"""Golden PNG checksum (unit) and live Manim drift (integration) tests for Q6."""

from __future__ import annotations

import hashlib
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
GOLDENS_DIR = REPO_ROOT / "goldens"
Q6_GOLDENS_DIR = GOLDENS_DIR / "ex4_q06"
MANIFEST_PATH = GOLDENS_DIR / "MANIFEST.sha256"
DIFF_MASK_DIR = REPO_ROOT / "media" / "diff_masks"
STOPS = ("B5", "B7", "SLIDE_A", "SLIDE_B", "SLIDE_C")
GOLDEN_SPECS: dict[str, tuple[str, tuple[str, ...]]] = {
    "ex4_q01": ("q01", ("P3", "P4", "B7", "SLIDE_A", "SLIDE_B", "SLIDE_C")),
    "ex4_q02": ("q02", ("P4", "S1", "S2", "B7", "SLIDE_C")),
    "ex4_q03": ("q03", ("P3", "P4", "B7", "SLIDE_C")),
    "ex4_q04": ("q04", ("P4", "S1", "S2", "S3", "B7", "SLIDE_C")),
    "ex4_q05": ("q05", ("C1", "C2", "C3", "B7", "SLIDE_C")),
    "ex4_q06": ("q06", ("B5", "B7", "SLIDE_A", "SLIDE_B", "SLIDE_C")),
    "ex4_q07": ("q07", ("B3-T1", "B3-T2", "B5", "B7", "SLIDE_C")),
    "ex4_q08": ("q08", ("B3-T2", "B6", "B3-θ", "B7", "SLIDE_C")),
    "ex4_q09": ("q09", ("B2", "B4", "B6", "B3-θ", "B3-φ", "B7", "SLIDE_A", "SLIDE_C")),
    "ex4_q10": ("q10", ("B3-θ", "B3-β", "B3-φ", "B7", "SLIDE_C")),
    "ex4_q11": ("q11", ("B2", "B3-φ", "B6", "B3-θ", "B7", "SLIDE_C")),
    "ex4_q12": ("q12", ("B5", "B7")),
    "ex4_q13": ("q13", ("B3-α", "B3-β", "B6", "B3-φ", "B7", "SLIDE_C")),
    "ex4_q14": ("q14", ("B3-TV", "B5", "B7", "SLIDE_C")),
    "ex4_q15": ("q15", ("B2", "B3-θ", "B4", "B3-φ", "B7", "SLIDE_C")),
    "ex4_q16": ("q16", ("B3-α", "B3-T2", "B6", "B3-θ", "B7", "SLIDE_C")),
    "ex4_q17": ("q17", ("B3-φ", "B4", "B6", "B3-θ", "B7", "SLIDE_C")),
    "ex5_q01": ("q01", ("P3", "P4", "P5", "P6", "P8", "B7", "SLIDE_A", "SLIDE_A2", "SLIDE_B", "SLIDE_C")),
    "ex5_q02": ("q02", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q03a": ("q03a", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q03b": ("q03b", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q04": ("q04", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q05a": ("q05a", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q05b": ("q05b", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q06": ("q06", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q07": ("q07", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q08": ("q08", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q09": ("q09", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q10": ("q10", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q11": ("q11", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q12a": ("q12a", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_q12b": ("q12b", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_e01": ("e01", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_e02": ("e02", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_e03": ("e03", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_e04": ("e04", ("B7", "SLIDE_A", "SLIDE_A2")),
    "ex5_e05": ("e05", ("B7", "SLIDE_A", "SLIDE_A2")),
}


def _manim_available() -> bool:
    return importlib.util.find_spec("manim") is not None


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_manifest(path: Path) -> tuple[dict[str, tuple[float, float]], dict[str, str]]:
    tols: dict[str, tuple[float, float]] = {}
    hashes: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("# tol:"):
            parts = line[6:].strip().split()
            kv = dict(p.split("=", 1) for p in parts[1:])
            tols[parts[0]] = (float(kv["max_mean_abs"]), float(kv["max_pct_diff_px"]))
        elif not line.startswith("#"):
            digest, rel = line.split(None, 1)
            hashes[rel.strip()] = digest.strip()
    return tols, hashes


def compare_images(
    ref_path: Path,
    cur_path: Path,
    max_mean_abs: float,
    max_pct_diff_px: float,
    diff_mask_out: Path | None = None,
) -> tuple[bool, dict]:
    """Compare two PNGs; write a diff-mask PNG whenever any pixel differs."""
    with Image.open(ref_path) as im_a, Image.open(cur_path) as im_b:
        a = np.asarray(im_a.convert("RGB"), dtype=np.int16)
        b = np.asarray(im_b.convert("RGB"), dtype=np.int16)
    if a.shape != b.shape:
        return False, {"error": f"shape mismatch {a.shape} vs {b.shape}"}
    diff = np.abs(a - b)
    mean_abs = float(diff.mean())
    mask = diff.max(axis=2) > 5
    pct_diff = float(mask.mean() * 100.0)
    if (mean_abs > 0.0 or pct_diff > 0.0) and diff_mask_out is not None:
        diff_mask_out.parent.mkdir(parents=True, exist_ok=True)
        vis = b.astype(np.uint8).copy()
        vis[mask] = [255, 0, 0]
        Image.fromarray(vis).save(diff_mask_out)
    passed = mean_abs <= max_mean_abs and pct_diff <= max_pct_diff_px
    return passed, {"mean_abs": round(mean_abs, 4), "pct_diff_px": round(pct_diff, 4)}


class TestGoldensUnit(unittest.TestCase):
    """Fast unit tests (no Manim): goldens exist at 640x360 and checksums match MANIFEST.sha256."""

    def test_manifest_and_goldens_match(self) -> None:
        self.assertTrue(MANIFEST_PATH.exists(), f"Missing {MANIFEST_PATH}")
        tols, hashes = _parse_manifest(MANIFEST_PATH)
        for prob_id, (q_tag, stops) in GOLDEN_SPECS.items():
            for s in stops:
                rel = f"{prob_id}/{q_tag}_{s}.png"
                with self.subTest(golden=rel):
                    p = GOLDENS_DIR / rel
                    self.assertTrue(p.exists(), f"Missing golden: {p}")
                    self.assertIn(rel, hashes, f"Missing checksum in MANIFEST.sha256 for {rel}")
                    self.assertIn(rel, tols, f"Missing tolerance in MANIFEST.sha256 for {rel}")
                    self.assertEqual(_sha256(p), hashes[rel], f"Checksum mismatch for {rel}")
                    with Image.open(p) as im:
                        self.assertEqual(im.size, (640, 360))


@unittest.skipUnless(
    sys.platform.startswith("linux") and _manim_available() and os.environ.get("ORTHOFLOW_INTEGRATION") == "1",
    "Golden drift integration tests run only on Linux VPS (set ORTHOFLOW_INTEGRATION=1); skipped on Windows",
)
class TestGoldensIntegration(unittest.TestCase):
    """Integration test: render all golden keyframes into temp dirs and compare against goldens/."""

    def test_render_keyframes_no_drift(self) -> None:
        tols, _ = _parse_manifest(MANIFEST_PATH)
        for prob_id, (q_tag, stops) in GOLDEN_SPECS.items():
            with self.subTest(problem=prob_id), tempfile.TemporaryDirectory() as tmp:
                tmp_dir = Path(tmp)
                cmd = [
                    sys.executable,
                    str(REPO_ROOT / "tools" / "render.py"),
                    "--pack", prob_id,
                    "--keyframes",
                    "--stop-at", *stops,
                    "--parallel", "1",
                    "--out", str(tmp_dir),
                ]
                res = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)
                drifts = []
                for s in stops:
                    rel = f"{prob_id}/{q_tag}_{s}.png"
                    max_ma, max_pct = tols[rel]
                    ok, metrics = compare_images(
                        GOLDENS_DIR / rel,
                        tmp_dir / f"{q_tag}_{s}.png",
                        max_ma,
                        max_pct,
                        diff_mask_out=DIFF_MASK_DIR / f"{prob_id}_{s}_diff.png",
                    )
                    if not ok:
                        drifts.append(f"{rel}: {metrics}")
                self.assertEqual(drifts, [], msg="Golden drift failed: " + "; ".join(drifts))


if __name__ == "__main__":
    unittest.main()
