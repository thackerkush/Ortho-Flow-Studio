#!/usr/bin/env python3
"""Ex.5 Q10 projection-of-planes pack generator (PLANE_SETSQUARE_VP).

First Angle, mm, XY-relative (+y above XY).
ONLY writes problems/ex5/q10/{verified.json,spec.md,ref.png}.
Does NOT touch shared files (_index.json, tools/step_text/ex5_steps.json).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "problems" / "ex5" / "q10"
SYLLABUS = ROOT / "docs" / "102es_syllabus_rules.txt"

# Layout parameters (tuned to keep clear of GIVEN/STEP/RESULT cards and canvas edges)
SCALE = 0.039
ORIGIN = [-3.05, -1.35]
K = 0.056 / SCALE

COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "O": "#D97706",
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


def angle_text_size(text):
    if len(text) == 1:
        return 2.6, 3.4
    if text in ("30°", "60°"):
        return 5.8, 3.2
    if text.startswith("θ"):
        return 8.9, 3.0
    return 9.3, 3.2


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
        cands = [polar(origin, r / 2, t) for r in range(6, 41) for t in range(0, 360, 5)]
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 9.5:
                continue
            if ok(bx, c, anchor):
                placed.append(bx)
                return R2(c)
        raise SystemExit(f"no clear label position for {label}")

    # Fixed-position texts (X, Y) must clear every stroke >= 2.05 mm
    for o in acts:
        if o["op"] == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append(box(o["at"], CH_W * K, LBL_H * K))

    # Fixed-position dims (strictly vertical or horizontal)
    for o in acts:
        if o["op"] == "dim":
            p1, p2 = o["from"], o["to"]
            if abs(p2[0] - p1[0]) < 1e-9:
                o["label_at"] = R2([p1[0] - 4.0 * K, (p1[1] + p2[1]) / 2])
                placed.append(box(o["label_at"], 2.7 * K, 3.9 * K))
            elif abs(p2[1] - p1[1]) < 1e-9:
                o["label_at"] = R2([(p1[0] + p2[0]) / 2, p1[1] + 3.6 * K])
                placed.append(box(o["label_at"], 4.7 * K, 3.3 * K))
            else:
                raise SystemExit(f"dim {o['name']} must be vertical or horizontal")

    # Angle labels (strictly inside sector, clear of strokes/dots/labels)
    for o in acts:
        if o["op"] == "angle":
            w, h = angle_text_size(o["text"])
            w, h = w * K, h * K
            v, r0 = o["vertex"], o["radius"]
            s_deg, e_deg = o["start_deg"], o["end_deg"]
            mid_deg = (s_deg + e_deg) / 2
            grid = []
            r_steps = int(round((9.0 - 1.5) / 0.5))
            for ri in range(r_steps + 1):
                rr = r0 + 1.5 + ri * 0.5
                a = s_deg + 2.0
                while a <= e_deg - 2.0 + 1e-6:
                    c = polar(v, rr, a)
                    score = abs(rr - r0 - 4.5) + abs(a - mid_deg) / 15.0
                    grid.append((score, c))
                    a += 1.0
            for _, c in sorted(grid):
                bx = box(c, w, h)
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append(bx)
                    break
            assert "label_at" in o, f"no clear angle label for {o['name']} (r={r0}, sector=[{s_deg},{e_deg}])"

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
            w, h = angle_text_size(o["text"])
            all_lbls.append((o["name"], box(o["label_at"], w * K, h * K), None))
        elif k == "text":
            all_lbls.append((o["name"], box(o["at"], CH_W * K, LBL_H * K), None))
        elif k == "dim":
            p1, p2 = o["from"], o["to"]
            if abs(p2[0] - p1[0]) < 1e-9:
                all_lbls.append((o["name"], box(o["label_at"], 2.7 * K, 3.9 * K), None))
            else:
                all_lbls.append((o["name"], box(o["label_at"], 4.7 * K, 3.3 * K), None))

    min_stroke_gap = 1e9
    min_dot_gap = 1e9
    min_lbl_gap = 1e9
    max_anchor_dist = 0.0
    max_angle_arc_gap = 0.0
    for nm, bx, anch in all_lbls:
        sg = min(seg_box(p, q, bx) for p, q in segs)
        dg = min(p_box(d, bx) - DOT_R * K for d in dots)
        if nm not in ("X", "Y"):
            min_stroke_gap = min(min_stroke_gap, sg)
        min_dot_gap = min(min_dot_gap, dg)
        if anch is not None:
            max_anchor_dist = max(max_anchor_dist, p_box(anch, bx))
    for o in acts:
        if o["op"] == "angle":
            arc_d = abs(dist(o["vertex"], o["label_at"]) - o["radius"])
            max_angle_arc_gap = max(max_angle_arc_gap, arc_d)
    for i in range(len(all_lbls)):
        for j in range(i + 1, len(all_lbls)):
            min_lbl_gap = min(min_lbl_gap, box_box(all_lbls[i][1], all_lbls[j][1]))
    return {
        "min_stroke_gap_mm": round(min_stroke_gap, 2),
        "min_dot_gap_mm": round(min_dot_gap, 2),
        "min_label_gap_mm": round(min_lbl_gap, 2),
        "max_anchor_dist_mm": round(max_anchor_dist, 2),
        "max_angle_arc_dist_mm": round(max_angle_arc_gap, 2),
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
    hyp = 80.0
    ang_a = 30.0
    ang_c = 60.0
    phi = 45.0
    theta = 30.0

    # Derived true lengths of the 30°-60°-90° set-square
    short_leg = hyp * math.sin(math.radians(ang_a))  # bc = 40.0 mm
    long_leg = hyp * math.cos(math.radians(ang_a))   # ab = 69.282032 mm
    alt = short_leg * math.cos(math.radians(ang_a))  # altitude from B to AC = 34.641016 mm
    am = long_leg * math.cos(math.radians(ang_a))    # 60.0 mm along AC from A

    # Assumed positions (mm, XY-relative)
    x1 = 0.0
    h0 = 10.0
    x2 = 54.0
    O_x = 104.0

    # Stage 1: true shape parallel to VP, hypotenuse a'c' vertical, b' at right
    A1 = [x1, h0]
    C1 = [x1, h0 + hyp]
    B1 = [x1 + alt, h0 + am]
    F1 = {"a": A1, "b": B1, "c": C1}
    T1 = {"ac": [x1, 0.0], "b": [B1[0], 0.0]}

    # Stage 2: TV inclined at phi = 45° downward from XY into 1st quadrant
    a1c1 = [x2, 0.0]
    b1 = polar(a1c1, alt, -phi)
    T2 = {"ac": a1c1, "b": b1}
    F2 = {
        "a": [x2, h0],
        "b": [b1[0], B1[1]],
        "c": [x2, h0 + hyp],
    }

    # Stage 3: redraw Stage 2 FV with hypotenuse a2'c2' at theta = 30° to XY
    # Matching q5_reference.pdf p.10: O on XY left of a2', b2' on upper side of a2'c2'
    O = [O_x, 0.0]
    ux, uy = math.cos(math.radians(theta)), math.sin(math.radians(theta))
    nx, ny = -uy, ux  # upper normal to a2'c2'
    d_O_a2 = h0 / uy  # 20.0 mm along 30° ray
    A3 = [O[0] + d_O_a2 * ux, h0]
    C3 = [A3[0] + hyp * ux, A3[1] + hyp * uy]
    proj_x = b1[0] - x2  # 24.494897 mm perpendicular offset of b1' from a1'c1'
    B3 = [A3[0] + am * ux + proj_x * nx, A3[1] + am * uy + proj_x * ny]
    F3 = {"a": A3, "b": B3, "c": C3}
    T3 = {
        "a": [A3[0], 0.0],
        "b": [B3[0], b1[1]],
        "c": [C3[0], 0.0],
    }

    r_a1b1 = dist(F2["a"], F2["b"])  # 64.807407 mm
    r_c1b1 = dist(F2["c"], F2["b"])  # 31.622777 mm

    xyl, xyr = [-12.0, 0.0], [C3[0] + 9.0, 0.0]
    dim1_x = x1 - 7.0
    ext1_x = x1 - 9.5

    steps = []
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", xyl, xyr, "xy"),
            {"op": "text", "name": "X", "text": "X", "at": R2([xyl[0] - 4.5, 0.0])},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xyr[0] + 4.5, 0.0])},
        ],
    ))

    steps.append((
        "P1",
        "Set-square || VP, longest side vertical. Draw a'c' = 80 mm above XY.",
        [
            line("s1_ac", A1, C1),
            dot("a'", A1),
            dot("c'", C1),
            line("ext_a80", A1, [ext1_x, A1[1]]),
            line("ext_c80", C1, [ext1_x, C1[1]]),
            {
                "op": "dim",
                "name": "dim_hyp",
                "from": R2([dim1_x, A1[1]]),
                "to": R2([dim1_x, C1[1]]),
                "text": "80",
                "align": "aligned",
            },
        ],
    ))

    steps.append((
        "P2",
        "At a' draw 30° ray and at c' draw 60° ray to meet at b'. Darken.",
        [
            protractor("p_s1_a", A1, 90, 60),
            line("s1_ab", A1, B1),
            angle("ang_30", A1, 60, 90, 22, "30°"),
            protractor("p_s1_c", C1, -90, -30),
            line("s1_cb", C1, B1),
            angle("ang_60", C1, -90, -30, 11, "60°"),
            dot("b'", B1),
            darken("s1_fv", [A1, B1, C1]),
        ],
    ))

    steps.append((
        "P3",
        "Project down to XY to get ac and b. Darken the top view on XY.",
        [
            line("p1_ac", A1, [x1, -4.5]),
            line("p1_b", B1, [B1[0], -4.5]),
            dot("ac", T1["ac"]),
            dot("b", T1["b"]),
            darken("s1_tv", [T1["ac"], T1["b"]], False),
        ],
    ))

    steps.append((
        "P4",
        "Stage 2: mark a1c1 on XY. Draw a 45° ray down into the 1st quadrant.",
        [
            dot("a1c1", a1c1),
            protractor("p_phi", a1c1, 0, -phi),
            line("s2_ray", a1c1, polar(a1c1, alt + 16.0, -phi)),
            angle("phi", a1c1, -phi, 0, 29, "φ=45°"),
        ],
    ))

    steps.append((
        "P5",
        "Cut arc R=ac-b from a1c1 to locate b1. Darken the top view line.",
        [
            arc("s2_arc_b", a1c1, alt, -phi, half=8, measure=(T1["ac"], T1["b"])),
            dot("b1", b1),
            darken("s2_tv", [a1c1, b1], False),
        ],
    ))

    steps.append((
        "P6",
        "Project up from stage 2 and across from stage 1 for a1', b1', c1'.",
        [
            line("p2_ac", a1c1, [x2, C1[1] + 4.0]),
            line("p2_b", b1, [b1[0], B1[1] + 4.0]),
            line("h12_a", A1, [x2 + 2.0, A1[1]]),
            line("h12_b", B1, [b1[0] + 2.0, B1[1]]),
            line("h12_c", C1, [x2 + 2.0, C1[1]]),
            dot("a1'", F2["a"]),
            dot("b1'", F2["b"]),
            dot("c1'", F2["c"]),
        ],
    ))

    steps.append((
        "P7",
        "Join and darken the foreshortened front view a1'b1'c1'.",
        [
            darken("s2_fv", [F2["a"], F2["b"], F2["c"]]),
        ],
    ))

    steps.append((
        "P8",
        "Stage 3: from O on XY draw a 30° line. Mark a2' and c2' = 80 mm.",
        [
            dot("O", O),
            protractor("p_theta", O, 0, theta),
            line("s3_ray", O, polar(O, d_O_a2 + hyp + 8.0, theta)),
            line("h23_a", F2["a"], [A3[0] + 2.0, A3[1]]),
            dot("a2'", A3),
            arc("s3_arc_c", A3, hyp, theta, half=6, measure=(F2["a"], F2["c"])),
            dot("c2'", C3),
            angle("theta", O, 0, theta, 32, "θ=30°"),
        ],
    ))

    steps.append((
        "P9",
        "Cut arcs R=a1'b1' from a2' and R=c1'b1' from c2' for b2'. Darken.",
        [
            arc("s3_arc_b_a", A3, r_a1b1, ang(A3, B3), half=7, measure=(F2["a"], F2["b"])),
            arc("s3_arc_b_c", C3, r_c1b1, ang(C3, B3), half=8, measure=(F2["c"], F2["b"])),
            dot("b2'", B3),
            darken("s3_fv", [A3, B3, C3]),
        ],
    ))

    steps.append((
        "P10",
        "Project down from stage 3 and across from b1 for a2, b2, c2.",
        [
            line("p3_a", A3, [T3["a"][0], -4.5]),
            line("p3_b", B3, [T3["b"][0], T3["b"][1] - 4.5]),
            line("p3_c", C3, [T3["c"][0], -4.5]),
            line("h23_b", b1, [T3["b"][0] + 4.0, b1[1]]),
            dot("a2", T3["a"]),
            dot("b2", T3["b"]),
            dot("c2", T3["c"]),
        ],
    ))

    steps.append((
        "B7",
        "Join and darken a2b2c2. Longest side a2c2 lies on XY (in VP).",
        [
            darken("s3_tv", [T3["a"], T3["b"], T3["c"]]),
        ],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    lbl_stats = place_labels(steps)
    oob, card_hits = check_bounds_and_cards(steps)

    # Independent 3D verification
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in ("a", "b", "c")}

    def vec(p, q):
        return [P[q][i] - P[p][i] for i in range(3)]

    def dot3(u, v):
        return sum(u[i] * v[i] for i in range(3))

    ac_len = math.dist(P["a"], P["c"])
    bc_len = math.dist(P["b"], P["c"])
    ab_len = math.dist(P["a"], P["b"])
    right_at_b = dot3(vec("b", "a"), vec("b", "c"))
    u = vec("a", "c")
    v = vec("a", "b")
    nx_3 = u[1] * v[2] - u[2] * v[1]
    ny_3 = u[2] * v[0] - u[0] * v[2]
    nz_3 = u[0] * v[1] - u[1] * v[0]
    nrm = math.hypot(nx_3, ny_3, nz_3)
    plane_to_vp = math.degrees(math.acos(abs(ny_3) / nrm))
    ac_to_hp = math.degrees(math.atan2(abs(u[2]), math.hypot(u[0], u[1])))

    # Compass opening verification
    compass_ok = True
    for _, _, al in steps:
        for o in al:
            if o["op"] == "arc" and "measure" in o:
                m = o["measure"]
                if abs(dist(m["from"], m["to"]) - o["radius"]) > 0.02:
                    compass_ok = False

    # Dim alignment check (strictly H or V)
    dims_hv = all(
        abs(o["from"][0] - o["to"][0]) < 1e-9 or abs(o["from"][1] - o["to"][1]) < 1e-9
        for _, _, al in steps for o in al if o["op"] == "dim"
    )

    checks = {
        "hypotenuse_ac_80": abs(ac_len - hyp) < 1e-6,
        "short_leg_bc_40": abs(bc_len - short_leg) < 1e-6,
        "long_leg_ab_69_28": abs(ab_len - long_leg) < 1e-6,
        "right_angle_at_b": abs(right_at_b) < 1e-6,
        "angle_a_30": abs(math.degrees(math.asin(bc_len / ac_len)) - 30.0) < 1e-6,
        "angle_c_60": abs(math.degrees(math.asin(ab_len / ac_len)) - 60.0) < 1e-6,
        "hypotenuse_in_vp": abs(P["a"][1]) < 1e-9 and abs(P["c"][1]) < 1e-9,
        "hypotenuse_30_to_hp": abs(ac_to_hp - theta) < 1e-6,
        "plane_45_to_vp": abs(plane_to_vp - phi) < 1e-6,
        "all_in_first_quadrant": all(p[1] > -1e-9 and p[2] > 0 for p in P.values()),
        "compass_openings_exact": compass_ok,
        "dims_strictly_hv": dims_hv,
        "inside_canvas": len(oob) == 0,
        "clear_of_cards": len(card_hits) == 0,
        "step_count_ok": len(steps) <= 12,
        "step_lines_ok": all(len(t) <= 95 for _, t, _ in steps),
    }
    checks["pass"] = all(checks.values())

    radii = {
        "b1": {"a1c1": round(alt, 2)},
        "c2'": {"a2'": round(hyp, 2)},
        "b2'": {"a2'": round(r_a1b1, 2), "c2'": round(r_c1b1, 2)},
    }
    verified = {
        "schema_version": "1.0",
        "id": "ex5_q10",
        "exercise": "Ex.5",
        "question": 10,
        "tag": "q10",
        "kind": "planes",
        "route": "PLANE_SETSQUARE_VP",
        "title": "Projections of planes, Q10",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": qtext,
        "given": {"hypotenuse": 80, "set_square_angles": [30, 60], "theta": 30, "phi": 45},
        "given_lines": [
            "30°-60° set-square",
            "Longest side AC = 80 mm",
            "AC in VP, 30° to HP",
            "Plane at 45° to VP",
        ],
        "derived": {
            "short_leg_bc_mm": round(short_leg, 2),
            "long_leg_ab_mm": round(long_leg, 2),
            "altitude_mm": round(alt, 2),
            "stage2_a1b1_fv_mm": round(r_a1b1, 2),
            "stage2_c1b1_fv_mm": round(r_c1b1, 2),
            "theta": 30,
            "phi": 45,
        },
        "assumed": {
            "stage1_a_height_above_hp_mm": h0,
            "stage1_ac_x_mm": x1,
            "stage2_a1c1_x_mm": x2,
            "stage3_O_x_mm": O_x,
            "stage3_a2_x_mm": round(A3[0], 2),
        },
        "stage3_arc_radii": radii,
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'",
            "TV: a2b2c2",
            "AC in VP, 30° to HP",
            "Plane at 45° to VP",
        ],
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": round(xyl[0] - 6.0, 2),
                "xmax": round(xyr[0] + 7.0, 2),
                "ymin": round(b1[1] - 8.0, 2),
                "ymax": round(C1[1] + 6.0, 2),
            },
        },
        "faculty_sheet": {
            "status": "MATCH",
            "note": "Matches q5_reference.pdf p.10: stage 1 vertical hypotenuse a'c'=80 mm (30° at a', 60° at c'), TV on XY; stage 2 TV inclined 45° below XY, foreshortened FV; stage 3 hypotenuse a2'c2' at 30° to XY from O, b2' on upper side transferred by compass, final TV a2b2c2 with a2c2 on XY.",
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "label_stats": lbl_stats,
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
                rot = 90 if abs(p2[0] - p1[0]) < 1e-9 else 0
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
    rad = "; ".join(f"{k}: " + ", ".join(f"R{r} from {c}" for c, r in d.items()) for k, d in v.get("stage3_arc_radii", {}).items())
    return f"""# Ex.5 Q10 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view and top view of the set-square.
Derived true dimensions:
- Short leg BC = {v['derived']['short_leg_bc_mm']} mm (80 sin 30°)
- Long leg AB = {v['derived']['long_leg_ab_mm']} mm (80 cos 30°)
- Altitude from B to AC = {v['derived']['altitude_mm']} mm (40 cos 30°)

Height of corner A above HP and horizontal stage positions are not given; assumed values:
- Stage 1 `a'` height above HP: {v['assumed']['stage1_a_height_above_hp_mm']} mm
- Stage 1 `a'c'` at x = {v['assumed']['stage1_ac_x_mm']} mm
- Stage 2 `a1c1` at x = {v['assumed']['stage2_a1c1_x_mm']} mm
- Stage 3 `O` on XY at x = {v['assumed']['stage3_O_x_mm']} mm (`a2'` at x = {v['assumed']['stage3_a2_x_mm']} mm)

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
{pts}

Compass transfer radii: {rad}.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: {"; ".join(v['result_lines'])}

### Layout
- `scale_units_per_mm_max`: {SCALE}
- `origin_units`: {ORIGIN}
- Label clearance stats: {v['label_stats']}

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: strictly vertical/horizontal aligned dim.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {{from, to}}: open compass on those two points, carry to `centre`, then cut.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
"""


def main():
    syl = SYLLABUS.read_text(encoding="utf-8").split("--- EXERCISE 5")[1].split("--- EXERCISE 6")[0].splitlines()
    qtext = next(l for l in syl if l.startswith("10. ")).split(". ", 1)[1]
    v, st, oob, card_hits = build(qtext)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "verified.json").write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    (OUT_DIR / "spec.md").write_bytes(spec_md(v, st).encode("utf-8"))
    if "--no-png" not in sys.argv:
        plot(v, OUT_DIR / "ref.png")

    print("ID:", v["id"])
    print("Checks:", json.dumps(v["checks"], indent=2))
    print("Label stats:", v["label_stats"])
    if oob:
        print("OOB:", oob)
    if card_hits:
        print("CARD HITS:", card_hits)
    print("\nEX5_STEPS_ENTRY:")
    print(json.dumps({"q10": st}, indent=1, ensure_ascii=False))
    print("\nINDEX_ENTRY:")
    print(json.dumps({
        "id": v["id"],
        "question": v["question"],
        "route": v["route"],
        "status": v["status"],
        "qc_pass": v["checks"]["pass"],
        "faculty_sheet": v["faculty_sheet"]["status"],
    }, indent=2))
    return 0 if v["checks"]["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
