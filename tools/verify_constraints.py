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

LEGACY_RE = re.compile(r"(?<![A-Za-z0-9_-])(-ql|-qm|-qh)(?![A-Za-z0-9_-])|\b(480p\d*|720p\d*|1080p60|240p10)\b")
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
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
from orthoflow_engine.tokens import PLANE_ROUTES, POINT_ROUTES, SUPPORTED_ROUTES  # noqa: E402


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
    radii = tokens["angles"].get("radii_mm", {})
    if radii != {"theta": 20.0, "phi": 26.0, "alpha": 36.0, "beta": 42.0}:
        errors.append(f"style_tokens: angles.radii_mm mismatch: {radii}")
    if float(tokens["angles"].get("arc_stagger_step_mm", 0)) != 6.0:
        errors.append("style_tokens: angles.arc_stagger_step_mm must be 6.0")
    if float(tokens["angles"].get("arc_arc_min_gap_mm", 0)) < 4.0:
        errors.append("style_tokens: angles.arc_arc_min_gap_mm must be >= 4.0")
    if float(tokens["angles"].get("label_side_tolerance_deg", 99)) > 2.0:
        errors.append("style_tokens: angles.label_side_tolerance_deg must be <= 2.0")
    if float(tokens["angles"].get("arc_end_foreign_warn_mm", 0)) != 1.5:
        errors.append("style_tokens: angles.arc_end_foreign_warn_mm must be 1.5")
    if int(tokens["timings"].get("max_simultaneous_animations", 99)) > 2:
        errors.append("style_tokens: timings.max_simultaneous_animations must be <= 2")
    if float(tokens["timings"].get("max_run_time", 99)) > 1.5:
        errors.append("style_tokens: timings.max_run_time must be <= 1.5")
    if float(tokens["layout"].get("label_clearance_min_mm", 0)) < 2.0:
        errors.append("style_tokens: layout.label_clearance_min_mm must be >= 2.0")
    if int(tokens["layout"]["scene_z_order"].get("dots", 0)) < 6:
        errors.append("style_tokens: scene_z_order.dots must be >= 6")
    sz = tokens["layout"]["scene_z_order"]
    if int(sz.get("cards", 0)) <= max(int(sz.get("protractor", 0)), int(sz.get("rim_compass", 0)), int(sz.get("roller", 0))):
        errors.append("style_tokens: scene_z_order.cards must be strictly above protractor, rim_compass, and roller")
    if int(sz.get("cards", 0)) + 1 >= int(sz.get("backdrop", 0)):
        errors.append("style_tokens: scene_z_order.cards + 1 must be strictly below backdrop")
    rh = tokens["timings"].get("reading_holds", {})
    for rk, op, limit in (
        ("intro_min_s", ">=", 4.0),
        ("intro_wps", "<=", 2.5),
        ("intro_question_max_s", "<=", 12.0),
        ("intro_given_max_s", "<=", 5.0),
        ("step_min_s", ">=", 2.0),
        ("step_wps", "<=", 3.0),
        ("slide_a_min_s", ">=", 8.0),
        ("slide_a_wps", "<=", 4.0),
        ("slide_a_max_s", "<=", 15.0),
        ("slide_b_min_s", ">=", 6.0),
        ("slide_c_min_s", ">=", 5.0),
    ):
        val = float(rh.get(rk, -1.0 if op == ">=" else 999.0))
        if (op == ">=" and val < limit) or (op == "<=" and val > limit):
            errors.append(f"style_tokens: timings.reading_holds.{rk}={val} violates {op} {limit}")
    z = tokens["layout"]["z_order"]
    if not (z["lines_arcs"] < z["instruments"] < z["dots"] < z["halo_labels"] < z["locus_labels"] < z["cards"]):
        errors.append("style_tokens: z_order must satisfy lines < instruments < dots < halo_labels < locus_labels < cards")
    if float(tokens["layout"].get("roller_edge_gap", 0)) < 0.04:
        errors.append("style_tokens: layout.roller_edge_gap must be >= 0.04")
    if float(tokens["instruments"].get("roller_length_mm", 0)) < 140:
        errors.append("style_tokens: instruments.roller_length_mm must be >= 140")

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


def check_skill_and_solver_uniqueness(errors: list[str]) -> None:
    """Enforce single SKILL.md under .agent/skills/orthoflow and single solver file."""
    orthoflow_dir = REPO_ROOT / ".agent" / "skills" / "orthoflow"
    skill_mds = sorted(orthoflow_dir.rglob("SKILL.md"))
    if skill_mds != [orthoflow_dir / "SKILL.md"]:
        rels = [str(p.relative_to(REPO_ROOT)) for p in skill_mds]
        errors.append(f"expected exactly one SKILL.md under .agent/skills/orthoflow, found: {rels}")
    for p in sorted(REPO_ROOT.rglob("*solver*.py")):
        if any(part in LEGACY_EXCL_DIRS for part in p.parts) or "tests" in p.parts:
            continue
        sp = str(p)
        if any(sp.startswith(pref) for pref in LEGACY_EXCL_PREFIXES):
            continue
        if p.resolve() != (REPO_ROOT / "tools" / "solve_lines.py").resolve():
            errors.append(f"unexpected second solver file: {p.relative_to(REPO_ROOT)}")


def check_push_review_tool(errors: list[str]) -> None:
    """Verify tools/push_review.py exists and cannot target protected branch main."""
    pr = REPO_ROOT / "tools" / "push_review.py"
    if not pr.exists():
        errors.append("missing tools/push_review.py")
        return
    src = pr.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(pr))
    default_ok = False
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "DEFAULT_BRANCH":
                    if isinstance(node.value, ast.Constant) and node.value.value == "review":
                        default_ok = True
                    else:
                        errors.append("tools/push_review.py: DEFAULT_BRANCH must be 'review'")
    if not default_ok:
        errors.append("tools/push_review.py: missing DEFAULT_BRANCH = 'review'")
    if '"main"' not in src or "FORBIDDEN_BRANCHES" not in src:
        errors.append("tools/push_review.py: must guard against targeting 'main'")


def check_arc_radii(errors: list[str], tokens: dict) -> None:
    """Verify every implemented problem has valid precomputed radii in core/arc_radii.json (no Manim)."""
    arc_radii_path = CORE_DIR / "arc_radii.json"
    if not arc_radii_path.exists():
        errors.append(f"missing precomputed arc radii file: {arc_radii_path}")
        return
    if str(REPO_ROOT) not in sys.path:
        sys.path.insert(0, str(REPO_ROOT))
    from orthoflow_engine.tokens import IMPLEMENTED_ROUTES
    from tools.solve_arcs import build_arc_points_np, build_problem_geometry_mm, segs_min_dist_np, segments_from_points_np

    data = json.loads(arc_radii_path.read_text(encoding="utf-8"))
    min_gap_mm = float(tokens["angles"].get("arc_arc_min_gap_mm", 4.0))
    role_map = {"theta": "θ", "phi": "φ", "alpha": "α", "beta": "β"}
    for vp in sorted((REPO_ROOT / "problems" / "ex4").glob("q*/verified.json")):
        v = json.loads(vp.read_text(encoding="utf-8"))
        if v.get("route") not in IMPLEMENTED_ROUTES:
            continue
        pid = str(v["id"])
        if pid not in data:
            errors.append(f"arc_radii.json: missing entry for implemented problem {pid}")
            continue
        rec = data[pid]
        r_th, r_ph, r_al, r_be = float(rec["theta"]), float(rec["phi"]), float(rec["alpha"]), float(rec["beta"])
        for rk, rv in (("theta", r_th), ("phi", r_ph), ("alpha", r_al), ("beta", r_be)):
            if not (14.0 <= rv <= 50.0):
                errors.append(f"arc_radii.json[{pid}]: {rk}={rv} outside [14, 50] mm")
        if r_al < r_th + 8.0 or r_be < r_ph + 8.0:
            errors.append(f"arc_radii.json[{pid}]: concentric spacing failed (theta={r_th}, phi={r_ph}, alpha={r_al}, beta={r_be})")
        if r_al < 30.0:
            errors.append(f"arc_radii.json[{pid}]: alpha={r_al} < 30 mm")
        if int(rec.get("score", {}).get("violations", 1)) != 0:
            errors.append(f"arc_radii.json[{pid}]: score.violations != 0")
        geom = build_problem_geometry_mm(v, tokens)
        segs = {
            k: segments_from_points_np(build_arc_points_np(*geom["vertices"][sym], float(rec[k]), geom["sweeps"][sym], n=64))
            for k, sym in role_map.items()
        }
        keys = list(segs.keys())
        for i in range(4):
            for j in range(i + 1, 4):
                g = segs_min_dist_np(*segs[keys[i]], *segs[keys[j]])
                if g < min_gap_mm - 1e-6:
                    errors.append(f"arc_radii.json[{pid}]: arc_arc_gap({keys[i]}, {keys[j]})={g:.3f} < {min_gap_mm} mm")


def check_qc_reports(errors: list[str], pack_id: str | None = None) -> tuple[int, list[dict], list[dict]]:
    """Scan qc_report_*.json (scoped to `pack_id` when given) for zero violations, fallbacks, and warnings."""
    if pack_id:
        reports = sorted(
            p for p in (REPO_ROOT / "scenes").rglob("qc_report_*.json")
            if p.parent.name == pack_id
        )
    else:
        reports = sorted((REPO_ROOT / "scenes").rglob("qc_report_*.json"))
    fallbacks: list[dict] = []
    warnings_list: list[dict] = []
    for rep_path in reports:
        rep = json.loads(rep_path.read_text(encoding="utf-8"))
        rel = rep_path.relative_to(REPO_ROOT)
        for key in (
            "violations",
            "angle_leader_violations",
            "instrument_overlaps",
            "locus_regression_violations",
            "label_arc_distance_violations",
            "arc_arc_gap_violations",
            "label_side_violations",
            "label_text_violations",
            "angle_placement_violations",
            "point_label_association_violations",
            "segment_tag_association_violations",
            "dim_alignment_violations",
            "mid_animation_step_overlap_violations",
            "mid_animation_instrument_card_violations",
            "hold_instrument_overlap_violations",
        ):
            vals = rep.get(key) or []
            if vals:
                errors.append(f"{rel}: {key} non-empty ({len(vals)}): {vals[:2]}")
        # Ex.5 (phase_3_planes): fail hard if any instrument passes behind a card.
        if "phase_3_planes" in str(rel):
            bh = rep.get("instrument_behind_card_events") or []
            if bh:
                errors.append(f"{rel}: instrument_behind_card_events non-empty ({len(bh)}): {bh[:2]}")
        for fb in rep.get("angle_label_fallbacks") or []:
            entry = {"problem_id": fb.get("problem_id", rep.get("problem_id")), "label": fb.get("label"), "report": str(rel)}
            if entry not in fallbacks:
                fallbacks.append(entry)
        for w in rep.get("warnings") or []:
            w_entry = {"problem_id": rep.get("problem_id"), "report": str(rel), **w}
            if w_entry not in warnings_list:
                warnings_list.append(w_entry)
    return len(reports), fallbacks, warnings_list


def check_pack(pack_path: Path, errors: list[str]) -> None:
    """Validate a problem verified.json pack."""
    v = json.loads(pack_path.read_text(encoding="utf-8"))
    if not v.get("checks", {}).get("pass"):
        errors.append(f"{pack_path}: checks.pass is not True")
    route = v.get("route")
    if route not in SUPPORTED_ROUTES and route not in POINT_ROUTES and route not in PLANE_ROUTES:
        errors.append(f"{pack_path}: unknown route {route!r}; supported: {sorted(SUPPORTED_ROUTES) + list(POINT_ROUTES) + list(PLANE_ROUTES)}")
    if v.get("projection") != "first_angle":
        errors.append(f"{pack_path}: projection must be 'first_angle'")


SECRET_KEY_RE = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
SECRET_PW_RE = re.compile(r"(?i)\b(?:password|passwd|ssh_pass)\s*[:=]\s*['\"][^'\"]+['\"]")
SECRET_IBSSH_RE = re.compile(r"ibssh_(?!REPLACE|YOUR|\*)[a-z0-9]+")
SECRET_SKIP_DIRS = {".git", "media", "renders", "goldens", "__pycache__", ".venv", "venv"}
SECRET_EXTS = {".py", ".sh", ".json", ".md", ".txt", ".yml", ".yaml", ".toml", ".cfg", ".ini"}


def check_secrets_and_remote_ignore(errors: list[str]) -> None:
    """Fail if remote.local.json is unignored or private keys / hardcoded passwords exist in repo files."""
    import os

    gi = REPO_ROOT / ".gitignore"
    if not gi.exists() or "remote.local.json" not in gi.read_text(encoding="utf-8", errors="ignore"):
        errors.append(".gitignore must ignore remote.local.json")
    for root, dirs, files in os.walk(REPO_ROOT):
        rel_root = Path(root).relative_to(REPO_ROOT).as_posix()
        dirs[:] = [
            d for d in dirs
            if d not in SECRET_SKIP_DIRS and (f"{rel_root}/{d}" if rel_root != "." else d) not in (".agent/skills/watch", ".agent/skills/rea-video")
        ]
        for fname in files:
            if fname == "remote.local.json":
                continue
            p = Path(root) / fname
            if p.suffix.lower() not in SECRET_EXTS:
                continue
            rel = p.relative_to(REPO_ROOT)
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if SECRET_KEY_RE.search(txt):
                errors.append(f"{rel}: contains a private key block")
            if SECRET_PW_RE.search(txt):
                errors.append(f"{rel}: contains a hardcoded password literal")
            if SECRET_IBSSH_RE.search(txt):
                errors.append(f"{rel}: contains an unredacted ibssh_ token")


def main() -> int:
    parser = argparse.ArgumentParser(description="OrthoFlow pre-render constraint verifier")
    parser.add_argument("--pack", type=str, default="", help="Optional path to verified.json, pack id (ex5_q03a, ex5_e01), or folder")
    parser.add_argument("--no-reports", action="store_true", help="Skip scanning qc_report_*.json")
    parser.add_argument("--all-reports", action="store_true", help="Scan all scenes/**/qc_report_*.json even when --pack is given")
    args = parser.parse_args()

    errors: list[str] = []
    tokens = check_tokens_and_profiles(errors)
    check_svg_assets(errors)
    check_python_sources(errors, tokens)
    check_legacy_flags(errors)
    check_skill_and_solver_uniqueness(errors)
    check_push_review_tool(errors)
    check_arc_radii(errors, tokens)
    check_secrets_and_remote_ignore(errors)

    pack_path: Path | None = None
    scoped_pack_id: str | None = None
    if args.pack:
        p = Path(args.pack)
        if not p.is_absolute():
            cand = REPO_ROOT / p
            if not cand.exists():
                m_ex = re.match(r"^(ex\d+)_((?:q\d+[ab]?)|(?:e\d+))$", args.pack.lower())
                if m_ex:
                    cand = REPO_ROOT / "problems" / m_ex.group(1) / m_ex.group(2) / "verified.json"
                else:
                    norm = args.pack.lower().replace("ex4_", "")
                    cand = REPO_ROOT / "problems" / "ex4" / norm / "verified.json"
            p = cand
        if p.is_dir():
            p = p / "verified.json"
        if not p.exists():
            errors.append(f"pack not found: {p}")
        else:
            pack_path = p
            check_pack(p, errors)
            try:
                scoped_pack_id = str(json.loads(p.read_text(encoding="utf-8")).get("id", "")).strip() or None
            except Exception:
                scoped_pack_id = None

    if args.no_reports:
        report_count, fallbacks, warnings_list = 0, [], []
    elif args.all_reports or not scoped_pack_id:
        report_count, fallbacks, warnings_list = check_qc_reports(errors)
    else:
        report_count, fallbacks, warnings_list = check_qc_reports(errors, pack_id=scoped_pack_id)

    if report_count:
        print(f"QC reports scanned: {report_count} | angle_label_fallbacks: {len(fallbacks)} {fallbacks} | warnings: {len(warnings_list)}")
    if errors:
        print("CONSTRAINTS FAIL:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("CONSTRAINTS PASS (0 violations)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
