"""Offline unit tests for tools/remote.py (fake transport, no network, no real VPS)."""

from __future__ import annotations

import json
import tarfile
import tempfile
import unittest
from pathlib import Path

from tools import remote as rem


class FakeTransport(rem.Transport):
    """Records SSH/SCP commands and returns canned responses."""

    def __init__(self, responses: list[rem.CmdResult] | None = None, secret_user: str | None = None) -> None:
        super().__init__(dry_run=False, secret_user=secret_user)
        self._responses = list(responses or [])

    def run(self, cmd: list[str], check: bool = True) -> rem.CmdResult:
        self.calls.append(cmd)
        if self._responses:
            res = self._responses.pop(0)
            if check and res.returncode != 0:
                raise RuntimeError(f"Fake failure: {self._fmt(cmd)}")
            return res
        return rem.CmdResult(0, "", "")


MOCK_USER = "ibssh_" + "secret123abc"


def _write_cfg(path: Path, **overrides: object) -> Path:
    data = {
        "host": "ssh.instabox.sh",
        "port": 2222,
        "user": MOCK_USER,
        "key_path": "/tmp/fake_key",
        "remote_dir": "/data/orthoflow",
        "transport": "ssh-stream",
        "keyframe_workers": 3,
        "video_workers": 2,
        "min_free_ram_gb": 1.5,
        "min_free_disk_gb": 3.0,
    }
    data.update(overrides)
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


class TestRemoteOffload(unittest.TestCase):
    def test_missing_config_refused(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rc = rem.main(["--config", str(Path(td) / "missing.json"), "doctor"])
            self.assertEqual(rc, 1)

    def test_config_validation_rejects_root_bad_port_and_bad_transport(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for kw in ({"user": "root"}, {"port": 70000}, {"remote_dir": "../escape"}, {"transport": "ftp"}):
                p = _write_cfg(Path(td) / f"cfg_{next(iter(kw))}.json", **kw)
                with self.assertRaises(ValueError):
                    rem.load_config(p)

    def test_ssh_stream_and_scp_o_command_construction(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cfg = rem.load_config(_write_cfg(Path(td) / "cfg.json"))
            ssh_cmd = rem.build_ssh_cmd(cfg, "echo hi")
            self.assertEqual(ssh_cmd[:2], ["ssh", "-T"])
            self.assertIn("BatchMode=yes", ssh_cmd)
            self.assertIn("StrictHostKeyChecking=accept-new", ssh_cmd)
            self.assertIn("-p", ssh_cmd)
            self.assertIn("2222", ssh_cmd)

            scp_cmd = rem.build_scp_to_cmd(cfg, Path("a.tar.gz"), "/data/orthoflow/a.tar.gz")
            self.assertEqual(scp_cmd[:2], ["scp", "-O"])
            self.assertIn("-P", scp_cmd)
            self.assertIn("2222", scp_cmd)

    def test_redact_secrets_masks_token(self) -> None:
        raw = f"ssh -T -p 2222 {MOCK_USER}@ssh.instabox.sh"
        red = rem.redact_secrets(raw, MOCK_USER)
        self.assertNotIn("secret123abc", red)
        self.assertIn("ibssh_***@ssh.instabox.sh", red)

    def test_ping_detects_missing_or_stale_marker(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cfg = rem.load_config(_write_cfg(Path(td) / "cfg.json"))
            tr_stale = FakeTransport([rem.CmdResult(0, "HOST=box1\nMARKER=stalehash\n")])
            self.assertFalse(rem.ping_remote(cfg, tr_stale, expected_hash="goodhash"))
            tr_ok = FakeTransport([rem.CmdResult(0, "HOST=box1\nMARKER=goodhash\n")])
            self.assertTrue(rem.ping_remote(cfg, tr_ok, expected_hash="goodhash"))

    def test_resource_guard_refuses_low_ram_or_disk(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cfg = rem.load_config(_write_cfg(Path(td) / "cfg.json"))
            tr_low_ram = FakeTransport([rem.CmdResult(0, "MEM_MB=512 DISK_KB=10485760\n")])
            self.assertFalse(rem.check_remote_resources(cfg, tr_low_ram))
            tr_low_disk = FakeTransport([rem.CmdResult(0, "MEM_MB=6000 DISK_KB=1048576\n")])
            self.assertFalse(rem.check_remote_resources(cfg, tr_low_disk))
            tr_ok = FakeTransport([rem.CmdResult(0, "MEM_MB=7300 DISK_KB=16777216\n")])
            self.assertTrue(rem.check_remote_resources(cfg, tr_ok))

    def test_missing_job_status_handled_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cfg = rem.load_config(_write_cfg(Path(td) / "cfg.json"))
            tr = FakeTransport([rem.CmdResult(2, "JOB_NOT_FOUND\n")])
            self.assertEqual(rem.cmd_status(cfg, tr, "missing-job"), 1)

    def test_path_safety_rejects_traversal_absolute_and_goldens(self) -> None:
        for bad in (
            "../secret.txt",
            "scenes/../../evil.png",
            "/etc/passwd",
            "C:\\Windows\\system32\\x.png",
            "goldens/ex4_q06/q06_B7.png",
            "media/partial_movie_files/part.mp4",
        ):
            self.assertFalse(rem.is_safe_rel_path(bad), bad)
        for good in (
            "scenes/phase_1_lines_and_points/ex4_q07/q07_B7.png",
            "renders/1080p30/ex4_q07_1080p30.mp4",
            ".agent/skills/orthoflow/core/arc_radii.json",
        ):
            self.assertTrue(rem.is_safe_rel_path(good), good)

    def test_verify_and_extract_checksum_and_tracked_guard(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            src = root / "src"
            dest = root / "dest"
            (src / "scenes").mkdir(parents=True)
            f_ok = src / "scenes" / "q07_B7.png"
            f_ok.write_bytes(b"png-bytes")
            f_tr = src / "scenes" / "tracked.json"
            f_tr.write_text('{"ok":true}', encoding="utf-8")

            tar_path = root / "results.tar.gz"
            with tarfile.open(tar_path, "w:gz") as tf:
                tf.add(f_ok, arcname="scenes/q07_B7.png")
                tf.add(f_tr, arcname="scenes/tracked.json")

            good_sha = rem.sha256_file(tar_path)
            with self.assertRaises(ValueError):
                rem.verify_and_extract_results(tar_path, "0" * 64, dest)

            written = rem.verify_and_extract_results(
                tar_path, good_sha, dest, force=False, tracked_files={"scenes/tracked.json"}
            )
            self.assertEqual(written, ["scenes/q07_B7.png"])
            self.assertTrue((dest / "scenes" / "q07_B7.png").exists())
            self.assertFalse((dest / "scenes" / "tracked.json").exists())

            bad_tar = root / "bad.tar.gz"
            with tarfile.open(bad_tar, "w:gz") as tf:
                tf.add(f_ok, arcname="../escape.png")
            with self.assertRaises(ValueError):
                rem.verify_and_extract_results(bad_tar, rem.sha256_file(bad_tar), dest)

    def test_detach_script_uses_nohup_setsid_and_nice(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cfg = rem.load_config(_write_cfg(Path(td) / "cfg.json"))
            tr = FakeTransport([rem.CmdResult(0, "JOB_ID=20261221-test\n"), rem.CmdResult(0, '{"state":"done"}\n')])
            inner = rem.build_render_inner_cmd(cfg, ["q07"], ["B7"], "draft", False, None)
            self.assertIn("--parallel 1", inner)
            self.assertIn("--min-free-ram-gb 1.5", inner)
            kf_par = rem.build_render_inner_cmd(cfg, ["q06", "q07", "q08"], ["B7"], "draft", False, None)
            self.assertIn("xargs -I{} -P 3", kf_par)
            self.assertIn("--parallel 1", kf_par)
            vid_inner = rem.build_render_inner_cmd(cfg, ["q07", "q08"], ["B7"], "final", True, 2)
            self.assertIn("xargs -I{} -P 2", vid_inner)

            rem.cmd_submit_job(cfg, tr, "20261221-test", inner)
            script = tr.calls[0][-1]
            self.assertIn("nohup setsid", script)
            self.assertIn("nice -n 10", script)
            self.assertIn("status.json", script)
            self.assertIn("results.tar.gz", script)
            self.assertEqual(rem.cmd_status(cfg, tr, "20261221-test"), 0)

    def test_pack_upload_tar_excludes_caches_and_goldens(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            (repo / "tools").mkdir(parents=True)
            (repo / "tools" / "a.py").write_text("print(1)\n", encoding="utf-8")
            (repo / "goldens" / "ex4_q06").mkdir(parents=True)
            (repo / "goldens" / "ex4_q06" / "q06_B7.png").write_bytes(b"g")
            (repo / "media").mkdir(parents=True)
            (repo / "media" / "cache.mp4").write_bytes(b"c")
            (repo / "remote.local.json").write_text("{}", encoding="utf-8")

            out_tar = Path(td) / "src.tar.gz"
            rem.pack_upload_tar(repo, out_tar)
            with tarfile.open(out_tar, "r:gz") as tf:
                names = tf.getnames()
            self.assertIn("tools/a.py", names)
            self.assertNotIn("remote.local.json", names)
            self.assertFalse(any(n.startswith("goldens/") for n in names))
            self.assertFalse(any(n.startswith("media/") for n in names))

    def test_video_mode_uses_per_job_media_dir(self) -> None:
        render_py = (rem.REPO_ROOT / "tools" / "render.py").read_text(encoding="utf-8")
        self.assertIn('media_dir = REPO_ROOT / "media" / "_video" / f"{verified[\'id\']}_{prof_tag}"', render_py)

    def test_remote_job_script_uses_start_marker_newer(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cfg = rem.load_config(_write_cfg(Path(td) / "cfg.json"))
            script = rem.remote_job_script(cfg, "20261225-marker", "echo ok")
            self.assertIn('touch "$JOB_DIR/.start_marker"', script)
            self.assertIn('-newer "$JOB_DIR/.start_marker"', script)

    def test_verify_and_extract_preserves_leading_dot(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            f_dot = root / "arc.json"
            f_dot.write_text("{}", encoding="utf-8")
            dest = root / "dest"
            dest.mkdir()
            tar_path = root / "dot.tar.gz"
            with tarfile.open(tar_path, "w:gz") as tf:
                tf.add(f_dot, arcname=".agent/skills/orthoflow/core/arc_radii.json")
            written = rem.verify_and_extract_results(tar_path, rem.sha256_file(tar_path), dest)
            self.assertEqual(written, [".agent/skills/orthoflow/core/arc_radii.json"])
            self.assertTrue((dest / ".agent" / "skills" / "orthoflow" / "core" / "arc_radii.json").exists())


if __name__ == "__main__":
    unittest.main()
