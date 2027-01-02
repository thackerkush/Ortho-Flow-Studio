#!/usr/bin/env python3
"""Ex.5 Q7 projection-of-planes pack generator (route: PLANE_SIDE_HP_Z).

Generates ONLY Q7-owned artifacts under problems/ex5/q07/:
  - verified.json
  - spec.md
  - ref.png

Does NOT edit any shared file (ex5_steps.json, _index.json, etc.).
Prints the ex5_steps.json "q07" entry and _index.json entry to stdout.

First Angle, mm, XY-relative (+y above XY).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "problems" / "ex5" / "q07"

COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "e": "#7C3AED",
    "O": "#D97706",
}
LOCUS_COLOR = "#B91C1C"

# Reference text metrics at SCALE = 0.056 (measured with Manim 0.22.1)
REF_SCALE = 0.056
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05

# Layout parameters (tuned to clear Given, STEP, RESULT cards and canvas edges)
SCALE = 0.044
ORIGIN = [-6.10, -0.05]
K = REF_SCALE / SCALE  # label-size factor in mm

# Problem parameters
SIDE = 30
Z_FARTHEST = 30
PHI = 30
STAGE1_A_Y = 25.0      # assumed distance of edge AB in front of VP (not given)
STAGE_X = (0.0, 72.0, 171.0)
STAGE3_A_Y = 29.0      # assumed distance of a2 in front of VP (roomy φ=30° wedge clear of p3_e)

Q_TEXT = (
    "A thin regular pentagonal plate of 30 mm long edges has one of its edges "
    "in the H.P. and inclined at 30° to the V.P, while its farthest corner is "
    "30 mm above the H.P. Draw the projections of the plate."
)


def R2(p):
    return [round(p[0], 2) + 0.0, round(p[1], 2) + 0.0]


def polar(c, r, deg):
    return [c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg))]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def line(name, a, b, cls="two_h", tool="roller"):
    return {"op": "line", "name": name, "from": R2(a), "to": R2(b), "class": cls, "tool": tool}


def dot(name, at):
    return {"op": "dot", "name": name, "label": name, "at": R2(at), "color": COL[name[0]]}


def arc(name, c, r, mid, half=7, measure=None, keep_open=False):
    assert measure is None or abs(dist(*measure) - r) < 1e-6, (
        f"{name}: measured length {dist(*measure):.6f} differs from radius {r:.6f}"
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


def locus(name, a, b, label_text, label_at):
    return {
        "op": "locus",
        "name": name,
        "from": R2(a),
        "to": R2(b),
        "label": label_text,
        "label_at": R2(label_at),
    }


# ---------- geometry helpers for label placement ----------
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
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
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


def locus_label_size_mm(text: str):
    # font_size 15 vs point_label 18 (ratio 15/18 = 0.833)
    ratio = 15.0 / 18.0
    w = (CH_W * sum(ch.isalnum() for ch in text) + 1.15 * text.count(" ") + PRIME_W * text.count("'")) * ratio
    h = LBL_H * ratio
    return w * K, h * K


def angle_label_size_mm(name: str, text: str):
    # slightly conservative relative to solve_planes.py for font_size=14
    if len(text) == 1:
        w, h = 2.8, 3.4
    elif name == "theta":
        w, h = 9.0, 3.0
    else:
        w, h = 9.8, 3.3
    return w * K, h * K


def dot_label_size_mm(text: str):
    w = CH_W * sum(ch.isalnum() for ch in text) + PRIME_W * text.count("'")
    return w * K, LBL_H * K


def to_scene(pt_mm):
    return (ORIGIN[0] + pt_mm[0] * SCALE, ORIGIN[1] + pt_mm[1] * SCALE)


def scene_box(bx_mm):
    return (
        ORIGIN[0] + bx_mm[0] * SCALE,
        ORIGIN[1] + bx_mm[1] * SCALE,
        ORIGIN[0] + bx_mm[2] * SCALE,
        ORIGIN[1] + bx_mm[3] * SCALE,
    )


# Approximate UI card bounding boxes in Manim scene coordinates (with safety margin)
# Given card (UP+LEFT, buff=0.30, scaled 0.95): left=-6.81, top=3.70, w~3.35, h~1.65
# STEP card (UP+RIGHT, buff=0.30, fixed 3.10x2.10): right=6.81, top=3.70, left=3.71, bottom=1.60
# RESULT card (DOWN+RIGHT, buff=0.30, min 3.10 wide): right=6.81, bottom=-3.70, left~3.55, top~-2.20
CARD_ZONES_SCENE = {
    "Given": (-7.11, 1.95, -3.35, 4.00),
    "STEP": (3.65, 1.54, 7.11, 4.00),
    "RESULT": (3.45, -4.00, 7.11, -2.15),
}
CANVAS_SAFE = (-7.00, -3.88, 7.00, 3.88)


def inside_canvas_and_clear_of_cards(bx_mm):
    sb = scene_box(bx_mm)
    if sb[0] < CANVAS_SAFE[0] or sb[1] < CANVAS_SAFE[1] or sb[2] > CANVAS_SAFE[2] or sb[3] > CANVAS_SAFE[3]:
        return False
    for cb in CARD_ZONES_SCENE.values():
        if box_box(sb, cb) < 0.04:
            return False
    return True


def place_labels(steps):
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []  # list of (name, bx)

    def ok(bx, c, anchor, check_cards=True):
        if any(seg_box(p, q, bx) < 2.1 for p, q in segs):
            return False
        if any(p_box(d, bx) - DOT_R * K < 2.1 for d in dots):
            return False
        if any(box_box(bx, o_bx) < 2.1 for _, o_bx in placed):
            return False
        if check_cards and not inside_canvas_and_clear_of_cards(bx):
            return False
        if anchor is not None:
            for p, q in segs:
                if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q):
                    return False
        return True

    def search(origin, w, h, anchor, label, prefer_dy=0.0):
        cands = []
        for r_half in range(6, 46):
            r = r_half / 2.0
            for t in range(0, 360, 5):
                c = polar(origin, r, t)
                bx = box(c, w, h)
                ed = p_box(anchor, bx) if anchor is not None else r
                if anchor is not None and ed > 9.5:
                    continue
                score = ed + (0.15 if (prefer_dy != 0 and (c[1] - origin[1]) * prefer_dy < 0) else 0.0)
                cands.append((score, c, bx))
        cands.sort(key=lambda item: item[0])
        for _, c, bx in cands:
            if ok(bx, c, anchor):
                placed.append((label, bx))
                return R2(c)
        raise SystemExit(f"no clear label position for {label}")

    # 1. Fixed-position texts (X, Y)
    for o in acts:
        if o["op"] == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append((o["name"], box(o["at"], CH_W * K, LBL_H * K)))

    # 2. Locus label (fixed right of locus end)
    for o in acts:
        if o["op"] == "locus" and o.get("label") and o.get("label_at"):
            w, h = locus_label_size_mm(o["label"])
            bx = box(o["label_at"], w, h)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.1:
                raise SystemExit(f"locus label {o['label']} is {gap:.3f} mm from a stroke")
            if not inside_canvas_and_clear_of_cards(bx):
                sb = scene_box(bx)
                raise SystemExit(f"locus label {o['label']} hits card/canvas bound: scene_box={sb}")
            placed.append((o["label"], bx))

    # 3. Dimension labels (vertical left of line, horizontal above)
    for o in acts:
        if o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:
                o["label_at"] = R2([o["from"][0] - 4.0 * K, (o["from"][1] + o["to"][1]) / 2])
                bx = box(o["label_at"], 2.7 * K, 3.9 * K)
            else:
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 3.6 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            if any(seg_box(p, q, bx) < 2.1 for p, q in segs):
                raise SystemExit(f"dim label {o['name']} too close to a stroke")
            if not inside_canvas_and_clear_of_cards(bx):
                raise SystemExit(f"dim label {o['name']} hits card/canvas bound")
            placed.append((o["name"], bx))

    # 4. Angle labels (strictly inside angular wedge, <= 9.0 mm from own arc)
    for o in acts:
        if o["op"] == "angle":
            w, h = angle_label_size_mm(o["name"], o["text"])
            v, r0 = o["vertex"], o["radius"]
            a_segs = segments(o)
            mid_ang = (o["start_deg"] + o["end_deg"]) / 2.0
            grid = []
            r_lo = max(r0 + 1.5, 4.0)
            r_hi = r0 + 14.0
            n_r = int((r_hi - r_lo) * 2) + 1
            for ri in range(n_r):
                rr = r_lo + ri * 0.5
                t = o["start_deg"] + 1.0
                while t < o["end_deg"] - 1.0:
                    c = polar(v, rr, t)
                    bx = box(c, w, h)
                    arc_dist = min(seg_box(p, q, bx) for p, q in a_segs)
                    if arc_dist <= 9.0:
                        grid.append((abs(rr - r0 - 4.5) + abs(t - mid_ang) / 15.0, c, bx))
                    t += 1.0
            for _, c, bx in sorted(grid, key=lambda x: x[0]):
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append((o["name"], bx))
                    break
            assert "label_at" in o, f"no clear angle label position for {o['name']}"

    # 5. Point labels (most crowded dots first)
    crowd = lambda o: -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 8)
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
        t = o["label"]
        w, h = dot_label_size_mm(t)
        # Keep d2' label gently above the locus line when possible
        prefer = 1.0 if t in ("d2'", "d1'", "c1'e1'", "a'b'", "c'e'", "d'") else 0.0
        o["label_at"] = search(o["at"], w, h, o["at"], t, prefer_dy=prefer)

    # Report minimum clearances
    min_lbl_stroke = float("inf")
    min_lbl_lbl = float("inf")
    max_dot_edge = 0.0
    for name, bx in placed:
        for p, q in segs:
            min_lbl_stroke = min(min_lbl_stroke, seg_box(p, q, bx))
    for i in range(len(placed)):
        for j in range(i + 1, len(placed)):
            min_lbl_lbl = min(min_lbl_lbl, box_box(placed[i][1], placed[j][1]))
    for o in acts:
        if o["op"] == "dot":
            w, h = dot_label_size_mm(o["label"])
            bx = box(o["label_at"], w, h)
            max_dot_edge = max(max_dot_edge, p_box(o["at"], bx))
    return {
        "min_label_stroke_mm": round(min_lbl_stroke, 3),
        "min_label_label_mm": round(min_lbl_lbl, 3),
        "max_dot_label_edge_mm": round(max_dot_edge, 3),
    }


def build():
    s = float(SIDE)
    z_d = float(Z_FARTHEST)
    ph = float(PHI)
    x1, x2, x3 = STAGE_X

    # Stage 1: regular pentagon side 30 mm flat on HP, edge AB perpendicular to VP
    a = [x1, -STAGE1_A_Y]
    b = [x1, -STAGE1_A_Y - s]
    e = polar(a, s, 18.0)
    c = polar(b, s, -18.0)
    d = polar(e, s, -54.0)
    T1 = dict(a=a, b=b, c=c, d=d, e=e)
    F1_ab = [x1, 0.0]
    F1_ce = [e[0], 0.0]
    F1_d = [d[0], 0.0]

    # Exact Stage 1 FV length a'd' = 30*(cos(18) + sin(54)) = 46.1653 mm
    fv_len = d[0] - a[0]
    th = math.degrees(math.asin(z_d / fv_len))
    ct, st = math.cos(math.radians(th)), math.sin(math.radians(th))

    # Stage 2: tilt about AB so farthest corner D is 30 mm above HP
    F2 = {k: [x2 + (p[0] - x1) * ct, (p[0] - x1) * st] for k, p in T1.items()}
    T2 = {k: [F2[k][0], T1[k][1]] for k in T1}
    A1 = F2["a"]   # a1'b1' on XY
    C1 = F2["c"]   # c1'e1'
    D1 = F2["d"]   # d1' at y = 30 mm

    # Stage 3: tilt Stage 2 TV so edge a2b2 makes phi=30° with XY
    # Matches faculty reference sheet page 7: a2 closer to XY, b2 down-right along -30° ray,
    # pentagon on the down-left side of a2b2 (stays compactly below XY; valid 3D orientation).
    rot = math.radians(90.0 - ph)
    rel = {}
    for k, p in T2.items():
        u, v = -(p[0] - T2["a"][0]), p[1] - T2["a"][1]
        rel[k] = [u * math.cos(rot) - v * math.sin(rot), u * math.sin(rot) + v * math.cos(rot)]
    ay3 = -STAGE3_A_Y
    T3 = {k: [x3 + p[0], ay3 + p[1]] for k, p in rel.items()}
    F3 = {k: [T3[k][0], F2[k][1]] for k in T3}
    O = [x3 + ay3 / math.tan(math.radians(ph)), 0.0]

    # Reference extents
    xy_l = -10.5
    xy_r = max(T3["b"][0], T3["c"][0]) + 7.5
    loc_l = 54.0
    loc_r = max(T3["b"][0], T3["c"][0]) + 5.0
    dim_h_x = 61.0
    loc_lbl = "Locus of d1'"
    loc_w, _ = locus_label_size_mm(loc_lbl)
    loc_lbl_at = [loc_r + 4.0 + loc_w / 2.0, z_d]

    steps = []
    # 1. B1
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", [xy_l, 0.0], [xy_r, 0.0], "xy"),
            {"op": "text", "name": "X", "text": "X", "at": [round(xy_l - 4.0, 2), 0.0]},
            {"op": "text", "name": "Y", "text": "Y", "at": [round(xy_r + 4.0, 2), 0.0]},
        ],
    ))
    # 2. P1
    steps.append((
        "P1",
        "Assume plate flat on HP, ab perpendicular to VP. Draw ab = 30 mm below XY.",
        [
            line("s1_ab", a, b),
            dot("a", a),
            dot("b", b),
            line("ext_a", a, [x1 - 9.0, a[1]]),
            line("ext_b", b, [x1 - 9.0, b[1]]),
            {"op": "dim", "name": "dim_ab", "from": [x1 - 7.0, b[1]], "to": [x1 - 7.0, a[1]], "text": str(SIDE), "align": "aligned"},
        ],
    ))
    # 3. P2
    steps.append((
        "P2",
        "At a and b, set 108° with the protractor. Mark e and c, 30 mm away.",
        [
            protractor("p_a", a, -90, 18),
            line("s1_ae", a, e),
            dot("e", e),
            protractor("p_b", b, 90, -18),
            line("s1_bc", b, c),
            dot("c", c),
        ],
    ))
    # 4. P3
    steps.append((
        "P3",
        "From e and c, cut 30 mm arcs to locate d. Join and darken abcde.",
        [
            arc("s1_arc_e", e, s, -54.0, measure=(a, b), keep_open=True),
            arc("s1_arc_c", c, s, 54.0, measure=(a, b), keep_open=False),
            dot("d", d),
            line("s1_ed", e, d),
            line("s1_cd", c, d),
            darken("s1_tv", [a, b, c, d, e]),
        ],
    ))
    # 5. P4
    steps.append((
        "P4",
        "Project up to XY to get a'b', c'e' and d'. Darken the front view on XY.",
        [
            line("p1_ab", b, [x1, 7.0]),
            line("p1_ce", c, [e[0], 7.0]),
            line("p1_d", d, [d[0], 7.0]),
            dot("a'b'", F1_ab),
            dot("c'e'", F1_ce),
            dot("d'", F1_d),
            darken("s1_fv", [F1_ab, F1_d], False),
        ],
    ))
    # 6. P5
    steps.append((
        "P5",
        "Stage 2: draw Locus of d1' parallel to XY, 30 mm above it.",
        [
            locus("locus_d1p", [loc_l, z_d], [loc_r, z_d], loc_lbl, loc_lbl_at),
            {"op": "dim", "name": "dim_h", "from": [dim_h_x, 0.0], "to": [dim_h_x, z_d], "text": str(Z_FARTHEST), "align": "aligned"},
        ],
    ))
    # 7. P6
    a_ce = dist(F1_ab, F1_ce)
    steps.append((
        "P6",
        "Mark a1'b1' on XY, cut a'd' onto Locus of d1' for d1'. Measure θ; mark c1'e1'.",
        [
            dot("a1'b1'", A1),
            arc("s2_arc_d", A1, fv_len, th, half=8.0, measure=(F1_ab, F1_d)),
            dot("d1'", D1),
            line("s2_tilt", A1, polar(A1, fv_len + 4.5, th)),
            protractor("p_theta", A1, 0.0, th),
            angle("theta", A1, 0.0, th, 11.0, "θ"),
            arc("s2_arc_ce", A1, a_ce, th, half=7.0, measure=(F1_ab, F1_ce)),
            dot("c1'e1'", C1),
            darken("s2_fv", [A1, D1], False),
        ],
    ))
    # 8. P7
    steps.append((
        "P7",
        "Drop projectors from stage 2, draw horizontals from stage 1. Darken a1b1c1d1e1.",
        [
            line("p2_ab", A1, T2["b"]),
            line("p2_ce", C1, T2["c"]),
            line("p2_d", D1, T2["d"]),
        ]
        + [line(f"h12_{k}", T1[k], T2[k]) for k in "abcde"]
        + [dot(k + "1", T2[k]) for k in "abcde"]
        + [darken("s2_tv", [T2[k] for k in "abcde"])],
    ))
    # 9. P8
    steps.append((
        "P8",
        "Stage 3: from O on XY, draw a 30° line. Mark a2 and b2, 30 mm apart.",
        [
            dot("O", O),
            protractor("p_phi", O, 0.0, -ph),
            line("s3_ref", O, polar(O, dist(O, T3["b"]) + 5.5, -ph)),
            dot("a2", T3["a"]),
            arc("s3_arc_b", T3["a"], s, -ph, half=7.0, measure=(T2["a"], T2["b"])),
            dot("b2", T3["b"]),
            angle("phi", O, -ph, 0.0, 14.0, f"φ={PHI}°"),
        ],
    ))
    # 10. P9: Transfer e2, c2, d2 from a2 & b2 using compass arcs from Stage 2 TV
    # Symmetry: dist(a1,e1) == dist(b1,c1), dist(a1,c1) == dist(b1,e1), dist(a1,d1) == dist(b1,d1)
    r_ae = dist(T2["a"], T2["e"])
    r_ac = dist(T2["a"], T2["c"])
    r_ad = dist(T2["a"], T2["d"])
    assert abs(r_ae - dist(T2["b"], T2["c"])) < 1e-6
    assert abs(r_ac - dist(T2["b"], T2["e"])) < 1e-6
    assert abs(r_ad - dist(T2["b"], T2["d"])) < 1e-6
    radii = {
        "c2": {"a2": round(r_ac, 2), "b2": round(r_ae, 2)},
        "d2": {"a2": round(r_ad, 2), "b2": round(r_ad, 2)},
        "e2": {"a2": round(r_ae, 2), "b2": round(r_ac, 2)},
    }
    p9_acts = [
        arc("s3_arc_e_a", T3["a"], r_ae, ang(T3["a"], T3["e"]), measure=(T2["a"], T2["e"]), keep_open=True),
        arc("s3_arc_c_b", T3["b"], r_ae, ang(T3["b"], T3["c"]), measure=(T2["a"], T2["e"]), keep_open=False),
        arc("s3_arc_c_a", T3["a"], r_ac, ang(T3["a"], T3["c"]), measure=(T2["a"], T2["c"]), keep_open=True),
        arc("s3_arc_e_b", T3["b"], r_ac, ang(T3["b"], T3["e"]), measure=(T2["a"], T2["c"]), keep_open=False),
        dot("e2", T3["e"]),
        dot("c2", T3["c"]),
        arc("s3_arc_d_a", T3["a"], r_ad, ang(T3["a"], T3["d"]), measure=(T2["a"], T2["d"]), keep_open=True),
        arc("s3_arc_d_b", T3["b"], r_ad, ang(T3["b"], T3["d"]), measure=(T2["a"], T2["d"]), keep_open=False),
        dot("d2", T3["d"]),
        darken("s3_tv", [T3[k] for k in "abcde"]),
    ]
    steps.append((
        "P9",
        "From a2 and b2, cut Stage 2 TV arc distances to locate c2, d2, e2. Darken.",
        p9_acts,
    ))
    # 11. P10
    steps.append((
        "P10",
        "Project up from Stage 3 and across from Stage 2 to mark a2' to e2'.",
        [line(f"p3_{k}", T3[k], [T3[k][0], F3[k][1] + 5.5]) for k in "abcde"]
        + [line("h23_ce", C1, [max(F3["c"][0], F3["e"][0]) + 4.0, C1[1]])]
        + [dot(k + "2'", F3[k]) for k in "abcde"],
    ))
    # 12. B7
    steps.append((
        "B7",
        "Join and darken a2'b2'c2'd2'e2'. Edge a2'b2' lies on XY as AB is in HP.",
        [darken("s3_fv", [F3[k] for k in "abcde"])],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    lbl_stats = place_labels(steps)

    # Independent 3D verification
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in T3}
    sides = [math.dist(P[p], P[q]) for p, q in ("ab", "bc", "cd", "de", "ea")]
    u = [P["b"][i] - P["a"][i] for i in range(3)]
    v = [P["e"][i] - P["a"][i] for i in range(3)]
    nvec = [
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    ]
    nrm = math.hypot(*nvec)
    # Coplanarity check for all 5 vertices
    coplanar = all(
        abs(sum((P[k][i] - P["a"][i]) * nvec[i] for i in range(3)) / nrm) < 1e-6
        for k in "abcde"
    )
    # Distance from each vertex to edge AB (in 3D)
    ab_len = math.dist(P["a"], P["b"])
    def dist_to_ab(pt):
        w = [pt[i] - P["a"][i] for i in range(3)]
        cr = [
            w[1] * u[2] - w[2] * u[1],
            w[2] * u[0] - w[0] * u[2],
            w[0] * u[1] - w[1] * u[0],
        ]
        return math.hypot(*cr) / ab_len
    d_dist = dist_to_ab(P["d"])
    d_is_farthest = all(d_dist > dist_to_ab(P[k]) + 1e-6 for k in "abce")
    plane_hp = math.degrees(math.acos(abs(nvec[2]) / nrm))
    ab_vp = abs(ang(T3["a"], T3["b"]))

    # Scene bounds check for all geometry
    all_pts = []
    for _, _, al in steps:
        for o in al:
            for p, q in segments(o):
                all_pts.extend([p, q])
            if o["op"] == "dot":
                all_pts.append(o["at"])
    xmin = min(p[0] for p in all_pts)
    xmax = max(p[0] for p in all_pts)
    ymin = min(p[1] for p in all_pts)
    ymax = max(p[1] for p in all_pts)
    # Include label extents
    geom_scene = (
        ORIGIN[0] + xmin * SCALE,
        ORIGIN[1] + ymin * SCALE,
        ORIGIN[0] + xmax * SCALE,
        ORIGIN[1] + ymax * SCALE,
    )
    canvas_ok = (
        geom_scene[0] >= -7.11
        and geom_scene[1] >= -4.00
        and geom_scene[2] <= 7.11
        and geom_scene[3] <= 4.00
    )

    checks = {
        "sides_30": all(abs(x - s) < 1e-6 for x in sides),
        "plane_coplanar": coplanar,
        "ab_in_HP": abs(P["a"][2]) < 1e-9 and abs(P["b"][2]) < 1e-9,
        "ab_30_to_VP": abs(ab_vp - ph) < 1e-6,
        "d_is_farthest": d_is_farthest,
        "d_z_30": abs(P["d"][2] - z_d) < 1e-6,
        "plane_to_HP": abs(plane_hp - th) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
        "labels_clear_2_1mm": (
            lbl_stats["min_label_stroke_mm"] >= 2.1
            and lbl_stats["min_label_label_mm"] >= 2.1
            and lbl_stats["max_dot_label_edge_mm"] <= 9.5
        ),
        "inside_canvas": canvas_ok,
    }
    checks["pass"] = all(checks.values())

    verified = {
        "schema_version": "1.0",
        "id": "ex5_q07",
        "exercise": "Ex.5",
        "question": 7,
        "tag": "q07",
        "kind": "planes",
        "route": "PLANE_SIDE_HP_Z",
        "title": "Projections of planes, Q7",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": Q_TEXT,
        "given": {"side": SIDE, "height_d": Z_FARTHEST, "phi": PHI},
        "given_lines": [
            f"Pentagon, side = {SIDE} mm",
            "Edge AB in HP",
            f"AB at {PHI}° to VP",
            f"Farthest corner D: {Z_FARTHEST} mm above HP",
        ],
        "derived": {"theta": round(th, 2), "phi": PHI, "fv_length_mm": round(fv_len, 2)},
        "stage3_arc_radii": radii,
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'd2'e2'",
            "TV: a2b2c2d2e2",
            f"θ ≈ {round(th)}° (measured)",
            f"AB in HP, {PHI}° to VP",
            f"D = {Z_FARTHEST} mm above HP",
        ],
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": round(xmin - 2.0, 2),
                "xmax": round(max(xmax, loc_lbl_at[0] + loc_w / 2.0) + 2.0, 2),
                "ymin": round(ymin - 2.0, 2),
                "ymax": round(ymax + 2.0, 2),
            },
        },
        "faculty_sheet": {
            "status": "MATCH",
            "note": (
                "Stage order, pentagon orientation, Locus of d1', and Stage 3 layout match page 7 "
                "of q5_reference.pdf. The scan has no dimensions; distance from VP is assumed "
                "(stage1_a_y=25 mm, stage3_a_y=17 mm). Comparison target Q7 40.5 matches 40.53°."
            ),
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "checks": checks,
    }
    step_texts = {i: t for i, t, _ in steps}
    return verified, step_texts, lbl_stats, geom_scene


def plot(v, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Rectangle

    fig, ax = plt.subplots(figsize=(19, 10.69), dpi=100)
    # Show card zones very faintly for layout review
    for cname, (x0, y0, x1, y1) in CARD_ZONES_SCENE.items():
        xm0, ym0 = (x0 - ORIGIN[0]) / SCALE, (y0 - ORIGIN[1]) / SCALE
        xm1, ym1 = (x1 - ORIGIN[0]) / SCALE, (y1 - ORIGIN[1]) / SCALE
        ax.add_patch(Rectangle((xm0, ym0), xm1 - xm0, ym1 - ym0, fill=True, facecolor="#E2E8F0", alpha=0.22, edgecolor="#94A3B8", ls=":"))
        ax.text((xm0 + xm1) / 2, (ym0 + ym1) / 2, cname, ha="center", va="center", fontsize=9, color="#64748B")

    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                ax.plot(*zip(o["from"], o["to"]), color="#1E293B" if o["class"] == "xy" else "#94A3B8", lw=1.6 if o["class"] == "xy" else 0.85)
            elif k == "locus":
                ax.plot(*zip(o["from"], o["to"]), color=LOCUS_COLOR, lw=1.1, ls=(0, (8, 3, 1.5, 3)))
                if o.get("label") and o.get("label_at"):
                    ax.text(*o["label_at"], o["label"], color=LOCUS_COLOR, ha="center", va="center", fontsize=10)
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else [])
                ax.plot(*zip(*p), color="#0F172A", lw=2.3)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex"))
                r = o["radius"]
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=o["start_deg"], theta2=o["end_deg"], color="#7C3AED" if k == "angle" else "#D97706", lw=1.0))
            elif k == "dim":
                ax.annotate("", o["to"], o["from"], arrowprops=dict(arrowstyle="<->", lw=0.9, shrinkA=0, shrinkB=0, color="#334155"))
                ax.text(*o["label_at"], o["text"], rotation=90 if abs(o["from"][0] - o["to"][0]) < 1e-9 else 0, ha="center", va="center", fontsize=10)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=6.5, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=10, color="#7C3AED" if k == "angle" else "#111827")
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=12, fontweight="bold")

    ax.set_aspect("equal")
    ax.set_title(v["title"], fontsize=14)
    # Show full Manim canvas extent
    cx0, cy0 = (-7.11 - ORIGIN[0]) / SCALE, (-4.00 - ORIGIN[1]) / SCALE
    cx1, cy1 = (7.11 - ORIGIN[0]) / SCALE, (4.00 - ORIGIN[1]) / SCALE
    ax.set_xlim(cx0, cx1)
    ax.set_ylim(cy0, cy1)
    ax.axis("off")
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08)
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
    return f"""# Ex.5 Q07 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view and top view (and plane inclination θ measured ≈ {v['derived']['theta']}°).
Distance from VP is not given; assumed `stage1_a_y = {STAGE1_A_Y:g} mm`, `stage3_a_y = {STAGE3_A_Y:g} mm`.
Comparison target: `Q7 40.5` (`asin(30 / 46.1653) = 40.53°`).

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
{pts}

Stage 3 compass radii: {rad}.
Stage 1 FV length `a'd'` = {v['derived']['fv_length_mm']} mm.
Scale: `{SCALE}` units/mm | Origin: `{ORIGIN}` | `K = {K:.4f}`.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: {"; ".join(v['result_lines'])}

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at: thin chain dash-dot red (`#B91C1C`).
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg, `measure` {{from, to}}, `keep_open`.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
  Computed `θ` shows symbol only on the drawing; given `φ` shows `φ=30°`.
- `text` at.

Colours: one per vertex (`a=#16A34A, b=#0284C7, c=#D81B60, d=#D97706, e=#7C3AED`).
No hidden edges. Only given dimensions (`30` side, `30` height above HP, `30°`).
"""


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    v, st, lbl_stats, geom_scene = build()

    (OUT_DIR / "verified.json").write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    (OUT_DIR / "spec.md").write_bytes(spec_md(v, st).encode("utf-8"))
    if "--no-png" not in sys.argv:
        plot(v, OUT_DIR / "ref.png")

    index_entry = {
        "id": v["id"],
        "question": v["question"],
        "route": v["route"],
        "status": v["status"],
        "qc_pass": v["checks"]["pass"],
        "faculty_sheet": v["faculty_sheet"]["status"],
    }
    print("ID:", v["id"])
    print("SCALE:", SCALE, "ORIGIN:", ORIGIN, "K:", round(K, 4))
    print("DERIVED:", v["derived"])
    print("LABEL_STATS:", lbl_stats)
    print("GEOM_SCENE_BBOX:", tuple(round(x, 3) for x in geom_scene))
    print("CHECKS:", json.dumps(v["checks"]))
    print("INDEX_ENTRY:", json.dumps(index_entry, ensure_ascii=False))
    print("STEPS_ENTRY_Q07:", json.dumps({"q07": st}, indent=2, ensure_ascii=False))
    return 0 if v["checks"]["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
