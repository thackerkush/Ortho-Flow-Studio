#!/usr/bin/env python3
"""Ex.5 Q4 projection-of-planes pack generator (PLANE_EDGE_VP).

First Angle, mm, XY-relative (+y above XY).
Writes ONLY problems/ex5/q04/{verified.json,spec.md,ref.png}.
Does NOT touch any shared files (_index.json, ex5_steps.json, tokens.py, etc.).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import textwrap

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "problems" / "ex5" / "q04"

# Layout parameters (tuned to keep figure + labels + cards clear on 14.22 x 8.0 canvas)
BASE_SCALE = 0.056
SCALE = 0.043
ORIGIN = [-5.88, -2.35]
K = BASE_SCALE / SCALE  # label-size factor relative to Manim font sizes measured at 0.056

# Exact geometry parameters (mm)
DIAM = 80.0
R = DIAM / 2.0
FRONT = 5.0        # given: straight edge 5 mm in front of VP
THETA = 45.0       # given: straight edge inclined at 45° to HP
PHI = 30.0         # given: surface inclined at 30° to VP
Z_A = 13.0         # assumed: lowest end A is 13 mm above HP (keeps entire Stage 3 FV & θ=45° clear above XY)
X1 = 0.0
X2 = 58.0
X3 = 132.0
N_CURVE = 33       # dense polyline sampling for smooth exact arcs/ellipses

COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "e": "#7C3AED",
    "O": "#D97706",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05

PROBLEM_TEXT = (
    "A semicircular plate of 80 mm diameter has its straight edge parallel to and "
    "5 mm in front of the V.P. and inclined at 45° to the H.P. The surface of the "
    "plate makes an angle of 30° with the V.P. Draw its projections."
)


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


def dot(name, at):
    return {"op": "dot", "name": name, "label": name, "at": R2(at), "color": COL[name[0]]}


def polyline(name, pts, cls="two_h", closed=False):
    return {"op": "polyline", "name": name, "points": [R2(p) for p in pts], "class": cls, "closed": closed}


def arc(name, c, r, mid, half=7, measure=None, keep_open=False):
    rr = round(float(r), 2)
    extra = {}
    if measure is not None:
        mf, mt = R2(measure[0]), R2(measure[1])
        opening = dist(mf, mt)
        assert abs(opening - rr) <= 0.05, f"{name}: rounded opening {opening:.4f} != radius {rr:.2f}"
        extra = {"measure": {"from": mf, "to": mt}, "keep_open": keep_open}
    return {
        **extra,
        "op": "arc",
        "name": name,
        "centre": R2(c),
        "radius": rr,
        "start_deg": round(mid - half, 2),
        "end_deg": round(mid + half, 2),
        "class": "two_h",
        "tool": "compass",
    }


def protractor(name, v, s, e):
    return {"op": "protractor", "name": name, "vertex": R2(v), "start_deg": round(s, 2), "end_deg": round(e, 2)}


def angle(key, v, s, e, r, text):
    return {"op": "angle", "name": key, "vertex": R2(v), "start_deg": round(s, 2), "end_deg": round(e, 2), "radius": round(r, 2), "text": text}


def darken(name, pts, closed=True):
    return {"op": "darken", "name": name, "points": [R2(p) for p in pts], "closed": closed}


def segments(o):
    k = o["op"]
    if k in ("line", "dim"):
        return [(o["from"], o["to"])]
    if k in ("darken", "polyline"):
        p = list(o["points"])
        if o.get("closed", False) and len(p) >= 2:
            p = p + [p[0]]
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
    # Fast AABB reject with 2.11 mm padding for quick clearance filtering
    minx, maxx = (a[0], b[0]) if a[0] < b[0] else (b[0], a[0])
    if maxx < bx[0] - 2.15 or minx > bx[2] + 2.15:
        return 99.0
    miny, maxy = (a[1], b[1]) if a[1] < b[1] else (b[1], a[1])
    if maxy < bx[1] - 2.15 or miny > bx[3] + 2.15:
        return 99.0
    cs = [(bx[0], bx[1]), (bx[2], bx[1]), (bx[2], bx[3]), (bx[0], bx[3])]
    edges = list(zip(cs, cs[1:] + cs[:1]))
    if p_box(a, bx) == 0 or p_box(b, bx) == 0 or any(cross(a, b, c, d) for c, d in edges):
        return 0.0
    return min(min(p_box(a, bx), p_box(b, bx)), min(p_seg(c, a, b) for c in cs))


def dim_box(o):
    """Bounding box for aligned dim label (vertical labels are rotated 90°)."""
    is_vert = abs(o["to"][0] - o["from"][0]) < 1e-9
    n_ch = max(1, len(str(o["text"])))
    if is_vert:
        # rotated 90 deg: height is text length, width is font height
        w = 2.6 * K
        h = (2.15 * n_ch + 0.6) * K
    else:
        w = (2.15 * n_ch + 0.6) * K
        h = 2.6 * K
    return box(o["label_at"], w, h)


def place_labels(steps):
    acts = [o for _, _, al in steps for o in al]
    segs = [(o["name"], sg) for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []

    def ok(bx, c, anchor, skip_names=()):
        if any(seg_box(p, q, bx) < 2.1 for nm, (p, q) in segs if nm not in skip_names):
            return False
        if any(p_box(d, bx) - DOT_R * K < 2.1 for d in dots):
            return False
        if any(box_box(bx, o) < 2.1 for o in placed):
            return False
        if anchor is not None:
            for nm, (p, q) in segs:
                if nm in skip_names:
                    continue
                if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q):
                    return False
        return True

    def search(origin, w, h, anchor, label, extra_filter=None, max_edge_dist=9.5):
        # Pre-filter to strokes near the anchor for instant search
        pad = max_edge_dist + max(w, h) + 4.0
        ox0, oy0 = origin[0] - pad, origin[1] - pad
        ox1, oy1 = origin[0] + pad, origin[1] + pad
        near_segs = [
            (nm, (p, q)) for nm, (p, q) in segs
            if max(p[0], q[0]) >= ox0 and min(p[0], q[0]) <= ox1
            and max(p[1], q[1]) >= oy0 and min(p[1], q[1]) <= oy1
        ]
        near_dots = [d for d in dots if ox0 <= d[0] <= ox1 and oy0 <= d[1] <= oy1]
        near_placed = [ob for ob in placed if ob[2] >= ox0 and ob[0] <= ox1 and ob[3] >= oy0 and ob[1] <= oy1]

        def ok_near(bx, c):
            if any(seg_box(p, q, bx) < 2.1 for _, (p, q) in near_segs):
                return False
            if any(p_box(d, bx) - DOT_R * K < 2.1 for d in near_dots):
                return False
            if any(box_box(bx, ob) < 2.1 for ob in near_placed):
                return False
            if anchor is not None:
                for _, (p, q) in near_segs:
                    if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q):
                        return False
            return True

        cands = [polar(origin, r / 2, t) for r in range(6, 48) for t in range(0, 360, 5)]
        for c in cands:
            if extra_filter is not None and not extra_filter(c):
                continue
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > max_edge_dist:
                continue
            if ok_near(bx, c):
                placed.append(bx)
                return R2(c)
        # Fine Cartesian fallback for tight pockets (0.2 mm grid)
        max_r = max_edge_dist + max(w, h) * 0.5 + 0.5
        best = (-1.0, None, None)
        ix_lo, ix_hi = int((origin[0] - max_r) * 5), int((origin[0] + max_r) * 5)
        iy_lo, iy_hi = int((origin[1] - max_r) * 5), int((origin[1] + max_r) * 5)
        fine = []
        for ix in range(ix_lo, ix_hi + 1):
            for iy in range(iy_lo, iy_hi + 1):
                c = (ix / 5.0, iy / 5.0)
                if extra_filter is not None and not extra_filter(c):
                    continue
                bx = box(c, w, h)
                ed = p_box(anchor, bx) if anchor is not None else 0.0
                if anchor is not None and ed > max_edge_dist:
                    continue
                if ok_near(bx, c):
                    fine.append((dist(origin, c), c, bx))
        if fine:
            _, c, bx = min(fine, key=lambda x: x[0])
            placed.append(bx)
            return R2(c)
        raise SystemExit(f"no clear label position for {label} near {origin} (w={w:.2f}, h={h:.2f})")

    # Fixed-position texts (X, Y)
    for o in acts:
        if o["op"] == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx) for _, (p, q) in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append(bx)

    # Aligned dims (vertical left of line, horizontal above line)
    for o in acts:
        if o["op"] == "dim":
            is_vert = abs(o["to"][0] - o["from"][0]) < 1e-9
            if is_vert:
                mid_y = (o["from"][1] + o["to"][1]) / 2.0
                if o["name"] == "dim_front":
                    # 5 mm gap is narrower than label + 2*2.1 mm clearance; place cleanly left of XY start
                    cand_xs = [o["from"][0] - d for d in [5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0]]
                    cand_ys = [mid_y, mid_y - 3.5, mid_y - 4.0, mid_y - 4.5, mid_y - 5.0]
                    found = None
                    for cy in cand_ys:
                        for cx in cand_xs:
                            o["label_at"] = R2([cx, cy])
                            bx = dim_box(o)
                            # Anchor on dim line closest to label
                            t = max(0.0, min(1.0, (cy - o["from"][1]) / (o["to"][1] - o["from"][1])))
                            ay = o["from"][1] + t * (o["to"][1] - o["from"][1])
                            ax = o["from"][0]
                            # Sightline must not cross any other stroke
                            sight_ok = all(
                                nm == o["name"] or not cross((cx, cy), (ax, ay), p, q)
                                for nm, (p, q) in segs
                            )
                            if sight_ok and ok(bx, (cx, cy), None):
                                found = bx
                                break
                        if found:
                            break
                    if found is None:
                        raise SystemExit(f"no clear dim position for {o['name']}")
                    placed.append(found)
                else:
                    o["label_at"] = R2([o["from"][0] - 4.2 * K, mid_y])
                    bx = dim_box(o)
                    if not ok(bx, o["label_at"], None):
                        # nudge left slightly if needed
                        for dx in (4.5, 5.0, 5.5, 6.0):
                            o["label_at"] = R2([o["from"][0] - dx * K, mid_y])
                            bx = dim_box(o)
                            if ok(bx, o["label_at"], None):
                                break
                    assert ok(bx, o["label_at"], None), f"dim {o['name']} not clear at {o['label_at']}"
                    placed.append(bx)
            else:
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 3.6 * K])
                bx = dim_box(o)
                assert ok(bx, o["label_at"], None), f"dim {o['name']} not clear at {o['label_at']}"
                placed.append(bx)

    # Angle labels (no leaders, strictly inside swept sector near arc)
    for o in acts:
        if o["op"] == "angle":
            t_str = o["text"]
            # Estimate width/height for e.g. "φ=30°", "θ=45°"
            w = (2.15 * len(t_str) + 0.5) * K
            h = 3.1 * K
            v, r0 = o["vertex"], o["radius"]
            s_deg, e_deg = o["start_deg"], o["end_deg"]
            grid = []
            mid_a = (s_deg + e_deg) / 2.0
            for r_step in range(int((r0 + 2.5) * 2), int((r0 + 18.0) * 2) + 1):
                rr = r_step / 2.0
                for a_step in range(int(s_deg * 2) + 2, int(e_deg * 2) - 1):
                    aa = a_step / 2.0
                    c = polar(v, rr, aa)
                    grid.append((abs(rr - r0 - 7.5) + abs(aa - mid_a) / 5.0, c))
            found = False
            for _, c in sorted(grid, key=lambda x: x[0]):
                bx = box(c, w, h)
                # distance from bbox to arc of radius r0 around v (inside sector)
                arc_pt = polar(v, r0, ang(v, c))
                if p_box(arc_pt, bx) > 9.0:
                    continue
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append(bx)
                    found = True
                    break
            assert found, f"no clear angle label for {o['name']} ({t_str})"

    # Point labels (most crowded dots first)
    crowd = lambda o: -sum(1 for _, (p, q) in segs if p_seg(o["at"], p, q) < 8)
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
        t = o["label"]
        w = (CH_W * sum(ch.isalnum() for ch in t) + PRIME_W * t.count("'")) * K
        h = LBL_H * K
        o["label_at"] = search(o["at"], w, h, o["at"], t)

    # Final independent audit of every placed label
    min_gap = 999.0
    for o in acts:
        k = o["op"]
        if k == "dot":
            t = o["label"]
            w = (CH_W * sum(ch.isalnum() for ch in t) + PRIME_W * t.count("'")) * K
            bx = box(o["label_at"], w, LBL_H * K)
            edge_d = p_box(o["at"], bx)
            assert edge_d <= 9.5 + 1e-6, f"{t} too far from dot: {edge_d:.2f} mm"
            sg = min(seg_box(p, q, bx) for _, (p, q) in segs)
            min_gap = min(min_gap, sg)
            assert sg >= 2.1 - 1e-6, f"{t} stroke gap {sg:.3f} < 2.1"
        elif k == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            sg = min(seg_box(p, q, bx) for _, (p, q) in segs)
            assert sg >= 2.05 - 1e-6, f"text {o['name']} gap {sg:.3f} < 2.05"
    return round(min_gap, 3)


def build():
    cp, sp = math.cos(math.radians(PHI)), math.sin(math.radians(PHI))
    ct, st = math.cos(math.radians(THETA)), math.sin(math.radians(THETA))
    u = (ct, st)          # along straight edge a2' -> e2' (+45°)
    w = (st, -ct)         # perpendicular bulge DOWN-RIGHT (-45°), direct 45° CW rotation of Stage 2 FV

    # Parameter angles psi in [-90, +90] (5 key points at -90, -45, 0, +45, +90)
    psis_key = {"a": -90.0, "b": -45.0, "c": 0.0, "d": 45.0, "e": 90.0}
    psis_dense = [-90.0 + 180.0 * i / (N_CURVE - 1) for i in range(N_CURVE)]

    # Stage 1 FV: true semicircle, straight edge vertical at x = X1, bottom at Z_A
    m1 = [X1, Z_A + R]
    F1 = {k: [X1 + R * math.cos(math.radians(p)), Z_A + R + R * math.sin(math.radians(p))] for k, p in psis_key.items()}
    F1_curve = [[X1 + R * math.cos(math.radians(p)), Z_A + R + R * math.sin(math.radians(p))] for p in psis_dense]

    # Stage 1 TV: horizontal line at y = -FRONT
    T1 = {k: [F1[k][0], -FRONT] for k in "abcde"}

    # Stage 2 TV: tilted down-right at PHI = 30° from (X2, -FRONT)
    T2 = {k: [X2 + (F1[k][0] - X1) * cp, -FRONT - (F1[k][0] - X1) * sp] for k in "abcde"}

    # Stage 2 FV: vertical projectors from Stage 2 TV, horizontal from Stage 1 FV
    m2 = [X2, Z_A + R]
    F2 = {k: [T2[k][0], F1[k][1]] for k in "abcde"}
    F2_curve = [[X2 + R * math.cos(math.radians(p)) * cp, Z_A + R + R * math.sin(math.radians(p))] for p in psis_dense]

    # Stage 3 FV: straight edge a2'e2' at THETA = 45°, semi-ellipse bulging UP-LEFT (along w)
    a3 = [X3, Z_A]
    m3 = [a3[0] + R * u[0], a3[1] + R * u[1]]
    O3 = [X3 - Z_A * ct / st, 0.0]

    def f3_pt(psi_deg):
        along = R * math.sin(math.radians(psi_deg))
        perp = R * math.cos(math.radians(psi_deg)) * cp
        return [m3[0] + along * u[0] + perp * w[0], m3[1] + along * u[1] + perp * w[1]]

    F3 = {k: f3_pt(p) for k, p in psis_key.items()}
    F3_curve = [f3_pt(p) for p in psis_dense]

    # Stage 3 TV: vertical projectors from Stage 3 FV, horizontal from Stage 2 TV
    T3 = {k: [F3[k][0], T2[k][1]] for k in "abcde"}
    T3_curve = [[f3_pt(p)[0], -FRONT - R * math.cos(math.radians(p)) * sp] for p in psis_dense]

    # Bounds for reference lines
    xl = X1 - 9.5
    xr = max(F3["e"][0], max(p[0] for p in F3_curve)) + 8.0
    y_bot = -FRONT - R * sp - 6.0
    y_top = Z_A + DIAM + 4.0

    # Key distances for compass transfers
    d_ae_bd = dist(T1["a"], T1["b"])
    d_ae_c = dist(T1["a"], T1["c"])
    d_m_a = dist(F2["a"], m2)
    d_a_b = dist(F2["a"], F2["b"])
    d_m_b = dist(m2, F2["b"])
    d_m_c = dist(m2, F2["c"])
    d_a_c = dist(F2["a"], F2["c"])

    # Step texts (each <= 2 lines at wrap=52)
    steps = []
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", [xl, 0.0], [xr, 0.0], "xy"),
            {"op": "text", "name": "X", "text": "X", "at": R2([xl - 4.5, 0.0])},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xr + 4.5, 0.0])},
        ],
    ))
    steps.append((
        "P1",
        "Assume plate || VP, edge vertical. Draw a'e' = 80 mm and the semicircle.",
        [
            line("s1_ae", F1["a"], F1["e"]),
            dot("a'", F1["a"]),
            dot("e'", F1["e"]),
            line("ext_a80", F1["a"], [X1 - 9.0, F1["a"][1]]),
            line("ext_e80", F1["e"], [X1 - 9.0, F1["e"][1]]),
            {"op": "dim", "name": "dim_diam", "from": R2([X1 - 7.0, F1["a"][1]]), "to": R2([X1 - 7.0, F1["e"][1]]), "text": "80", "align": "aligned"},
            polyline("s1_semi_2h", F1_curve, cls="two_h", closed=False),
        ],
    ))
    steps.append((
        "P2",
        "Divide the semicircle into 4 equal parts at b', c', d'. Darken the front view.",
        [
            line("s1_mb", m1, F1["b"]),
            line("s1_mc", m1, F1["c"]),
            line("s1_md", m1, F1["d"]),
            dot("b'", F1["b"]),
            dot("c'", F1["c"]),
            dot("d'", F1["d"]),
            polyline("s1_fv", F1_curve, cls="hb", closed=True),
        ],
    ))
    steps.append((
        "P3",
        "Project down to a line 5 mm below XY to get ae, bd, c. Darken the top view.",
        [
            line("locus_5", [xl, -FRONT], [xr - 2.0, -FRONT]),
            line("p1_ae", F1["a"], T1["a"]),
            line("p1_bd", F1["b"], T1["b"]),
            line("p1_c", F1["c"], T1["c"]),
            {"op": "dim", "name": "dim_front", "from": R2([X1 - 7.0, -FRONT]), "to": R2([X1 - 7.0, 0.0]), "text": "5", "align": "aligned"},
            dot("ae", T1["a"]),
            dot("bd", T1["b"]),
            dot("c", T1["c"]),
            darken("s1_tv", [T1["a"], T1["c"]], False),
        ],
    ))
    steps.append((
        "P4",
        "Stage 2: from a1e1, draw a 30° line below XY. Transfer ae-bd and ae-c.",
        [
            dot("a1e1", T2["a"]),
            protractor("p_phi", T2["a"], 0.0, -PHI),
            line("s2_tv_line", T2["a"], polar(T2["a"], R + 12.0, -PHI)),
            arc("s2_arc_bd", T2["a"], d_ae_bd, -PHI, half=8, measure=(T1["a"], T1["b"])),
            dot("b1d1", T2["b"]),
            arc("s2_arc_c", T2["a"], d_ae_c, -PHI, half=8, measure=(T1["a"], T1["c"])),
            dot("c1", T2["c"]),
            darken("s2_tv", [T2["a"], T2["c"]], False),
            angle("phi", T2["a"], -PHI, 0.0, 42.0, "φ=30°"),
        ],
    ))
    steps.append((
        "P5",
        "Project up from stage 2 and across from stage 1 to mark a1' to e1'.",
        [
            line("p2_ae", T2["a"], [X2, F1["e"][1] + 2.5]),
            line("p2_bd", T2["b"], [T2["b"][0], F1["d"][1] + 2.5]),
            line("p2_c", T2["c"], [T2["c"][0], F1["c"][1] + 2.5]),
            line("h12_a", F1["a"], F2["a"]),
            line("h12_b", F1["b"], F2["b"]),
            line("h12_c", F1["c"], F2["c"]),
            line("h12_d", F1["d"], F2["d"]),
            line("h12_e", F1["e"], F2["e"]),
            dot("a1'", F2["a"]),
            dot("b1'", F2["b"]),
            dot("c1'", F2["c"]),
            dot("d1'", F2["d"]),
            dot("e1'", F2["e"]),
        ],
    ))
    steps.append((
        "P6",
        "Join a1'-e1' with a smooth semi-ellipse. Darken edge a1'e1' and the curve.",
        [
            polyline("s2_fv_2h", F2_curve, cls="two_h", closed=False),
            polyline("s2_fv", F2_curve, cls="hb", closed=True),
        ],
    ))
    steps.append((
        "P7",
        "Stage 3: draw a 45° line from XY. Mark a2', midpoint, and e2' by compass.",
        [
            protractor("p_theta", O3, 0.0, THETA),
            line("s3_line", O3, polar(O3, dist(O3, F3["e"]) + 7.0, THETA)),
            line("h23_a", F2["a"], F3["a"]),
            dot("a2'", F3["a"]),
            arc("s3_arc_m", F3["a"], d_m_a, THETA, half=7, measure=(F2["a"], m2), keep_open=True),
            arc("s3_arc_e", m3, d_m_a, THETA, half=7, measure=(F2["a"], m2)),
            dot("e2'", F3["e"]),
            angle("theta", O3, 0.0, THETA, 22.0, "θ=45°"),
        ],
    ))
    steps.append((
        "P8",
        "Cut arcs from a2', midpoint, and e2' using stage 2 FV to get b2', c2', d2'.",
        [
            arc("s3_arc_b_a", F3["a"], d_a_b, ang(F3["a"], F3["b"]), half=7, measure=(F2["a"], F2["b"]), keep_open=True),
            arc("s3_arc_d_e", F3["e"], d_a_b, ang(F3["e"], F3["d"]), half=7, measure=(F2["a"], F2["b"])),
            arc("s3_arc_b_m", m3, d_m_b, ang(m3, F3["b"]), half=7, measure=(m2, F2["b"]), keep_open=True),
            arc("s3_arc_d_m", m3, d_m_b, ang(m3, F3["d"]), half=7, measure=(m2, F2["b"])),
            dot("b2'", F3["b"]),
            dot("d2'", F3["d"]),
            arc("s3_arc_c_m", m3, d_m_c, ang(m3, F3["c"]), half=7, measure=(m2, F2["c"])),
            arc("s3_arc_c_a", F3["a"], d_a_c, ang(F3["a"], F3["c"]), half=7, measure=(F2["a"], F2["c"])),
            dot("c2'", F3["c"]),
        ],
    ))
    steps.append((
        "P9",
        "Join a2'-e2' with a smooth semi-ellipse. Darken the final front view.",
        [
            polyline("s3_fv_2h", F3_curve, cls="two_h", closed=False),
            polyline("s3_fv", F3_curve, cls="hb", closed=True),
        ],
    ))
    steps.append((
        "P10",
        "Project down from stage 3 and across from stage 2 to get a2 to e2.",
        [
            line("p3_a", F3["a"], T3["a"]),
            line("p3_b", F3["b"], T3["b"]),
            line("p3_c", F3["c"], T3["c"]),
            line("p3_d", F3["d"], T3["d"]),
            line("p3_e", F3["e"], T3["e"]),
            line("h23_bd", T2["b"], [T3["d"][0] + 4.0, T2["b"][1]]),
            line("h23_c", T2["c"], [T3["c"][0] + 4.0, T2["c"][1]]),
            dot("a2", T3["a"]),
            dot("b2", T3["b"]),
            dot("c2", T3["c"]),
            dot("d2", T3["d"]),
            dot("e2", T3["e"]),
        ],
    ))
    steps.append((
        "B7",
        "Join a2-e2 with a smooth semi-ellipse. Darken the final top view.",
        [
            polyline("s3_tv_2h", T3_curve, cls="two_h", closed=False),
            polyline("s3_tv", T3_curve, cls="hb", closed=True),
        ],
    ))

    # Validate step wrapping (<= 2 lines at wrap=52)
    step_texts = {sid: stxt for sid, stxt, _ in steps}
    wrap_counts = {sid: len(textwrap.wrap(stxt, width=52)) for sid, stxt, _ in steps}
    assert all(c <= 2 for c in wrap_counts.values()), f"Step wrapped > 2 lines: {wrap_counts}"

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    min_label_gap = place_labels(steps)

    # Independent 3D geometric verification (from final views T3 and F3)
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in "abcde"}
    M3 = tuple((P["a"][i] + P["e"][i]) / 2.0 for i in range(3))
    u3 = [P["e"][i] - P["a"][i] for i in range(3)]
    v3 = [P["c"][i] - M3[i] for i in range(3)]
    n3 = [
        u3[1] * v3[2] - u3[2] * v3[1],
        u3[2] * v3[0] - u3[0] * v3[2],
        u3[0] * v3[1] - u3[1] * v3[0],
    ]
    n_len = math.hypot(*n3)
    radii_3d = {k: math.dist(P[k], M3) for k in "abcde"}
    coplanar = {k: abs(sum((P[k][i] - M3[i]) * n3[i] for i in range(3))) / n_len for k in "abcde"}
    sector_angles = []
    for p1, p2 in (("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")):
        r1 = [P[p1][i] - M3[i] for i in range(3)]
        r2 = [P[p2][i] - M3[i] for i in range(3)]
        cos_a = sum(r1[i] * r2[i] for i in range(3)) / (math.hypot(*r1) * math.hypot(*r2))
        sector_angles.append(math.degrees(math.acos(max(-1.0, min(1.0, cos_a)))))
    ae_dx, ae_dy, ae_dz = u3
    ae_to_hp_3d = math.degrees(math.atan2(abs(ae_dz), math.hypot(ae_dx, ae_dy)))
    plane_to_vp_3d = math.degrees(math.acos(abs(n3[1]) / n_len))

    # Compass opening check across all arcs
    compass_ok = True
    for _, _, al in steps:
        for o in al:
            if o["op"] == "arc" and "measure" in o:
                mf, mt = o["measure"]["from"], o["measure"]["to"]
                if abs(dist(mf, mt) - o["radius"]) > 0.05:
                    compass_ok = False

    # Extent check (mm and scene units)
    all_pts = []
    for _, _, al in steps:
        for o in al:
            for p, q in segments(o):
                all_pts.extend([p, q])
            if o["op"] == "dot":
                all_pts.extend([o["at"], o["label_at"]])
            if o["op"] == "text":
                all_pts.append(o["at"])
            if o["op"] in ("dim", "angle"):
                all_pts.append(o["label_at"])
    xmin_mm = min(p[0] for p in all_pts)
    xmax_mm = max(p[0] for p in all_pts)
    ymin_mm = min(p[1] for p in all_pts)
    ymax_mm = max(p[1] for p in all_pts)

    def to_scene(p):
        return (ORIGIN[0] + p[0] * SCALE, ORIGIN[1] + p[1] * SCALE)

    s_xmin, s_ymin = to_scene((xmin_mm, ymin_mm))
    s_xmax, s_ymax = to_scene((xmax_mm, ymax_mm))
    in_canvas = (s_xmin >= -6.95 and s_xmax <= 6.95 and s_ymin >= -3.85 and s_ymax <= 3.85)
    # Approximate UI card exclusion zones in scene units
    clear_given = not (s_xmin < -3.70 and s_ymax > 1.95)
    clear_step = not (s_xmax > 3.60 and s_ymax > 1.50)
    clear_result = not (s_xmax > 3.45 and s_ymin < -1.95)

    checks = {
        "diameter_80": abs(math.dist(P["a"], P["e"]) - DIAM) < 1e-6,
        "semicircle_r40": all(abs(r - R) < 1e-6 for r in radii_3d.values()),
        "coplanar": all(d < 1e-6 for d in coplanar.values()),
        "equal_45_sectors": all(abs(a - 45.0) < 1e-6 for a in sector_angles),
        "edge_5_from_vp": abs(P["a"][1] - FRONT) < 1e-9 and abs(P["e"][1] - FRONT) < 1e-9,
        "edge_45_to_hp": abs(ae_to_hp_3d - THETA) < 1e-6 and abs(ang(F3["a"], F3["e"]) - THETA) < 1e-6,
        "plane_30_to_vp": abs(plane_to_vp_3d - PHI) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > 0 for p in P.values()),
        "compass_openings_ok": compass_ok,
        "labels_clear_min_2_1mm": min_label_gap >= 2.1,
        "steps_fit_2_lines": all(c <= 2 for c in wrap_counts.values()),
        "in_canvas_and_clear_cards": in_canvas and clear_given and clear_step and clear_result,
    }
    checks["pass"] = all(checks.values())

    verified = {
        "schema_version": "1.0",
        "id": "ex5_q04",
        "exercise": "Ex.5",
        "question": 4,
        "tag": "q04",
        "kind": "planes",
        "route": "PLANE_EDGE_VP",
        "title": "Projections of planes, Q4",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": PROBLEM_TEXT,
        "given": {"diameter": 80, "front": 5, "theta": 45, "phi": 30},
        "given_lines": [
            "Semicircle, dia = 80 mm",
            "Straight edge || VP, 5 mm front",
            "Straight edge at 45° to HP",
            "Surface at 30° to VP",
        ],
        "derived": {
            "radius": 40,
            "theta": 45,
            "phi": 30,
            "semi_minor_fv": round(R * cp, 2),
            "tv_depth_from_edge": round(R * sp, 2),
        },
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'd2'e2'",
            "TV: a2b2c2d2e2",
            "AE || VP, 45° to HP",
            "Surface 30° to VP",
        ],
        "frame_path": [sid for sid, _, _ in steps],
        "steps": [{"id": sid, "actions": al} for sid, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": round(xmin_mm - 2.0, 2),
                "xmax": round(xmax_mm + 2.0, 2),
                "ymin": round(ymin_mm - 2.0, 2),
                "ymax": round(ymax_mm + 2.0, 2),
            },
        },
        "faculty_sheet": {
            "status": "MATCH",
            "note": (
                "Matches page 4 of q5_reference.pdf method: 4 equal angular divisions (a-b-c-d-e), "
                "straight edge vertical on left in Stage 1/2, Stage 2 TV tilted 30° below XY, "
                "Stage 3 FV directly rotated 45° clockwise above XY (equivalent valid symmetry "
                "without mirror flip; faculty scan shows the reflected up-left bulge), final TV below. "
                "Faculty sheet wrote c1' at the top vertex of Stage 2 FV; labeled correctly as e1'."
            ),
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "checks": checks,
    }

    scene_bounds = {
        "xmin": round(s_xmin, 3),
        "xmax": round(s_xmax, 3),
        "ymin": round(s_ymin, 3),
        "ymax": round(s_ymax, 3),
        "clear_given": clear_given,
        "clear_step": clear_step,
        "clear_result": clear_result,
        "min_label_gap_mm": min_label_gap,
    }
    return verified, step_texts, scene_bounds


def write_spec(v, st, path):
    def names(al):
        return ", ".join(o["name"] for o in al)

    rows = "\n".join(f"| {s['id']} | {st[s['id']]} | {names(s['actions'])} |" for s in v["steps"])
    pts = "\n".join(f"| {k} | {p[0]} | {p[1]} |" for k, p in v["coordinates_mm_xy_relative"].items())
    txt = f"""# Ex.5 Q04 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view and top view. Height of the lower end A above HP is not given; assumed as {Z_A:.0f} mm (straight edge vertical in Stage 1/2, tilted 45° in Stage 3).

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
{pts}

Semicircle divided into 4 equal angular parts (45° each: a, b, c, d, e), matching `q5_reference.pdf` page 4. Smooth arcs and semi-ellipses use 33-point exact `polyline` actions. Compass transfer openings are stored in `verified.json`.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: {"; ".join(v['result_lines'])}

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {{from, to}}: open the compass
  on those two points (highlight that edge briefly), carry it to `centre` without changing the opening, then cut.
  `keep_open: true`: the next arc uses the same opening, so carry it straight there and do not measure again.
- `polyline` dense list of points along exact arc/ellipse, `class` (`two_h` | `hb`), `closed` (`false` | `true`).
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
"""
    path.write_bytes(txt.encode("utf-8"))


def plot(v, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Rectangle

    fig, ax = plt.subplots(figsize=(19, 11), dpi=100)
    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                ax.plot(*zip(o["from"], o["to"]), color="#1E293B" if o["class"] == "xy" else "#94A3B8", lw=1.8 if o["class"] == "xy" else 0.8)
            elif k == "polyline":
                p = list(o["points"])
                if o.get("closed", False) and len(p) >= 2:
                    p = p + [p[0]]
                ax.plot(*zip(*p), color="#0F172A" if o["class"] == "hb" else "#94A3B8", lw=2.2 if o["class"] == "hb" else 0.9, zorder=3 if o["class"] == "hb" else 1)
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else [])
                ax.plot(*zip(*p), color="#0F172A", lw=2.2, zorder=3)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex"))
                r = o["radius"]
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=o["start_deg"], theta2=o["end_deg"], color="#7C3AED" if k == "angle" else "#D97706", lw=1.2 if k == "angle" else 0.9))
            elif k == "dim":
                ax.annotate("", o["to"], o["from"], arrowprops=dict(arrowstyle="<->", lw=0.8, shrinkA=0, shrinkB=0))
                ax.text(*o["label_at"], o["text"], rotation=90 if abs(o["from"][0] - o["to"][0]) < 1e-9 else 0, ha="center", va="center", fontsize=11)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=6.5, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=11)
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=12)

    # Lightly show canvas bounds & card zones in mm as faint dashed reference
    def rect_mm(sx0, sy0, sx1, sy1, label, col):
        mx0, my0 = (sx0 - ORIGIN[0]) / SCALE, (sy0 - ORIGIN[1]) / SCALE
        mw, mh = (sx1 - sx0) / SCALE, (sy1 - sy0) / SCALE
        ax.add_patch(Rectangle((mx0, my0), mw, mh, fill=False, ec=col, ls="--", lw=0.7, alpha=0.5))
        ax.text(mx0 + mw / 2, my0 + mh / 2, label, color=col, alpha=0.5, ha="center", va="center", fontsize=9)

    rect_mm(-7.11, -4.0, 7.11, 4.0, "", "#CBD5E1")
    rect_mm(-6.81, 2.05, -3.70, 3.70, "GIVEN", "#0284C7")
    rect_mm(3.71, 1.60, 6.81, 3.70, "STEP", "#7C3AED")
    rect_mm(3.56, -3.70, 6.81, -2.05, "RESULT", "#0F172A")

    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(v["title"])
    mx_min, my_min = (-7.11 - ORIGIN[0]) / SCALE, (-4.0 - ORIGIN[1]) / SCALE
    mx_max, my_max = (7.11 - ORIGIN[0]) / SCALE, (4.0 - ORIGIN[1]) / SCALE
    ax.set_xlim(mx_min - 3, mx_max + 3)
    ax.set_ylim(my_min - 3, my_max + 3)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    v, st, bounds = build()
    (OUT_DIR / "verified.json").write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    write_spec(v, st, OUT_DIR / "spec.md")
    if "--no-png" not in sys.argv:
        plot(v, OUT_DIR / "ref.png")
    print("ID:", v["id"])
    print("SCALE:", SCALE, "ORIGIN:", ORIGIN)
    print("EXTENT_MM:", v["layout"]["extent_mm"])
    print("SCENE_BOUNDS:", bounds)
    print("CHECKS:", json.dumps(v["checks"], indent=2))
    print("STEPS_ENTRY:", json.dumps({"q04": st}, indent=2, ensure_ascii=False))
    print("INDEX_ENTRY:", json.dumps({
        "id": v["id"],
        "question": v["question"],
        "route": v["route"],
        "status": v["status"],
        "qc_pass": v["checks"]["pass"],
        "faculty_sheet": v["faculty_sheet"]["status"],
    }))
    return 0 if v["checks"]["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
