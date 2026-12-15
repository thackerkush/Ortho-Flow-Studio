"""Golden PNG pixel-drift comparison utility/test for Q6 (B5, B7, SLIDE_A/B/C)."""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
Q6_DIR = REPO_ROOT / "scenes" / "phase_1_lines_and_points" / "ex4_q06"
STOPS = ("B5", "B7", "SLIDE_A", "SLIDE_B", "SLIDE_C")


def compare_images(ref_path: Path, cur_path: Path, max_mean_abs: float = 1.5, max_pct_diff_px: float = 0.25) -> tuple[bool, dict]:
    """Compare two PNGs with small pixel tolerance; return `(passed, metrics)`."""
    with Image.open(ref_path) as im_a, Image.open(cur_path) as im_b:
        a = np.asarray(im_a.convert("RGB"), dtype=np.int16)
        b = np.asarray(im_b.convert("RGB"), dtype=np.int16)
    if a.shape != b.shape:
        return False, {"error": f"shape mismatch {a.shape} vs {b.shape}"}
    diff = np.abs(a - b)
    mean_abs = float(diff.mean())
    pct_diff = float((diff.max(axis=2) > 5).mean() * 100.0)
    passed = mean_abs <= max_mean_abs and pct_diff <= max_pct_diff_px
    return passed, {
        "mean_abs": round(mean_abs, 4),
        "pct_diff_px": round(pct_diff, 4),
        "sha_match": hashlib.sha256(ref_path.read_bytes()).hexdigest() == hashlib.sha256(cur_path.read_bytes()).hexdigest(),
    }


def snapshot_goldens(snapshot_dir: Path) -> None:
    """Copy current Q6 goldens into snapshot_dir before post-refactor comparison."""
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    for s in STOPS:
        shutil.copy2(Q6_DIR / f"q06_{s}.png", snapshot_dir / f"q06_{s}.png")


def verify_against_snapshot(snapshot_dir: Path) -> int:
    """Compare Q6 goldens in Q6_DIR against pre-refactor snapshots."""
    all_ok = True
    for s in STOPS:
        ref = snapshot_dir / f"q06_{s}.png"
        cur = Q6_DIR / f"q06_{s}.png"
        ok, metrics = compare_images(ref, cur)
        print(f"DRIFT {s}: {'PASS' if ok else 'FAIL'} {metrics}")
        if not ok:
            all_ok = False
    return 0 if all_ok else 1


class TestGoldensPresent(unittest.TestCase):
    """Verify Q6 360p15 goldens exist at 640x360."""

    def test_q06_goldens_exist_360p(self) -> None:
        for s in STOPS:
            p = Q6_DIR / f"q06_{s}.png"
            self.assertTrue(p.exists(), f"Missing golden: {p}")
            with Image.open(p) as im:
                self.assertEqual(im.size, (640, 360))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", default="", help="Copy Q6 goldens to snapshot dir")
    ap.add_argument("--compare", default="", help="Compare Q6 goldens against snapshot dir")
    args = ap.parse_args()
    if args.snapshot:
        snapshot_goldens(Path(args.snapshot))
        print(f"Snapshotted {len(STOPS)} Q6 goldens to {args.snapshot}")
    elif args.compare:
        sys.exit(verify_against_snapshot(Path(args.compare)))
    else:
        for s in STOPS:
            p = Q6_DIR / f"q06_{s}.png"
            if not p.exists():
                print(f"MISSING GOLDEN: {p}")
                sys.exit(1)
        print("All 5 Q6 goldens present.")
