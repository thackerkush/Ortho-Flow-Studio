#!/usr/bin/env python3
"""Ex.5 Extra 3 projection-of-planes pack generator (PLANE_EXTRA_PENT_CORNER).

Writes ONLY:
  - problems/ex5/e03/verified.json
  - problems/ex5/e03/spec.md
  - problems/ex5/e03/ref.png

Does NOT touch any shared file (_index.json, ex5_steps.json, tokens, scenes).
Prints checks plus suggested ex5_steps.json and _index.json entries.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import textwrap

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE_SCALE = 0.056
SCALE = 0.044
ORIGIN = [-5.55, 0.25]
K = BASE_SCALE / SCALE  # ~1.273

COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "e": "#7C3AED",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05  # mm at BASE_SCALE=0.056

PROBLEM_TEXT = (
    "ABCDE is a regular pentagonal plate of 40 mm sides. It has its corner A in the HP. "
    "The plate is inclined to the HP such that the plan length of edges AB & AE is 35 mm. "
    "The side CD is parallel to both the reference planes. "
    "Draw the projections of the plate & find its inclination with the HP."
)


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
    assert measure is None or abs(dist(*measure) - r) <= 0.05, (
        f"{name}: measured length {dist(*measure):.4f} differs from radius {r:.4f}"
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
    return {"op": "protractor", "name": name, "vertex": R2(v), "start_deg": s, "end_deg": e}


def angle(key, v, s, e, r, text):
    return {
        "op": "angle",
        "name": key,
        "vertex": R2(v),
        "start_deg": s,
        "end_deg": e,
        "radius": r,
        "text": text,
    }


def darken(name, pts, closed=True):
    return {"op": "darken", "name": name, "points": [R2(p) for p in pts], "closed": closed}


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


def label_dims(text):
    w = CH_W * sum(ch.isalnum() for ch in text) + PRIME_W * text.count("'")
    return w * K, LBL_H * K


def mm_to_scene(p):
    return (ORIGIN[0] + p[0] * SCALE, ORIGIN[1] + p[1] * SCALE)


def scene_box_mm(sx0, sy0, sx1, sy1):
    return ((sx0 - ORIGIN[0]) / SCALE, (sy0 - ORIGIN[1]) / SCALE, (sx1 - ORIGIN[0]) / SCALE, (sy1 - ORIGIN[1]) / SCALE)


def place_labels(steps):
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []
    min_stroke_gap = 999.0
    min_label_gap = 999.0

    def ok(bx, c, anchor, pad=2.1):
        if any(seg_box(p, q, bx) < pad for p, q in segs):
            return False
        if any(p_box(d, bx) - DOT_R * K < pad for d in dots):
            return False
        if any(box_box(bx, o) < pad for o in placed):
            return False
        if anchor is not None:
            for p, q in segs:
                if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q):
                    return False
        return True

    def search(origin, w, h, anchor, label):
        cands = [polar(origin, r / 2, t) for r in range(6, 48) for t in range(0, 360, 5)]
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 10.5:
                continue
            if ok(bx, c, anchor):
                placed.append(bx)
                return R2(c), bx
        raise SystemExit(f"no clear label position for {label}")

    # Fixed-position texts (X, Y) and dim labels
    for o in acts:
        if o["op"] == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append(box(o["at"], CH_W * K, LBL_H * K))
        if o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:
                o["label_at"] = R2([o["from"][0] - 4.0 * K, (o["from"][1] + o["to"][1]) / 2])
                bx = box(o["label_at"], 2.7 * K, 3.9 * K)
            else:
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 3.6 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"dim {o['name']} label is {gap:.3f} mm from a stroke")
            placed.append(bx)

    # Angle labels inside wedge
    for o in acts:
        if o["op"] == "angle":
            if len(o["text"]) == 1:
                w, h = 2.6 * K, 3.4 * K
            else:
                w, h = 8.9 * K, 2.7 * K
            v, r0 = o["vertex"], o["radius"]
            arc_segs = segments(o)
            grid = []
            lo, hi = min(o["start_deg"], o["end_deg"]), max(o["start_deg"], o["end_deg"])
            mid_ang = (o["start_deg"] + o["end_deg"]) / 2
            for i in range(-160, 161):
                for j in range(-120, 121):
                    c = [v[0] + i / 4, v[1] + j / 4]
                    rr = dist(v, c)
                    a_c = ang(v, c)
                    if r0 + 2.0 <= rr <= r0 + 18.0 and lo + 1.0 < a_c < hi - 1.0:
                        grid.append((abs(rr - r0 - 5.0) + abs(a_c - mid_ang) / 10.0, c))
            for _, c in sorted(grid):
                bx = box(c, w, h)
                d_own_arc = min(seg_box(p, q, bx) for p, q in arc_segs)
                if d_own_arc > 8.8:
                    continue
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append(bx)
                    break
            assert "label_at" in o, f"could not place angle label {o['name']}"

    # Most crowded dots first
    crowd = lambda o: -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 8)
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
        w, h = label_dims(o["label"])
        c, _ = search(o["at"], w, h, o["at"], o["label"])
        o["label_at"] = c

    # Re-verify clearances across all placed labels
    all_lbls = []
    for o in acts:
        if o["op"] == "text":
            all_lbls.append((o["name"], box(o["at"], CH_W * K, LBL_H * K), None, o["op"]))
        elif o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:
                all_lbls.append((o["name"], box(o["label_at"], 2.7 * K, 3.9 * K), None, o["op"]))
            else:
                all_lbls.append((o["name"], box(o["label_at"], 4.7 * K, 3.3 * K), None, o["op"]))
        elif o["op"] == "angle":
            w, h = (2.6 * K, 3.4 * K) if len(o["text"]) == 1 else (8.9 * K, 2.7 * K)
            all_lbls.append((o["name"], box(o["label_at"], w, h), None, o["op"]))
        elif o["op"] == "dot":
            w, h = label_dims(o["label"])
            all_lbls.append((o["name"], box(o["label_at"], w, h), o["at"], o["op"]))

    for i, (n, bx, anch, op) in enumerate(all_lbls):
        sg = min(seg_box(p, q, bx) for p, q in segs)
        min_stroke_gap = min(min_stroke_gap, sg)
        if op == "text":
            assert sg >= 2.05, f"text {n} stroke gap {sg:.3f} < 2.05"
        elif op != "dim":
            assert sg >= 2.1 - 1e-6, f"{n} stroke gap {sg:.3f} < 2.1"
        if anch is not None:
            assert p_box(anch, bx) <= 10.5 + 1e-6, f"{n} anchor dist {p_box(anch, bx):.3f} > 10.5"
        for j in range(i + 1, len(all_lbls)):
            lg = box_box(bx, all_lbls[j][1])
            min_label_gap = min(min_label_gap, lg)
            assert lg >= 2.1 - 1e-6, f"label gap {n} vs {all_lbls[j][0]} = {lg:.3f} < 2.1"

    return all_lbls, round(min_stroke_gap, 3), round(min_label_gap, 3)


def build():
    s = 40.0       # pentagon side length (mm)
    plan_ab = 35.0 # given foreshortened plan length of AB & AE (mm)

    # Stage 1 geometry: regular pentagon with corner A on left, CD vertical on right
    dx_ab = s * math.cos(math.radians(54.0))  # 23.5114 mm
    dy_ab = s * math.sin(math.radians(54.0))  # 32.3607 mm
    dx_bc = s * math.cos(math.radians(18.0))  # 38.0423 mm
    H = dx_ab + dx_bc                         # 61.5537 mm (A to midpoint of CD)
    half_cd = s / 2.0                         # 20.0 mm

    # Derived HP inclination theta from plan_ab
    dx_ab1 = math.sqrt(plan_ab ** 2 - dy_ab ** 2)  # 13.3337 mm
    cos_theta = dx_ab1 / dx_ab
    theta = math.degrees(math.acos(cos_theta))     # 55.4508 deg
    dx_H1 = H * cos_theta                          # 34.9080 mm
    z_be1 = dx_ab * math.sin(math.radians(theta))  # 19.3666 mm
    z_cd1 = H * math.sin(math.radians(theta))      # 50.7024 mm

    # Layout anchor coordinates (mm)
    x1 = 0.0
    x2 = 82.0
    x3 = 162.0
    y_mid = -46.0   # horizontal symmetry axis of Stage 1 & 2 TV
    y_a2 = -18.0    # corner a2 in Stage 3 TV (assumed distance from VP)

    # Stage 1 TV (true shape)
    a = [x1, y_mid]
    b = [x1 + dx_ab, y_mid + dy_ab]
    c = [x1 + H, y_mid + half_cd]
    d = [x1 + H, y_mid - half_cd]
    e = [x1 + dx_ab, y_mid - dy_ab]
    T1 = dict(a=a, b=b, c=c, d=d, e=e)

    # Stage 1 FV on XY
    ap = [x1, 0.0]
    bpep = [x1 + dx_ab, 0.0]
    cpdp = [x1 + H, 0.0]

    # Stage 2 TV (tilted around line parallel to cd; y unchanged)
    a1 = [x2, y_mid]
    b1 = [x2 + dx_ab1, y_mid + dy_ab]
    c1 = [x2 + dx_H1, y_mid + half_cd]
    d1 = [x2 + dx_H1, y_mid - half_cd]
    e1 = [x2 + dx_ab1, y_mid - dy_ab]
    T2 = dict(a=a1, b=b1, c=c1, d=d1, e=e1)

    # Stage 2 FV (constructed from b1,e1 up + compass arcs from Stage 1 FV)
    a1p = [x2, 0.0]
    b1e1p = [x2 + dx_ab1, z_be1]
    c1d1p = [x2 + dx_H1, z_cd1]

    # Stage 3 TV: rotate Stage 2 TV 90 deg CW so c2d2 is parallel to XY (horizontal)
    # Relative (dx, dy) -> (+dy, -dx)
    a2 = [x3, y_a2]
    b2 = [x3 + dy_ab, y_a2 - dx_ab1]
    c2 = [x3 + half_cd, y_a2 - dx_H1]
    d2 = [x3 - half_cd, y_a2 - dx_H1]
    e2 = [x3 - dy_ab, y_a2 - dx_ab1]
    T3 = dict(a=a2, b=b2, c=c2, d=d2, e=e2)

    # Stage 3 FV (projected up from T3 and across from Stage 2 FV)
    F3 = {
        "a": [a2[0], 0.0],
        "b": [b2[0], z_be1],
        "c": [c2[0], z_cd1],
        "d": [d2[0], z_cd1],
        "e": [e2[0], z_be1],
    }

    r_ac1 = dist(a1, c1)  # 40.23 mm (equals dist(a1, d1))

    xyl = [-12.0, 0.0]
    xyr = [b2[0] + 10.0, 0.0]

    steps = []
    # B1: XY reference line
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", xyl, xyr, "xy"),
            {"op": "text", "name": "X", "text": "X", "at": R2([xyl[0] - 4.0, 0.0])},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xyr[0] + 4.0, 0.0])},
        ],
    ))

    # P1: Stage 1 TV — corner a on left, ±54° lines to b and e, 40 mm sides
    steps.append((
        "P1",
        "Assume plate flat on HP, cd perp to VP. Draw ab, ae = 40 mm at ±54° from axis.",
        [
            line("s1_axis", [x1 - 4.0, y_mid], [x1 + H + 4.0, y_mid]),
            dot("a", a),
            protractor("p_a_b", a, 0, 54),
            line("s1_ab", a, b),
            dot("b", b),
            protractor("p_a_e", a, 0, -54),
            line("s1_ae", a, e),
            dot("e", e),
        ],
    ))

    # P2: Stage 1 TV — 108° at b and e, mark c and d at 40 mm, darken abcde, show given dim 40
    steps.append((
        "P2",
        "At b and e, set 108° and mark c, d at 40 mm. Darken true shape abcde.",
        [
            protractor("p_b", b, -126, -18),
            line("s1_bc", b, c),
            dot("c", c),
            protractor("p_e", e, 126, 18),
            line("s1_ed", e, d),
            dot("d", d),
            line("s1_cd", c, d),
            darken("s1_tv", [a, b, c, d, e], True),
        ],
    ))

    # P3: Stage 1 FV on XY
    steps.append((
        "P3",
        "Project up to XY to get a', b'e' and c'd'. Darken this front view on XY.",
        [
            line("p1_a", a, [x1, 6.0]),
            line("p1_be", e, [x1 + dx_ab, 6.0]),
            line("p1_cd", d, [x1 + H, 6.0]),
            dot("a'", ap),
            dot("b'e'", bpep),
            dot("c'd'", cpdp),
            darken("s1_fv", [ap, cpdp], False),
        ],
    ))

    # P4: Stage 2 TV — mark a1, horizontal loci from b & e, compass R=35 mm cuts b1 and e1
    steps.append((
        "P4",
        "Stage 2: mark a1 and draw loci from b, e. Cut R=35 mm arcs from a1 for b1, e1.",
        [
            line("h12_a", [x1 + H + 4.0, y_mid], [x2 + dx_H1 + 5.0, y_mid]),
            line("h12_b", b, [x2 + dx_ab1 + 8.0, b[1]]),
            line("h12_e", e, [x2 + dx_ab1 + 8.0, e[1]]),
            dot("a1", a1),
            arc("s2_arc_b1", a1, plan_ab, ang(a1, b1), half=8.0, keep_open=True),
            arc("s2_arc_e1", a1, plan_ab, ang(a1, e1), half=8.0, keep_open=False),
            dot("b1", b1),
            dot("e1", e1),
        ],
    ))

    # P5: Stage 2 FV — project b1, e1 up, compass R = a'b' from a1' cuts b1'e1'
    steps.append((
        "P5",
        "Project b1, e1 up. From a1' on XY, cut R=a'b' arc to locate b1'e1'.",
        [
            dot("a1'", a1p),
            line("p2_a", a1, [x2, 6.0]),
            line("p2_be", e1, [x2 + dx_ab1, z_be1 + 5.0]),
            arc("s2_arc_be", a1p, dx_ab, theta, half=9.0, measure=(ap, bpep)),
            dot("b1'e1'", b1e1p),
        ],
    ))

    # P6: Stage 2 FV — extend ray through b1'e1', compass R=a'c' to c1'd1', darken, measure θ
    steps.append((
        "P6",
        "Extend a1'-b1'e1' and cut R=a'c' for c1'd1'. Darken FV and measure θ.",
        [
            line("s2_fv_ray", a1p, polar(a1p, H + 5.0, theta)),
            arc("s2_arc_cd", a1p, H, theta, half=8.0, measure=(ap, cpdp)),
            dot("c1'd1'", c1d1p),
            darken("s2_fv", [a1p, c1d1p], False),
            protractor("p_theta", a1p, 0, round(theta, 2)),
            angle("theta", a1p, 0, round(theta, 2), 11.0, "θ"),
        ],
    ))

    # P7: Stage 2 TV — drop c1'd1' to loci from c, d; join & darken a1b1c1d1e1
    steps.append((
        "P7",
        "Drop projector from c1'd1' to meet loci from c, d at c1, d1. Darken TV.",
        [
            line("h12_c", c, [c1[0] + 5.0, c[1]]),
            line("h12_d", d, [d1[0] + 5.0, d[1]]),
            line("p2_cd", c1d1p, [c1[0], d1[1] - 4.0]),
            dot("c1", c1),
            dot("d1", d1),
            darken("s2_tv", [a1, b1, c1, d1, e1], True),
        ],
    ))

    # P8: Stage 3 TV — rotate Stage 2 TV 90° CW so c2d2 is parallel to XY
    steps.append((
        "P8",
        "Stage 3: rotate TV 90° so c2d2 is parallel to XY using compass arcs. Darken.",
        [
            line("s3_axis", [x3, y_a2 + 4.0], [x3, y_a2 - dx_H1]),
            line("h3_be", [x3 - dy_ab - 5.0, y_a2 - dx_ab1], [x3 + dy_ab + 5.0, y_a2 - dx_ab1]),
            line("h3_cd", [x3 - half_cd - 5.0, y_a2 - dx_H1], [x3 + half_cd + 5.0, y_a2 - dx_H1]),
            dot("a2", a2),
            arc("s3_arc_b2", a2, plan_ab, ang(a2, b2), half=7.0, measure=(a1, b1), keep_open=True),
            arc("s3_arc_e2", a2, plan_ab, ang(a2, e2), half=7.0, measure=(a1, b1), keep_open=False),
            dot("b2", b2),
            dot("e2", e2),
            arc("s3_arc_c2", a2, r_ac1, ang(a2, c2), half=7.0, measure=(a1, c1), keep_open=True),
            arc("s3_arc_d2", a2, r_ac1, ang(a2, d2), half=7.0, measure=(a1, c1), keep_open=False),
            dot("c2", c2),
            dot("d2", d2),
            darken("s3_tv", [a2, b2, c2, d2, e2], True),
            line("ext_c2", c2, [c2[0], c2[1] - 12.0]),
            line("ext_d2", d2, [d2[0], d2[1] - 12.0]),
            {"op": "dim", "name": "dim_cd", "from": R2([d2[0], d2[1] - 10.0]), "to": R2([c2[0], c2[1] - 10.0]), "text": "40", "align": "aligned"},
        ],
    ))

    # P9: Project up from Stage 3 TV and across from Stage 2 FV
    steps.append((
        "P9",
        "Project up from Stage 3 and across from Stage 2 to mark a2' to e2'.",
        [
            line("h23_be", b1e1p, [b2[0] + 4.0, z_be1]),
            line("h23_cd", c1d1p, [c2[0] + 4.0, z_cd1]),
            line("p3_a", a2, [a2[0], 5.0]),
            line("p3_b", b2, [b2[0], z_be1 + 5.0]),
            line("p3_e", e2, [e2[0], z_be1 + 5.0]),
            line("p3_c", c2, [c2[0], z_cd1 + 5.0]),
            line("p3_d", d2, [d2[0], z_cd1 + 5.0]),
            dot("a2'", F3["a"]),
            dot("b2'", F3["b"]),
            dot("c2'", F3["c"]),
            dot("d2'", F3["d"]),
            dot("e2'", F3["e"]),
        ],
    ))

    # B7: Final FV
    steps.append((
        "B7",
        "Join and darken a2'b2'c2'd2'e2'. Corner a2' lies on XY; c2'd2' is parallel to both planes.",
        [darken("s3_fv", [F3["a"], F3["b"], F3["c"], F3["d"], F3["e"]], True)],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    all_lbls, min_sg, min_lg = place_labels(steps)

    # ---------- Independent 3D Verification ----------
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in "abcde"}
    edges_3d = [math.dist(P[u], P[v]) for u, v in (("a", "b"), ("b", "c"), ("c", "d"), ("d", "e"), ("e", "a"))]

    def vsub(p, q):
        return (p[0] - q[0], p[1] - q[1], p[2] - q[2])

    def vdot(u, v):
        return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]

    def vcross(u, v):
        return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])

    n = vcross(vsub(P["b"], P["a"]), vsub(P["e"], P["a"]))
    n_len = math.sqrt(vdot(n, n))
    coplanar = all(abs(vdot(n, vsub(P[k], P["a"]))) < 1e-6 for k in "bcde")
    plane_to_hp = math.degrees(math.acos(abs(n[2]) / n_len))

    # Plan lengths of AB & AE
    plan_ab_chk = dist(T3["a"], T3["b"])
    plan_ae_chk = dist(T3["a"], T3["e"])
    # CD parallel to both HP (dz=0) and VP (dy=0)
    cd_vec = vsub(P["d"], P["c"])
    cd_parallel_both = abs(cd_vec[1]) < 1e-9 and abs(cd_vec[2]) < 1e-9 and abs(abs(cd_vec[0]) - s) < 1e-6

    # Canvas and card clearance checks
    acts = [o for _, _, al in steps for o in al]
    all_pts = []
    for o in acts:
        for sg in segments(o):
            all_pts.extend(sg)
        if o["op"] == "dot":
            all_pts.append(o["at"])
    all_bxs = [bx for _, bx, _, _ in all_lbls]
    xmin = min(min(p[0] for p in all_pts), min(b[0] for b in all_bxs))
    xmax = max(max(p[0] for p in all_pts), max(b[2] for b in all_bxs))
    ymin = min(min(p[1] for p in all_pts), min(b[1] for b in all_bxs))
    ymax = max(max(p[1] for p in all_pts), max(b[3] for b in all_bxs))

    sx_min, sy_min = mm_to_scene((xmin, ymin))
    sx_max, sy_max = mm_to_scene((xmax, ymax))
    in_canvas = sx_min >= -7.11 and sx_max <= 7.11 and sy_min >= -4.0 and sy_max <= 4.0

    # Conservative UI card boxes in scene coords:
    card_boxes_mm = {
        "Given": scene_box_mm(-6.85, 2.00, -3.50, 3.72),
        "STEPS": scene_box_mm(3.70, 1.58, 6.82, 3.72),
        "RESULT": scene_box_mm(3.70, -3.72, 6.82, -1.95),
    }
    card_hits = []
    for cname, cb in card_boxes_mm.items():
        for o in acts:
            for p, q in segments(o):
                if seg_box(p, q, cb) < 0.01:
                    card_hits.append((cname, o["name"]))
        for ln, bx, _, _ in all_lbls:
            if box_box(bx, cb) < 0.01:
                card_hits.append((cname, f"lbl:{ln}"))

    # Check only given dims, BIS SP-46 aligned dim side, and angle text rules
    dim_texts = [o["text"] for o in acts if o["op"] == "dim"]
    dim_aligned_ok = all(
        (o["label_at"][0] < o["from"][0])
        if abs(o["to"][0] - o["from"][0]) < 1e-9
        else (o["label_at"][1] > o["from"][1])
        for o in acts
        if o["op"] == "dim"
    )
    angle_texts = {o["name"]: o["text"] for o in acts if o["op"] == "angle"}
    compass_ok = all(
        abs(dist(o["measure"]["from"], o["measure"]["to"]) - o["radius"]) <= 0.05
        for o in acts
        if o["op"] == "arc" and "measure" in o
    )
    angle_arc_dist_ok = True
    angle_arc_dists = {}
    for o in acts:
        if o["op"] == "angle":
            w_a, h_a = (2.6 * K, 3.4 * K) if len(o["text"]) == 1 else (8.9 * K, 2.7 * K)
            bx_a = box(o["label_at"], w_a, h_a)
            d_arc = min(seg_box(p, q, bx_a) for p, q in segments(o))
            angle_arc_dists[o["name"]] = round(d_arc, 2)
            if d_arc > 9.0:
                angle_arc_dist_ok = False
                print(f"WARN: angle {o['name']} label bbox dist from arc = {d_arc:.2f} mm > 9.0")

    checks = {
        "pentagon_40mm": all(abs(e_len - s) < 1e-6 for e_len in edges_3d) and coplanar,
        "a_in_HP": abs(P["a"][2]) < 1e-9,
        "plan_ab_ae_35": abs(plan_ab_chk - plan_ab) < 1e-6 and abs(plan_ae_chk - plan_ab) < 1e-6,
        "cd_parallel_both": cd_parallel_both,
        "plane_to_HP_theta": abs(plane_to_hp - theta) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
        "compass_measures_ok": compass_ok,
        "only_given_dims": set(dim_texts) <= {"40"},
        "dim_aligned_ok": dim_aligned_ok,
        "angle_labels_ok": angle_texts == {"theta": "θ"} and angle_arc_dist_ok,
        "step_count_ok": len(steps) <= 12,
        "in_canvas": in_canvas,
        "cards_clear": len(card_hits) == 0,
        "clearance_ok": min_sg >= 2.05 and min_lg >= 2.1,
    }
    checks["pass"] = all(checks.values())
    if card_hits:
        print("CARD HITS:", card_hits[:10])

    step_dict = {sid: txt for sid, txt, _ in steps}
    for sid, txt in step_dict.items():
        lines = textwrap.wrap(txt, width=52)
        assert len(lines) <= 2, f"{sid} exceeds 2 lines at wrap=52: {lines}"

    verified = {
        "schema_version": "1.0",
        "id": "ex5_e03",
        "exercise": "Ex.5",
        "question": "e03",
        "tag": "e03",
        "kind": "planes",
        "route": "PLANE_EXTRA_PENT_CORNER",
        "title": "Projections of planes, Extra 3",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": PROBLEM_TEXT,
        "given": {
            "side": 40,
            "plan_ab_ae": 35,
        },
        "given_lines": [
            "Pentagon, side = 40 mm",
            "Corner A in HP",
            "Plan AB = AE = 35 mm",
            "Side CD || HP & VP",
        ],
        "derived": {
            "theta": round(theta, 2),
        },
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'd2'e2'",
            "TV: a2b2c2d2e2",
            "CD || HP & VP; A in HP",
            f"Plane ≈{theta:.0f}° to HP",
        ],
        "frame_path": [sid for sid, _, _ in steps],
        "steps": [{"id": sid, "actions": al} for sid, _, al in steps],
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
            "status": "UNVERIFIED_EXTRA",
            "note": (
                "Extra problem (no faculty reference scan). "
                "Distance of corner A from VP (46 mm axis in Stage 1, 18 mm corner a2 in Stage 3) is assumed. "
                f"Theta ({theta:.2f}°) is derived by locus construction from plan AB = AE = 35 mm and shown as symbol θ on the drawing."
            ),
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "checks": checks,
    }
    meta = {
        "theta_deg_exact": round(theta, 6),
        "edges_3d_mm": [round(x, 6) for x in edges_3d],
        "plan_ab_ae_mm": [round(plan_ab_chk, 6), round(plan_ae_chk, 6)],
        "cd_vec_3d": [round(x, 6) for x in cd_vec],
        "coplanar": coplanar,
        "min_stroke_gap_mm": min_sg,
        "min_label_gap_mm": min_lg,
        "scene_bounds": [round(sx_min, 3), round(sy_min, 3), round(sx_max, 3), round(sy_max, 3)],
        "assumed_distances_mm": {
            "stage1_axis_y": y_mid,
            "stage2_offset_x": x2,
            "stage3_a2_xy": [x3, y_a2],
        },
        "angle_label_arc_dists_mm": angle_arc_dists,
    }
    return verified, step_dict, meta


def write_spec(v, st):
    def names(al):
        return ", ".join(o["name"] for o in al)

    rows = "\n".join(f"| {s['id']} | {st[s['id']]} | {names(s['actions'])} |" for s in v["steps"])
    pts = "\n".join(f"| {k} | {p[0]} | {p[1]} |" for k, p in v["coordinates_mm_xy_relative"].items())
    return (
        f"# Ex.5 Extra 3 (`e03`) — Projections of planes\n\n"
        f"STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY\n\n"
        f"## 1. Given & Required\n{v['problem_text']}\n\n"
        + "\n".join("- " + ln for ln in v["given_lines"])
        + f"\n\nRequired: front view, top view, and inclination of the plate with HP (derived θ = {v['derived']['theta']:.2f}°).\n"
        "Assumed distances: Stage 1 symmetry axis at y = -46 mm; Stage 2 at x = 82 mm; Stage 3 corner a2 at (162, -18) mm.\n\n"
        "## 2. Verified Coordinates & Step Order\n"
        "| Point | x | y |\n|---|---|---|\n"
        f"{pts}\n\n"
        "Compass transfers: `s2_arc_b1`/`s2_arc_e1` R=35 mm; "
        "`s2_arc_be` R=23.51 mm from `a'-b'e'`; `s2_arc_cd` R=61.55 mm from `a'-c'd'`; "
        "`s3_arc_b2`/`s3_arc_e2` R=35 mm from `a1-b1`; `s3_arc_c2`/`s3_arc_d2` R=40.23 mm from `a1-c1`.\n\n"
        "## 3. Antigravity Scene Spec\n"
        "| Frame | STEP text | Actions, in drawing order |\n|---|---|---|\n"
        f"{rows}\n\n"
        f"RESULT: {'; '.join(v['result_lines'])}\n\n"
        "### Action schema (draw in list order; compute no geometry)\n"
        "- `line` from, to, class (`xy` | `two_h`), tool `roller`.\n"
        "- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.\n"
        "- `dim` from, to, text, label_at: aligned, vertical number rotated left of line, horizontal centered above line.\n"
        "- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.\n"
        "- `arc` compass arc: centre, radius, start_deg, end_deg, `measure` {from, to}, `keep_open`.\n"
        "- `darken` HB over the listed points (closed or open), at the end of its stage.\n"
        "- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader. Derived `θ` is symbol-only on drawing.\n"
        "- `text` at.\n\n"
        "Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.\n"
    )


def plot_ref(v, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc

    fig, ax = plt.subplots(figsize=(19, 11), dpi=100)
    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                ax.plot(
                    *zip(o["from"], o["to"]),
                    color="#1E293B" if o["class"] == "xy" else "#94A3B8",
                    lw=1.8 if o["class"] == "xy" else 0.9,
                )
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else [])
                ax.plot(*zip(*p), color="#0F172A", lw=2.3)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex"))
                r = o["radius"]
                ax.add_patch(
                    Arc(
                        c,
                        2 * r,
                        2 * r,
                        theta1=o["start_deg"],
                        theta2=o["end_deg"],
                        color="#7C3AED" if k == "angle" else "#D97706",
                    )
                )
            elif k == "dim":
                ax.annotate("", o["to"], o["from"], arrowprops=dict(arrowstyle="<->", lw=0.9, shrinkA=0, shrinkB=0))
                ax.text(
                    *o["label_at"],
                    o["text"],
                    rotation=90 if abs(o["from"][0] - o["to"][0]) < 1e-6 else 0,
                    ha="center",
                    va="center",
                    fontsize=12,
                )
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=7, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=12)
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=13)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(v["title"])
    e = v["layout"]["extent_mm"]
    ax.set_xlim(e["xmin"] - 3, e["xmax"] + 3)
    ax.set_ylim(e["ymin"] - 3, e["ymax"] + 3)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main():
    v, st, meta = build()
    out_dir = ROOT / "problems" / "ex5" / "e03"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "verified.json").write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    (out_dir / "spec.md").write_bytes(write_spec(v, st).encode("utf-8"))
    if "--no-png" not in sys.argv:
        plot_ref(v, out_dir / "ref.png")

    index_entry = {
        "id": v["id"],
        "question": v["question"],
        "route": v["route"],
        "status": v["status"],
        "qc_pass": v["checks"]["pass"],
        "faculty_sheet": v["faculty_sheet"]["status"],
    }
    print("CHECKS:", json.dumps(v["checks"], indent=2))
    print("META:", json.dumps(meta, indent=2))
    print("INDEX_ENTRY:", json.dumps(index_entry, indent=2))
    print("STEPS_ENTRY:", json.dumps(st, indent=2, ensure_ascii=False))
    return 0 if v["checks"]["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
