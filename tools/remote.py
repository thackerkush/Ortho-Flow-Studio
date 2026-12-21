#!/usr/bin/env python3
"""Remote Linux VPS offloader for OrthoFlow Studio (key-based SSH/SCP, zero secrets in repo)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Callable

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = REPO_ROOT / "remote.local.json"
SSH_BASE_OPTS = ("-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new")
UPLOAD_EXCLUDES = {".git", "media", "renders", "__pycache__", "goldens", "remote.local.json", ".venv", "venv"}
RESULT_PATTERNS = (
    "*.png",
    "*.mp4",
    "qc_report_*.json",
    "actual.json",
    "beat_timestamps.json",
    "arc_radii.json",
)
REQUIRED_KEYS = ("host", "port", "user", "key_path", "remote_dir")


@dataclass(frozen=True)
class RemoteConfig:
    host: str
    port: int
    user: str
    key_path: str
    remote_dir: str
    keyframe_workers: int = 3
    video_workers: int = 2
    min_free_ram_gb: float = 1.5


@dataclass
class CmdResult:
    returncode: int
    stdout: str = ""
    stderr: str = ""


class Transport:
    """Thin SSH/SCP command runner (subclass or replace in unit tests)."""

    def __init__(self, dry_run: bool = False) -> None:
        self.dry_run = dry_run
        self.calls: list[list[str]] = []

    def run(self, cmd: list[str], check: bool = True) -> CmdResult:
        self.calls.append(cmd)
        if self.dry_run:
            print("DRY-RUN:", " ".join(shlex.quote(c) for c in cmd))
            return CmdResult(0, "", "")
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if check and proc.returncode != 0:
            raise RuntimeError(f"Command failed (exit {proc.returncode}): {' '.join(cmd)}\n{proc.stderr or proc.stdout}")
        return CmdResult(proc.returncode, proc.stdout, proc.stderr)


def load_config(config_path: Path = DEFAULT_CONFIG) -> RemoteConfig:
    """Load and validate `remote.local.json`; refuse cleanly if missing or unsafe."""
    if not config_path.exists():
        raise FileNotFoundError(
            f"Missing {config_path}. Copy remote.example.json to remote.local.json and fill in your VPS details "
            "(key-based SSH only; remote.local.json is git-ignored)."
        )
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    for key in REQUIRED_KEYS:
        if key not in raw or raw[key] in (None, ""):
            raise ValueError(f"Missing required key {key!r} in {config_path}")
    user = str(raw["user"]).strip()
    if user.lower() == "root":
        raise ValueError("Refusing to run remote jobs as 'root'; configure a non-root user in remote.local.json")
    port = int(raw["port"])
    if not (1 <= port <= 65535):
        raise ValueError(f"Invalid SSH port: {port}")
    remote_dir = str(raw["remote_dir"]).strip()
    if ".." in remote_dir.split("/"):
        raise ValueError(f"Unsafe remote_dir containing '..': {remote_dir!r}")
    return RemoteConfig(
        host=str(raw["host"]).strip(),
        port=port,
        user=user,
        key_path=str(raw["key_path"]).strip(),
        remote_dir=remote_dir,
        keyframe_workers=max(1, int(raw.get("keyframe_workers", 3))),
        video_workers=max(1, int(raw.get("video_workers", 2))),
        min_free_ram_gb=max(0.5, float(raw.get("min_free_ram_gb", 1.5))),
    )


def build_ssh_cmd(cfg: RemoteConfig, remote_command: str) -> list[str]:
    return [
        "ssh",
        *SSH_BASE_OPTS,
        "-i", cfg.key_path,
        "-p", str(cfg.port),
        f"{cfg.user}@{cfg.host}",
        remote_command,
    ]


def build_scp_to_cmd(cfg: RemoteConfig, local_path: Path, remote_path: str) -> list[str]:
    return [
        "scp",
        *SSH_BASE_OPTS,
        "-i", cfg.key_path,
        "-P", str(cfg.port),
        str(local_path),
        f"{cfg.user}@{cfg.host}:{remote_path}",
    ]


def build_scp_from_cmd(cfg: RemoteConfig, remote_path: str, local_path: Path) -> list[str]:
    return [
        "scp",
        *SSH_BASE_OPTS,
        "-i", cfg.key_path,
        "-P", str(cfg.port),
        f"{cfg.user}@{cfg.host}:{remote_path}",
        str(local_path),
    ]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_safe_rel_path(member_name: str) -> bool:
    """Reject absolute paths, Windows drive letters, backslashes escaping root, '..' and goldens/."""
    if not member_name or member_name.startswith(("/", "\\")):
        return False
    norm = member_name.replace("\\", "/")
    if len(norm) >= 2 and norm[1] == ":":
        return False
    parts = PurePosixPath(norm).parts
    if not parts or any(p in ("..", "") for p in parts):
        return False
    if parts[0].lower() == "goldens":
        return False
    if "partial_movie_files" in parts:
        return False
    return True


def pack_upload_tar(repo_root: Path, out_tar: Path) -> tuple[Path, str]:
    """Create a working-tree tar.gz excluding caches, .git, goldens/, and remote.local.json."""
    out_tar.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_tar, "w:gz") as tf:
        for item in sorted(repo_root.rglob("*")):
            if not item.is_file():
                continue
            rel = item.relative_to(repo_root)
            if any(part in UPLOAD_EXCLUDES for part in rel.parts):
                continue
            if item.suffix == ".pyc":
                continue
            tf.add(item, arcname=rel.as_posix())
    return out_tar, sha256_file(out_tar)


def verify_and_extract_results(
    tar_path: Path,
    expected_sha256: str,
    dest_root: Path,
    force: bool = False,
    tracked_files: set[str] | None = None,
) -> list[str]:
    """Verify SHA-256 and safely extract `results.tar.gz` into `dest_root`."""
    actual = sha256_file(tar_path)
    if actual.lower() != expected_sha256.strip().lower():
        raise ValueError(f"SHA-256 mismatch for {tar_path.name}: expected {expected_sha256}, got {actual}")
    tracked = {p.replace("\\", "/") for p in (tracked_files or set())}
    written: list[str] = []
    with tarfile.open(tar_path, "r:gz") as tf:
        members = tf.getmembers()
        for m in members:
            if not is_safe_rel_path(m.name) or not m.isfile():
                raise ValueError(f"Unsafe or non-file entry in archive: {m.name!r}")
        for m in members:
            norm_rel = m.name.replace("\\", "/").lstrip("./")
            target = (dest_root / norm_rel).resolve()
            if not str(target).startswith(str(dest_root.resolve())):
                raise ValueError(f"Archive path escapes destination: {m.name!r}")
            if norm_rel in tracked and not force:
                print(f"SKIP (git-tracked, use --force to overwrite): {norm_rel}")
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            src = tf.extractfile(m)
            if src is None:
                continue
            with target.open("wb") as out_f:
                shutil.copyfileobj(src, out_f)
            written.append(norm_rel)
    return written


def get_tracked_files(repo_root: Path) -> set[str]:
    res = subprocess.run(["git", "ls-files"], cwd=str(repo_root), capture_output=True, text=True)
    if res.returncode != 0:
        return set()
    return {line.strip().replace("\\", "/") for line in res.stdout.splitlines() if line.strip()}


def make_job_id(prefix: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return f"{ts}-{prefix}"


def current_git_ref(repo_root: Path) -> str:
    res = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=str(repo_root), capture_output=True, text=True)
    return res.stdout.strip() or "main"


def remote_job_script(cfg: RemoteConfig, job_id: str, inner_cmd: str, collect_arc_radii: bool = False) -> str:
    """Build bash script that runs `inner_cmd` detached under `nice -n 10`, tracks status.json, and packs results."""
    job_dir = f"{cfg.remote_dir}/jobs/{job_id}"
    repo_dir = f"{cfg.remote_dir}/repo"
    venv_py = f"{cfg.remote_dir}/venv/bin/python"
    arc_line = (
        'if [ -f .agent/skills/orthoflow/core/arc_radii.json ]; then '
        'LIST="$LIST .agent/skills/orthoflow/core/arc_radii.json"; fi'
        if collect_arc_radii
        else ""
    )
    return f"""set -euo pipefail
JOB_DIR={shlex.quote(job_dir)}
REPO_DIR={shlex.quote(repo_dir)}
VENV_PY={shlex.quote(venv_py)}
JOB_DIR="${{JOB_DIR/#\\~/$HOME}}"
REPO_DIR="${{REPO_DIR/#\\~/$HOME}}"
VENV_PY="${{VENV_PY/#\\~/$HOME}}"
mkdir -p "$JOB_DIR/out"
cat > "$JOB_DIR/run.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
cd "{repo_dir}"
export VENV_PY="{venv_py}"
export JOB_DIR="{job_dir}"
echo '{{"id":"{job_id}","state":"running","started_at":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"}}' > "$JOB_DIR/status.json"
RC=0
nice -n 10 bash -lc {shlex.quote(inner_cmd)} > "$JOB_DIR/log.txt" 2>&1 || RC=$?
LIST=""
for f in $(find scenes renders -type f \\( -name '*.png' -o -name '*.mp4' -o -name 'qc_report_*.json' -o -name 'actual.json' -o -name 'beat_timestamps.json' \\) 2>/dev/null | grep -v partial_movie_files || true); do
  LIST="$LIST $f"
done
{arc_line}
if [ -n "$LIST" ]; then
  tar -czf "$JOB_DIR/results.tar.gz" $LIST
  sha256sum "$JOB_DIR/results.tar.gz" | awk '{{print $1}}' > "$JOB_DIR/results.sha256"
fi
STATE="done"
[ "$RC" -ne 0 ] && STATE="failed"
echo '{{"id":"{job_id}","state":"'"$STATE"'","exit_code":'"$RC"',"finished_at":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"}}' > "$JOB_DIR/status.json"
exit "$RC"
EOF
chmod +x "$JOB_DIR/run.sh"
if command -v tmux >/dev/null 2>&1; then
  tmux new-session -d -s "of_{job_id}" "bash '$JOB_DIR/run.sh'"
else
  nohup bash "$JOB_DIR/run.sh" >/dev/null 2>&1 &
fi
echo "JOB_ID={job_id}"
"""


def cmd_setup(cfg: RemoteConfig, transport: Transport) -> int:
    mk_cmd = f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; mkdir -p "$RD/repo" "$RD/jobs"'
    transport.run(build_ssh_cmd(cfg, mk_cmd))
    transport.run(build_scp_to_cmd(cfg, REPO_ROOT / "tools" / "remote_setup.sh", f"{cfg.remote_dir}/remote_setup.sh"))
    transport.run(build_scp_to_cmd(cfg, REPO_ROOT / "requirements.txt", f"{cfg.remote_dir}/requirements.txt"))
    run_cmd = f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; chmod +x "$RD/remote_setup.sh" && bash "$RD/remote_setup.sh" "$RD"'
    res = transport.run(build_ssh_cmd(cfg, run_cmd))
    if res.stdout:
        print(res.stdout)
    return 0


def cmd_sync(cfg: RemoteConfig, transport: Transport, ref: str | None = None, upload: bool = False) -> int:
    if upload:
        with tempfile.TemporaryDirectory() as td:
            tar_path, digest = pack_upload_tar(REPO_ROOT, Path(td) / "src.tar.gz")
            remote_tar = f"{cfg.remote_dir}/src.tar.gz"
            transport.run(build_scp_to_cmd(cfg, tar_path, remote_tar))
            verify_and_extract = (
                f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
                f'ACT=$(sha256sum "$RD/src.tar.gz" | awk "{{print \\$1}}"); '
                f'[ "$ACT" = "{digest}" ] || {{ echo "SHA mismatch: $ACT"; exit 1; }}; '
                f'mkdir -p "$RD/repo" && tar -xzf "$RD/src.tar.gz" -C "$RD/repo" && rm -f "$RD/src.tar.gz"'
            )
            transport.run(build_ssh_cmd(cfg, verify_and_extract))
        print(f"Synced working tree via tar.gz (sha256={digest[:12]}...)")
        return 0
    target_ref = ref or current_git_ref(REPO_ROOT)
    origin_url = subprocess.run(["git", "remote", "get-url", "origin"], cwd=str(REPO_ROOT), capture_output=True, text=True).stdout.strip()
    git_cmd = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
        f'if [ ! -d "$RD/repo/.git" ]; then git clone {shlex.quote(origin_url)} "$RD/repo"; fi; '
        f'cd "$RD/repo" && git fetch origin {shlex.quote(target_ref)} && git checkout -f FETCH_HEAD'
    )
    transport.run(build_ssh_cmd(cfg, git_cmd))
    print(f"Synced git ref {target_ref!r} on VPS.")
    return 0


def cmd_doctor(cfg: RemoteConfig, transport: Transport) -> int:
    c = f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; cd "$RD/repo" && "$RD/venv/bin/python" tools/doctor.py'
    res = transport.run(build_ssh_cmd(cfg, c))
    if res.stdout:
        print(res.stdout)
    return 0


def build_render_inner_cmd(cfg: RemoteConfig, packs: list[str], stops: list[str], profile: str, video: bool, jobs: int | None) -> str:
    profiles = ["draft", "final"] if profile == "both" else [profile]
    kf_workers = cfg.keyframe_workers
    vid_workers = max(1, min(jobs or cfg.video_workers, cfg.video_workers))
    cmds: list[str] = []
    for p in packs:
        for prof in profiles:
            flag = "--final" if prof == "final" else "--draft"
            if video:
                cmds.append(
                    f'"$VENV_PY" tools/render.py --pack {shlex.quote(p)} {flag} '
                    f'--parallel 1 --min-free-ram-gb {cfg.min_free_ram_gb}'
                )
            else:
                stop_str = " ".join(shlex.quote(s) for s in stops)
                cmds.append(
                    f'"$VENV_PY" tools/render.py --pack {shlex.quote(p)} {flag} --keyframes '
                    f'--stop-at {stop_str} --contact-sheet --parallel {kf_workers} '
                    f'--min-free-ram-gb {cfg.min_free_ram_gb}'
                )
    if video and vid_workers > 1 and len(cmds) > 1:
        # Run at most vid_workers video renders concurrently via xargs -P
        joined = "\n".join(cmds)
        return f"printf '%s\\n' {shlex.quote(joined)} | xargs -I{{}} -P {vid_workers} bash -lc '{{}}'"
    return " && ".join(cmds)


def cmd_submit_job(cfg: RemoteConfig, transport: Transport, job_id: str, inner_cmd: str, collect_arc_radii: bool = False) -> str:
    script = remote_job_script(cfg, job_id, inner_cmd, collect_arc_radii=collect_arc_radii)
    res = transport.run(build_ssh_cmd(cfg, script))
    if res.stdout:
        print(res.stdout.strip())
    return job_id


def cmd_status(cfg: RemoteConfig, transport: Transport, job_id: str) -> int:
    c = f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; cat "$RD/jobs/{shlex.quote(job_id)}/status.json"'
    res = transport.run(build_ssh_cmd(cfg, c))
    print(res.stdout.strip() or "{}")
    return 0


def cmd_tail(cfg: RemoteConfig, transport: Transport, job_id: str, lines: int = 40) -> int:
    c = f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; tail -n {int(lines)} "$RD/jobs/{shlex.quote(job_id)}/log.txt"'
    res = transport.run(build_ssh_cmd(cfg, c))
    if res.stdout:
        print(res.stdout)
    return 0


def cmd_pull(cfg: RemoteConfig, transport: Transport, job_id: str, force: bool = False, dest_root: Path = REPO_ROOT) -> list[str]:
    remote_tar = f"{cfg.remote_dir}/jobs/{job_id}/results.tar.gz"
    remote_sha = f"{cfg.remote_dir}/jobs/{job_id}/results.sha256"
    with tempfile.TemporaryDirectory() as td:
        local_tar = Path(td) / "results.tar.gz"
        local_sha = Path(td) / "results.sha256"
        transport.run(build_scp_from_cmd(cfg, remote_tar, local_tar))
        transport.run(build_scp_from_cmd(cfg, remote_sha, local_sha))
        if transport.dry_run:
            return []
        digest = local_sha.read_text(encoding="utf-8").strip().split()[0]
        tracked = get_tracked_files(dest_root)
        written = verify_and_extract_results(local_tar, digest, dest_root, force=force, tracked_files=tracked)
        for rel in written:
            print(f"WROTE: {rel}")
        print(f"Pulled {len(written)} file(s) from job {job_id}.")
        return written


def cmd_clean(cfg: RemoteConfig, transport: Transport, older_than_days: int = 7) -> int:
    c = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
        f'find "$RD/jobs" -mindepth 1 -maxdepth 1 -type d -mtime +{int(older_than_days)} -exec rm -rf {{}} +'
    )
    transport.run(build_ssh_cmd(cfg, c))
    print(f"Cleaned remote jobs older than {older_than_days} day(s).")
    return 0


def main(argv: list[str] | None = None, transport: Transport | None = None) -> int:
    parser = argparse.ArgumentParser(description="OrthoFlow remote Linux VPS offloader")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="Path to remote.local.json")
    parser.add_argument("--dry-run", action="store_true", help="Print ssh/scp commands without executing")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("setup", help="Install dependencies and venv on VPS via tools/remote_setup.sh")
    p_sync = sub.add_parser("sync", help="Sync git ref (default) or working tree (--upload)")
    p_sync.add_argument("--ref", default="", help="Git branch or commit SHA")
    p_sync.add_argument("--upload", action="store_true", help="Upload working tree as tar.gz over scp")

    sub.add_parser("doctor", help="Run tools/doctor.py on the VPS")

    p_ren = sub.add_parser("render", help="Detach remote render job (keyframes or video)")
    p_ren.add_argument("--pack", nargs="+", required=True, help="Problem IDs (e.g. q09 q15)")
    p_ren.add_argument("--stops", nargs="+", default=["B7"], help="Keyframe STOP_AT list")
    p_ren.add_argument("--profile", choices=("draft", "final", "both"), default="draft")
    p_ren.add_argument("--video", action="store_true", help="Render video instead of keyframes")
    p_ren.add_argument("--jobs", type=int, default=0, help="Max concurrent video renders (<= video_workers)")
    p_ren.add_argument("--ref", default="")
    p_ren.add_argument("--upload", action="store_true")

    p_sa = sub.add_parser("solve-arcs", help="Run tools/solve_arcs.py detached on VPS")
    p_sa.add_argument("--pack", nargs="*", default=[])
    p_sa.add_argument("--ref", default="")
    p_sa.add_argument("--upload", action="store_true")

    p_test = sub.add_parser("test", help="Run test suite on VPS (golden-drift renders skipped on Linux)")
    p_test.add_argument("--ref", default="")
    p_test.add_argument("--upload", action="store_true")

    p_st = sub.add_parser("status", help="Show job status.json")
    p_st.add_argument("job_id")
    p_tl = sub.add_parser("tail", help="Show tail of job log.txt")
    p_tl.add_argument("job_id")
    p_tl.add_argument("-n", type=int, default=40)
    p_pl = sub.add_parser("pull", help="Pull and verify results.tar.gz into matching local paths")
    p_pl.add_argument("job_id")
    p_pl.add_argument("--force", action="store_true", help="Allow overwriting git-tracked files (never goldens/)")
    p_cl = sub.add_parser("clean", help="Delete remote jobs older than N days")
    p_cl.add_argument("--older-than-days", type=int, default=7)

    raw_argv = list(sys.argv[1:] if argv is None else argv)
    # Allow --dry-run before or after subcommand (e.g. `remote.py doctor --dry-run`)
    trailing_dry = False
    if "--dry-run" in raw_argv:
        trailing_dry = True
        raw_argv = [a for a in raw_argv if a != "--dry-run"]

    args = parser.parse_args(raw_argv)
    tr = transport or Transport(dry_run=bool(args.dry_run or trailing_dry))
    try:
        cfg = load_config(Path(args.config))
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.command == "setup":
        return cmd_setup(cfg, tr)
    if args.command == "sync":
        return cmd_sync(cfg, tr, ref=args.ref or None, upload=bool(args.upload))
    if args.command == "doctor":
        return cmd_doctor(cfg, tr)
    if args.command == "render":
        cmd_sync(cfg, tr, ref=args.ref or None, upload=bool(args.upload))
        jid = make_job_id("render")
        inner = build_render_inner_cmd(cfg, args.pack, args.stops, args.profile, bool(args.video), args.jobs or None)
        cmd_submit_job(cfg, tr, jid, inner)
        return 0
    if args.command == "solve-arcs":
        cmd_sync(cfg, tr, ref=args.ref or None, upload=bool(args.upload))
        jid = make_job_id("solve-arcs")
        pack_args = f"--pack {' '.join(shlex.quote(p) for p in args.pack)}" if args.pack else ""
        cmd_submit_job(cfg, tr, jid, f'"$VENV_PY" tools/solve_arcs.py {pack_args}'.strip(), collect_arc_radii=True)
        return 0
    if args.command == "test":
        cmd_sync(cfg, tr, ref=args.ref or None, upload=bool(args.upload))
        jid = make_job_id("test")
        # On Linux, run full unit suite while skipping golden-drift Manim renders (different font file)
        inner = 'unset ORTHOFLOW_INTEGRATION && "$VENV_PY" tools/test_all.py --fast'
        cmd_submit_job(cfg, tr, jid, inner)
        return 0
    if args.command == "status":
        return cmd_status(cfg, tr, args.job_id)
    if args.command == "tail":
        return cmd_tail(cfg, tr, args.job_id, lines=args.n)
    if args.command == "pull":
        cmd_pull(cfg, tr, args.job_id, force=bool(args.force))
        return 0
    if args.command == "clean":
        return cmd_clean(cfg, tr, older_than_days=args.older_than_days)
    return 1


if __name__ == "__main__":
    sys.exit(main())
