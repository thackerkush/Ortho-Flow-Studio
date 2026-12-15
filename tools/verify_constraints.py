#!/usr/bin/env python3
"""Pre-render static constraint verifier for OrthoFlow Studio (< 5 s, no Manim import)."""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CORE_DIR = REPO_ROOT / ".agent" / "skills" / "orthoflow" / "core"
TOKENS_PATH = CORE_DIR / "style_tokens.json"
PROFILES_PATH = CORE_DIR / "render_profiles.json"
ASSETS_DIR = REPO_ROOT / "scenes" / "assets"

LEGACY_RE = re.compile(r"(-ql|-qm|-qh|480p|720p|1080p60|240p10)")
LEGACY_EXCL_DIRS = {
    "media",
    "renders",
    "partial_movie_files",
    "__pycache__",
    ".git",
    ".venv",
    "venv",
    "adtw_references",
}
LEGACY_EXCL_PREFIXES = (
    str(REPO_ROOT / "docs" / "archive"),
    str(REPO_ROOT / ".agent" / "skills" / "edg-adtw-core"),
    str(REPO_ROOT / ".agent" / "skills" / "rea-video"),
    str(REPO_ROOT / ".agent" / "skills" / "watch"),
    str(REPO_ROOT / "tools" / "verify_constraints.py"),
)
TEXT_EXTS = {".md", ".py", ".json", ".txt", ".cfg", ".yaml", ".yml", ".ps1", ".sh", ".toml", ".ini"}
FORBIDDEN_MANIM_CALLS = ("MathTex", "Tex", "SingleStringMathTex", "ThreeDScene")
SUPPORTED_ROUTES = {
    "TL_THETA_PHI", "TL_TV_FV", "TL_FV_BZ", "ENDPROJ_POS", "TL_THETA_BETA",
    "ENDPROJ_PHI", "ALPHA_BETA_FV", "TV_THETA_PHI", "ENDPROJ_FV_THETA",
    "TL_FV_ALPHA", "PHI_TV_BY",
}


def check_tokens_and_profiles(errors: list[str]) -> dict:
    """Validate style_tokens.json and render_profiles.json against non-negotiable standards."""
    tokens = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    profiles = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))

    if tokens["font"].get("latex_allowed") is not False:
        errors.append("style_tokens: font.latex_allowed must be false")
    if tokens["font"].get("italics_allowed") is not False:
        errors.append("style_tokens: font.italics_allowed must be false")
    if tokens["angles"].get("no_leaders") is not True:
        errors.append("style_tokens: angles.no_leaders must be true")
    if int(tokens["timings"].get("max_simultaneous_animations", 99)) > 2:
        errors.append("style_tokens: timings.max_simultaneous_animations must be <= 2")
    if float(tokens["timings"].get("max_run_time", 99)) > 1.5:
        errors.append("style_tokens: timings.max_run_time must be <= 1.5")
    if float(tokens["layout"].get("label_clearance_min_mm", 0)) < 2.0:
        errors.append("style_tokens: layout.label_clearance_min_mm must be >= 2.0")
    if int(tokens["layout"]["scene_z_order"].get("dots", 0)) < 6:
        errors.append("style_tokens: scene_z_order.dots must be >= 6")
    z = tokens["layout"]["z_order"]
    if not (z["lines_arcs"] < z["instruments"] < z["dots"] < z["halo_labels"] < z["locus_labels"] < z["cards"]):
        errors.append("style_tokens: z_order must satisfy lines < instruments < dots < halo_labels < locus_labels < cards")

    if profiles.get("renderer") != "cairo":
        errors.append("render_profiles: renderer must be 'cairo'")
    if int(profiles.get("one_parallel_render_max", 99)) != 1:
        errors.append("render_profiles: one_parallel_render_max must be 1")
    draft = profiles.get("draft", {})
    final = profiles.get("final", {})
    if draft.get("resolution") != "640x360" or draft.get("fps") != 15:
        errors.append("render_profiles: draft must be 640x360 @ 15 fps")
    if final.get("resolution") != "1920x1080" or final.get("fps") != 30:
        errors.append("render_profiles: final must be 1920x1080 @ 30 fps")
    for bad in ("1080p60", "480p30", "240p10"):
        if bad in profiles:
            errors.append(f"render_profiles: legacy profile {bad} must not exist")
    return tokens


def check_svg_assets(errors: list[str]) -> None:
    """Verify SVG assets exist, contain no <text>/<tspan>, and compass has no crossbar."""
    required = [
        "adtw_roller_scale.svg",
        "adtw_protractor.svg",
        "adtw_compass_needle_arm.svg",
        "adtw_compass_pencil_arm.svg",
        "adtw_french_curve.svg",
    ]
    for fname in required:
        p = ASSETS_DIR / fname
        if not p.exists():
            errors.append(f"missing SVG asset: {p}")
            continue
        root = ET.fromstring(p.read_text(encoding="utf-8"))
        for elem in root.iter():
            tag = elem.tag.rsplit("}", 1)[-1].lower()
            if tag in ("text", "tspan"):
                errors.append(f"SVG {fname} contains forbidden <{tag}> element")
            if "compass" in fname and tag == "rect":
                errors.append(f"SVG {fname} contains unexpected <rect> (possible crossbar)")


def check_python_sources(errors: list[str], tokens: dict) -> None:
    """AST check on scenes/ and orthoflow_engine/ without importing Manim."""
    max_rt = float(tokens["timings"]["max_run_time"])
    py_files = sorted(
        list((REPO_ROOT / "scenes").rglob("*.py")) + list((REPO_ROOT / "orthoflow_engine").rglob("*.py"))
    )
    for py_file in py_files:
        if "__pycache__" in py_file.parts:
            continue
        src = py_file.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id in FORBIDDEN_MANIM_CALLS:
                errors.append(f"{py_file.relative_to(REPO_ROOT)}:{node.lineno}: forbidden Manim symbol {node.id}")
            elif isinstance(node, ast.alias) and node.name in FORBIDDEN_MANIM_CALLS:
                errors.append(f"{py_file.relative_to(REPO_ROOT)}:{node.lineno}: forbidden Manim import {node.name}")
            elif isinstance(node, ast.Call):
                for kw in node.keywords:
                    if kw.arg == "run_time" and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, (int, float)):
                        if float(kw.value.value) > max_rt:
                            errors.append(f"{py_file.relative_to(REPO_ROOT)}:{node.lineno}: run_time={kw.value.value} > {max_rt}")
                    if kw.arg in ("slant", "font_style") and isinstance(kw.value, ast.Constant) and "italic" in str(kw.value.value).lower():
                        errors.append(f"{py_file.relative_to(REPO_ROOT)}:{node.lineno}: italic text forbidden")


def check_legacy_flags(errors: list[str]) -> None:
    """Scan repo docs, skills, scripts, and READMEs for unmarked legacy render flags/profiles."""
    for p in sorted(REPO_ROOT.rglob("*")):
        if any(part in LEGACY_EXCL_DIRS for part in p.parts):
            continue
        sp = str(p)
        if any(sp.startswith(pref) for pref in LEGACY_EXCL_PREFIXES):
            continue
        if not p.is_file() or p.suffix.lower() not in TEXT_EXTS:
            continue
        for lineno, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if LEGACY_RE.search(line) and "legacy" not in line.lower():
                errors.append(f"unmarked legacy render flag at {p.relative_to(REPO_ROOT)}:{lineno}: {line.strip()[:90]}")


def check_pack(pack_path: Path, errors: list[str]) -> None:
    """Validate a problem verified.json pack."""
    v = json.loads(pack_path.read_text(encoding="utf-8"))
    if not v.get("checks", {}).get("pass"):
        errors.append(f"{pack_path}: checks.pass is not True")
    route = v.get("route")
    if route not in SUPPORTED_ROUTES:
        errors.append(f"{pack_path}: unknown route {route!r}; supported: {sorted(SUPPORTED_ROUTES)}")
    if v.get("projection") != "first_angle":
        errors.append(f"{pack_path}: projection must be 'first_angle'")


def main() -> int:
    parser = argparse.ArgumentParser(description="OrthoFlow pre-render constraint verifier")
    parser.add_argument("--pack", type=str, default="", help="Optional path to verified.json or problem folder")
    args = parser.parse_args()

    errors: list[str] = []
    tokens = check_tokens_and_profiles(errors)
    check_svg_assets(errors)
    check_python_sources(errors, tokens)
    check_legacy_flags(errors)

    if args.pack:
        p = Path(args.pack)
        if not p.is_absolute():
            cand = REPO_ROOT / p
            if not cand.exists():
                norm = args.pack.lower().replace("ex4_", "")
                cand = REPO_ROOT / "problems" / "ex4" / norm / "verified.json"
            p = cand
        if p.is_dir():
            p = p / "verified.json"
        if not p.exists():
            errors.append(f"pack not found: {p}")
        else:
            check_pack(p, errors)

    if errors:
        print("CONSTRAINTS FAIL:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("CONSTRAINTS PASS (0 violations)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
