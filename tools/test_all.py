#!/usr/bin/env python3
"""Run OrthoFlow tests: --fast (default, no Manim, < 10 s) or --full (with live golden renders)."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description="OrthoFlow test runner")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fast", action="store_true", help="Fast unit tests without Manim renders (default)")
    mode.add_argument("--full", action="store_true", help="Full suite including ORTHOFLOW_INTEGRATION=1 golden drift renders")
    args = parser.parse_args()

    full = bool(args.full)
    env = dict(os.environ)
    if full:
        env["ORTHOFLOW_INTEGRATION"] = "1"
        cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
    else:
        env.pop("ORTHOFLOW_INTEGRATION", None)
        cmd = [
            sys.executable,
            "-m",
            "unittest",
            "tests.test_solvers",
            "tests.test_golden_drift",
            "tests.test_remote",
            "tests.test_ex5_review",
            "-v",
        ]

    t0 = time.perf_counter()
    res = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env)
    elapsed = time.perf_counter() - t0
    print(f"test_all ({'full' if full else 'fast'}): exit={res.returncode} elapsed={elapsed:.2f}s")
    return res.returncode


if __name__ == "__main__":
    sys.exit(main())
