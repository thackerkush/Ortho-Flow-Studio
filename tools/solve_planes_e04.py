#!/usr/bin/env python3
"""Ex.5 Extra 4 projection-of-planes pack generator (PLANE_EXTRA_TRUE_SHAPE).

First Angle, mm, XY-relative (+y above XY).
ONLY writes problems/ex5/e04/{verified.json,spec.md,ref.png}.
Does NOT touch shared files (_index.json, tools/step_text/ex5_steps.json).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "problems" / "ex5" / "e04"

# Layout parameters (tuned to keep >=0.2u clear of GIVEN/STEP/RESULT cards and canvas edges)
SCALE = 0.036
ORIGIN = [-3.65, -0.10]
K = 0.056 / SCALE

COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "e": "#7C3AED",
    "f": "#0D9488",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05  # mm at SCALE=0.056

# Canvas & card guard rects in Manim units (from .agent/skills/orthoflow/core/style_tokens.json)
CANVAS = (-7.11, -4.0, 7.11, 4.0)
CARD_RECTS = {
    "GIVEN": (-7.11, 1.95, -3.70, 4.0),
    "STEP": (3.65, 1.55, 7.11, 4.0),
    "RESULT": (3.65, -4.0, 7.11, -1.95),
}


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
    assert measure is None or abs(dist(*measure) - r) < 1e-6, f"{name}: measured length differs from radius"
    extra = {} if measure is None else {"measure": {"from": R2(measure[0]), "to": R2(measure[1])}, "keep_open": keep_open}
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
    return {"op": "angle", "name": key, "vertex": R2(v), "start_deg": s, "end_deg": e, "radius": r, "text": text}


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


def to_manim(pt_mm):
    return (ORIGIN[0] + pt_mm[0] * SCALE, ORIGIN[1] + pt_mm[1] * SCALE)


def box_mm_to_manim(bx):
    x1, y1 = to_manim((bx[0], bx[1]))
    x2, y2 = to_manim((bx[2], bx[3]))
    return (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))


def rect_inside_canvas(r, margin=0.05):
    return (
        r[0] >= CANVAS[0] + margin
        and r[1] >= CANVAS[1] + margin
        and r[2] <= CANVAS[2] - margin
        and r[3] <= CANVAS[3] - margin
    )


def rects_overlap(a, b):
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


def place_labels(steps):
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []

    def ok(bx, c, anchor):
        if any(seg_box(p, q, bx) < 2.1 for p, q in segs):
            return False
        if any(p_box(d, bx) - DOT_R * K < 2.1 for d in dots):
            return False
        if any(box_box(bx, o) < 2.1 for o in placed):
            return False
        if anchor is not None:
            for p, q in segs:
                if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q):
                    return False
        rm = box_mm_to_manim(bx)
        if not rect_inside_canvas(rm, margin=0.08):
            return False
        if any(rects_overlap(rm, cr) for cr in CARD_RECTS.values()):
            return False
        return True

    def search(origin, w, h, anchor, label):
        cands = [polar(origin, r / 2, t) for r in range(6, 51) for t in range(0, 360, 5)]
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 12.5:
                continue
            if ok(bx, c, anchor):
                placed.append(bx)
                return R2(c)
        raise SystemExit(f"no clear label position for {label}")

    # Fixed-position texts must clear every stroke >= 2.05 mm
    for o in acts:
        if o["op"] == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append(box(o["at"], CH_W * K, LBL_H * K))

    # Fixed-position dims (supports vertical, horizontal, and arbitrary aligned angle)
    for o in acts:
        if o["op"] == "dim":
            p1, p2 = o["from"], o["to"]
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            L = math.hypot(dx, dy)
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            if abs(dx) < 1e-9:
                o["label_at"] = R2([p1[0] - 4.0 * K, my])
                bx = box(o["label_at"], 2.7 * K, 3.9 * K)
            elif abs(dy) < 1e-9:
                # Always ABOVE horizontal dim line
                o["label_at"] = R2([mx, p1[1] + 3.8 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            else:
                side = float(o.get("_label_side", -1.0))
                nx, ny = -dy / L * side, dx / L * side
                o["label_at"] = R2([mx + nx * 5.2 * K, my + ny * 5.2 * K])
                bx = box(o["label_at"], 4.7 * K, 4.7 * K)
            o.pop("_label_side", None)
            placed.append(bx)

    # Angle labels (strictly inside sector, clear of strokes/dots/labels)
    for o in acts:
        if o["op"] == "angle":
            w, h = (2.6, 3.4) if len(o["text"]) == 1 else (9.3, 3.2)
            w, h = w * K, h * K
            v, r0 = o["vertex"], o["radius"]
            grid = []
            for i in range(-120, 121):
                for j in range(-120, 121):
                    c = [v[0] + i / 4, v[1] + j / 4]
                    rr = dist(v, c)
                    a = ang(v, c)
                    if r0 + 2.0 <= rr <= r0 + 22.0 and o["start_deg"] < a < o["end_deg"]:
                        score = abs(rr - r0 - 7.5) + abs(a - (o["start_deg"] + o["end_deg"]) / 2) / 15.0
                        grid.append((score, c))
            for _, c in sorted(grid):
                bx = box(c, w, h)
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append(bx)
                    break
            assert "label_at" in o, f"no clear angle label for {o['name']}"

    # Dot labels: most crowded first
    crowd = lambda o: -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 8)
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
        t = o["label"]
        w = CH_W * sum(ch.isalnum() for ch in t) + PRIME_W * t.count("'")
        o["label_at"] = search(o["at"], w * K, LBL_H * K, o["at"], t)

    # Verify minimum clearance summary
    all_lbls = []
    for o in acts:
        k = o["op"]
        if k == "dot":
            t = o["label"]
            w = (CH_W * sum(ch.isalnum() for ch in t) + PRIME_W * t.count("'")) * K
            h = LBL_H * K
            all_lbls.append((o["name"], box(o["label_at"], w, h), o["at"]))
        elif k == "angle":
            w, h = ((2.6, 3.4) if len(o["text"]) == 1 else (9.3, 3.2))
            all_lbls.append((o["name"], box(o["label_at"], w * K, h * K), None))
        elif k == "text":
            all_lbls.append((o["name"], box(o["at"], CH_W * K, LBL_H * K), None))
        elif k == "dim":
            p1, p2 = o["from"], o["to"]
            if abs(p2[0] - p1[0]) < 1e-9:
                all_lbls.append((o["name"], box(o["label_at"], 2.7 * K, 3.9 * K), None))
            elif abs(p2[1] - p1[1]) < 1e-9:
                all_lbls.append((o["name"], box(o["label_at"], 4.7 * K, 3.3 * K), None))
            else:
                all_lbls.append((o["name"], box(o["label_at"], 4.7 * K, 4.7 * K), None))

    min_stroke_gap = 1e9
    min_dot_gap = 1e9
    min_lbl_gap = 1e9
    max_anchor_dist = 0.0
    for nm, bx, anch in all_lbls:
        sg = min(seg_box(p, q, bx) for p, q in segs)
        dg = min(p_box(d, bx) - DOT_R * K for d in dots)
        if nm not in ("X", "Y"):
            min_stroke_gap = min(min_stroke_gap, sg)
        min_dot_gap = min(min_dot_gap, dg)
        if anch is not None:
            max_anchor_dist = max(max_anchor_dist, p_box(anch, bx))
    for i in range(len(all_lbls)):
        for j in range(i + 1, len(all_lbls)):
            min_lbl_gap = min(min_lbl_gap, box_box(all_lbls[i][1], all_lbls[j][1]))
    return {
        "min_stroke_gap_mm": round(min_stroke_gap, 2),
        "min_dot_gap_mm": round(min_dot_gap, 2),
        "min_label_gap_mm": round(min_lbl_gap, 2),
        "max_anchor_dist_mm": round(max_anchor_dist, 2),
    }


def check_bounds_and_cards(steps):
    acts = [o for _, _, al in steps for o in al]
    hits = []
    oob = []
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


def build(qtext):
    side = 40.0
    theta = 45.0
    half_flat = side * math.sin(math.radians(60.0))  # 20*sqrt(3) = 34.641016 mm

    # Stage 1: TV is a regular hexagon of side 40 mm with sides bc, ef parallel to XY
    # Assumed: top flat edge ef at y = -11.00 mm (clear of XY)
    ef_dist_vp = 11.0
    yc = ef_dist_vp + half_flat  # 45.641016 mm
    a = [0.0, -yc]
    b = [side / 2.0, -yc - half_flat]
    c = [1.5 * side, -yc - half_flat]
    d = [2.0 * side, -yc]
    e = [1.5 * side, -yc + half_flat]
    f = [side / 2.0, -yc + half_flat]
    T1 = {"a": a, "b": b, "c": c, "d": d, "e": e, "f": f}

    # Front View (edge view): perpendicular to VP, inclined at theta=45 deg to HP, corner A on HP
    tan_t = math.tan(math.radians(theta))
    cos_t = math.cos(math.radians(theta))
    F1 = {k: [T1[k][0], T1[k][0] * tan_t] for k in T1}

    # Stage 2: Rebat edge-view FV horizontally onto XY starting at a1' = (x2, 0)
    # Using compass transfer of distances a'->b'f', a'->c'e', a'->d'
    x2 = 96.0
    r_bf = dist(F1["a"], F1["b"])  # 28.284271 mm
    r_ce = dist(F1["a"], F1["c"])  # 84.852814 mm
    r_d = dist(F1["a"], F1["d"])   # 113.137085 mm

    F2 = {
        "a": [x2, 0.0],
        "b": [x2 + r_bf, 0.0],
        "c": [x2 + r_ce, 0.0],
        "d": [x2 + r_d, 0.0],
        "e": [x2 + r_ce, 0.0],
        "f": [x2 + r_bf, 0.0],
    }

    # True shape: drop verticals from F2 and draw horizontals from T1
    T2 = {k: [F2[k][0], T1[k][1]] for k in T1}

    # Extent of XY line
    xyl, xyr = [-10.0, 0.0], [T2["d"][0] + 10.0, 0.0]

    # Dimension for GIVEN side bc = 40 mm (below bc, label strictly ABOVE dim line)
    dim_y = b[1] - 10.5
    ext_y = dim_y - 2.2

    steps = []
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", xyl, xyr, "xy"),
            {"op": "text", "name": "X", "text": "X", "at": [-14.5, 0.0]},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xyr[0] + 4.5, 0.0])},
        ],
    ))

    steps.append((
        "P1",
        "Below XY, draw horizontal side bc = 40 mm and mark b and c.",
        [
            line("s1_bc", b, c),
            dot("b", b),
            dot("c", c),
            line("ext_b", b, [b[0], ext_y]),
            line("ext_c", c, [c[0], ext_y]),
            {
                "op": "dim",
                "name": "dim_side",
                "from": R2([b[0], dim_y]),
                "to": R2([c[0], dim_y]),
                "text": "40",
                "align": "aligned",
            },
        ],
    ))

    steps.append((
        "P2",
        "At b and c, set 120° outward. Cut 40 mm arcs to mark a and d.",
        [
            protractor("p_b", b, 0, 120),
            line("s1_ba", b, a),
            arc("s1_arc_a", b, side, ang(b, a), half=8, measure=(b, c), keep_open=True),
            dot("a", a),
            protractor("p_c", c, 180, 60),
            line("s1_cd", c, d),
            arc("s1_arc_d", c, side, ang(c, d), half=8, measure=(b, c), keep_open=True),
            dot("d", d),
        ],
    ))

    steps.append((
        "P3",
        "At a and d, set 120°. Mark f and e 40 mm away; darken abcdef.",
        [
            protractor("p_a", a, -60, 60),
            line("s1_af", a, f),
            arc("s1_arc_f", a, side, ang(a, f), half=8, measure=(b, c), keep_open=True),
            dot("f", f),
            protractor("p_d", d, -120, 120),
            line("s1_de", d, e),
            arc("s1_arc_e", d, side, ang(d, e), half=8, measure=(b, c), keep_open=False),
            dot("e", e),
            line("s1_fe", f, e),
            darken("s1_tv", [a, b, c, d, e, f]),
        ],
    ))

    steps.append((
        "P4",
        "Project up from a, bf, ce, d. From a' on XY draw a 45° line.",
        [
            line("p1_a", a, [a[0], 5.0]),
            line("p1_bf", b, [f[0], F1["b"][1] + 5.0]),
            line("p1_ce", c, [e[0], F1["c"][1] + 5.0]),
            line("p1_d", d, [d[0], F1["d"][1] + 5.0]),
            dot("a'", F1["a"]),
            protractor("p_theta", F1["a"], 0, theta),
            line("s1_fv_ray", F1["a"], polar(F1["a"], r_d + 6.0, theta)),
            angle("theta", F1["a"], 0, theta, 18.0, "θ=45°"),
        ],
    ))

    steps.append((
        "P5",
        "Mark b'f', c'e', d' on the 45° line and darken the edge view.",
        [
            dot("b'f'", F1["b"]),
            dot("c'e'", F1["c"]),
            dot("d'", F1["d"]),
            darken("s1_fv", [F1["a"], F1["d"]], False),
        ],
    ))

    steps.append((
        "P6",
        "Mark a1' on XY. Transfer a'b'f', a'c'e', a'd' onto XY with arcs.",
        [
            dot("a1'", F2["a"]),
            arc("s2_arc_bf", F2["a"], r_bf, 0, half=8, measure=(F1["a"], F1["b"])),
            dot("b1'f1'", F2["b"]),
            arc("s2_arc_ce", F2["a"], r_ce, 0, half=8, measure=(F1["a"], F1["c"])),
            dot("c1'e1'", F2["c"]),
            arc("s2_arc_d", F2["a"], r_d, 0, half=8, measure=(F1["a"], F1["d"])),
            dot("d1'", F2["d"]),
            darken("s2_fv", [F2["a"], F2["d"]], False),
        ],
    ))

    steps.append((
        "P7",
        "Project across from a to f and drop verticals from a1' to d1'.",
        [
            line("h12_a", d, [T2["d"][0] + 4.0, a[1]]),
            line("h12_b", c, [T2["c"][0] + 4.0, b[1]]),
            line("h12_f", e, [T2["e"][0] + 4.0, f[1]]),
            line("p2_a", F2["a"], [F2["a"][0], T2["a"][1] - 4.0]),
            line("p2_bf", F2["b"], [F2["b"][0], T2["b"][1] - 4.0]),
            line("p2_ce", F2["c"], [F2["c"][0], T2["c"][1] - 4.0]),
            line("p2_d", F2["d"], [F2["d"][0], T2["d"][1] - 4.0]),
        ],
    ))

    steps.append((
        "P8",
        "Mark intersections a1, b1, c1, d1, e1, f1.",
        [
            dot("a1", T2["a"]),
            dot("b1", T2["b"]),
            dot("c1", T2["c"]),
            dot("d1", T2["d"]),
            dot("e1", T2["e"]),
            dot("f1", T2["f"]),
        ],
    ))

    steps.append((
        "B7",
        "Join and darken a1b1c1d1e1f1 for the true shape.",
        [
            darken("s2_ts", [T2["a"], T2["b"], T2["c"], T2["d"], T2["e"], T2["f"]]),
        ],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    lbl_stats = place_labels(steps)

    # Override theta label_at to match approved placement
    for _, _, al in steps:
        for o in al:
            if o["op"] == "angle" and o["name"] == "theta":
                o["label_at"] = [29.35, 5.5]
    oob, card_hits = check_bounds_and_cards(steps)

    # Independent 3D verification (surface perpendicular to VP at 45 deg to HP, corner A on HP)
    P = {k: (T1[k][0], -T1[k][1], F1[k][1]) for k in T1}
    tv_sides = [dist(T1[p], T1[q]) for p, q in ("ab", "bc", "cd", "de", "ef", "fa")]
    ts_horiz_sides = [dist(T2["b"], T2["c"]), dist(T2["e"], T2["f"])]
    ts_incl_sides = [dist(T2[p], T2[q]) for p, q in ("ab", "cd", "de", "fa")]
    expected_incl = math.hypot((side / 2.0) / cos_t, half_flat)
    expected_width = 2.0 * side / cos_t
    expected_horiz = side / cos_t
    true_3d_horiz = [math.dist(P["b"], P["c"]), math.dist(P["e"], P["f"])]
    true_3d_incl = [math.dist(P[p], P[q]) for p, q in ("ab", "cd", "de", "fa")]

    # Compass opening verification (<= 0.05 mm)
    max_compass_err = 0.0
    for _, _, al in steps:
        for o in al:
            if o["op"] == "arc" and "measure" in o:
                m = o["measure"]
                err = abs(dist(m["from"], m["to"]) - o["radius"])
                max_compass_err = max(max_compass_err, err)

    checks = {
        "tv_sides_40": all(abs(e - side) < 1e-6 for e in tv_sides),
        "tv_two_sides_parallel_xy": abs(b[1] - c[1]) < 1e-9 and abs(e[1] - f[1]) < 1e-9,
        "a_on_hp": abs(P["a"][2]) < 1e-9,
        "fv_edge_view_45": all(abs(F1[k][1] - F1[k][0] * tan_t) < 1e-6 for k in F1),
        "ts_matches_3d_horiz": all(abs(a_ - b_) < 1e-6 for a_, b_ in zip(ts_horiz_sides, true_3d_horiz)),
        "ts_matches_3d_incl": all(abs(a_ - b_) < 1e-6 for a_, b_ in zip(ts_incl_sides, true_3d_incl)),
        "ts_width_exact": abs(dist(T2["a"], T2["d"]) - expected_width) < 1e-6,
        "ts_horiz_side_exact": all(abs(s_ - expected_horiz) < 1e-6 for s_ in ts_horiz_sides),
        "ts_incl_side_exact": all(abs(s_ - expected_incl) < 1e-6 for s_ in ts_incl_sides),
        "ts_height_exact": abs((T2["e"][1] - T2["c"][1]) - 2.0 * half_flat) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
        "compass_openings_exact": max_compass_err <= 0.05,
        "inside_canvas": len(oob) == 0,
        "clear_of_cards": len(card_hits) == 0,
        "step_count_ok": len(steps) <= 12,
        "step_lines_ok": all(len(t) <= 95 for _, t, _ in steps),
    }
    checks["pass"] = all(checks.values())

    verified = {
        "schema_version": "1.0",
        "id": "ex5_e04",
        "exercise": "Ex.5",
        "question": "Extra 4",
        "tag": "e04",
        "kind": "planes",
        "route": "PLANE_EXTRA_TRUE_SHAPE",
        "title": "Projections of planes, Extra 4",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": qtext,
        "given": {"tv_side": 40, "theta": 45, "two_sides_parallel_xy": True, "corner_on_hp": True},
        "given_lines": [
            "TV: reg. hexagon, side 40 mm",
            "Two sides || to XY-line",
            "Surface ⊥ VP, θ = 45° to HP",
            "Corner A on HP",
        ],
        "derived": {
            "theta": 45.0,
            "tv_width_across_corners_mm": round(2.0 * side, 2),
            "tv_height_across_flats_mm": round(2.0 * half_flat, 2),
            "true_shape_length_a1d1_mm": round(expected_width, 2),
            "true_shape_height_mm": round(2.0 * half_flat, 2),
            "true_shape_horiz_side_mm": round(expected_horiz, 2),
            "true_shape_incl_side_mm": round(expected_incl, 2),
            "fv_edge_length_mm": round(r_d, 2),
            "d_height_mm": round(F1["d"][1], 2),
        },
        "assumed": {
            "stage1_ef_front_of_vp_mm": ef_dist_vp,
            "stage1_center_front_of_vp_mm": round(yc, 2),
            "stage2_a1_x_mm": x2,
        },
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "True shape: a1b1c1d1e1f1",
            "Elongated hexagon",
            f"a1d1 = {round(expected_width, 2)} mm",
            f"b1c1 = e1f1 = {round(expected_horiz, 2)} mm",
        ],
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": -18.0,
                "xmax": round(xyr[0] + 8.0, 2),
                "ymin": round(ext_y - 4.0, 2),
                "ymax": round(F1["d"][1] + 8.0, 2),
            },
        },
        "faculty_sheet": {
            "status": "DERIVED",
            "note": "First-angle true-shape determination via edge-view rebatment onto XY starting at a1' = (96, 0). Compass transfers match edge-view lengths within <= 0.05 mm.",
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "label_stats": lbl_stats,
        "max_compass_err_mm": round(max_compass_err, 4),
        "checks": checks,
    }
    return verified, {i: t for i, t, _ in steps}, oob, card_hits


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
        ax.add_patch(Rectangle((x0, y0), w, h, facecolor="#F5F3FF" if cname == "STEP" else "#F8FAFC",
                               edgecolor="#7C3AED" if cname == "STEP" else "#0284C7", lw=1.0, ls="--", alpha=0.6))
        ax.text(x0 + w / 2, y0 + h / 2, cname, ha="center", va="center", fontsize=11, color="#64748B", alpha=0.8)

    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                ax.plot(*zip(o["from"], o["to"]),
                        color="#1E293B" if o["class"] == "xy" else "#94A3B8",
                        lw=1.6 if o["class"] == "xy" else 0.8)
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else [])
                ax.plot(*zip(*p), color="#0F172A", lw=2.2)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex"))
                r = o["radius"]
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=o["start_deg"], theta2=o["end_deg"],
                                 color="#7C3AED" if k == "angle" else "#D97706", lw=1.2))
            elif k == "dim":
                p1, p2 = o["from"], o["to"]
                ax.annotate("", p2, p1, arrowprops=dict(arrowstyle="<->", lw=0.8, shrinkA=0, shrinkB=0, color="#64748B"))
                rot = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
                if rot > 90:
                    rot -= 180
                elif rot <= -90:
                    rot += 180
                ax.text(*o["label_at"], o["text"], rotation=rot, ha="center", va="center", fontsize=10)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=6, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=10,
                        color="#7C3AED" if k == "angle" else "#111827")
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=11)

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
    return f"""# Ex.5 Extra 4 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: true shape of the object.
Result: elongated symmetrical hexagon `a1b1c1d1e1f1`:
- Length across corners `a1d1` = {v['derived']['true_shape_length_a1d1_mm']} mm (`80 / cos 45°`)
- Height across flats = {v['derived']['true_shape_height_mm']} mm (`40√3`)
- Horizontal sides `b1c1 = e1f1` = {v['derived']['true_shape_horiz_side_mm']} mm (`40 / cos 45°`)
- Inclined sides `a1b1 = c1d1 = d1e1 = f1a1` = {v['derived']['true_shape_incl_side_mm']} mm

Distances from VP are not given; assumed values:
- Stage 1 top flat edge `ef` in front of VP: {v['assumed']['stage1_ef_front_of_vp_mm']} mm (centre at {v['assumed']['stage1_center_front_of_vp_mm']} mm in front of VP)
- Stage 2 rebatment origin `a1'` at x = {v['assumed']['stage2_a1_x_mm']} mm on XY

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
{pts}

Max compass `measure`/`radius` error: {v['max_compass_err_mm']} mm (tolerance <= 0.05 mm).

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: """ + "; ".join(v["result_lines"]) + """

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: horizontal dim label above line; vertical rotated left of line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. `measure` {from, to} opens compass on those two points; `keep_open: true` reuses opening.
- `darken` HB over listed points (closed or open).
- `angle` vertex, start_deg, end_deg, radius, text, label_at.
- `text` at.
"""


def main():
    qtext = (
        "The top view of a plane object is a regular hexagon of side 40 mm with two sides "
        "of the hexagon parallel to XY-line, when the surface of the object is perpendicular "
        "to the V.P., inclined at 45° to the HP, and with a corner on the HP. Determine the "
        "true shape of the object."
    )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    v, st, oob, card_hits = build(qtext)
    (OUT_DIR / "verified.json").write_text(json.dumps(v, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT_DIR / "spec.md").write_text(spec_md(v, st), encoding="utf-8")
    if "--no-png" not in sys.argv:
        plot(v, OUT_DIR / "ref.png")

    print("checks:", json.dumps(v["checks"], indent=2))
    print("label_stats:", v["label_stats"])
    print("max_compass_err_mm:", v["max_compass_err_mm"])
    if oob:
        print("OOB:", oob)
    if card_hits:
        print("CARD_HITS:", card_hits)

    steps_dict = {"e04": st}
    print("\nex5_steps.json[\"e04\"]:")
    print(json.dumps(steps_dict["e04"], indent=2, ensure_ascii=False))
    if not v["checks"]["pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
