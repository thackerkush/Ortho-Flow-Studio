#!/usr/bin/env python3
"""Remote Linux VPS / InstaBox offloader for OrthoFlow Studio (ssh-stream default, scp -O fallback)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = REPO_ROOT / "remote.local.json"
SSH_BASE_OPTS = ("-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new")
UPLOAD_EXCLUDES = {".git", "media", "renders", "adtw_references", "__pycache__", "goldens", "remote.local.json", ".venv", "venv"}
UPLOAD_EXCLUDE_REL = {".agent/skills/watch", ".agent/skills/rea-video"}
REQUIRED_KEYS = ("host", "port", "user", "remote_dir")
VALID_TRANSPORTS = ("ssh-stream", "scp")
PART_SIZE_BYTES = 50 * 1024 * 1024  # 50 MiB chunk threshold for resumable ssh-stream transfers
IBSSH_RE = re.compile(r"ibssh_[A-Za-z0-9]+")


@dataclass(frozen=True)
class RemoteConfig:
    host: str
    port: int
    user: str
    key_path: str
    remote_dir: str
    transport: str = "ssh-stream"
    keyframe_workers: int = 3
    video_workers: int = 2
    min_free_ram_gb: float = 1.5
    min_free_disk_gb: float = 3.0


@dataclass
class CmdResult:
    returncode: int
    stdout: str = ""
    stderr: str = ""


def redact_secrets(text: str, extra_secret: str | None = None) -> str:
    """Redact InstaBox SSH token usernames (`ibssh_...`) from logs, errors, and output."""
    out = text
    if extra_secret and extra_secret.startswith("ibssh_"):
        out = out.replace(extra_secret, "ibssh_***")
    return IBSSH_RE.sub("ibssh_***", out)


def compute_setup_hash(repo_root: Path = REPO_ROOT) -> str:
    """Return combined SHA-256 of `tools/remote_setup.sh`, `tools/conda-env.lock.yml`, and `requirements.txt`."""
    h = hashlib.sha256()
    for rel in ("tools/remote_setup.sh", "tools/conda-env.lock.yml", "requirements.txt"):
        p = repo_root / rel
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        if p.exists():
            h.update(p.read_bytes())
        h.update(b"\0")
    return h.hexdigest()


class Transport:
    """Thin SSH/SCP runner using binary streams (never PowerShell pipes)."""

    def __init__(self, dry_run: bool = False, secret_user: str | None = None) -> None:
        self.dry_run = dry_run
        self.secret_user = secret_user
        self.calls: list[list[str]] = []

    def _fmt(self, cmd: list[str]) -> str:
        return redact_secrets(" ".join(shlex.quote(c) for c in cmd), self.secret_user)

    def run(self, cmd: list[str], check: bool = True) -> CmdResult:
        self.calls.append(cmd)
        if self.dry_run:
            print("DRY-RUN:", self._fmt(cmd))
            return CmdResult(0, "", "")
        proc = subprocess.run(cmd, capture_output=True, text=True)
        stdout = redact_secrets(proc.stdout or "", self.secret_user)
        stderr = redact_secrets(proc.stderr or "", self.secret_user)
        if check and proc.returncode != 0:
            raise RuntimeError(f"Command failed (exit {proc.returncode}): {self._fmt(cmd)}\n{stderr or stdout}")
        return CmdResult(proc.returncode, stdout, stderr)

    def stream_upload(self, cfg: RemoteConfig, local_path: Path, remote_path: str) -> str:
        """Stream `local_path` over `ssh -T` stdin to `remote_path`, verify SHA-256; chunk >50 MB with resume."""
        digest = sha256_file(local_path)
        size = local_path.stat().st_size
        if size <= PART_SIZE_BYTES:
            remote_cmd = (
                f'RP={shlex.quote(remote_path)}; RP="${{RP/#\\~/$HOME}}"; '
                f'mkdir -p "$(dirname "$RP")" && cat > "$RP.tmp" && mv -f "$RP.tmp" "$RP" && sha256sum "$RP" | awk "{{print \\$1}}"'
            )
            cmd = build_ssh_cmd(cfg, remote_cmd, non_tty=True)
            self.calls.append(cmd)
            if self.dry_run:
                print(f"DRY-RUN (stdin={local_path}):", self._fmt(cmd))
                return digest
            with local_path.open("rb") as f_in:
                proc = subprocess.run(cmd, stdin=f_in, capture_output=True)
            out = redact_secrets(proc.stdout.decode("utf-8", errors="replace").strip(), self.secret_user)
            err = redact_secrets(proc.stderr.decode("utf-8", errors="replace").strip(), self.secret_user)
            if proc.returncode != 0:
                raise RuntimeError(f"ssh-stream upload failed (exit {proc.returncode}): {self._fmt(cmd)}\n{err or out}")
            remote_sha = out.splitlines()[-1].strip().split()[0] if out else ""
            if remote_sha.lower() != digest.lower():
                raise ValueError(f"Upload SHA-256 mismatch for {local_path.name}: local={digest}, remote={remote_sha}")
            return digest

        # Chunked resumable upload for files > 50 MiB
        part_names: list[str] = []
        with local_path.open("rb") as src:
            idx = 0
            while True:
                chunk = src.read(PART_SIZE_BYTES)
                if not chunk:
                    break
                part_sha = hashlib.sha256(chunk).hexdigest()
                r_part = f"{remote_path}.part{idx:03d}"
                part_names.append(r_part)
                check_cmd = f'RP={shlex.quote(r_part)}; RP="${{RP/#\\~/$HOME}}"; [ -f "$RP" ] && sha256sum "$RP" | awk "{{print \\$1}}" || true'
                chk = self.run(build_ssh_cmd(cfg, check_cmd, non_tty=True), check=False)
                if chk.returncode == 0 and chk.stdout.strip().lower() == part_sha.lower():
                    idx += 1
                    continue
                with tempfile.NamedTemporaryFile(delete=False) as tf:
                    tf.write(chunk)
                    tmp_part = Path(tf.name)
                try:
                    up_cmd = (
                        f'RP={shlex.quote(r_part)}; RP="${{RP/#\\~/$HOME}}"; '
                        f'mkdir -p "$(dirname "$RP")" && cat > "$RP.tmp" && mv -f "$RP.tmp" "$RP" && sha256sum "$RP" | awk "{{print \\$1}}"'
                    )
                    cmd = build_ssh_cmd(cfg, up_cmd, non_tty=True)
                    self.calls.append(cmd)
                    if not self.dry_run:
                        with tmp_part.open("rb") as pf:
                            proc = subprocess.run(cmd, stdin=pf, capture_output=True)
                        if proc.returncode != 0:
                            raise RuntimeError(f"Part {idx} upload failed")
                        r_sha = proc.stdout.decode("utf-8", errors="replace").strip().split()[0]
                        if r_sha.lower() != part_sha.lower():
                            raise ValueError(f"Part {idx} SHA-256 mismatch: expected {part_sha}, got {r_sha}")
                finally:
                    tmp_part.unlink(missing_ok=True)
                idx += 1
        cat_list = " ".join(f'"${{RP%/*}}/{PurePosixPath(p).name}"' for p in part_names)
        assemble_cmd = (
            f'RP={shlex.quote(remote_path)}; RP="${{RP/#\\~/$HOME}}"; '
            f'cat {cat_list} > "$RP.tmp" && mv -f "$RP.tmp" "$RP" && rm -f {cat_list} && sha256sum "$RP" | awk "{{print \\$1}}"'
        )
        res = self.run(build_ssh_cmd(cfg, assemble_cmd, non_tty=True))
        if not self.dry_run:
            r_sha = res.stdout.strip().splitlines()[-1].split()[0] if res.stdout.strip() else ""
            if r_sha.lower() != digest.lower():
                raise ValueError(f"Assembled upload SHA-256 mismatch: local={digest}, remote={r_sha}")
        return digest

    def stream_download(self, cfg: RemoteConfig, remote_path: str, local_path: Path) -> None:
        """Stream `remote_path` over `ssh -T` stdout directly into `local_path` (binary)."""
        local_path.parent.mkdir(parents=True, exist_ok=True)
        remote_cmd = f'RP={shlex.quote(remote_path)}; RP="${{RP/#\\~/$HOME}}"; cat "$RP"'
        cmd = build_ssh_cmd(cfg, remote_cmd, non_tty=True)
        self.calls.append(cmd)
        if self.dry_run:
            print(f"DRY-RUN (stdout>{local_path}):", self._fmt(cmd))
            return
        with local_path.open("wb") as f_out:
            proc = subprocess.run(cmd, stdout=f_out, stderr=subprocess.PIPE)
        if proc.returncode != 0:
            err = redact_secrets((proc.stderr or b"").decode("utf-8", errors="replace").strip(), self.secret_user)
            local_path.unlink(missing_ok=True)
            raise RuntimeError(f"ssh-stream download failed (exit {proc.returncode}): {self._fmt(cmd)}\n{err}")


def load_config(config_path: Path = DEFAULT_CONFIG) -> RemoteConfig:
    """Load and validate `remote.local.json`; refuse cleanly if missing or unsafe."""
    if not config_path.exists():
        raise FileNotFoundError(
            f"Missing {config_path}. Copy remote.example.json to remote.local.json and fill in your InstaBox/VPS details "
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
    transport = str(raw.get("transport", "ssh-stream")).strip().lower()
    if transport not in VALID_TRANSPORTS:
        raise ValueError(f"Invalid transport {transport!r}; expected one of {VALID_TRANSPORTS}")
    return RemoteConfig(
        host=str(raw["host"]).strip(),
        port=port,
        user=user,
        key_path=str(raw.get("key_path") or "").strip(),
        remote_dir=remote_dir,
        transport=transport,
        keyframe_workers=max(1, int(raw.get("keyframe_workers", 3))),
        video_workers=max(1, int(raw.get("video_workers", 2))),
        min_free_ram_gb=max(0.5, float(raw.get("min_free_ram_gb", 1.5))),
        min_free_disk_gb=max(0.5, float(raw.get("min_free_disk_gb", 3.0))),
    )


def build_ssh_cmd(cfg: RemoteConfig, remote_command: str, non_tty: bool = True) -> list[str]:
    tty_flag = ["-T"] if non_tty else []
    key_args = ["-i", cfg.key_path] if cfg.key_path else []
    return [
        "ssh",
        *tty_flag,
        *SSH_BASE_OPTS,
        *key_args,
        "-p", str(cfg.port),
        f"{cfg.user}@{cfg.host}",
        remote_command,
    ]


def build_scp_to_cmd(cfg: RemoteConfig, local_path: Path, remote_path: str) -> list[str]:
    key_args = ["-i", cfg.key_path] if cfg.key_path else []
    return [
        "scp",
        "-O",
        *SSH_BASE_OPTS,
        *key_args,
        "-P", str(cfg.port),
        str(local_path),
        f"{cfg.user}@{cfg.host}:{remote_path}",
    ]


def build_scp_from_cmd(cfg: RemoteConfig, remote_path: str, local_path: Path) -> list[str]:
    key_args = ["-i", cfg.key_path] if cfg.key_path else []
    return [
        "scp",
        "-O",
        *SSH_BASE_OPTS,
        *key_args,
        "-P", str(cfg.port),
        f"{cfg.user}@{cfg.host}:{remote_path}",
        str(local_path),
    ]


def upload_file(cfg: RemoteConfig, transport: Transport, local_path: Path, remote_path: str) -> str:
    """Upload using `ssh-stream` (default) or `scp -O` fallback."""
    if cfg.transport == "scp":
        digest = sha256_file(local_path)
        transport.run(build_scp_to_cmd(cfg, local_path, remote_path))
        return digest
    return transport.stream_upload(cfg, local_path, remote_path)


def download_file(cfg: RemoteConfig, transport: Transport, remote_path: str, local_path: Path) -> None:
    """Download using `ssh-stream` (default) or `scp -O` fallback."""
    if cfg.transport == "scp":
        transport.run(build_scp_from_cmd(cfg, remote_path, local_path))
        return
    transport.stream_download(cfg, remote_path, local_path)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_safe_rel_path(member_name: str) -> bool:
    """Reject absolute paths, Windows drive letters, '..' traversal, goldens/, and partial_movie_files."""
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
    """Create a working-tree tar.gz excluding caches, .git, external clones, goldens/, and remote.local.json."""
    import os

    out_tar.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out_tar, "w:gz") as tf:
        for root, dirs, files in os.walk(repo_root):
            rel_root = Path(root).relative_to(repo_root).as_posix()
            dirs[:] = sorted(
                d for d in dirs
                if d not in UPLOAD_EXCLUDES
                and (f"{rel_root}/{d}" if rel_root != "." else d) not in UPLOAD_EXCLUDE_REL
            )
            for fname in sorted(files):
                if fname == "remote.local.json" or fname.endswith(".pyc"):
                    continue
                item = Path(root) / fname
                rel_posix = item.relative_to(repo_root).as_posix()
                tf.add(item, arcname=rel_posix)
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
            norm_rel = m.name.replace("\\", "/")
            if norm_rel.startswith("./"):
                norm_rel = norm_rel[2:]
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


def ping_remote(cfg: RemoteConfig, transport: Transport, expected_hash: str | None = None) -> bool:
    """Cheap pre-flight check: hostname + `.setup_done` hash marker (detects InstaBox reset or setup changes)."""
    if transport.dry_run:
        transport.run(build_ssh_cmd(cfg, f'hostname && cat {shlex.quote(cfg.remote_dir + "/.setup_done")} 2>/dev/null || echo MISSING'))
        return True
    exp = expected_hash or compute_setup_hash()
    cmd = f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; echo "HOST=$(hostname)"; echo "MARKER=$(cat "$RD/.setup_done" 2>/dev/null || echo MISSING)"'
    res = transport.run(build_ssh_cmd(cfg, cmd), check=False)
    if res.returncode != 0:
        print(f"ERROR: remote ping failed: {redact_secrets(res.stderr or res.stdout, cfg.user)}", file=sys.stderr)
        return False
    marker = ""
    for line in res.stdout.splitlines():
        if line.startswith("MARKER="):
            marker = line.split("=", 1)[1].strip()
    if marker != exp:
        print("machine was reset or setup changed: run remote.py setup", file=sys.stderr)
        return False
    return True


def check_remote_resources(cfg: RemoteConfig, transport: Transport) -> bool:
    """Refuse jobs when free RAM < min_free_ram_gb or free disk < min_free_disk_gb."""
    if transport.dry_run:
        return True
    cmd = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; mkdir -p "$RD"; '
        f'MEM_MB=$(free -m | awk "/^Mem:/ {{print \\$7}}"); '
        f'DISK_KB=$(df -Pk "$RD" | awk "NR==2 {{print \\$4}}"); '
        f'echo "MEM_MB=${{MEM_MB:-0}} DISK_KB=${{DISK_KB:-0}}"'
    )
    res = transport.run(build_ssh_cmd(cfg, cmd), check=False)
    if res.returncode != 0:
        return False
    kv = dict(tok.split("=", 1) for tok in res.stdout.strip().split() if "=" in tok)
    free_ram_gb = float(kv.get("MEM_MB", "0")) / 1024.0
    free_disk_gb = float(kv.get("DISK_KB", "0")) / (1024.0 ** 2)
    if free_ram_gb < cfg.min_free_ram_gb:
        print(f"ERROR: insufficient free RAM on VPS ({free_ram_gb:.2f} GiB < {cfg.min_free_ram_gb:.2f} GiB)", file=sys.stderr)
        return False
    if free_disk_gb < cfg.min_free_disk_gb:
        print(f"ERROR: insufficient free disk on VPS ({free_disk_gb:.2f} GiB < {cfg.min_free_disk_gb:.2f} GiB)", file=sys.stderr)
        return False
    return True


def remote_job_script(cfg: RemoteConfig, job_id: str, inner_cmd: str, collect_arc_radii: bool = False) -> str:
    """Build detached bash script (`tmux` or `nohup setsid`, `nice -n 10`) writing status.json, log.txt, results.tar.gz."""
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
touch "$JOB_DIR/.start_marker"
RC=0
nice -n 10 bash -lc {shlex.quote(inner_cmd)} > "$JOB_DIR/log.txt" 2>&1 || RC=$?
LIST=""
for f in $(find scenes renders -type f -newer "$JOB_DIR/.start_marker" \\( -name '*.png' -o -name '*.mp4' -o -name 'qc_report_*.json' -o -name 'actual.json' -o -name 'beat_timestamps.json' -o -name 'transfer_timestamps.json' \\) 2>/dev/null | grep -v partial_movie_files || true); do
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
  nohup setsid bash "$JOB_DIR/run.sh" </dev/null >/dev/null 2>&1 &
fi
echo "JOB_ID={job_id}"
"""


def cmd_setup(cfg: RemoteConfig, transport: Transport) -> int:
    setup_hash = compute_setup_hash()
    mk_cmd = f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; mkdir -p "$RD/repo" "$RD/jobs"'
    transport.run(build_ssh_cmd(cfg, mk_cmd))
    upload_file(cfg, transport, REPO_ROOT / "tools" / "remote_setup.sh", f"{cfg.remote_dir}/remote_setup.sh")
    upload_file(cfg, transport, REPO_ROOT / "tools" / "conda-env.lock.yml", f"{cfg.remote_dir}/conda-env.lock.yml")
    upload_file(cfg, transport, REPO_ROOT / "requirements.txt", f"{cfg.remote_dir}/requirements.txt")
    run_cmd = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
        f'chmod +x "$RD/remote_setup.sh" && bash "$RD/remote_setup.sh" "$RD" {shlex.quote(setup_hash)}'
    )
    res = transport.run(build_ssh_cmd(cfg, run_cmd))
    if res.stdout:
        print(res.stdout)
    return 0


def cmd_sync(cfg: RemoteConfig, transport: Transport, ref: str | None = None, upload: bool = False) -> int:
    if upload:
        with tempfile.TemporaryDirectory() as td:
            tar_path, digest = pack_upload_tar(REPO_ROOT, Path(td) / "src.tar.gz")
            remote_tar = f"{cfg.remote_dir}/src.tar.gz"
            upload_file(cfg, transport, tar_path, remote_tar)
            verify_and_extract = (
                f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
                f'ACT=$(sha256sum "$RD/src.tar.gz" | awk "{{print \\$1}}"); '
                f'[ "$ACT" = "{digest}" ] || {{ echo "SHA mismatch: $ACT"; exit 1; }}; '
                f'mkdir -p "$RD/repo" && tar -xzf "$RD/src.tar.gz" -C "$RD/repo" && rm -f "$RD/src.tar.gz"'
            )
            transport.run(build_ssh_cmd(cfg, verify_and_extract))
        print(f"Synced working tree via {cfg.transport} tar.gz (sha256={digest[:12]}...)")
        return 0
    target_ref = ref or current_git_ref(REPO_ROOT)
    origin_url = subprocess.run(["git", "remote", "get-url", "origin"], cwd=str(REPO_ROOT), capture_output=True, text=True).stdout.strip()
    git_cmd = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
        f'if [ ! -d "$RD/repo/.git" ]; then git clone {shlex.quote(origin_url)} "$RD/repo"; fi; '
        f'cd "$RD/repo" && git fetch origin {shlex.quote(target_ref)} && git checkout -f FETCH_HEAD'
    )
    transport.run(build_ssh_cmd(cfg, git_cmd))
    print(f"Synced git ref {target_ref!r} on remote host.")
    return 0


def cmd_doctor(cfg: RemoteConfig, transport: Transport) -> int:
    diag = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
        'echo "hostname: $(hostname)"; '
        'echo "nproc: $(nproc)"; '
        'echo "free -m:"; free -m; '
        'echo "df -h ~:"; df -h ~; '
        'echo "python3: $(python3 --version 2>&1 || echo MISSING)"; '
        'echo "ffmpeg: $(ffmpeg -version 2>/dev/null | head -n 1 || echo MISSING)"; '
        'echo "git: $(git --version 2>&1 || echo MISSING)"; '
        'echo "tmux: $(tmux -V 2>&1 || echo MISSING)"; '
        'if command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then echo "sudo: passwordless OK"; else echo "sudo: unavailable"; fi; '
        'if [ -f "$RD/repo/tools/doctor.py" ] && [ -x "$RD/venv/bin/python" ]; then '
        'cd "$RD/repo" && "$RD/venv/bin/python" tools/doctor.py; fi'
    )
    res = transport.run(build_ssh_cmd(cfg, diag))
    if res.stdout:
        print(res.stdout)
    return 0


def build_render_inner_cmd(cfg: RemoteConfig, packs: list[str], stops: list[str], profile: str, video: bool, jobs: int | None) -> str:
    profiles = ["draft", "final"] if profile == "both" else [profile]
    kf_workers = max(1, min(jobs or cfg.keyframe_workers, cfg.keyframe_workers))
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
                    f'--stop-at {stop_str} --contact-sheet --parallel 1 '
                    f'--min-free-ram-gb {cfg.min_free_ram_gb}'
                )
    n_parallel = vid_workers if video else kf_workers
    if n_parallel > 1 and len(cmds) > 1:
        joined = "\n".join(cmds)
        return f"printf '%s\\n' {shlex.quote(joined)} | xargs -I{{}} -P {n_parallel} bash -lc '{{}}'"
    return " && ".join(cmds)


def cmd_submit_job(cfg: RemoteConfig, transport: Transport, job_id: str, inner_cmd: str, collect_arc_radii: bool = False) -> str:
    script = remote_job_script(cfg, job_id, inner_cmd, collect_arc_radii=collect_arc_radii)
    res = transport.run(build_ssh_cmd(cfg, script))
    if res.stdout:
        print(res.stdout.strip())
    return job_id


def cmd_status(cfg: RemoteConfig, transport: Transport, job_id: str) -> int:
    c = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
        f'JD="$RD/jobs/{shlex.quote(job_id)}"; '
        f'if [ ! -f "$JD/status.json" ]; then echo "JOB_NOT_FOUND"; exit 2; fi; '
        f'cat "$JD/status.json"'
    )
    res = transport.run(build_ssh_cmd(cfg, c), check=False)
    if res.returncode == 2 or "JOB_NOT_FOUND" in res.stdout:
        print(f"ERROR: job {job_id!r} not found (disposable machine may have been reset).", file=sys.stderr)
        return 1
    if res.returncode != 0:
        print(redact_secrets(res.stderr or res.stdout, cfg.user), file=sys.stderr)
        return res.returncode
    print(res.stdout.strip() or "{}")
    return 0


def cmd_tail(cfg: RemoteConfig, transport: Transport, job_id: str, lines: int = 40) -> int:
    c = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
        f'JD="$RD/jobs/{shlex.quote(job_id)}"; '
        f'if [ ! -f "$JD/log.txt" ]; then echo "JOB_LOG_NOT_FOUND"; exit 2; fi; '
        f'tail -n {int(lines)} "$JD/log.txt"'
    )
    res = transport.run(build_ssh_cmd(cfg, c), check=False)
    if res.returncode == 2 or "JOB_LOG_NOT_FOUND" in res.stdout:
        print(f"ERROR: log for job {job_id!r} not found.", file=sys.stderr)
        return 1
    if res.stdout:
        print(res.stdout)
    return res.returncode


def cmd_pull(cfg: RemoteConfig, transport: Transport, job_id: str, force: bool = False, dest_root: Path = REPO_ROOT) -> list[str]:
    chk_cmd = (
        f'RD={shlex.quote(cfg.remote_dir)}; RD="${{RD/#\\~/$HOME}}"; '
        f'JD="$RD/jobs/{shlex.quote(job_id)}"; '
        f'[ -f "$JD/results.tar.gz" ] && [ -f "$JD/results.sha256" ] && echo OK || echo MISSING'
    )
    if not transport.dry_run:
        chk = transport.run(build_ssh_cmd(cfg, chk_cmd), check=False)
        if "OK" not in chk.stdout:
            raise FileNotFoundError(f"Results for job {job_id!r} not found (still running, failed, or machine reset).")
    remote_tar = f"{cfg.remote_dir}/jobs/{job_id}/results.tar.gz"
    remote_sha = f"{cfg.remote_dir}/jobs/{job_id}/results.sha256"
    with tempfile.TemporaryDirectory() as td:
        local_tar = Path(td) / "results.tar.gz"
        local_sha = Path(td) / "results.sha256"
        download_file(cfg, transport, remote_tar, local_tar)
        download_file(cfg, transport, remote_sha, local_sha)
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
    parser = argparse.ArgumentParser(description="OrthoFlow remote Linux VPS / InstaBox offloader")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="Path to remote.local.json")
    parser.add_argument("--dry-run", action="store_true", help="Print ssh/scp commands without executing")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("setup", help="Install dependencies and venv via tools/remote_setup.sh")
    p_sync = sub.add_parser("sync", help="Sync git ref (default) or working tree (--upload)")
    p_sync.add_argument("--ref", default="", help="Git branch or commit SHA")
    p_sync.add_argument("--upload", action="store_true", help="Upload working tree as tar.gz")

    sub.add_parser("doctor", help="Check remote host resources, versions, sudo, and tools/doctor.py")

    p_ren = sub.add_parser("render", help="Detach remote render job (keyframes or video)")
    p_ren.add_argument("--pack", nargs="+", required=True, help="Problem IDs (e.g. q09 q15)")
    p_ren.add_argument("--stops", nargs="+", default=["B7"], help="Keyframe STOP_AT list")
    p_ren.add_argument("--profile", choices=("draft", "final", "both"), default="draft")
    p_ren.add_argument("--video", action="store_true", help="Render video instead of keyframes")
    p_ren.add_argument("--jobs", type=int, default=0, help="Max concurrent video renders (<= video_workers)")
    p_ren.add_argument("--ref", default="")
    p_ren.add_argument("--upload", action="store_true")

    p_sa = sub.add_parser("solve-arcs", help="Run tools/solve_arcs.py detached on remote host")
    p_sa.add_argument("--pack", nargs="*", default=[])
    p_sa.add_argument("--ref", default="")
    p_sa.add_argument("--upload", action="store_true")

    p_test = sub.add_parser("test", help="Run test suite on remote host (pass --full for golden-drift on VPS)")
    p_test.add_argument("--full", action="store_true", help="Run full suite incl. live Manim golden drift on VPS")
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
    trailing_dry = False
    if "--dry-run" in raw_argv:
        trailing_dry = True
        raw_argv = [a for a in raw_argv if a != "--dry-run"]
    args = parser.parse_args(raw_argv)

    try:
        cfg = load_config(Path(args.config))
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {redact_secrets(str(exc))}", file=sys.stderr)
        return 1

    tr = transport or Transport(dry_run=bool(args.dry_run or trailing_dry), secret_user=cfg.user)
    if args.command == "setup":
        return cmd_setup(cfg, tr)

    if not ping_remote(cfg, tr):
        return 1

    if args.command == "sync":
        return cmd_sync(cfg, tr, ref=args.ref or None, upload=bool(args.upload))
    if args.command == "doctor":
        return cmd_doctor(cfg, tr)
    if args.command == "render":
        if not check_remote_resources(cfg, tr):
            return 1
        cmd_sync(cfg, tr, ref=args.ref or None, upload=bool(args.upload))
        jid = make_job_id("render")
        inner = build_render_inner_cmd(cfg, args.pack, args.stops, args.profile, bool(args.video), args.jobs or None)
        cmd_submit_job(cfg, tr, jid, inner)
        return 0
    if args.command == "solve-arcs":
        if not check_remote_resources(cfg, tr):
            return 1
        cmd_sync(cfg, tr, ref=args.ref or None, upload=bool(args.upload))
        jid = make_job_id("solve-arcs")
        pack_args = f"--pack {' '.join(shlex.quote(p) for p in args.pack)}" if args.pack else ""
        cmd_submit_job(cfg, tr, jid, f'"$VENV_PY" tools/solve_arcs.py {pack_args}'.strip(), collect_arc_radii=True)
        return 0
    if args.command == "test":
        if not check_remote_resources(cfg, tr):
            return 1
        cmd_sync(cfg, tr, ref=args.ref or None, upload=bool(args.upload))
        jid = make_job_id("test-full" if args.full else "test")
        if args.full:
            inner = 'ORTHOFLOW_INTEGRATION=1 "$VENV_PY" tools/test_all.py --full'
        else:
            inner = 'unset ORTHOFLOW_INTEGRATION && "$VENV_PY" tools/test_all.py --fast'
        cmd_submit_job(cfg, tr, jid, inner)
        return 0
    if args.command == "status":
        return cmd_status(cfg, tr, args.job_id)
    if args.command == "tail":
        return cmd_tail(cfg, tr, args.job_id, lines=args.n)
    if args.command == "pull":
        try:
            cmd_pull(cfg, tr, args.job_id, force=bool(args.force))
        except FileNotFoundError as exc:
            print(f"ERROR: {redact_secrets(str(exc), cfg.user)}", file=sys.stderr)
            return 1
        return 0
    if args.command == "clean":
        return cmd_clean(cfg, tr, older_than_days=args.older_than_days)
    return 1


if __name__ == "__main__":
    sys.exit(main())
