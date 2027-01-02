#!/usr/bin/env python3
"""Ex.5 Q11 projection-of-planes pack generator (PLANE_CORNER_HP_ANGLE).

First Angle, mm, XY-relative (+y above XY).
ONLY writes:
  - problems/ex5/q11/verified.json
  - problems/ex5/q11/spec.md
  - problems/ex5/q11/ref.png

Does NOT touch any shared file (_index.json, tools/step_text/ex5_steps.json, etc.).
Prints checks, label stats, bounds check, ex5_steps.json "q11" entry, and _index.json entry.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "problems" / "ex5" / "q11"

# Layout parameters (tuned so all geometry + labels stay inside [-7.11, 7.11] x [-4.0, 4.0]
# and clear Given, STEP, and RESULT cards with comfortable margin)
REF_SCALE = 0.056
SCALE = 0.037
ORIGIN = [-6.05, -0.05]
K = REF_SCALE / SCALE  # label-size factor in mm

# Problem parameters
SIDE = 50.0
THETA = 45.0   # plane inclination to HP (given)
PHI = 30.0     # top view inclination of diagonal AC to VP (given)

# Assumed placement distances (not given in problem statement)
STAGE1_D_FRONT = 10.0   # corner d in front of VP (mm)
STAGE2_X = 88.0         # a1 / a1' x coordinate (mm)
STAGE3_X = 205.0        # a2 / a2' x coordinate (mm)
STAGE3_A2_FRONT = 29.0  # corner a2 in front of VP (mm)

Q_TEXT = (
    "A square plate of 50 mm side is resting on the HP on one of its corners in "
    "such a way that its surface makes an angle of 45° to the H.P. Draw the "
    "projections of the square plate when the Top View of the diagonal passing "
    "through the corner in the HP makes an angle of 30° to the V.P."
)

COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "O": "#D97706",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05  # mm at REF_SCALE = 0.056

# Canvas & UI card guard rects in Manim scene units (from style_tokens.json + safety margin)
CANVAS = (-7.11, -4.00, 7.11, 4.00)
CANVAS_SAFE = (-6.98, -3.86, 6.98, 3.86)
CARD_RECTS = {
    "GIVEN": (-7.11, 1.90, -3.20, 4.00),
    "STEP": (3.55, 1.45, 7.11, 4.00),
    "RESULT": (3.50, -4.00, 7.11, -1.95),
}


def R2(p):
    return [round(p[0], 2) + 0.0, round(p[1], 2) + 0.0]


def polar(c, r, deg):
    rad = math.radians(deg)
    return [c[0] + r * math.cos(rad), c[1] + r * math.sin(rad)]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def line(name, a, b, cls="two_h", tool="roller"):
    return {"op": "line", "name": name, "from": R2(a), "to": R2(b), "class": cls, "tool": tool}


def dot(name, at):
    return {"op": "dot", "name": name, "label": name, "at": R2(at), "color": COL[name[0]]}


def arc(name, c, r, mid, half=7.0, measure=None, keep_open=False):
    assert measure is None or abs(dist(*measure) - r) < 1e-6, (
        f"{name}: measured length {dist(*measure):.6f} != radius {r:.6f}"
    )
    extra = (
        {}
        if measure is None
        else {"measure": {"from": R2(measure[0]), "to": R2(measure[1])}, "keep_open": keep_open}
    )
    return {
        **extra,
        "op": "arc",
        "name": name,
        "centre": R2(c),
        "radius": round(r, 2),
        "start_deg": round(mid - half, 2),
        "end_deg": round(mid + half, 2),
        "class": "two_h",
        "tool": "compass",
    }


def protractor(name, v, s, e):
    return {"op": "protractor", "name": name, "vertex": R2(v), "start_deg": round(s, 2), "end_deg": round(e, 2)}


def angle(key, v, s, e, r, text):
    return {
        "op": "angle",
        "name": key,
        "vertex": R2(v),
        "start_deg": round(s, 2),
        "end_deg": round(e, 2),
        "radius": round(r, 2),
        "text": text,
    }


def darken(name, pts, closed=True):
    return {"op": "darken", "name": name, "points": [R2(p) for p in pts], "closed": closed}


# ---------- geometry & label placement helpers ----------
def segments(o):
    k = o["op"]
    if k in ("line", "dim"):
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
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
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


def to_manim(pt_mm):
    return (ORIGIN[0] + pt_mm[0] * SCALE, ORIGIN[1] + pt_mm[1] * SCALE)


def box_mm_to_manim(bx):
    x1, y1 = to_manim((bx[0], bx[1]))
    x2, y2 = to_manim((bx[2], bx[3]))
    return (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))


def rects_overlap(a, b):
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


def inside_canvas_and_clear_of_cards(bx_mm):
    rm = box_mm_to_manim(bx_mm)
    if rm[0] < CANVAS_SAFE[0] or rm[1] < CANVAS_SAFE[1] or rm[2] > CANVAS_SAFE[2] or rm[3] > CANVAS_SAFE[3]:
        return False
    return not any(rects_overlap(rm, cr) for cr in CARD_RECTS.values())


def dot_label_size_mm(text: str):
    w = CH_W * sum(ch.isalnum() for ch in text) + PRIME_W * text.count("'")
    return w * K, LBL_H * K


def angle_label_size_mm(name: str, text: str):
    # Measured text metrics from solve_planes.py (Manim 0.22.1 at REF_SCALE=0.056)
    if len(text) == 1:
        return 2.6 * K, 3.4 * K
    if name == "theta":
        return 8.9 * K, 2.7 * K
    return 9.3 * K, 3.2 * K


def place_labels(steps):
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []  # (name, bx, anchor, is_fixed_xy)

    def ok(bx, c, anchor):
        if any(seg_box(p, q, bx) < 2.1 for p, q in segs):
            return False
        if any(p_box(d, bx) - DOT_R * K < 2.1 for d in dots):
            return False
        if any(box_box(bx, o_bx) < 2.1 for _, o_bx, _, _ in placed):
            return False
        if not inside_canvas_and_clear_of_cards(bx):
            return False
        if anchor is not None:
            for p, q in segs:
                if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q):
                    return False
        return True

    def search(origin, w, h, anchor, label):
        cands = []
        for r_half in range(6, 56):
            r = r_half / 2.0
            for t in range(0, 360, 5):
                c = polar(origin, r, t)
                bx = box(c, w, h)
                ed = p_box(anchor, bx)
                if ed > 9.5:
                    continue
                cands.append((ed, r_half, t, c, bx))
        cands.sort(key=lambda item: (round(item[0], 6), item[1], item[2]))
        for _, _, _, c, bx in cands:
            if ok(bx, c, anchor):
                placed.append((label, bx, anchor, False))
                return R2(c)
        raise SystemExit(f"no clear label position for {label} at {origin} (w={w:.2f}, h={h:.2f})")

    # 1. Fixed-position texts (X, Y)
    for o in acts:
        if o["op"] == "text":
            bx_chk = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx_chk) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            bx = box(o["at"], CH_W * K, LBL_H * K)
            if not inside_canvas_and_clear_of_cards(bx):
                raise SystemExit(f"text {o['name']} hits canvas/card bound: {box_mm_to_manim(bx)}")
            placed.append((o["name"], bx, None, True))

    # 2. Angle labels (strictly inside sector, <= 8.8 mm from own arc)
    for o in acts:
        if o["op"] == "angle":
            w, h = angle_label_size_mm(o["name"], o["text"])
            v, r0 = o["vertex"], o["radius"]
            a_segs = segments(o)
            lo, hi = min(o["start_deg"], o["end_deg"]), max(o["start_deg"], o["end_deg"])
            mid_ang = (o["start_deg"] + o["end_deg"]) / 2.0
            grid = []
            lo_r, hi_r = max(r0 + 1.0, 4.0), r0 + 18.0
            for ix in range(-180, 181):
                for iy in range(-140, 141):
                    c = [v[0] + ix / 4.0, v[1] + iy / 4.0]
                    rr = dist(v, c)
                    if not (lo_r <= rr <= hi_r):
                        continue
                    a_c = ang(v, c)
                    if not (lo + 0.5 < a_c < hi - 0.5):
                        continue
                    bx = box(c, w, h)
                    arc_dist = min(seg_box(p, q, bx) for p, q in a_segs)
                    if arc_dist <= 8.8:
                        score = abs(rr - r0 - 4.5) + abs(a_c - mid_ang) / 12.0
                        grid.append((score, c, bx))
            for _, c, bx in sorted(grid, key=lambda x: x[0]):
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append((o["name"], bx, None, False))
                    break
            assert "label_at" in o, f"no clear angle label position for {o['name']} at {v} (r={r0})"

    # 3. Dot labels: most crowded dots first
    crowd = lambda o: -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 8)
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
        t = o["label"]
        w, h = dot_label_size_mm(t)
        o["label_at"] = search(o["at"], w, h, o["at"], t)

    # Audit stats
    min_stroke_gap = 1e9
    min_dot_gap = 1e9
    min_lbl_gap = 1e9
    max_anchor_dist = 0.0
    max_angle_arc_dist = 0.0
    xy_min_gap = 1e9
    for nm, bx, anch, is_xy in placed:
        sg = min(seg_box(p, q, bx) for p, q in segs)
        dg = min(p_box(d, bx) - DOT_R * K for d in dots)
        if is_xy:
            xy_min_gap = min(xy_min_gap, sg)
        else:
            min_stroke_gap = min(min_stroke_gap, sg)
        min_dot_gap = min(min_dot_gap, dg)
        if anch is not None:
            max_anchor_dist = max(max_anchor_dist, p_box(anch, bx))
    for i in range(len(placed)):
        for j in range(i + 1, len(placed)):
            min_lbl_gap = min(min_lbl_gap, box_box(placed[i][1], placed[j][1]))
    for o in acts:
        if o["op"] == "angle":
            w, h = angle_label_size_mm(o["name"], o["text"])
            bx = box(o["label_at"], w, h)
            ad = min(seg_box(p, q, bx) for p, q in segments(o))
            max_angle_arc_dist = max(max_angle_arc_dist, ad)

    return {
        "min_stroke_gap_mm": round(min_stroke_gap, 3),
        "xy_min_gap_mm": round(xy_min_gap, 3),
        "min_dot_gap_mm": round(min_dot_gap, 3),
        "min_label_gap_mm": round(min_lbl_gap, 3),
        "max_anchor_dist_mm": round(max_anchor_dist, 3),
        "max_angle_arc_dist_mm": round(max_angle_arc_dist, 3),
    }


def check_bounds_and_cards(steps):
    acts = [o for _, _, al in steps for o in al]
    oob, hits = [], []
    for o in acts:
        pts = []
        k = o["op"]
        if k in ("line", "dim"):
            pts = [o["from"], o["to"]]
            if "label_at" in o:
                pts.append(o["label_at"])
        elif k == "darken":
            pts = o["points"]
        elif k in ("arc", "angle"):
            c = o.get("centre", o.get("vertex"))
            pts = [polar(c, o["radius"], o["start_deg"] + (o["end_deg"] - o["start_deg"]) * i / 8) for i in range(9)]
            if "label_at" in o:
                pts.append(o["label_at"])
        elif k == "dot":
            pts = [o["at"], o["label_at"]]
        elif k == "text":
            pts = [o["at"]]
        for p in pts:
            mp = to_manim(p)
            if not (CANVAS[0] + 0.08 <= mp[0] <= CANVAS[2] - 0.08 and CANVAS[1] + 0.08 <= mp[1] <= CANVAS[3] - 0.08):
                oob.append((o["name"], R2(mp)))
            for cname, cr in CARD_RECTS.items():
                if cr[0] <= mp[0] <= cr[2] and cr[1] <= mp[1] <= cr[3]:
                    hits.append((o["name"], cname, R2(mp)))
    return oob, hits


def build():
    side = SIDE
    diag = side * math.sqrt(2.0)       # 70.710678 mm
    half_diag = diag / 2.0             # 35.355339 mm
    ct = math.cos(math.radians(THETA))
    st = math.sin(math.radians(THETA))

    # Stage 1: true square flat on HP, diagonal AC horizontal (BD vertical)
    yc = STAGE1_D_FRONT + half_diag    # 45.355339 mm
    x1 = 0.0
    a = [x1, -yc]
    b = [x1 + half_diag, -yc - half_diag]
    c = [x1 + diag, -yc]
    d = [x1 + half_diag, -yc + half_diag]
    T1 = {"a": a, "b": b, "c": c, "d": d}
    F1 = {k: [T1[k][0], 0.0] for k in T1}

    # Stage 2: tilt FV line at theta = 45° to XY; project down to get rhombus TV
    x2 = STAGE2_X
    F2 = {k: [x2 + (T1[k][0] - x1) * ct, (T1[k][0] - x1) * st] for k in T1}
    T2 = {k: [F2[k][0], T1[k][1]] for k in T1}
    a1, b1, c1, d1 = T2["a"], T2["b"], T2["c"], T2["d"]
    tv_diag = dist(a1, c1)             # 50.000000 mm
    s2_side = dist(a1, b1)             # 43.301270 mm

    # Stage 3: redraw Stage 2 TV with diagonal a2c2 at phi = 30° below XY (matching q5_reference.pdf p. 11)
    rot = math.radians(-PHI)
    ux, uy = math.cos(rot), math.sin(rot)  # along a2 -> c2
    nx, ny = -uy, ux                       # along m2 -> d2 (+60°)
    a2 = [STAGE3_X, -STAGE3_A2_FRONT]
    m2 = [a2[0] + (tv_diag / 2.0) * ux, a2[1] + (tv_diag / 2.0) * uy]
    c2 = [a2[0] + tv_diag * ux, a2[1] + tv_diag * uy]
    b2 = [m2[0] - half_diag * nx, m2[1] - half_diag * ny]
    d2 = [m2[0] + half_diag * nx, m2[1] + half_diag * ny]
    T3 = {"a": a2, "b": b2, "c": c2, "d": d2}
    F3 = {k: [T3[k][0], F2[k][1]] for k in T3}
    O = [a2[0] - a2[1] * ux / uy, 0.0]

    # Reference line XY
    xy_l = -9.0
    xy_r = c2[0] + 7.5
    x_pos = [round(xy_l - 4.0 * K, 2), 0.0]
    y_pos = [round(xy_r + 4.0 * K, 2), 0.0]

    steps = []
    # 1. B1
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", [xy_l, 0.0], [xy_r, 0.0], "xy"),
            {"op": "text", "name": "X", "text": "X", "at": x_pos},
            {"op": "text", "name": "Y", "text": "Y", "at": y_pos},
        ],
    ))
    # 2. P1 (No ±45° dim op: qc.py check_aligned_dim_labels enforces 0°/90° only; side=50 mm stated here & Given)
    steps.append((
        "P1",
        "Flat on HP: from a draw rays at ±45°. Mark d, b 50 mm from a.",
        [
            line("s1_ac_ref", a, [c[0] + 3.0, c[1]]),
            dot("a", a),
            protractor("p_s1_d", a, 0.0, 45.0),
            line("s1_ad", a, d),
            dot("d", d),
            protractor("p_s1_b", a, 0.0, -45.0),
            line("s1_ab", a, b),
            dot("b", b),
        ],
    ))
    # 3. P2
    steps.append((
        "P2",
        "Cut 50 mm arcs from b, d to get c. Join diagonals; darken square.",
        [
            arc("s1_arc_b", b, side, ang(b, c), half=7.0, measure=(a, d), keep_open=True),
            arc("s1_arc_d", d, side, ang(d, c), half=7.0, measure=(a, d), keep_open=False),
            dot("c", c),
            line("s1_bc", b, c),
            line("s1_dc", d, c),
            line("s1_bd", b, d),
            darken("s1_tv", [a, b, c, d]),
        ],
    ))
    # 4. P3
    steps.append((
        "P3",
        "Project up to XY to mark a', b'd', c'. Darken the front view.",
        [
            line("p1_a", a, [a[0], 5.0]),
            line("p1_bd", b, [d[0], 5.0]),
            line("p1_c", c, [c[0], 5.0]),
            dot("a'", F1["a"]),
            dot("b'd'", F1["b"]),
            dot("c'", F1["c"]),
            darken("s1_fv", [F1["a"], F1["c"]], closed=False),
        ],
    ))
    # 5. P4
    steps.append((
        "P4",
        "Stage 2: mark a1' on XY, draw a 45° line. Cut a'b', a'c'. Darken.",
        [
            dot("a1'", F2["a"]),
            protractor("p_theta", F2["a"], 0.0, THETA),
            line("s2_tilt", F2["a"], polar(F2["a"], diag + 5.0, THETA)),
            arc("s2_arc_b", F2["a"], half_diag, THETA, half=7.0, measure=(F1["a"], F1["b"])),
            arc("s2_arc_c", F2["a"], diag, THETA, half=7.0, measure=(F1["a"], F1["c"])),
            dot("b1'd1'", F2["b"]),
            dot("c1'", F2["c"]),
            darken("s2_fv", [F2["a"], F2["c"]], closed=False),
            angle("theta", F2["a"], 0.0, THETA, 6.0, "θ=45°"),
        ],
    ))
    # 6. P5
    steps.append((
        "P5",
        "Drop projectors from stage 2, horizontals from stage 1. Mark a1-d1.",
        [
            line("p2_a", F2["a"], [a1[0], a1[1] - 4.0]),
            line("p2_bd", F2["b"], [b1[0], b1[1] - 4.0]),
            line("p2_c", F2["c"], [c1[0], c1[1] - 4.0]),
            line("h12_d", d, [d1[0] + 3.0, d[1]]),
            line("h12_ac", c, [c1[0] + 3.0, c[1]]),
            line("h12_b", b, [b1[0] + 3.0, b[1]]),
            dot("a1", a1),
            dot("b1", b1),
            dot("c1", c1),
            dot("d1", d1),
        ],
    ))
    # 7. P6
    steps.append((
        "P6",
        "Join diagonals and edges. Darken rhombus a1b1c1d1.",
        [
            line("s2_bd", b1, d1),
            darken("s2_tv", [a1, b1, c1, d1]),
        ],
    ))
    # 8. P7
    steps.append((
        "P7",
        "Stage 3: from O on XY, draw a 30° line. Mark a2, c2 = a1c1.",
        [
            dot("O", O),
            protractor("p_phi", O, 0.0, -PHI),
            line("s3_ref", O, polar(O, dist(O, c2) + 5.5, -PHI)),
            dot("a2", a2),
            arc("s3_arc_c", a2, tv_diag, -PHI, half=7.0, measure=(a1, c1)),
            dot("c2", c2),
            angle("beta", O, -PHI, 0.0, 24.0, "β=30°"),
        ],
    ))
    # 9. P8
    steps.append((
        "P8",
        "From a2, c2 cut arcs equal to a1b1 for b2, d2. Darken rhombus.",
        [
            arc("s3_arc_b_a", a2, s2_side, ang(a2, b2), half=7.0, measure=(a1, b1), keep_open=True),
            arc("s3_arc_b_c", c2, s2_side, ang(c2, b2), half=7.0, measure=(a1, b1), keep_open=True),
            dot("b2", b2),
            arc("s3_arc_d_a", a2, s2_side, ang(a2, d2), half=7.0, measure=(a1, b1), keep_open=True),
            arc("s3_arc_d_c", c2, s2_side, ang(c2, d2), half=7.0, measure=(a1, b1), keep_open=False),
            dot("d2", d2),
            line("s3_bd", b2, d2),
            darken("s3_tv", [a2, b2, c2, d2]),
        ],
    ))
    # 10. P9
    steps.append((
        "P9",
        "Project up from stage 3, across from stage 2 for a2' to d2'.",
        [
            line("p3_a", a2, [a2[0], 4.5]),
            line("p3_b", b2, [b2[0], F3["b"][1] + 4.0]),
            line("p3_c", c2, [c2[0], F3["c"][1] + 4.0]),
            line("p3_d", d2, [d2[0], F3["d"][1] + 4.0]),
            line("h23_bd", F2["b"], [F3["d"][0] + 4.0, F2["b"][1]]),
            line("h23_c", F2["c"], [F3["c"][0] + 4.0, F2["c"][1]]),
            dot("a2'", F3["a"]),
            dot("b2'", F3["b"]),
            dot("c2'", F3["c"]),
            dot("d2'", F3["d"]),
        ],
    ))
    # 11. B7
    steps.append((
        "B7",
        "Join and darken a2'b2'c2'd2'. Corner a2' lies on XY (HP).",
        [
            darken("s3_fv", [F3["a"], F3["b"], F3["c"], F3["d"]]),
        ],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    lbl_stats = place_labels(steps)
    oob, card_hits = check_bounds_and_cards(steps)

    # Independent 3D verification
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in T3}

    def vec(p, q):
        return [P[q][i] - P[p][i] for i in range(3)]

    def dot3(u, v):
        return sum(u[i] * v[i] for i in range(3))

    s3_edges = [math.dist(P[p], P[q]) for p, q in ("ab", "bc", "cd", "da")]
    u = vec("a", "b")
    v = vec("a", "d")
    nvec = [
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    ]
    nrm = math.hypot(*nvec)
    coplanar = all(
        abs(sum((P[k][i] - P["a"][i]) * nvec[i] for i in range(3)) / nrm) < 1e-6
        for k in "abcd"
    )
    plane_to_hp = math.degrees(math.acos(abs(nvec[2]) / nrm))
    ac_tv_angle = abs(ang(T3["a"], T3["c"]))
    bd_angle_to_vp = math.degrees(math.atan2(abs(P["d"][1] - P["b"][1]), abs(P["d"][0] - P["b"][0])))

    # Compass opening verification after rounding (matches ex5_plane_scene.py <= 0.05 mm assert)
    compass_ok = True
    for _, _, al in steps:
        for o in al:
            if o["op"] == "arc" and "measure" in o:
                m = o["measure"]
                if abs(dist(m["from"], m["to"]) - o["radius"]) > 0.02:
                    compass_ok = False

    # Extent including all strokes and labels
    all_pts = []
    for _, _, al in steps:
        for o in al:
            for p, q in segments(o):
                all_pts.extend([p, q])
            if o["op"] == "dot":
                all_pts.extend([o["at"], o["label_at"]])
            elif o["op"] == "text":
                all_pts.append(o["at"])
    xmin = min(p[0] for p in all_pts)
    xmax = max(p[0] for p in all_pts)
    ymin = min(p[1] for p in all_pts)
    ymax = max(p[1] for p in all_pts)

    checks = {
        "sides_50": all(abs(e - side) < 1e-6 for e in s3_edges),
        "diagonals_true": (
            abs(math.dist(P["a"], P["c"]) - diag) < 1e-6
            and abs(math.dist(P["b"], P["d"]) - diag) < 1e-6
        ),
        "square_right_angles": abs(dot3(u, v)) < 1e-6,
        "plane_coplanar": coplanar,
        "a_on_hp": abs(P["a"][2]) < 1e-9,
        "plane_45_to_hp": abs(plane_to_hp - THETA) < 1e-6,
        "ac_tv_30_to_vp": abs(ac_tv_angle - PHI) < 1e-6,
        "bd_horizontal": abs(P["b"][2] - P["d"][2]) < 1e-9,
        "stage2_tv_diag_50": abs(tv_diag - 50.0) < 1e-6 and abs(dist(T3["a"], T3["c"]) - 50.0) < 1e-6,
        "stage2_tv_other_diag_true": abs(dist(T2["b"], T2["d"]) - diag) < 1e-6,
        "tv_rhombus_sides": all(abs(dist(T3[p], T3[q]) - s2_side) < 1e-6 for p, q in ("ab", "bc", "cd", "da")),
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
        "compass_openings_exact": compass_ok,
        "labels_clear_2_1mm": (
            lbl_stats["min_stroke_gap_mm"] >= 2.1
            and lbl_stats["xy_min_gap_mm"] >= 2.05
            and lbl_stats["min_dot_gap_mm"] >= 2.1
            and lbl_stats["min_label_gap_mm"] >= 2.1
            and lbl_stats["max_anchor_dist_mm"] <= 9.5
            and lbl_stats["max_angle_arc_dist_mm"] <= 9.0
        ),
        "inside_canvas": len(oob) == 0,
        "clear_of_cards": len(card_hits) == 0,
        "step_count_ok": len(steps) <= 12,
        "step_lines_ok": all(len(t) <= 95 for _, t, _ in steps),
    }
    checks["pass"] = all(checks.values())

    radii = {
        "c2": {"a2": round(tv_diag, 2)},
        "b2": {"a2": round(s2_side, 2), "c2": round(s2_side, 2)},
        "d2": {"a2": round(s2_side, 2), "c2": round(s2_side, 2)},
    }
    verified = {
        "schema_version": "1.0",
        "id": "ex5_q11",
        "exercise": "Ex.5",
        "question": 11,
        "tag": "q11",
        "kind": "planes",
        "route": "PLANE_CORNER_HP_ANGLE",
        "title": "Projections of planes, Q11",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": Q_TEXT,
        "given": {"side": 50, "theta": 45, "beta": 30},
        "given_lines": [
            "Square plate, side = 50 mm",
            "Corner A on HP",
            "Surface at 45° to HP",
            "TV diag. AC at 30° to VP",
        ],
        "derived": {
            "true_diagonal_mm": round(diag, 2),
            "stage2_tv_diagonal_mm": round(tv_diag, 2),
            "stage2_rhombus_side_mm": round(s2_side, 2),
            "theta": 45,
            "beta": 30,
            "bd_height_mm": round(F2["b"][1], 2),
            "c_height_mm": round(F2["c"][1], 2),
            "bd_angle_to_vp_deg": round(bd_angle_to_vp, 2),
        },
        "assumed": {
            "stage1_d_front_of_vp_mm": STAGE1_D_FRONT,
            "stage1_center_front_of_vp_mm": round(yc, 2),
            "stage2_a1_x_mm": STAGE2_X,
            "stage3_a2_x_mm": STAGE3_X,
            "stage3_a2_front_of_vp_mm": STAGE3_A2_FRONT,
            "stage3_d2_front_of_vp_mm": round(-d2[1], 2),
        },
        "stage3_arc_radii": radii,
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'd2'",
            "TV: a2b2c2d2",
            "Plane at θ = 45° to HP",
            "TV diag. a2c2 at β = 30°",
        ],
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": round(xmin - 2.0, 2),
                "xmax": round(xmax + 2.0, 2),
                "ymin": round(ymin - 2.0, 2),
                "ymax": round(ymax + 2.0, 2),
            },
        },
        "faculty_sheet": {
            "status": "MATCH",
            "note": (
                "Matches q5_reference.pdf p. 11: Stage 1 square with AC horizontal and BD vertical; "
                "Stage 2 FV tilted at θ=45° to XY, rhombus TV with a1c1=50 mm and b1d1=70.71 mm; "
                "Stage 3 TV diagonal a2c2 (top view length, NOT true length) inclined at β=30° below XY, "
                "final parallelogram FV a2'b2'c2'd2' with a2' on XY."
            ),
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "label_stats": lbl_stats,
        "checks": checks,
    }
    step_texts = {i: t for i, t, _ in steps}
    return verified, step_texts, oob, card_hits


def plot(v, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Rectangle

    fig, ax = plt.subplots(figsize=(16, 9), dpi=120)
    for cname, cr in CARD_RECTS.items():
        x0 = (cr[0] - ORIGIN[0]) / SCALE
        y0 = (cr[1] - ORIGIN[1]) / SCALE
        w = (cr[2] - cr[0]) / SCALE
        h = (cr[3] - cr[1]) / SCALE
        ax.add_patch(
            Rectangle(
                (x0, y0), w, h,
                facecolor="#F5F3FF" if cname == "STEP" else "#F8FAFC",
                edgecolor="#7C3AED" if cname == "STEP" else "#0284C7",
                lw=1.0, ls="--", alpha=0.6,
            )
        )
        ax.text(x0 + w / 2, y0 + h / 2, cname, ha="center", va="center", fontsize=11, color="#64748B", alpha=0.8)

    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                ax.plot(
                    *zip(o["from"], o["to"]),
                    color="#1E293B" if o["class"] == "xy" else "#94A3B8",
                    lw=1.6 if o["class"] == "xy" else 0.85,
                )
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else [])
                ax.plot(*zip(*p), color="#0F172A", lw=2.2)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex"))
                r = o["radius"]
                ax.add_patch(
                    Arc(
                        c, 2 * r, 2 * r,
                        theta1=o["start_deg"], theta2=o["end_deg"],
                        color="#7C3AED" if k == "angle" else "#D97706", lw=1.2,
                    )
                )
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=6, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(
                    *o["label_at"], o.get("label", o.get("text")),
                    ha="center", va="center", fontsize=10,
                    color="#7C3AED" if k == "angle" else "#111827",
                )
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=11, fontweight="bold")

    cx0 = (CANVAS[0] - ORIGIN[0]) / SCALE
    cy0 = (CANVAS[1] - ORIGIN[1]) / SCALE
    cw = (CANVAS[2] - CANVAS[0]) / SCALE
    ch = (CANVAS[3] - CANVAS[1]) / SCALE
    ax.add_patch(Rectangle((cx0, cy0), cw, ch, fill=False, edgecolor="#CBD5E1", lw=1.0))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{v['title']}  (scale={SCALE}, origin={ORIGIN})")
    ax.set_xlim(cx0 - 4, cx0 + cw + 4)
    ax.set_ylim(cy0 - 4, cy0 + ch + 4)
    fig.savefig(path, bbox_inches="tight", dpi=120)
    plt.close(fig)


def spec_md(v, st):
    def names(al):
        return ", ".join(o["name"] for o in al)

    rows = "\n".join(f"| {s['id']} | {st[s['id']]} | {names(s['actions'])} |" for s in v["steps"])
    pts = "\n".join(f"| {k} | {p[0]} | {p[1]} |" for k, p in v["coordinates_mm_xy_relative"].items())
    rad = "; ".join(
        f"{k}: " + ", ".join(f"R{r} from {c}" for c, r in d.items())
        for k, d in v["stage3_arc_radii"].items()
    )
    return f"""# Ex.5 Q11 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view and top view when the **top view** of diagonal AC passing through corner A in HP makes `30°` with VP (NOT true length — matches `q5_reference.pdf` p. 11).

Dimensioning note: No `dim` op is emitted for side `50 mm` because all four Stage 1 square sides are at ±45°, while `orthoflow_engine/qc.py::check_aligned_dim_labels` enforces strictly horizontal (`0°`) or vertical (`90°`) dim labels. Stage 2 diagonal `a1c1 = 50 mm` and `c2'` height `= 50 mm` are derived consequences of `50√2 · cos(45°) = 50`, so they are not dimensioned as givens. Angles `θ=45°` and `β=30°` are dimensioned via `angle` ops; side `50 mm` appears in the `Given` card and `P1` step text.

Assumed distances (not given in problem statement):
- Stage 1 corner `d` in front of VP: `{v['assumed']['stage1_d_front_of_vp_mm']}` mm (center at `{v['assumed']['stage1_center_front_of_vp_mm']}` mm)
- Stage 2 `a1` x-offset: `{v['assumed']['stage2_a1_x_mm']}` mm
- Stage 3 `a2` x-offset: `{v['assumed']['stage3_a2_x_mm']}` mm, `{v['assumed']['stage3_a2_front_of_vp_mm']}` mm in front of VP (corner `d2` at `{v['assumed']['stage3_d2_front_of_vp_mm']}` mm in front of VP)

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
{pts}

Derived geometry: true diagonal `ac = bd = {v['derived']['true_diagonal_mm']}` mm; Stage 2 TV diagonal `a1c1 = {v['derived']['stage2_tv_diagonal_mm']}` mm; Stage 2 rhombus side `= {v['derived']['stage2_rhombus_side_mm']}` mm; `bd` height `= {v['derived']['bd_height_mm']}` mm; `c` height `= {v['derived']['c_height_mm']}` mm.
Stage 3 compass radii: {rad}.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: {"; ".join(v['result_lines'])}

### Layout & QC
- `scale_units_per_mm_max`: `{SCALE}` | `origin_units`: `{ORIGIN}` | `K = 0.056 / {SCALE} = {K:.4f}`
- Label stats (mm): `{json.dumps(v['label_stats'])}`
- Checks: `{json.dumps(v['checks'])}`

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {{from, to}}: open the compass on those two points, carry it to `centre` without changing the opening, then cut. `keep_open: true`: reuse the same opening for the next arc.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
"""


def main():
    v, st, oob, card_hits = build()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "verified.json").write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    (OUT_DIR / "spec.md").write_bytes(spec_md(v, st).encode("utf-8"))
    if "--no-png" not in sys.argv:
        plot(v, OUT_DIR / "ref.png")

    print("label_stats:", json.dumps(v["label_stats"], indent=2))
    print("oob:", oob)
    print("card_hits:", card_hits)
    print("checks:", json.dumps(v["checks"], indent=2))
    print("ex5_steps.json entry q11:")
    print(json.dumps({"q11": st}, indent=2, ensure_ascii=False))
    print("_index.json entry:")
    idx_entry = {
        "id": v["id"],
        "question": v["question"],
        "route": v["route"],
        "status": v["status"],
        "qc_pass": v["checks"]["pass"],
        "faculty_sheet": v["faculty_sheet"]["status"],
    }
    print(json.dumps(idx_entry, indent=2, ensure_ascii=False))
    return 0 if v["checks"]["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
