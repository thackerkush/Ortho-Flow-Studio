"""Portable environment setup script for OrthoFlow Studio.

Configures the workspace directory layout, verifies required system binaries
(ffmpeg, ffprobe, git), installs global Python dependencies (manim, yt-dlp)
without creating a virtual environment, and shallow-clones external skill
repositories into `.agent/skills/`.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

if os.name == "nt":
    import winreg

REPO_ROOT = Path(__file__).resolve().parent

REQUIRED_DIRS = (
    ".agent/skills/edg-projections-points-lines",
    "adtw_references/phase_1_lines_and_points",
    "adtw_references/phase_2_curves",
    "adtw_references/phase_3_planes",
    "adtw_references/phase_4_ortho_and_iso",
    "style_bible",
    "docs",
    "scenes/phase_1_lines_and_points",
    "voiceovers",
    "renders/drafts_ql",
    "renders/final_qm",
    "media",
)

GLOBAL_PACKAGES = ("manim", "yt-dlp")

REQUIRED_BINARIES = (
    ("ffmpeg", "-version"),
    ("ffprobe", "-version"),
    ("git", "--version"),
)

SKILL_REPOS = (
    (".agent/skills/watch", "https://github.com/oxbshw/watch-skill.git"),
    (".agent/skills/rea-video", "https://github.com/JuneYaooo/rea-video.git"),
)


def assert_global_python() -> None:
    """Ensure the script is running against a global Python interpreter."""
    in_venv = (
        sys.prefix != getattr(sys, "base_prefix", sys.prefix)
        or bool(os.environ.get("VIRTUAL_ENV"))
    )
    if in_venv:
        raise RuntimeError(
            "Virtual environment detected. Deactivate .venv/VIRTUAL_ENV and run "
            "with the global Python interpreter."
        )
    print(f"[OK] Global Python: {sys.executable} ({sys.version.split()[0]})")


def ensure_directories(root: Path) -> None:
    """Create the required workspace directories if they do not exist."""
    for rel_path in REQUIRED_DIRS:
        target = root / rel_path
        target.mkdir(parents=True, exist_ok=True)
        print(f"[OK] Directory ready: {rel_path}")


def refresh_windows_path() -> None:
    """Merge Machine and User registry PATH entries on Windows if not yet in env."""
    if os.name != "nt":
        return

    registry_locations = (
        (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
        (winreg.HKEY_CURRENT_USER, r"Environment"),
    )
    current_entries = [p for p in os.environ.get("PATH", "").split(os.pathsep) if p]
    seen = {os.path.normcase(os.path.normpath(p)) for p in current_entries}

    for root_key, subkey in registry_locations:
        try:
            with winreg.OpenKey(root_key, subkey) as key:
                value, _ = winreg.QueryValueEx(key, "Path")
        except OSError:
            continue
        for raw_entry in str(value).split(os.pathsep):
            entry = os.path.expandvars(raw_entry.strip())
            if not entry:
                continue
            norm = os.path.normcase(os.path.normpath(entry))
            if norm not in seen:
                current_entries.append(entry)
                seen.add(norm)

    os.environ["PATH"] = os.pathsep.join(current_entries)


def verify_path_binaries() -> None:
    """Verify required CLI tools are on PATH and executable."""
    refresh_windows_path()
    missing: list[str] = []
    for binary, version_flag in REQUIRED_BINARIES:
        resolved = shutil.which(binary)
        if not resolved:
            missing.append(binary)
            print(f"[MISSING] {binary} not found in PATH")
            continue

        result = subprocess.run(
            [resolved, version_flag],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"Binary '{binary}' at {resolved} failed '{version_flag}': "
                f"{result.stderr.strip()}"
            )
        first_line = (result.stdout or result.stderr).splitlines()[0]
        print(f"[OK] {binary}: {first_line} ({resolved})")

    if missing:
        raise RuntimeError(
            "Missing required binaries in PATH: " + ", ".join(missing)
        )


def install_global_packages() -> None:
    """Install/upgrade Python packages into the global Python environment."""
    cmd = [
        sys.executable,
        "-m",
        "pip",
        "install",
        "--upgrade",
        *GLOBAL_PACKAGES,
    ]
    print(f"[RUN] {' '.join(cmd)}")
    subprocess.run(cmd, check=True)
    print(f"[OK] Installed/upgraded globally: {', '.join(GLOBAL_PACKAGES)}")


def clone_skill_repos(root: Path) -> None:
    """Shallow-clone required skill repositories if not already present."""
    git_prefix = ["git"]
    if os.environ.get("GIT_SSL_CAINFO"):
        git_prefix.extend(["-c", "http.sslBackend=openssl"])

    for rel_dest, repo_url in SKILL_REPOS:
        dest = root / rel_dest
        if dest.exists() and any(dest.iterdir()):
            print(f"[SKIP] Skill already present: {rel_dest}")
            continue

        dest.parent.mkdir(parents=True, exist_ok=True)
        cmd = [*git_prefix, "clone", "--depth", "1", repo_url, str(dest)]
        print(f"[RUN] {' '.join(cmd)}")
        subprocess.run(cmd, check=True)
        print(f"[OK] Cloned {repo_url} -> {rel_dest}")


def main() -> int:
    """Run all workspace and environment setup steps."""
    print(f"=== OrthoFlow Studio Environment Setup ({REPO_ROOT}) ===")
    assert_global_python()
    ensure_directories(REPO_ROOT)
    verify_path_binaries()
    install_global_packages()
    clone_skill_repos(REPO_ROOT)
    print("=== Setup completed successfully ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
