#!/usr/bin/env python3
"""Explicitly approve rendered keyframes into goldens/<problem_id>/ and update MANIFEST.sha256."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
GOLDENS_ROOT = REPO_ROOT / "goldens"
MANIFEST_PATH = GOLDENS_ROOT / "MANIFEST.sha256"
DEFAULT_STOPS = ("B5", "B7", "SLIDE_A", "SLIDE_B", "SLIDE_C")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_manifest(path: Path) -> tuple[dict[str, tuple[float, float]], dict[str, str], list[str]]:
    """Return `(tolerances, hashes, notes)` from MANIFEST.sha256."""
    tols: dict[str, tuple[float, float]] = {}
    hashes: dict[str, str] = {}
    notes: list[str] = []
    if not path.exists():
        return tols, hashes, notes
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# tol:"):
            parts = line[6:].strip().split()
            rel = parts[0]
            kv = dict(p.split("=", 1) for p in parts[1:])
            tols[rel] = (float(kv["max_mean_abs"]), float(kv["max_pct_diff_px"]))
        elif line.startswith("# note:"):
            notes.append(line[7:].strip())
        elif not line.startswith("#"):
            digest, rel = line.split(None, 1)
            hashes[rel.strip()] = digest.strip()
    return tols, hashes, notes


def write_manifest(path: Path, tols: dict[str, tuple[float, float]], hashes: dict[str, str], notes: list[str]) -> None:
    lines = ["# OrthoFlow Approved Goldens Manifest"]
    for rel in sorted(tols):
        ma, mp = tols[rel]
        lines.append(f"# tol: {rel} max_mean_abs={ma:.2f} max_pct_diff_px={mp:.2f}")
    for note in notes:
        lines.append(f"# note: {note}")
    for rel in sorted(hashes):
        lines.append(f"{hashes[rel]}  {rel}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Approve rendered keyframes into goldens/ and update MANIFEST.sha256")
    ap.add_argument("--pack", default="q06", help="Problem id (e.g. q06 or ex4_q06)")
    ap.add_argument("--stops", nargs="+", default=list(DEFAULT_STOPS), help="Keyframe tags to approve")
    ap.add_argument("--max-mean-abs", type=float, default=0.10, help="Per-file mean_abs pixel drift tolerance")
    ap.add_argument("--max-pct-diff", type=float, default=0.15, help="Per-file differing pixels %% tolerance")
    ap.add_argument("--note", default="", help="Optional approval note to record in MANIFEST.sha256")
    args = ap.parse_args()

    import re as _re

    m_ex = _re.match(r"^(ex\d+)_((?:q\d+[ab]?)|(?:e\d+))$", args.pack.strip().lower())
    if m_ex:
        ex_tag, q_tag = m_ex.group(1), m_ex.group(2)
        prob_id = f"{ex_tag}_{q_tag}"
        vp = REPO_ROOT / "problems" / ex_tag / q_tag / "verified.json"
    else:
        norm = args.pack.lower().replace("ex4_", "")
        prob_id = f"ex4_{norm}"
        q_tag = norm
        vp = REPO_ROOT / "problems" / "ex4" / norm / "verified.json"
    phase_folder = "phase_1_lines_and_points"
    if vp.exists():
        v_data = json.loads(vp.read_text(encoding="utf-8"))
        if v_data.get("kind") == "planes":
            phase_folder = "phase_3_planes"
    src_dir = REPO_ROOT / "scenes" / phase_folder / prob_id
    dst_dir = GOLDENS_ROOT / prob_id
    dst_dir.mkdir(parents=True, exist_ok=True)

    tols, hashes, notes = parse_manifest(MANIFEST_PATH)
    for s in args.stops:
        src_png = src_dir / f"{q_tag}_{s}.png"
        qc_json = src_dir / f"qc_report_{s}.json"
        if not src_png.exists():
            raise FileNotFoundError(f"Missing rendered keyframe: {src_png}")
        if qc_json.exists():
            rep = json.loads(qc_json.read_text(encoding="utf-8"))
            if rep.get("violations"):
                raise RuntimeError(f"Refusing to approve {src_png}: QC violations present: {rep['violations']}")
        with Image.open(src_png) as im:
            if im.size != (640, 360):
                raise RuntimeError(f"Expected 640x360 golden, got {im.size} for {src_png}")
        dst_png = dst_dir / src_png.name
        shutil.copy2(src_png, dst_png)
        rel = f"{prob_id}/{src_png.name}"
        hashes[rel] = sha256_file(dst_png)
        tols[rel] = (0.05, 0.05) if s in ("SLIDE_A", "SLIDE_B") or s.startswith("SLIDE_A") else (args.max_mean_abs, args.max_pct_diff)
        print(f"Approved {rel} ({hashes[rel][:12]}...)")

    if args.note and args.note not in notes:
        notes.append(args.note)
    write_manifest(MANIFEST_PATH, tols, hashes, notes)
    print(f"Updated {MANIFEST_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
