"""No-network tests for tools/push_review.py using a temporary repo and bare remote."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
PUSH_REVIEW = REPO_ROOT / "tools" / "push_review.py"


def _git(args: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
    res = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)
    if check and res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {res.stderr or res.stdout}")
    return res


def _setup_temp_repo(base: Path) -> tuple[Path, Path]:
    bare = base / "remote.git"
    work = base / "work"
    _git(["init", "--bare", str(bare)], cwd=base)
    _git(["clone", str(bare), str(work)], cwd=base)
    _git(["config", "user.name", "Test User"], cwd=work)
    _git(["config", "user.email", "test@example.com"], cwd=work)
    _git(["checkout", "-b", "main"], cwd=work)

    # Commit minimal valid structure on main
    (work / "README.md").write_text("main\n", encoding="utf-8")
    (work / "media").mkdir(parents=True, exist_ok=True)
    (work / ".gitignore").write_text("media/\n", encoding="utf-8")
    prob_dir = work / "problems" / "ex4" / "q06"
    prob_dir.mkdir(parents=True, exist_ok=True)
    (prob_dir / "verified.json").write_text(json.dumps({"id": "ex4_q06", "question": 6}), encoding="utf-8")

    scene_dir = work / "scenes" / "phase_1_lines_and_points" / "ex4_q06"
    scene_dir.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (640, 360), "#FFFFFF").save(scene_dir / "q06_B7.png")
    Image.new("RGB", (426, 240), "#FFFFFF").save(scene_dir / "q06_contact_sheet.png")
    (scene_dir / "qc_report_B7.json").write_text(
        json.dumps({"problem_id": "ex4_q06", "stop_at": "B7", "violations": [], "min_clearance_mm": 2.1}),
        encoding="utf-8",
    )
    (scene_dir / "actual.json").write_text("{}", encoding="utf-8")
    (scene_dir / "beat_timestamps.json").write_text('{"schema_version":"1.0","beats":[]}', encoding="utf-8")

    (work / "tools").mkdir(parents=True, exist_ok=True)
    (work / "tools" / "verify_constraints.py").write_text("print('CONSTRAINTS PASS (0 violations)')\n", encoding="utf-8")

    _git(["add", "-A"], cwd=work)
    _git(["commit", "-m", "initial"], cwd=work)
    _git(["push", "-u", "origin", "main"], cwd=work)

    # Create uncommitted changes on main that must remain untouched
    (work / "README.md").write_text("main\nuncommitted edit\n", encoding="utf-8")
    return bare, work


class TestPushReview(unittest.TestCase):
    """Test orphan review publishing, pruning, main isolation, and size/branch guards."""

    def test_orphan_publish_prunes_to_5_and_preserves_main(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bare, work = _setup_temp_repo(base)
            main_sha_before = _git(["rev-parse", "HEAD"], cwd=work).stdout.strip()
            status_before = _git(["status", "--porcelain"], cwd=work).stdout

            for i in range(6):
                res = subprocess.run(
                    [
                        sys.executable, str(PUSH_REVIEW),
                        "--repo", str(work),
                        "--name", f"slug-{i}",
                        "--pack", "q06",
                        "--stops", "B7",
                        "--no-render",
                        "--with-diff",
                        "--notes", f"note {i}",
                    ],
                    capture_output=True, text=True,
                )
                self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)

            # Working branch & uncommitted tree unchanged
            self.assertEqual(_git(["rev-parse", "HEAD"], cwd=work).stdout.strip(), main_sha_before)
            self.assertEqual(_git(["status", "--porcelain"], cwd=work).stdout, status_before)
            self.assertEqual(_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=work).stdout.strip(), "main")

            # Verify orphan branch on bare remote
            inspect = base / "inspect"
            _git(["clone", "--branch", "review", str(bare), str(inspect)], cwd=base)
            # No shared history with main
            main_sha_remote = _git(["rev-parse", "main"], cwd=bare).stdout.strip()
            review_sha_remote = _git(["rev-parse", "review"], cwd=bare).stdout.strip()
            mb = _git(["merge-base", main_sha_remote, review_sha_remote], cwd=bare, check=False)
            self.assertNotEqual(mb.returncode, 0)

            folders = sorted(d.name for d in (inspect / "review").iterdir() if d.is_dir())
            self.assertEqual(len(folders), 5)
            self.assertTrue((inspect / "review" / "LATEST.md").exists())
            latest_folder = folders[-1]
            review_md_path = inspect / "review" / latest_folder / "REVIEW.md"
            self.assertTrue(review_md_path.exists())
            review_md = review_md_path.read_text(encoding="utf-8")
            self.assertIn("- `ex4_q06`:\n  - `360p15`: PASS", review_md)
            pack_root = inspect / "review" / latest_folder / "ex4_q06"
            self.assertFalse((pack_root / "qc_report_B7.json").exists())
            self.assertFalse((pack_root / "actual.json").exists())
            self.assertFalse((pack_root / "beat_timestamps.json").exists())
            self.assertTrue((pack_root / "360p15" / "qc_report_B7.json").exists())
            self.assertTrue((pack_root / "360p15" / "q06_B7.png").exists())
            self.assertTrue((inspect / "review" / latest_folder / "working_tree.patch").exists())
            self.assertIn("uncommitted edit", (inspect / "review" / latest_folder / "working_tree.patch").read_text(encoding="utf-8"))

    def test_refuses_oversized_and_main_branch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            _, work = _setup_temp_repo(base)

            # Refuse target branch main
            res_main = subprocess.run(
                [sys.executable, str(PUSH_REVIEW), "--repo", str(work), "--name", "bad", "--branch", "main", "--no-render"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(res_main.returncode, 0)

            # Refuse oversized bundle (> 25 MB)
            big = work / "big.bin"
            big.write_bytes(b"0" * (26 * 1024 * 1024))
            res_big = subprocess.run(
                [sys.executable, str(PUSH_REVIEW), "--repo", str(work), "--name", "big", "--pack", "q06", "--no-render", "--include", str(big)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(res_big.returncode, 0)

    def test_feature_branch_diff_uses_merge_base_with_main(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bare, work = _setup_temp_repo(base)
            _git(["checkout", "-b", "feat/arc-test"], cwd=work)
            (work / "committed_feature.txt").write_text("committed change on feature\n", encoding="utf-8")
            _git(["add", "committed_feature.txt"], cwd=work)
            _git(["commit", "-m", "feature commit"], cwd=work)

            res = subprocess.run(
                [sys.executable, str(PUSH_REVIEW), "--repo", str(work), "--name", "feat-diff", "--pack", "q06", "--stops", "B7", "--no-render", "--with-diff"],
                capture_output=True, text=True,
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)
            inspect = base / "inspect_feat"
            _git(["clone", "--branch", "review", str(bare), str(inspect)], cwd=base)
            folders = sorted(d.name for d in (inspect / "review").iterdir() if d.is_dir())
            patch_txt = (inspect / "review" / folders[-1] / "working_tree.patch").read_text(encoding="utf-8")
            self.assertIn("committed change on feature", patch_txt)
            self.assertIn("uncommitted edit", patch_txt)


if __name__ == "__main__":
    unittest.main()
