#!/usr/bin/env python3
"""Compare scene-exported actual.json with verified.json (tolerance 0.1 mm / 0.1 deg).
Usage: python tools/diff_actual.py problems/ex4/q06/verified.json scenes/.../actual.json
actual.json keys: {"coordinates_mm_xy_relative": {name: [x, y]}, "derived": {"theta":..,"phi":..}}  (derived optional)"""
import json, sys, pathlib
v = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
a = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
bad = []
for k, (x, y) in v["coordinates_mm_xy_relative"].items():
    if k not in a["coordinates_mm_xy_relative"]: bad.append(f"missing {k}"); continue
    ax, ay = a["coordinates_mm_xy_relative"][k]
    if abs(ax - x) > v["tolerance"]["mm"] or abs(ay - y) > v["tolerance"]["mm"]:
        bad.append(f"{k}: verified ({x},{y}) actual ({ax},{ay})")
for k, val in a.get("derived", {}).items():
    ref = v["derived"].get(k)
    if ref is not None and abs(ref - val) > v["tolerance"]["deg" if k in ("theta", "phi", "alpha", "beta") else "mm"]:
        bad.append(f"derived {k}: verified {ref} actual {val}")
print("DIFF PASS" if not bad else "DIFF FAIL\n" + "\n".join(bad))
sys.exit(1 if bad else 0)
