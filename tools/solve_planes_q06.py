#!/usr/bin/env python3
"""Ex.5 Q6 projection-of-planes pack generator (PLANE_RECT_HP).

Writes ONLY:
  - problems/ex5/q06/verified.json
  - problems/ex5/q06/spec.md
  - problems/ex5/q06/ref.png

Does NOT touch any shared file (_index.json, ex5_steps.json, tokens, scenes).
Prints checks plus suggested ex5_steps.json and _index.json entries.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE_SCALE = 0.056
SCALE = 0.049
ORIGIN = [-5.82, -0.10]
K = BASE_SCALE / SCALE  # ~1.143

COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "O": "#D97706",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05  # mm at BASE_SCALE=0.056

PROBLEM_TEXT = (
    "A thin rectangular plate of sides 60 mm x 30 mm has its shorter side in the H.P. "
    "and inclined at 30° to the V.P. Draw its projections if its top view is a square "
    "of 30 mm long sides. Find the inclination of the plane with any reference plane."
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
        cands = [polar(origin, r / 2, t) for r in range(6, 44) for t in range(0, 360, 5)]
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 9.5:
                continue
            if ok(bx, c, anchor):
                placed.append(bx)
                return R2(c), bx
        raise SystemExit(f"no clear label position for {label}")

    # Fixed-position texts (X, Y)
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
            elif o["name"] == "theta":
                w, h = 8.9 * K, 2.7 * K
            else:
                w, h = 9.3 * K, 3.2 * K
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
            w, h = (2.6 * K, 3.4 * K) if len(o["text"]) == 1 else (9.3 * K, 3.2 * K)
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
            assert p_box(anch, bx) <= 9.5 + 1e-6, f"{n} anchor dist {p_box(anch, bx):.3f} > 9.5"
        for j in range(i + 1, len(all_lbls)):
            lg = box_box(bx, all_lbls[j][1])
            min_label_gap = min(min_label_gap, lg)
            assert lg >= 2.1 - 1e-6, f"label gap {n} vs {all_lbls[j][0]} = {lg:.3f} < 2.1"

    return all_lbls, round(min_stroke_gap, 3), round(min_label_gap, 3)


def build():
    L = 60.0   # longer side (mm)
    W = 30.0   # shorter side (mm), in HP
    phi = 30.0 # given inclination of shorter side AB with VP
    theta = math.degrees(math.acos(W / L))  # 60.0° derived inclination with HP

    x1, x2, x3 = 0.0, 76.0, 152.0
    front = 18.0  # assumed distance of side AB from VP (mm)

    # Stage 1: thin rectangle 60 x 30 flat on HP, shorter side ab perp to VP
    a = [x1, -front]
    b = [x1, -front - W]
    c = [x1 + L, -front - W]
    d = [x1 + L, -front]
    T1 = dict(a=a, b=b, c=c, d=d)
    apbp = [x1, 0.0]
    cpdp = [x1 + L, 0.0]

    # Stage 2: top view is a 30 x 30 square; tilt plane so FV = 60 mm true length
    a1 = [x2, -front]
    b1 = [x2, -front - W]
    c1 = [x2 + W, -front - W]
    d1 = [x2 + W, -front]
    T2 = dict(a=a1, b=b1, c=c1, d=d1)
    a1b1p = [x2, 0.0]
    c1d1p = [x2 + W, math.sqrt(L * L - W * W)]  # (x2 + 30, 51.9615)

    # Stage 3: redraw 30 x 30 square TV with shorter side a2b2 at phi = 30° below XY
    # Orientation matches faculty scan page 6: a2 upper-left, b2 lower-right, square down-left.
    a2 = [x3, -front]
    b2 = polar(a2, W, -phi)
    d2 = polar(a2, W, -phi - 90.0)
    c2 = polar(b2, W, -phi - 90.0)
    T3 = dict(a=a2, b=b2, c=c2, d=d2)
    O = [x3 - front / math.tan(math.radians(phi)), 0.0]

    F3 = {
        "a": [a2[0], 0.0],
        "b": [b2[0], 0.0],
        "c": [c2[0], c1d1p[1]],
        "d": [d2[0], c1d1p[1]],
    }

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

    # P1: Stage 1 TV true shape rectangle 60 x 30
    steps.append((
        "P1",
        "Assume plate flat on HP, shorter side ab perp to VP. Draw abcd (60 x 30 mm).",
        [
            line("s1_ab", a, b),
            line("s1_bc", b, c),
            line("s1_cd", c, d),
            line("s1_da", d, a),
            dot("a", a),
            dot("b", b),
            dot("c", c),
            dot("d", d),
            darken("s1_tv", [a, b, c, d], True),
            line("ext_a", a, [x1 - 9.0, a[1]]),
            line("ext_b", b, [x1 - 9.0, b[1]]),
            {"op": "dim", "name": "dim_ab", "from": R2([x1 - 7.0, a[1]]), "to": R2([x1 - 7.0, b[1]]), "text": "30", "align": "aligned"},
            line("ext_b_h", b, [b[0], b[1] - 11.0]),
            line("ext_c_h", c, [c[0], c[1] - 11.0]),
            {"op": "dim", "name": "dim_bc", "from": R2([b[0], b[1] - 9.0]), "to": R2([c[0], c[1] - 9.0]), "text": "60", "align": "aligned"},
        ],
    ))

    # P2: Stage 1 FV on XY
    steps.append((
        "P2",
        "Project up to XY to get a'b' and c'd'. Darken this front view on XY.",
        [
            line("p1_ab", a, [x1, 6.0]),
            line("p1_cd", d, [x1 + L, 6.0]),
            dot("a'b'", apbp),
            dot("c'd'", cpdp),
            darken("s1_fv", [apbp, cpdp], False),
        ],
    ))

    # P3: Stage 2 resting edge a1'b1' on XY, horizontals and vertical projector to a1, b1
    steps.append((
        "P3",
        "Stage 2: mark a1'b1' on XY and project down. Carry horizontals to get a1 and b1.",
        [
            dot("a1'b1'", a1b1p),
            line("p2_ab", a1b1p, [x2, b1[1] - 4.0]),
            line("h12_ad", d, [d1[0] + 4.0, a1[1]]),
            line("h12_bc", c, [c1[0] + 4.0, b1[1]]),
            dot("a1", a1),
            dot("b1", b1),
        ],
    ))

    # P4: Stage 2 TV square 30 x 30
    steps.append((
        "P4",
        "Cut 30 mm arcs from a1 and b1 to locate d1 and c1. Darken square a1b1c1d1.",
        [
            arc("s2_arc_d", a1, W, 0.0, half=9.0, measure=(a1, b1), keep_open=True),
            arc("s2_arc_c", b1, W, 0.0, half=9.0, measure=(a1, b1), keep_open=False),
            dot("d1", d1),
            dot("c1", c1),
            line("s2_dc", d1, c1),
            darken("s2_tv", [a1, b1, c1, d1], True),
        ],
    ))

    # P5: Project c1d1 up, compass transfer R=60 mm from Stage 1 FV
    steps.append((
        "P5",
        "Project c1d1 up. From a1'b1', cut R=60 mm arc (a'c') to mark c1'd1'.",
        [
            line("p2_cd", c1, [c1d1p[0], c1d1p[1] + 5.0]),
            arc("s2_arc_tl", a1b1p, L, theta, half=7.0, measure=(apbp, cpdp)),
            dot("c1'd1'", c1d1p),
        ],
    ))

    # P6: Darken Stage 2 FV, measure theta with protractor (symbol only!)
    steps.append((
        "P6",
        "Join and darken a1'b1'-c1'd1'. Measure inclination θ with the protractor.",
        [
            line("s2_fv_line", a1b1p, c1d1p),
            darken("s2_fv", [a1b1p, c1d1p], False),
            protractor("p_theta", a1b1p, 0, round(theta, 2)),
            angle("theta", a1b1p, 0, round(theta, 2), 10.0, "θ"),
        ],
    ))

    # P7: Stage 3 reference line at 30° below XY, mark a2 and b2
    ref_len = dist(O, b2) + 8.0
    steps.append((
        "P7",
        "Stage 3: from O on XY, draw a 30° line below XY. Mark a2 and b2, 30 mm apart.",
        [
            dot("O", O),
            protractor("p_phi", O, 0, -phi),
            line("s3_ref", O, polar(O, ref_len, -phi)),
            dot("a2", a2),
            arc("s3_arc_b", a2, W, -phi, half=8.0, measure=(a1, b1)),
            dot("b2", b2),
            angle("phi", O, -phi, 0, 13.0, "φ=30°"),
        ],
    ))

    # P8: Redraw 30 x 30 square a2b2c2d2 on a2b2 (all 3 compass cuts consecutive keep_open!)
    steps.append((
        "P8",
        "Draw the 30 mm square a2b2c2d2 perpendicular to a2b2 using compass arcs. Darken.",
        [
            protractor("p_sq_a", a2, -phi, -phi - 90.0),
            line("s3_ad_guide", a2, polar(a2, W + 4.0, -phi - 90.0)),
            arc("s3_arc_d", a2, W, -phi - 90.0, half=8.0, measure=(a1, b1), keep_open=True),
            arc("s3_arc_c_b", b2, W, -phi - 90.0, half=8.0, measure=(a1, b1), keep_open=True),
            arc("s3_arc_c_d", d2, W, -phi, half=8.0, measure=(a1, b1), keep_open=False),
            dot("d2", d2),
            dot("c2", c2),
            line("s3_bc", b2, c2),
            line("s3_dc", d2, c2),
            darken("s3_tv", [a2, b2, c2, d2], True),
        ],
    ))

    # P9: Project up from Stage 3 and across from Stage 2
    steps.append((
        "P9",
        "Project up from Stage 3 and across from Stage 2 to mark a2', b2', c2' and d2'.",
        [
            line("h23_cd", c1d1p, [b2[0] + 4.0, c1d1p[1]]),
            line("p3_a", a2, [a2[0], 6.0]),
            line("p3_b", b2, [b2[0], 6.0]),
            line("p3_d", d2, [d2[0], c1d1p[1] + 5.0]),
            line("p3_c", c2, [c2[0], c1d1p[1] + 5.0]),
            dot("a2'", F3["a"]),
            dot("b2'", F3["b"]),
            dot("c2'", F3["c"]),
            dot("d2'", F3["d"]),
        ],
    ))

    # B7: Final FV
    steps.append((
        "B7",
        "Join and darken a2'b2'c2'd2'. Side a2'b2' lies on XY; plane is at 60° to HP.",
        [darken("s3_fv", [F3["a"], F3["b"], F3["c"], F3["d"]], True)],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    all_lbls, min_sg, min_lg = place_labels(steps)

    # ---------- Independent 3D Verification ----------
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in "abcd"}
    e_ab = math.dist(P["a"], P["b"])
    e_bc = math.dist(P["b"], P["c"])
    e_cd = math.dist(P["c"], P["d"])
    e_da = math.dist(P["d"], P["a"])

    def vsub(p, q):
        return (p[0] - q[0], p[1] - q[1], p[2] - q[2])

    def vdot(u, v):
        return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]

    def vcross(u, v):
        return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])

    u = vsub(P["b"], P["a"])
    v = vsub(P["d"], P["a"])
    w = vsub(P["c"], P["b"])
    z_vec = vsub(P["c"], P["d"])
    n = vcross(u, v)
    n_len = math.sqrt(vdot(n, n))
    coplanar = abs(vdot(n, vsub(P["c"], P["a"]))) < 1e-6
    right_angles = (
        abs(vdot(u, v)) < 1e-6
        and abs(vdot(u, w)) < 1e-6
        and abs(vdot(z_vec, v)) < 1e-6
        and abs(vdot(z_vec, w)) < 1e-6
    )
    plane_to_hp = math.degrees(math.acos(abs(n[2]) / n_len))

    # TV square check
    tv_sides = [dist(T3[p], T3[q]) for p, q in (("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"))]
    tv_diag = [dist(T3["a"], T3["c"]), dist(T3["b"], T3["d"])]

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
    # Given top-left (~3.25 x 1.65 at buff 0.30), STEPS top-right (3.10 x 2.10), RESULT bottom-right (~3.10 x 1.70)
    card_boxes_mm = {
        "Given": scene_box_mm(-6.85, 2.00, -3.50, 3.72),
        "STEPS": scene_box_mm(3.70, 1.58, 6.82, 3.72),
        "RESULT": scene_box_mm(3.70, -3.72, 6.82, -1.95),
    }
    card_hits = []
    all_segs = [sg for o in acts for sg in segments(o)]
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
    # Check angle label bbox distance to its own arc <= 9.0 mm (matches qc.py)
    angle_arc_dist_ok = True
    angle_arc_dists = {}
    for o in acts:
        if o["op"] == "angle":
            w_a, h_a = (2.6 * K, 3.4 * K) if len(o["text"]) == 1 else (9.3 * K, 3.2 * K)
            bx_a = box(o["label_at"], w_a, h_a)
            d_arc = min(seg_box(p, q, bx_a) for p, q in segments(o))
            angle_arc_dists[o["name"]] = round(d_arc, 2)
            if d_arc > 9.0:
                angle_arc_dist_ok = False
                print(f"WARN: angle {o['name']} label bbox dist from arc = {d_arc:.2f} mm > 9.0")

    checks = {
        "rect_60x30": (
            abs(e_ab - W) < 1e-6
            and abs(e_cd - W) < 1e-6
            and abs(e_bc - L) < 1e-6
            and abs(e_da - L) < 1e-6
            and right_angles
            and coplanar
        ),
        "ab_in_HP": abs(P["a"][2]) < 1e-9 and abs(P["b"][2]) < 1e-9,
        "ab_to_VP_30": abs(abs(ang(T3["a"], T3["b"])) - phi) < 1e-6,
        "tv_square_30x30": (
            all(abs(s - W) < 1e-6 for s in tv_sides)
            and all(abs(d - W * math.sqrt(2)) < 1e-6 for d in tv_diag)
        ),
        "plane_to_HP_60": abs(plane_to_hp - 60.0) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
        "compass_measures_ok": compass_ok,
        "only_given_dims": set(dim_texts) <= {"60", "30"},
        "dim_aligned_ok": dim_aligned_ok,
        "angle_labels_ok": angle_texts == {"theta": "θ", "phi": "φ=30°"} and angle_arc_dist_ok,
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
        import textwrap
        lines = textwrap.wrap(txt, width=52)
        assert len(lines) <= 2, f"{sid} exceeds 2 lines at wrap=52: {lines}"

    verified = {
        "schema_version": "1.0",
        "id": "ex5_q06",
        "exercise": "Ex.5",
        "question": 6,
        "tag": "q06",
        "kind": "planes",
        "route": "PLANE_RECT_HP",
        "title": "Projections of planes, Q6",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": PROBLEM_TEXT,
        "given": {
            "length": 60,
            "width": 30,
            "phi": 30,
        },
        "given_lines": [
            "Rectangle 60 x 30 mm",
            "Shorter side AB in HP",
            "AB at 30° to VP",
            "TV is a 30 mm square",
        ],
        "derived": {
            "theta": round(theta, 2),
            "phi": 30.0,
        },
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'd2'",
            "TV: a2b2c2d2 (square)",
            "AB in HP, 30° to VP",
            "Plane ≈60° to HP",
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
            "status": "MATCH",
            "note": (
                "Method, stage order, and labels compared by eye with page 6 of q5_reference.pdf. "
                "Distance of side AB from VP (18 mm) is not given and is assumed. "
                "Theta (60.0°) is derived via R=60 mm arc from Stage 1 FV and shown as symbol θ on the drawing."
            ),
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "checks": checks,
    }
    meta = {
        "min_stroke_gap_mm": min_sg,
        "min_label_gap_mm": min_lg,
        "scene_bounds": [round(sx_min, 3), round(sy_min, 3), round(sx_max, 3), round(sy_max, 3)],
        "assumed_distances_mm": {
            "stage1_ab_front_of_vp": front,
            "stage2_offset_x": x2,
            "stage3_a2_x": x3,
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
        f"# Ex.5 Q{v['question']:02d} — Projections of planes\n\n"
        f"STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY\n\n"
        f"## 1. Given & Required\n{v['problem_text']}\n\n"
        + "\n".join("- " + ln for ln in v["given_lines"])
        + "\n\nRequired: front view, top view, and inclination of the plane with HP (derived θ = 60.0°).\n"
        "Assumed distances: side AB is 18 mm in front of VP; Stage 2 at x = 76 mm; Stage 3 vertex a2 at x = 152 mm.\n\n"
        "## 2. Verified Coordinates & Step Order\n"
        "| Point | x | y |\n|---|---|---|\n"
        f"{pts}\n\n"
        "Compass transfers: `s2_arc_d`/`s2_arc_c` R=30 mm from `a1b1`; "
        "`s2_arc_tl` R=60 mm from `a'b'-c'd'`; `s3_arc_b`/`s3_arc_d`/`s3_arc_c_b`/`s3_arc_c_d` R=30 mm from `a1b1`.\n\n"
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
    out_dir = ROOT / "problems" / "ex5" / "q06"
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
