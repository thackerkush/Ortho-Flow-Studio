#!/usr/bin/env python3
"""Environment and asset self-check for OrthoFlow Studio."""

from __future__ import annotations

import ctypes
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def get_free_ram_gb() -> float:
    """Return available physical memory in GiB (cross-platform fallback)."""
    if os.name == "nt":
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):  # type: ignore[attr-defined]
            return stat.ullAvailPhys / (1024 ** 3)
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("MemAvailable:"):
                parts = line.split()
                if len(parts) >= 2 and parts[1].isdigit():
                    return int(parts[1]) / (1024 ** 2)
    return 4.0


def main() -> int:
    failures: list[str] = []
    checks: list[str] = []

    py_ok = sys.version_info >= (3, 10)
    checks.append(f"python: {sys.version.split()[0]} ({'OK' if py_ok else 'FAIL'})")
    if not py_ok:
        failures.append("Python >= 3.10 required")

    try:
        import manim  # noqa: F401
        checks.append(f"manim: {manim.__version__} (OK)")
    except Exception as exc:
        failures.append(f"manim import failed: {exc}")
        checks.append(f"manim: FAIL ({exc})")

    for exe in ("ffmpeg", "ffprobe"):
        loc = shutil.which(exe)
        checks.append(f"{exe}: {loc or 'MISSING'}")
        if not loc:
            failures.append(f"{exe} not found on PATH")

    font_dir = REPO_ROOT / "assets" / "fonts"
    for fname in ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf", "LICENSE"):
        fp = font_dir / fname
        if not fp.is_file():
            failures.append(f"Missing bundled font/license file: {fp}")
    try:
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))
        from orthoflow_engine.geometry import register_bundled_fonts
        register_bundled_fonts()
        checks.append("font: bundled Liberation Sans registered (OK)")
    except Exception as exc:
        failures.append(f"Bundled Liberation Sans registration failed: {exc}")
        checks.append(f"font: FAIL ({exc})")

    svg_files = list((REPO_ROOT / "scenes" / "assets").glob("*.svg"))
    checks.append(f"svg_assets: {len(svg_files)} files")
    if len(svg_files) < 5:
        failures.append("Missing SVG assets in scenes/assets/")

    for tok_name in ("style_tokens.json", "render_profiles.json"):
        tp = REPO_ROOT / ".agent" / "skills" / "orthoflow" / "core" / tok_name
        try:
            json.loads(tp.read_text(encoding="utf-8"))
            checks.append(f"{tok_name}: valid")
        except Exception as exc:
            failures.append(f"{tok_name} invalid JSON: {exc}")

    res = subprocess.run([sys.executable, str(REPO_ROOT / "tools" / "verify_constraints.py")], capture_output=True, text=True)
    checks.append(f"verify_constraints: {'PASS' if res.returncode == 0 else 'FAIL'}")
    if res.returncode != 0:
        failures.append(res.stdout.strip() or res.stderr.strip())

    free_gb = get_free_ram_gb()
    checks.append(f"free_ram_gb: {free_gb:.2f}")

    for line in checks:
        print(line)
    if failures:
        print("DOCTOR FAIL:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("DOCTOR PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
