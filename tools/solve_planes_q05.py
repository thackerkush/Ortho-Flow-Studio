#!/usr/bin/env python3
"""Ex.5 Q5(a) and Q5(b) pack generator (PLANE_RHOMBUS_VP).

First Angle, mm, XY-relative (+y above XY). Writes ONLY:
  - problems/ex5/q05a/{verified.json,spec.md,ref.png}
  - problems/ex5/q05b/{verified.json,spec.md,ref.png}

Prints ex5_steps.json and _index.json entries to stdout without modifying shared files.

CRITICAL DRAFTING RULE:
  Construct the Stage 2 square front view strictly by equal perpendicular diagonals
  bisecting each other (b1'd1' = 40 mm, a1'c1' = 40 mm, ±20 mm each side of midpoint).
  Cut the true diagonal AC = 60 mm by arc in Stage 2 top view and measure φ directly.
  Never use or mention 45° anywhere.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE_SCALE = 0.056
COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "m": "#64748B",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05  # mm at BASE_SCALE (Manim 0.22.1)

PROBLEM_TEXT = (
    "Draw the projections of a rhombus ABCD having diagonals AC=60 mm and BD=40 mm. "
    "Its corner A is in the V.P. and the plane is inclined to the V.P. such that its "
    "elevation appears to be a square and (a) the front view of the diagonal AC is "
    "inclined at 30° to the H.P. and (b) The diagonal AC is inclined at 30° to the "
    "H.P. Also find the inclination of the plane with the V.P."
)

K = 1.0  # label-size factor: BASE_SCALE / layout scale


def R2(p):
    return [round(float(p[0]), 2) + 0.0, round(float(p[1]), 2) + 0.0]


def polar(c, r, deg):
    return [c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg))]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def line(name, a, b, cls="two_h", tool="roller"):
    return {"op": "line", "name": name, "from": R2(a), "to": R2(b), "class": cls, "tool": tool}


def locus(name, a, b, label, label_at):
    return {
        "op": "locus",
        "name": name,
        "from": R2(a),
        "to": R2(b),
        "label": label,
        "label_at": R2(label_at),
    }


def dot(name, at):
    return {"op": "dot", "name": name, "label": name, "at": R2(at), "color": COL[name[0]]}


def arc(name, c, r, mid, half=7, measure=None, keep_open=False):
    assert measure is not None, f"{name}: every arc op must include measure"
    diff = abs(dist(measure[0], measure[1]) - r)
    assert diff <= 0.05, f"{name}: measured length differs from radius by {diff:.4f} mm"
    return {
        "measure": {"from": R2(measure[0]), "to": R2(measure[1])},
        "keep_open": keep_open,
        "op": "arc",
        "name": name,
        "centre": R2(c),
        "radius": round(float(r), 2),
        "start_deg": round(float(mid - half), 2),
        "end_deg": round(float(mid + half), 2),
        "class": "two_h",
        "tool": "compass",
    }


def protractor(name, v, s, e):
    return {"op": "protractor", "name": name, "vertex": R2(v), "start_deg": round(float(s), 2), "end_deg": round(float(e), 2)}


def angle(key, v, s, e, r, text):
    return {
        "op": "angle",
        "name": key,
        "vertex": R2(v),
        "start_deg": round(float(s), 2),
        "end_deg": round(float(e), 2),
        "radius": round(float(r), 2),
        "text": text,
    }


def darken(name, pts, closed=True):
    return {"op": "darken", "name": name, "points": [R2(p) for p in pts], "closed": closed}


def segments(o):
    k = o["op"]
    if k in ("line", "dim", "locus"):
        return [(o["from"], o["to"])]
    if k == "darken":
        p = o["points"] + ([o["points"][0]] if o["closed"] else [])
        return list(zip(p, p[1:]))
    if k in ("arc", "angle"):
        c = o.get("centre", o.get("vertex"))
        pts = [polar(c, o["radius"], o["start_deg"] + (o["end_deg"] - o["start_deg"]) * i / 16) for i in range(17)]
        return list(zip(pts, pts[1:]))
    return []


def box(c, w, h):
    return (c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2)


def p_box(p, bx):
    return math.hypot(max(bx[0] - p[0], 0, p[0] - bx[2]), max(bx[1] - p[1], 0, p[1] - bx[3]))


def box_box(a, b):
    return math.hypot(max(a[0] - b[2], 0, b[0] - a[2]), max(a[1] - b[3], 0, b[1] - a[3]))


def p_seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L == 0.0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return dist(p, (a[0] + t * dx, a[1] + t * dy))


def cross(p1, p2, p3, p4):
    o = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < -1e-9 and o(p3, p4, p1) * o(p3, p4, p2) < -1e-9


def seg_box(a, b, bx):
    cs = [(bx[0], bx[1]), (bx[2], bx[1]), (bx[2], bx[3]), (bx[0], bx[3])]
    edges = list(zip(cs, cs[1:] + cs[:1]))
    if p_box(a, bx) == 0 or p_box(b, bx) == 0 or any(cross(a, b, c, d) for c, d in edges):
        return 0.0
    return min(min(p_box(a, bx), p_box(b, bx)), min(p_seg(c, a, b) for c in cs))


def text_box_wh(t, font_scale=1.0):
    w = 0.0
    for ch in t:
        if ch == "'":
            w += PRIME_W
        elif ch == " ":
            w += 0.9
        elif ch.isdigit():
            w += 2.05
        elif ch.isupper():
            w += 2.45
        elif ch in "il.,":
            w += 1.15
        elif ch in "=°":
            w += 2.15
        else:
            w += CH_W
    return w * font_scale * K, LBL_H * font_scale * K


def seg_box_clear_enough(a, b, bx, thr):
    if max(a[0], b[0]) < bx[0] - thr or min(a[0], b[0]) > bx[2] + thr:
        return True
    if max(a[1], b[1]) < bx[1] - thr or min(a[1], b[1]) > bx[3] + thr:
        return True
    return seg_box(a, b, bx) >= thr


def place_labels(steps, angle_prefs=None):
    angle_prefs = angle_prefs or {}
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []
    dot_records = []

    def ok(bx, c, anchor, min_clear=2.1):
        if any(not seg_box_clear_enough(p, q, bx, min_clear) for p, q in segs):
            return False
        if any(p_box(d, bx) - DOT_R * K < min_clear for d in dots):
            return False
        if any(box_box(bx, o) < min_clear for o in placed):
            return False
        if anchor is not None:
            for p, q in segs:
                if p_seg(anchor, p, q) > 0.35 and cross(anchor, c, p, q):
                    return False
        return True

    def search(origin, w, h, anchor, label, max_edge_mm=9.5, pref_deg=None):
        best = None
        lim_x = max_edge_mm + w / 2.0 + 0.5
        lim_y = max_edge_mm + h / 2.0 + 0.5
        # Fast Cartesian grid (0.5 mm step) centered at origin
        x_steps = [origin[0] + i * 0.5 for i in range(int(-lim_x * 2), int(lim_x * 2) + 1)]
        y_steps = [origin[1] + j * 0.5 for j in range(int(-lim_y * 2), int(lim_y * 2) + 1)]
        cands = []
        for cx in x_steps:
            for cy in y_steps:
                bx = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                edge_d = p_box(anchor, bx)
                if edge_d > max_edge_mm:
                    continue
                if best is not None and edge_d >= best[0]:
                    continue
                cands.append((edge_d, cx, cy, bx))
        cands.sort(key=lambda t: t[0])
        for edge_d, cx, cy, bx in cands:
            if ok(bx, (cx, cy), anchor):
                placed.append(bx)
                dot_records.append((label, R2((cx, cy)), round(edge_d, 2)))
                return R2((cx, cy))
        raise SystemExit(f"no clear label position for {label} (w={w:.2f}, h={h:.2f}, at={origin})")

    # Check fixed-position texts (X, Y)
    for o in acts:
        if o["op"] == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append(box(o["at"], CH_W * K, LBL_H * K))

    # Reserve locus labels (already placed carefully)
    for o in acts:
        if o["op"] == "locus" and o.get("label") and o.get("label_at"):
            w, h = text_box_wh(o["label"], font_scale=15.0 / 18.0)
            bx = box(o["label_at"], w, h)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.1:
                raise SystemExit(f"locus label {o['label']!r} is {gap:.3f} mm from a stroke")
            if any(box_box(bx, pbx) < 2.1 for pbx in placed):
                raise SystemExit(f"locus label {o['label']!r} overlaps another fixed label")
            placed.append(bx)

    # Fixed dim labels
    for o in acts:
        if o["op"] == "dim":
            is_vert = abs(o["to"][0] - o["from"][0]) < 1e-9
            if is_vert:
                o["label_at"] = R2([o["from"][0] - 4.0 * K, (o["from"][1] + o["to"][1]) / 2])
                bx = box(o["label_at"], 2.9 * K, 4.1 * K)
            else:
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 3.6 * K])
                bx = box(o["label_at"], 4.8 * K, 3.3 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.1:
                raise SystemExit(f"dim label {o['name']} is {gap:.3f} mm from a stroke")
            placed.append(bx)

    # Angle labels (within 9.0 mm of arc, strictly inside sector)
    for o in acts:
        if o["op"] == "angle":
            t = o["text"]
            w, h = text_box_wh(t, font_scale=14.0 / 18.0)
            w, h = max(w, 2.6 * K), max(h, 3.0 * K)
            v, r0 = o["vertex"], o["radius"]
            pref_ang = angle_prefs.get(o["name"], (o["start_deg"] + o["end_deg"]) / 2)
            grid = []
            for rr_i in range(int((r0 + 2.0) * 2), int((r0 + 10.5) * 2) + 1):
                rr = rr_i / 2.0
                for a_i in range(int(o["start_deg"] + 2.0), int(o["end_deg"] - 2.0) + 1):
                    aa = float(a_i)
                    c = polar(v, rr, aa)
                    score = abs(rr - (r0 + 4.8)) * 0.6 + abs(aa - pref_ang) * 0.25
                    grid.append((score, c))
            found = None
            for _, c in sorted(grid):
                bx = box(c, w, h)
                if ok(bx, c, None, min_clear=2.1):
                    found = (c, bx)
                    break
            if found is None:
                grid2 = []
                for rr_i in range(int(max(6.0, r0 - 11.0) * 2), int((r0 + 11.5) * 2) + 1):
                    rr = rr_i / 2.0
                    if abs(rr - r0) < 2.2:
                        continue
                    for a_i in range(int(o["start_deg"] + 1.5), int(o["end_deg"] - 1.5) + 1):
                        aa = float(a_i)
                        c = polar(v, rr, aa)
                        score = abs(abs(rr - r0) - 5.0) * 0.8 + abs(aa - pref_ang) * 0.25
                        grid2.append((score, c))
                for _, c in sorted(grid2):
                    bx = box(c, w, h)
                    if ok(bx, c, None, min_clear=2.1):
                        found = (c, bx)
                        break
            assert found is not None, f"no clear angle label for {o['name']} ({t})"
            o["label_at"] = R2(found[0])
            placed.append(found[1])

    # Most crowded dots first
    crowd = lambda o: -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 9.0)
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
        t = o["label"]
        w, h = text_box_wh(t, font_scale=1.0)
        o["label_at"] = search(o["at"], w, h, o["at"], t, max_edge_mm=9.5)

    return dot_records


def audit_clearances(v):
    """Independently verify minimum clearance of all labels against strokes/dots/labels."""
    acts = [o for s in v["steps"] for o in s["actions"]]
    segs = [(o["name"], sg[0], sg[1]) for o in acts for sg in segments(o)]
    dots = [(o["name"], o["at"]) for o in acts if o["op"] == "dot"]
    boxes = []
    for o in acts:
        k = o["op"]
        if k == "dot":
            w, h = text_box_wh(o["label"], 1.0)
            boxes.append((o["label"], o["label_at"], box(o["label_at"], w, h), o["at"], "dot"))
        elif k == "text":
            w, h = text_box_wh(o["text"], 1.0)
            boxes.append((o["name"], o["at"], box(o["at"], w, h), None, "text"))
        elif k == "locus" and o.get("label"):
            w, h = text_box_wh(o["label"], 15.0 / 18.0)
            boxes.append((o["label"], o["label_at"], box(o["label_at"], w, h), None, "locus"))
        elif k == "dim":
            is_vert = abs(o["to"][0] - o["from"][0]) < 1e-9
            w, h = (2.9 * K, 4.1 * K) if is_vert else (4.8 * K, 3.3 * K)
            boxes.append((o["name"], o["label_at"], box(o["label_at"], w, h), None, "dim"))
        elif k == "angle":
            w, h = text_box_wh(o["text"], 14.0 / 18.0)
            w, h = max(w, 2.6 * K), max(h, 3.0 * K)
            boxes.append((o["name"], o["label_at"], box(o["label_at"], w, h), None, "angle"))

    min_seg = 999.0
    min_dot = 999.0
    min_lbl = 999.0
    max_anchor = 0.0
    worst = {}
    for name, c, bx, anchor, kind in boxes:
        for sname, p, q in segs:
            g = seg_box(p, q, bx)
            if g < min_seg:
                min_seg = g
                worst["seg"] = (name, sname, round(g, 2))
        for dname, dp in dots:
            g = p_box(dp, bx) - DOT_R * K
            if g < min_dot:
                min_dot = g
                worst["dot"] = (name, dname, round(g, 2))
        if anchor is not None:
            ad = p_box(anchor, bx)
            if ad > max_anchor:
                max_anchor = ad
                worst["anchor"] = (name, round(ad, 2))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            g = box_box(boxes[i][2], boxes[j][2])
            if g < min_lbl:
                min_lbl = g
                worst["lbl"] = (boxes[i][0], boxes[j][0], round(g, 2))
    return {
        "min_stroke_clearance_mm": round(min_seg, 2),
        "min_dot_clearance_mm": round(min_dot, 2),
        "min_label_clearance_mm": round(min_lbl, 2),
        "max_dot_edge_dist_mm": round(max_anchor, 2),
        "worst": worst,
    }


def check_no_45_anywhere(obj, where=""):
    """Ensure '45' / '45°' never appears in any text/given/result/label."""
    bad = []

    def walk(x, p):
        if isinstance(x, dict):
            for k, val in x.items():
                if k in ("from", "to", "at", "label_at", "centre", "vertex", "points", "coordinates_mm_xy_relative", "extent_mm", "origin_units"):
                    continue
                if k in ("start_deg", "end_deg", "radius"):
                    continue
                walk(val, f"{p}.{k}")
        elif isinstance(x, list):
            for i, val in enumerate(x):
                walk(val, f"{p}[{i}]")
        elif isinstance(x, str):
            if "45" in x:
                bad.append((p, x))

    walk(obj, where)
    assert not bad, f"FORBIDDEN '45' found: {bad}"


def check_step_wraps(steps_dict, max_wrap=52, max_lines=2):
    import textwrap
    for sid, txt in steps_dict.items():
        lines = textwrap.wrap(txt, width=max_wrap)
        assert len(lines) <= max_lines, f"Step {sid} wraps to {len(lines)} lines at wrap={max_wrap}: {lines}"
        assert "45" not in txt, f"Step {sid} contains forbidden '45': {txt}"


def build_q05(part: str):
    """Build Ex.5 Q5(a) or Q5(b) verified.json pack and step text dict."""
    global K
    assert part in ("a", "b")
    ac = 60.0
    bd = 40.0
    theta = 30.0
    phi = math.degrees(math.acos(bd / ac))  # 48.189685°
    sq_side = (bd / 2.0) * math.sqrt(2.0)   # 28.284271 mm
    alpha = math.degrees(math.asin((ac * math.sin(math.radians(theta))) / bd))  # 48.590378°
    depth_c = math.sqrt(ac ** 2 - bd ** 2)  # 44.721360 mm
    depth_bd = depth_c / 2.0                # 22.360680 mm

    x1, x2, x3 = 0.0, 78.0, 142.0
    h_ac = 28.0

    if part == "a":
        scale = 0.044
        origin = [-6.00, -0.75]
    else:
        scale = 0.038
        origin = [-6.00, -1.00]
    K = BASE_SCALE / scale

    # Stage 1: True rhombus in FV (AC horizontal = 60, BD vertical = 40), corner A in VP (TV on XY)
    A = [x1, h_ac]
    B = [x1 + ac / 2.0, h_ac - bd / 2.0]
    C = [x1 + ac, h_ac]
    D = [x1 + ac / 2.0, h_ac + bd / 2.0]
    a, bd_t, c = [x1, 0.0], [x1 + ac / 2.0, 0.0], [x1 + ac, 0.0]

    # Stage 2: Square FV constructed by equal perpendicular bisecting diagonals (40 x 40)
    M1 = [x2 + bd / 2.0, h_ac]
    A1 = [x2, h_ac]
    B1 = [x2 + bd / 2.0, h_ac - bd / 2.0]
    C1 = [x2 + bd, h_ac]
    D1 = [x2 + bd / 2.0, h_ac + bd / 2.0]
    a1 = [x2, 0.0]
    bd1 = [x2 + bd / 2.0, -depth_bd]
    c1 = [x2 + bd, -depth_c]

    # Stage 3: Diagonal a2'c2' rotated by diag_ang above horizontal
    diag_ang = theta if part == "a" else alpha
    u = (math.cos(math.radians(diag_ang)), math.sin(math.radians(diag_ang)))
    n = (-u[1], u[0])  # CCW 90° normal pointing toward d2'
    A2 = [x3, h_ac]
    C2 = [x3 + bd * u[0], h_ac + bd * u[1]]
    M2 = [(A2[0] + C2[0]) / 2.0, (A2[1] + C2[1]) / 2.0]
    B2 = [M2[0] - (bd / 2.0) * n[0], M2[1] - (bd / 2.0) * n[1]]
    D2 = [M2[0] + (bd / 2.0) * n[0], M2[1] + (bd / 2.0) * n[1]]

    a2 = [A2[0], 0.0]
    b2 = [B2[0], -depth_bd]
    c2 = [C2[0], -depth_c]
    d2 = [D2[0], -depth_bd]

    c_tl = polar(A2, ac, theta)  # Q5(b) true-length AC at θ=30°

    # Extents
    xl = -12.0
    xr = (x3 + 56.0) if part == "a" else (x3 + 84.0)
    x_label_left = xl - 4.3 * K
    x_label_right = xr + 4.3 * K
    y_dim_ac = D[1] + 9.0
    y_bot = -depth_c - 6.0

    steps = []
    # B1
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", [xl, 0.0], [xr, 0.0], "xy"),
            {"op": "text", "name": "X", "text": "X", "at": R2([x_label_left, 0.0])},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([x_label_right, 0.0])},
        ],
    ))
    # P1
    steps.append((
        "P1",
        "Assume rhombus || VP. Draw horizontal a'c' = 60 mm above XY.",
        [
            line("s1_ac", A, C),
            dot("a'", A),
            dot("c'", C),
            line("ext_a60", A, [A[0], y_dim_ac + 2.0]),
            line("ext_c60", C, [C[0], y_dim_ac + 2.0]),
            {"op": "dim", "name": "dim_ac", "from": R2([A[0], y_dim_ac]), "to": R2([C[0], y_dim_ac]), "text": "60", "align": "aligned"},
        ],
    ))
    # P2
    x_dim_bd = -7.5
    steps.append((
        "P2",
        "Bisect a'c' with vertical b'd' = 40 mm. Join and darken a'b'c'd'.",
        [
            line("s1_bd", B, D),
            dot("b'", B),
            dot("d'", D),
            line("s1_ab", A, B),
            line("s1_bc", B, C),
            line("s1_cd", C, D),
            line("s1_da", D, A),
            darken("s1_fv", [A, B, C, D], closed=True),
            line("ext_d40", D, [x_dim_bd - 2.0, D[1]]),
            line("ext_b40", B, [x_dim_bd - 2.0, B[1]]),
            {"op": "dim", "name": "dim_bd", "from": R2([x_dim_bd, B[1]]), "to": R2([x_dim_bd, D[1]]), "text": "40", "align": "aligned"},
        ],
    ))
    # P3
    steps.append((
        "P3",
        "Corner A is in VP. Project to XY for a, bd, c; darken top view.",
        [
            line("p1_a", A, [a[0], -3.5]),
            line("p1_bd", B, [bd_t[0], -3.5]),
            line("p1_c", C, [c[0], -3.5]),
            dot("a", a),
            dot("bd", bd_t),
            dot("c", c),
            darken("s1_tv", [a, c], closed=False),
        ],
    ))
    # P4
    steps.append((
        "P4",
        "Stage 2: draw vertical diagonal b1'd1' = 40 mm at the same height.",
        [
            line("h12_d", D, D1),
            line("h12_b", B, B1),
            line("s2_bd", B1, D1),
            dot("b1'", B1),
            dot("d1'", D1),
        ],
    ))
    # P5: Square strictly by equal bisecting diagonals (NO mention or use of 45°)
    steps.append((
        "P5",
        "Bisect b1'd1' with horizontal a1'c1' = 40 mm. Darken the square.",
        [
            line("h12_ac", C, C1),
            arc("s2_arc_a", M1, bd / 2.0, 180.0, measure=(M1, D1), keep_open=True),
            arc("s2_arc_c", M1, bd / 2.0, 0.0, measure=(M1, D1), keep_open=False),
            dot("a1'", A1),
            dot("c1'", C1),
            line("s2_ab", A1, B1),
            line("s2_bc", B1, C1),
            line("s2_cd", C1, D1),
            line("s2_da", D1, A1),
            darken("s2_fv", [A1, B1, C1, D1], closed=True),
        ],
    ))
    # P6
    steps.append((
        "P6",
        "Drop projectors from stage 2. From a1, cut true AC = 60 mm to c1.",
        [
            line("p2_a", A1, [a1[0], -3.5]),
            dot("a1", a1),
            line("p2_bd", B1, [bd1[0], bd1[1] - 3.5]),
            line("p2_c", C1, [c1[0], c1[1] - 3.5]),
            arc("s2_arc_ac", a1, ac, -phi, measure=(a, c)),
            dot("c1", c1),
        ],
    ))
    # P7
    steps.append((
        "P7",
        "Join and darken a1c1, mark b1d1, and measure angle φ to XY.",
        [
            line("s2_tv_line", a1, c1),
            darken("s2_tv", [a1, c1], closed=False),
            dot("b1d1", bd1),
            protractor("p_phi", a1, 0.0, -phi),
            angle("phi", a1, -phi, 0.0, 13.0, "φ"),
        ],
    ))

    if part == "a":
        # P8: FV of AC inclined at α=30° to HP
        steps.append((
            "P8",
            "Stage 3: from a2', draw diagonal a2'c2' = 40 mm at α=30° to XY.",
            [
                line("h23_a", C1, [A2[0] + 54.0, A2[1]]),
                dot("a2'", A2),
                protractor("p_theta", A2, 0.0, theta),
                line("s3_diag_ac", A2, polar(A2, 54.0, theta)),
                arc("s3_arc_c", A2, bd, theta, measure=(A1, C1)),
                dot("c2'", C2),
                angle("alpha", A2, 0.0, theta, 39.0, "α=30°"),
            ],
        ))
        # P9: Cut square side from a2' and c2'
        steps.append((
            "P9",
            "Cut arcs of square side a1'b1' from a2', c2' to get b2' and d2'.",
            [
                arc("s3_arc_b1", A2, sq_side, ang(A2, B2), measure=(A1, B1), keep_open=True),
                arc("s3_arc_b2", C2, sq_side, ang(C2, B2), measure=(A1, B1), keep_open=True),
                dot("b2'", B2),
                arc("s3_arc_d1", A2, sq_side, ang(A2, D2), measure=(A1, B1), keep_open=True),
                arc("s3_arc_d2", C2, sq_side, ang(C2, D2), measure=(A1, B1), keep_open=False),
                dot("d2'", D2),
            ],
        ))
        # P10: Darken square FV
        steps.append((
            "P10",
            "Join and darken square a2'b2'c2'd2' with its diagonal b2'd2'.",
            [
                line("s3_diag_bd", B2, D2),
                line("s3_ab", A2, B2),
                line("s3_bc", B2, C2),
                line("s3_cd", C2, D2),
                line("s3_da", D2, A2),
                darken("s3_fv", [A2, B2, C2, D2], closed=True),
            ],
        ))
        # P11: Project down to TV
        steps.append((
            "P11",
            "Project down and across from stage 2 to mark a2, b2, c2 and d2.",
            [
                line("h23_bd", bd1, [max(B2[0], D2[0]) + 12.0, bd1[1]]),
                line("h23_c", c1, [C2[0] + 6.0, c1[1]]),
                line("p3_a", A2, [a2[0], -3.5]),
                line("p3_b", B2, [b2[0], b2[1] - 3.5]),
                line("p3_d", D2, [d2[0], d2[1] - 3.5]),
                line("p3_c", C2, [c2[0], c2[1] - 3.5]),
                dot("a2", a2),
                dot("b2", b2),
                dot("c2", c2),
                dot("d2", d2),
            ],
        ))
        # B7
        steps.append((
            "B7",
            "Join and darken a2b2c2d2. This is the required top view.",
            [
                darken("s3_tv", [a2, b2, c2, d2], closed=True),
            ],
        ))
        angle_prefs = {"phi": -24.0, "alpha": 12.0}
        given_lines = [
            "Rhombus ABCD, AC = 60, BD = 40 mm",
            "Corner A in VP",
            "Elevation appears as a square",
            "FV of AC at α = 30° to HP",
        ]
        result_lines = [
            "FV: a2'b2'c2'd2'",
            "TV: a2b2c2d2",
            f"φ ≈ {phi:.0f}° (measured)",
            "FV of AC at 30° to HP",
        ]
        given = {"ac": 60, "bd": 40, "alpha": 30}
        derived = {"alpha": 30, "phi": round(phi, 2)}
        sheet_note = (
            "Matches page 5(a) of q5_reference.pdf in method: square FV constructed by equal bisecting "
            "diagonals (40 x 40 mm), true diagonal AC = 60 mm cut by arc in Stage 2 TV, then square FV "
            "tilted so diagonal a2'c2' makes 30° to XY. Diagonal AC is placed horizontal in Stage 1 for "
            "compact 16:9 layout (faculty scan draws AC vertical). Exact plane inclination to VP is "
            "acos(40/60) = 48.19°; the faculty sketch angle label is only a rough approximation."
        )
    else:
        # Q5(b): True diagonal AC inclined at θ=30° to HP via Locus of c2'
        loc_l = x3 + 15.0
        loc_r = x3 + 82.0
        loc_lbl_at = [x3 + 71.0, c_tl[1] + 6.3]
        steps.append((
            "P8",
            "Stage 3: draw true AC = 60 mm at θ=30° and the Locus of c2'.",
            [
                line("h23_a", C1, [A2[0] + 68.0, A2[1]]),
                dot("a2'", A2),
                protractor("p_theta", A2, 0.0, theta),
                line("s3_tl_ac", A2, c_tl),
                arc("s3_arc_tl", A2, ac, theta, half=4.0, measure=(a, c)),
                angle("theta", A2, 0.0, theta, 44.0, "θ=30°"),
                locus("locus_c2p", [loc_l, c_tl[1]], [loc_r, c_tl[1]], "Locus of c2'", loc_lbl_at),
            ],
        ))
        # P9: Cut apparent diagonal 40 mm onto Locus of c2' to get c2'; measure α
        steps.append((
            "P9",
            "Cut a1'c1' = 40 mm onto Locus of c2' for c2'; measure angle α.",
            [
                arc("s3_arc_c", A2, bd, alpha, half=4.5, measure=(A1, C1)),
                dot("c2'", C2),
                line("s3_diag_ac", A2, polar(A2, 66.0, alpha)),
                protractor("p_alpha", A2, 0.0, alpha),
                angle("alpha", A2, 0.0, alpha, 63.0, "α"),
            ],
        ))
        # P10: Redraw square on a2'c2' using side a1'b1'
        steps.append((
            "P10",
            "Cut arcs of square side a1'b1' from a2', c2' to get b2' and d2'.",
            [
                arc("s3_arc_b1", A2, sq_side, ang(A2, B2), half=4.0, measure=(A1, B1), keep_open=True),
                arc("s3_arc_b2", C2, sq_side, ang(C2, B2), half=4.0, measure=(A1, B1), keep_open=True),
                dot("b2'", B2),
                arc("s3_arc_d1", A2, sq_side, ang(A2, D2), half=4.0, measure=(A1, B1), keep_open=True),
                arc("s3_arc_d2", C2, sq_side, ang(C2, D2), half=4.0, measure=(A1, B1), keep_open=False),
                dot("d2'", D2),
            ],
        ))
        # P11: Darken square FV
        steps.append((
            "P11",
            "Join and darken square a2'b2'c2'd2' with its diagonal b2'd2'.",
            [
                line("s3_diag_bd", B2, D2),
                line("s3_ab", A2, B2),
                line("s3_bc", B2, C2),
                line("s3_cd", C2, D2),
                line("s3_da", D2, A2),
                darken("s3_fv", [A2, B2, C2, D2], closed=True),
            ],
        ))
        # P12: Project down to TV
        steps.append((
            "P12",
            "Project down and across from stage 2 to mark a2, b2, c2 and d2.",
            [
                line("h23_bd", bd1, [max(B2[0], C2[0]) + 6.0, bd1[1]]),
                line("h23_c", c1, [C2[0] + 6.0, c1[1]]),
                line("p3_a", A2, [a2[0], -3.5]),
                line("p3_b", B2, [b2[0], b2[1] - 3.5]),
                line("p3_d", D2, [d2[0], d2[1] - 3.5]),
                line("p3_c", C2, [c2[0], c2[1] - 3.5]),
                dot("a2", a2),
                dot("b2", b2),
                dot("c2", c2),
                dot("d2", d2),
            ],
        ))
        # B7
        steps.append((
            "B7",
            "Join and darken a2b2c2d2. This is the required top view.",
            [
                darken("s3_tv", [a2, b2, c2, d2], closed=True),
            ],
        ))
        angle_prefs = {"phi": -24.0, "theta": 12.0, "alpha": 41.0}
        given_lines = [
            "Rhombus ABCD, AC = 60, BD = 40 mm",
            "Corner A in VP",
            "Elevation appears as a square",
            "AC at 30° to HP",
        ]
        result_lines = [
            "FV: a2'b2'c2'd2'",
            "TV: a2b2c2d2",
            f"φ ≈ {phi:.0f}° (measured)",
            f"α ≈ {alpha:.0f}° (measured)",
        ]
        given = {"ac": 60, "bd": 40, "theta": 30}
        derived = {"theta": 30, "phi": round(phi, 2), "alpha": round(alpha, 2)}
        sheet_note = (
            "Matches page 5(b) of q5_reference.pdf in method: square FV constructed by equal bisecting "
            "diagonals (40 x 40 mm), true diagonal AC = 60 mm cut by arc in Stage 2 TV, then Locus of c2' "
            "drawn at θ=30° using true AC = 60 mm and apparent diagonal a1'c1' = 40 mm cut onto the locus. "
            "Diagonal AC is placed horizontal in Stage 1 for compact 16:9 layout (faculty scan draws AC vertical). "
            "Exact plane inclination to VP is acos(40/60) = 48.19° (faculty sketch angle label is rough). "
            "Note on target 48.6: analytically α = asin(60·sin(30°)/40) = asin(30/40) = 48.5904° ≈ 48.6° is the "
            "apparent FV diagonal angle α, NOT the diagonal length (which remains 40 mm)."
        )

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    place_labels(steps, angle_prefs=angle_prefs)

    # 3D verification checks
    P = {
        "A": (a2[0], -a2[1], A2[1]),
        "B": (b2[0], -b2[1], B2[1]),
        "C": (c2[0], -c2[1], C2[1]),
        "D": (d2[0], -d2[1], D2[1]),
    }
    ac_vec = [P["C"][i] - P["A"][i] for i in range(3)]
    bd_vec = [P["D"][i] - P["B"][i] for i in range(3)]
    ac_3d = math.dist(P["A"], P["C"])
    bd_3d = math.dist(P["B"], P["D"])
    mid_ac = [(P["A"][i] + P["C"][i]) / 2.0 for i in range(3)]
    mid_bd = [(P["B"][i] + P["D"][i]) / 2.0 for i in range(3)]
    dot_diag = sum(ac_vec[i] * bd_vec[i] for i in range(3))
    sides_3d = [math.dist(P[p], P[q]) for p, q in ("AB", "BC", "CD", "DA")]
    side_true = math.sqrt((ac / 2.0) ** 2 + (bd / 2.0) ** 2)
    n3 = [
        ac_vec[1] * bd_vec[2] - ac_vec[2] * bd_vec[1],
        ac_vec[2] * bd_vec[0] - ac_vec[0] * bd_vec[2],
        ac_vec[0] * bd_vec[1] - ac_vec[1] * bd_vec[0],
    ]
    plane_vp_deg = math.degrees(math.acos(abs(n3[1]) / math.hypot(*n3)))
    fv_sides = [dist(A2, B2), dist(B2, C2), dist(C2, D2), dist(D2, A2)]
    fv_diag_ac = dist(A2, C2)
    fv_diag_bd = dist(B2, D2)
    fv_dot = (C2[0] - A2[0]) * (D2[0] - B2[0]) + (C2[1] - A2[1]) * (D2[1] - B2[1])
    if part == "a":
        ac_angle_ok = abs(ang(A2, C2) - theta) < 1e-6
    else:
        ac_angle_3d = math.degrees(math.asin(abs(ac_vec[2]) / ac_3d))
        ac_angle_ok = abs(ac_angle_3d - theta) < 1e-6 and abs(ang(A2, C2) - alpha) < 1e-6

    checks = {
        "diag_ac_60": abs(ac_3d - ac) < 1e-6,
        "diag_bd_40": abs(bd_3d - bd) < 1e-6,
        "diags_perp_bisect": abs(dot_diag) < 1e-6 and math.dist(mid_ac, mid_bd) < 1e-6,
        "sides_equal_36_06": all(abs(s - side_true) < 1e-6 for s in sides_3d),
        "fv_square_diag_40": (
            abs(fv_diag_ac - bd) < 1e-6
            and abs(fv_diag_bd - bd) < 1e-6
            and abs(fv_dot) < 1e-6
            and all(abs(s - sq_side) < 1e-6 for s in fv_sides)
        ),
        "corner_a_in_vp": abs(P["A"][1]) < 1e-9,
        "plane_to_vp_48_19": abs(plane_vp_deg - phi) < 1e-6,
        "ac_inclination_30": ac_angle_ok,
        "all_in_first_quadrant": all(p[1] > -1e-9 and p[2] > 0 for p in P.values()),
    }
    checks["pass"] = all(checks.values())

    # Extent bounds (including placed labels)
    xmin, xmax, ymin, ymax = x_label_left - 4.0 * K, x_label_right + 4.0 * K, y_bot - 2.0, y_dim_ac + 6.0 * K
    if part == "b":
        ymax = max(ymax, loc_lbl_at[1] + 4.5 * K, A2[1] + 66.0 * math.sin(math.radians(alpha)) + 3.0)
        xmax = max(xmax, loc_lbl_at[0] + 15.0 * K, x_label_right + 4.0 * K)

    tag = f"q05{part}"
    qid = f"ex5_{tag}"
    v = {
        "schema_version": "1.0",
        "id": qid,
        "exercise": "Ex.5",
        "question": f"5({part})",
        "tag": tag,
        "kind": "planes",
        "route": "PLANE_RHOMBUS_VP",
        "title": f"Projections of planes, Q5({part})",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": PROBLEM_TEXT,
        "given": given,
        "given_lines": given_lines,
        "derived": derived,
        "coordinates_mm_xy_relative": coords,
        "result_lines": result_lines,
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": scale,
            "origin_units": origin,
            "extent_mm": {
                "xmin": round(xmin, 2),
                "xmax": round(xmax, 2),
                "ymin": round(ymin, 2),
                "ymax": round(ymax, 2),
            },
        },
        "faculty_sheet": {"status": "MATCH", "note": sheet_note},
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "checks": checks,
    }
    step_texts = {i: t for i, t, _ in steps}

    # Verify canvas bounds & card zones in scene units
    sx_min = origin[0] + xmin * scale
    sx_max = origin[0] + xmax * scale
    sy_min = origin[1] + ymin * scale
    sy_max = origin[1] + ymax * scale
    assert -7.11 < sx_min and sx_max < 3.65, f"{qid} scene X out of safe zone: [{sx_min:.2f}, {sx_max:.2f}]"
    assert -3.95 < sy_min and sy_max < 2.20, f"{qid} scene Y out of safe zone: [{sy_min:.2f}, {sy_max:.2f}]"

    check_step_wraps(step_texts)
    check_no_45_anywhere(v, qid)
    clr = audit_clearances(v)
    assert clr["min_stroke_clearance_mm"] >= 2.05, f"{qid} stroke clearance low: {clr}"
    assert clr["min_dot_clearance_mm"] >= 2.05, f"{qid} dot clearance low: {clr}"
    assert clr["min_label_clearance_mm"] >= 2.05, f"{qid} label clearance low: {clr}"
    assert clr["max_dot_edge_dist_mm"] <= 9.5, f"{qid} dot anchor dist high: {clr}"

    return v, step_texts, clr, (sx_min, sx_max, sy_min, sy_max)


def plot(v, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc

    fig, ax = plt.subplots(figsize=(19, 10.7), dpi=100)
    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                ax.plot(*zip(o["from"], o["to"]), color="#1E293B" if o["class"] == "xy" else "#94A3B8", lw=1.6 if o["class"] == "xy" else 0.9)
            elif k == "locus":
                ax.plot(*zip(o["from"], o["to"]), color="#B91C1C", lw=1.2, ls=(0, (8, 3, 1.5, 3)))
                if o.get("label"):
                    ax.text(*o["label_at"], o["label"], color="#B91C1C", ha="center", va="center", fontsize=10)
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else [])
                ax.plot(*zip(*p), color="#0F172A", lw=2.3)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex"))
                r = o["radius"]
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=o["start_deg"], theta2=o["end_deg"], color="#7C3AED" if k == "angle" else "#D97706", lw=1.1))
            elif k == "dim":
                ax.annotate("", o["to"], o["from"], arrowprops=dict(arrowstyle="<->", lw=0.9, shrinkA=0, shrinkB=0))
                ax.text(*o["label_at"], o["text"], rotation=90 if abs(o["from"][0] - o["to"][0]) < 1e-9 else 0, ha="center", va="center", fontsize=11)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=6.5, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=11, color="#7C3AED" if k == "angle" else "#111827")
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=12)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(v["title"])
    e = v["layout"]["extent_mm"]
    ax.set_xlim(e["xmin"] - 3, e["xmax"] + 3)
    ax.set_ylim(e["ymin"] - 3, e["ymax"] + 3)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def make_spec(v, st, clr, scene_box):
    def names(al):
        return ", ".join(o["name"] for o in al)

    rows = "\n".join(f"| {s['id']} | {st[s['id']]} | {names(s['actions'])} |" for s in v["steps"])
    pts = "\n".join(f"| {k} | {p[0]} | {p[1]} |" for k, p in v["coordinates_mm_xy_relative"].items())
    extra_note = ""
    if v["tag"] == "q05b":
        extra_note = (
            "\n> **Faculty target note (48.6):** Analytically `α = asin(60·sin(30°)/40) = asin(30/40) = 48.5904° ≈ 48.6°`. "
            "This is the **apparent front-view diagonal angle `α`**, NOT the diagonal length (which stays `40 mm`).\n"
        )
    return f"""# Ex.5 Q{v['question']} — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view, top view, and plane inclination to V.P. (`φ`). Height of diagonal AC above XY is not given; it is assumed as 28 mm. Corner A is in V.P. (zero dimension omitted).
{extra_note}
## 2. Construction Method & Verified Coordinates
Stage 2 elevation is constructed as a square strictly by **equal perpendicular diagonals bisecting each other** (`b1'd1' = 40 mm`, `a1'c1' = 40 mm`, `20 mm` each side of the midpoint; side = `28.28 mm`). Stage 2 TV cuts the true diagonal `AC = 60 mm` by compass arc from `a1` onto the projector of `c1'`. Exact plane inclination to VP: `φ = acos(40/60) = 48.19°` (measured on drawing as symbol `φ`).

Layout: `scale = {v['layout']['scale_units_per_mm_max']}`, `origin = {v['layout']['origin_units']}`, scene box `x=[{scene_box[0]:.2f}, {scene_box[1]:.2f}], y=[{scene_box[2]:.2f}, {scene_box[3]:.2f}]` (clear of Given, STEP, and RESULT cards).

Clearances: min stroke `{clr['min_stroke_clearance_mm']} mm`, min dot `{clr['min_dot_clearance_mm']} mm`, min label `{clr['min_label_clearance_mm']} mm`, max dot-edge `{clr['max_dot_edge_dist_mm']} mm`.

| Point | x | y |
|---|---|---|
{pts}

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: {"; ".join(v['result_lines'])}

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at (thin chain dash-dot red).
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg, `measure` {{from, to}}, `keep_open`.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
"""


def main():
    steps_out = {}
    index_out = []
    bad = 0
    for part in ("a", "b"):
        v, st, clr, sbox = build_q05(part)
        out_dir = ROOT / "problems" / "ex5" / v["tag"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "verified.json").write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
        (out_dir / "spec.md").write_bytes(make_spec(v, st, clr, sbox).encode("utf-8"))
        if "--no-png" not in sys.argv:
            plot(v, out_dir / "ref.png")
        steps_out[v["tag"]] = st
        index_out.append({
            "id": v["id"],
            "question": v["question"],
            "tag": v["tag"],
            "route": v["route"],
            "status": v["status"],
            "qc_pass": v["checks"]["pass"],
            "faculty_sheet": v["faculty_sheet"]["status"],
        })
        bad += int(not v["checks"]["pass"])
        print(f"=== {v['id']} ===")
        print("checks:", json.dumps(v["checks"]))
        print("clearances:", json.dumps(clr))
        print("layout:", json.dumps(v["layout"]), "scene_box:", [round(x, 3) for x in sbox])
    print("=== EX5_STEPS_ENTRIES ===")
    print(json.dumps(steps_out, indent=1, ensure_ascii=False))
    print("=== INDEX_ENTRIES ===")
    print(json.dumps(index_out, indent=2, ensure_ascii=False))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
