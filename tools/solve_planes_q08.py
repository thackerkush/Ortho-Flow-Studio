#!/usr/bin/env python3
"""Ex.5 Q08 projection-of-planes pack generator (PLANE_CORNER_HP_DIAG).

First Angle, mm, XY-relative (+y above XY).
ONLY writes problems/ex5/q08/{verified.json,spec.md,ref.png}.
Does NOT touch shared files (_index.json, tools/step_text/ex5_steps.json).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "problems" / "ex5" / "q08"
SYLLABUS = ROOT / "docs" / "102es_syllabus_rules.txt"

# Layout parameters (tuned to keep >=0.2u clear of GIVEN/STEP/RESULT cards and canvas edges)
SCALE = 0.045
ORIGIN = [-5.90, 0.30]
K = 0.056 / SCALE

COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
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
                side = float(o.get("_label_side", 1.0))  # +1 above, -1 below
                o["label_at"] = R2([mx, p1[1] + side * 3.6 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            else:
                # Perpendicular outward normal (right-hand or left-hand via _label_side)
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
                    if r0 + 2.0 <= rr <= r0 + 16.0 and o["start_deg"] < a < o["end_deg"]:
                        score = abs(rr - r0 - 4.5) + abs(a - (o["start_deg"] + o["end_deg"]) / 2) / 15.0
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
    diag = side * math.sqrt(2.0)        # 56.568542 mm
    half_diag = diag / 2.0              # 28.284271 mm
    tv_diag = 40.0                      # given TV diagonal a1c1 = 40 mm
    phi = 45.0                          # given angle to VP = 45 deg
    theta = math.degrees(math.acos(tv_diag / diag))  # 45.0 deg (to be determined)
    s2_side = math.hypot(tv_diag / 2.0, half_diag)   # 20*sqrt(3) = 34.641016 mm

    # Stage 1: square flat on HP, diagonal AC horizontal, BD vertical
    # Assumed center y = -39.28 so topmost corner d is at y = -11.00 mm (clear of XY)
    yc = 39.2842712474619
    x1 = 0.0
    a = [x1, -yc]
    b = [x1 + half_diag, -yc - half_diag]
    c = [x1 + diag, -yc]
    d = [x1 + half_diag, -yc + half_diag]
    T1 = {"a": a, "b": b, "c": c, "d": d}
    F1 = {k: [T1[k][0], 0.0] for k in T1}

    # Stage 2: TV is rhombus with a1c1 = 40 mm horizontal, b1d1 = 56.57 mm vertical (BD horizontal)
    x2 = 72.0
    a1 = [x2, -yc]
    c1 = [x2 + tv_diag, -yc]
    b1 = [x2 + tv_diag / 2.0, -yc - half_diag]
    d1 = [x2 + tv_diag / 2.0, -yc + half_diag]
    T2 = {"a": a1, "b": b1, "c": c1, "d": d1}
    # Project up to FV: a1' on XY, c1' at intersection of arc R=a'c' and projector of c1
    z_c = math.sqrt(diag * diag - tv_diag * tv_diag)  # 40.0 mm
    z_bd = z_c / 2.0                                   # 20.0 mm
    F2 = {
        "a": [a1[0], 0.0],
        "b": [b1[0], z_bd],
        "c": [c1[0], z_c],
        "d": [d1[0], z_bd],
    }

    # Stage 3: rotate Stage 2 TV so diagonal a2c2 is at -45 deg to XY (and BD is horizontal at +45 deg to VP!)
    rot = math.radians(-phi)
    ux, uy = math.cos(rot), math.sin(rot)   # along a2 -> c2
    nx, ny = -uy, ux                        # along b2 -> d2 (pointing up-right, +45 deg)
    a2_x = 154.0
    a2_y = -30.0                            # clears XY and leaves roomy phi=45° sector left of p3_b
    a2 = [a2_x, a2_y]
    m2 = [a2[0] + (tv_diag / 2.0) * ux, a2[1] + (tv_diag / 2.0) * uy]
    c2 = [a2[0] + tv_diag * ux, a2[1] + tv_diag * uy]
    b2 = [m2[0] - half_diag * nx, m2[1] - half_diag * ny]
    d2 = [m2[0] + half_diag * nx, m2[1] + half_diag * ny]
    T3 = {"a": a2, "b": b2, "c": c2, "d": d2}
    F3 = {k: [T3[k][0], F2[k][1]] for k in T3}
    # Intersection of line a2c2 with XY
    O = [a2[0] - a2[1] * ux / uy, 0.0]

    xyl, xyr = [-9.5, 0.0], [d2[0] + 9.0, 0.0]

    # Extension + dimension geometry for GIVEN side ab = 40 mm (outward down-left of ab)
    ext_n = [-math.sqrt(0.5), -math.sqrt(0.5)]
    ext_len = 10.5
    dim_off = 8.0
    ea_end = [a[0] + ext_n[0] * ext_len, a[1] + ext_n[1] * ext_len]
    eb_end = [b[0] + ext_n[0] * ext_len, b[1] + ext_n[1] * ext_len]
    da = [a[0] + ext_n[0] * dim_off, a[1] + ext_n[1] * dim_off]
    db = [b[0] + ext_n[0] * dim_off, b[1] + ext_n[1] * dim_off]

    # Extension + dimension geometry for GIVEN TV diagonal a1c1 = 40 mm (below b1, label strictly ABOVE line)
    dim2_y = b1[1] - 10.5
    ext2_y = dim2_y - 2.0

    steps = []
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", xyl, xyr, "xy"),
            {"op": "text", "name": "X", "text": "X", "at": [-13.5, 0.0]},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xyr[0] + 4.0, 0.0])},
        ],
    ))

    steps.append((
        "P1",
        "Flat on HP: from a draw rays at ±45°. Mark d, b 40 mm from a.",
        [
            line("s1_ac_ref", a, [c[0] + 3.0, c[1]]),
            dot("a", a),
            protractor("p_s1_d", a, 0, 45),
            line("s1_ad", a, d),
            dot("d", d),
            protractor("p_s1_b", a, 0, -45),
            line("s1_ab", a, b),
            dot("b", b),
            line("ext_a40", a, ea_end),
            line("ext_b40", b, eb_end),
            {
                "op": "dim",
                "name": "dim_side",
                "from": R2(da),
                "to": R2(db),
                "text": "40",
                "align": "aligned",
                "_label_side": -1.0,
            },
        ],
    ))

    steps.append((
        "P2",
        "Cut 40 mm arcs from b, d to get c. Join diagonals; darken square.",
        [
            arc("s1_arc_b", b, side, ang(b, c), measure=(a, d), keep_open=True),
            arc("s1_arc_d", d, side, ang(d, c), measure=(a, d), keep_open=False),
            dot("c", c),
            line("s1_bc", b, c),
            line("s1_dc", d, c),
            line("s1_bd", b, d),
            darken("s1_tv", [a, b, c, d]),
        ],
    ))

    steps.append((
        "P3",
        "Project up to XY to mark a', b'd', c' and darken the front view.",
        [
            line("p1_a", a, [a[0], 5.0]),
            line("p1_bd", b, [d[0], 5.0]),
            line("p1_c", c, [c[0], 5.0]),
            dot("a'", F1["a"]),
            dot("b'd'", F1["b"]),
            dot("c'", F1["c"]),
            darken("s1_fv", [F1["a"], F1["c"]], False),
        ],
    ))

    steps.append((
        "P4",
        "Stage 2: project a, b, d across. Mark c1 with a1c1 = 40 mm.",
        [
            line("h12_a", c, [c1[0] + 2.0, c[1]]),
            line("h12_d", d, [d1[0] + 2.0, d[1]]),
            line("h12_b", b, [b1[0] + 2.0, b[1]]),
            dot("a1", a1),
            dot("c1", c1),
            line("ext_a1", a1, [a1[0], ext2_y]),
            line("ext_c1", c1, [c1[0], ext2_y]),
            {
                "op": "dim",
                "name": "dim_diag",
                "from": R2([a1[0], dim2_y]),
                "to": R2([c1[0], dim2_y]),
                "text": "40",
                "align": "aligned",
                "_label_side": 1.0,
            },
        ],
    ))

    steps.append((
        "P5",
        "At midpoint of a1c1, mark b1, d1 on horizontals. Darken rhombus.",
        [
            line("s2_bd", b1, d1),
            dot("b1", b1),
            dot("d1", d1),
            line("s2_ab", a1, b1),
            line("s2_bc", b1, c1),
            line("s2_cd", c1, d1),
            line("s2_da", d1, a1),
            darken("s2_tv", [a1, b1, c1, d1]),
        ],
    ))

    steps.append((
        "P6",
        "Project up; cut R=a'c' from a1' to get c1'. Measure θ.",
        [
            line("p2_a", a1, [a1[0], 5.0]),
            line("p2_bd", d1, [d1[0], F2["b"][1] + 4.0]),
            line("p2_c", c1, [c1[0], F2["c"][1] + 5.0]),
            dot("a1'", F2["a"]),
            arc("s2_arc_c", F2["a"], diag, theta, half=8, measure=(F1["a"], F1["c"])),
            dot("c1'", F2["c"]),
            dot("b1'd1'", F2["b"]),
            darken("s2_fv", [F2["a"], F2["c"]], False),
            protractor("p_theta", F2["a"], 0, round(theta, 2)),
            angle("theta", F2["a"], 0, round(theta, 2), 6, "θ"),
        ],
    ))

    steps.append((
        "P7",
        "Stage 3: from O on XY, draw a 45° line. Mark a2, c2 = a1c1.",
        [
            dot("O", O),
            protractor("p_phi", O, 0, -phi),
            line("s3_ref", O, polar(O, dist(O, c2) + 6.0, -phi)),
            dot("a2", a2),
            arc("s3_arc_c", a2, tv_diag, -phi, half=7, measure=(a1, c1)),
            dot("c2", c2),
            angle("phi", O, -phi, 0, 6, "φ=45°"),
        ],
    ))

    steps.append((
        "P8",
        "From a2, c2 cut arcs of radius a1b1 for b2, d2. Darken rhombus.",
        [
            arc("s3_arc_b_a", a2, s2_side, ang(a2, b2), half=8, measure=(a1, b1), keep_open=True),
            arc("s3_arc_b_c", c2, s2_side, ang(c2, b2), half=8, measure=(a1, b1), keep_open=True),
            dot("b2", b2),
            arc("s3_arc_d_a", a2, s2_side, ang(a2, d2), half=8, measure=(a1, b1), keep_open=True),
            arc("s3_arc_d_c", c2, s2_side, ang(c2, d2), half=8, measure=(a1, b1), keep_open=False),
            dot("d2", d2),
            line("s3_bd", b2, d2),
            darken("s3_tv", [a2, b2, c2, d2]),
        ],
    ))

    steps.append((
        "P9",
        "Project up from stage 3 and across from stage 2 for a2' to d2'.",
        [
            line("p3_a", a2, [a2[0], 4.0]),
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

    steps.append((
        "B7",
        "Join and darken a2'b2'c2'd2'. Corner a2' lies on XY (ground).",
        [
            darken("s3_fv", [F3["a"], F3["b"], F3["c"], F3["d"]]),
        ],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    lbl_stats = place_labels(steps)
    oob, card_hits = check_bounds_and_cards(steps)

    # Independent 3D verification
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in T3}
    s3_edges = [math.dist(P[p], P[q]) for p, q in ("ab", "bc", "cd", "da")]
    # Adjacent dot products = 0 (square)
    def vec(p, q):
        return [P[q][i] - P[p][i] for i in range(3)]
    def dot3(u, v):
        return sum(u[i] * v[i] for i in range(3))
    u = vec("a", "b")
    v = vec("a", "d")
    nz = u[0] * v[1] - u[1] * v[0]
    nrm = math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], nz)
    bd_vec = vec("b", "d")
    ac_vec = vec("a", "c")
    bd_angle_to_vp = math.degrees(math.atan2(abs(bd_vec[1]), abs(bd_vec[0])))
    ac_tv_angle_to_vp = abs(ang(T3["a"], T3["c"]))
    plane_to_hp = math.degrees(math.acos(abs(nz) / nrm))

    # Compass opening verification
    compass_ok = True
    for _, _, al in steps:
        for o in al:
            if o["op"] == "arc" and "measure" in o:
                m = o["measure"]
                if abs(dist(m["from"], m["to"]) - o["radius"]) > 0.02:
                    compass_ok = False

    checks = {
        "sides_40": all(abs(e - side) < 1e-6 for e in s3_edges),
        "diagonals_true": abs(math.dist(P["a"], P["c"]) - diag) < 1e-6 and abs(math.dist(P["b"], P["d"]) - diag) < 1e-6,
        "square_right_angles": abs(dot3(u, v)) < 1e-6,
        "a_on_hp": abs(P["a"][2]) < 1e-9,
        "bd_horizontal": abs(P["b"][2] - P["d"][2]) < 1e-9,
        "tv_diag_40": abs(dist(T2["a"], T2["c"]) - tv_diag) < 1e-6 and abs(dist(T3["a"], T3["c"]) - tv_diag) < 1e-6,
        "tv_other_diag_true": abs(dist(T2["b"], T2["d"]) - diag) < 1e-6 and abs(dist(T3["b"], T3["d"]) - diag) < 1e-6,
        "tv_rhombus_sides": all(abs(dist(T3[p], T3[q]) - s2_side) < 1e-6 for p, q in ("ab", "bc", "cd", "da")),
        "bd_45_to_vp": abs(bd_angle_to_vp - phi) < 1e-6,
        "ac_tv_45_to_vp": abs(ac_tv_angle_to_vp - phi) < 1e-6,
        "plane_to_HP": abs(plane_to_hp - 45.0) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
        "compass_openings_exact": compass_ok,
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
        "id": "ex5_q08",
        "exercise": "Ex.5",
        "question": 8,
        "tag": "q08",
        "kind": "planes",
        "route": "PLANE_CORNER_HP_DIAG",
        "title": "Projections of planes, Q8",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": qtext,
        "given": {"side": 40, "tv_diagonal": 40, "phi": 45},
        "given_lines": [
            "Square plate, side = 40 mm",
            "Corner A on ground (HP)",
            "TV diagonal AC = 40 mm",
            "Diag. horizontal, 45° to VP",
        ],
        "derived": {
            "true_diagonal_mm": round(diag, 2),
            "stage2_rhombus_side_mm": round(s2_side, 2),
            "theta": round(theta, 1),
            "phi": 45,
            "bd_horizontal_height_mm": round(z_bd, 2),
            "c_height_mm": round(z_c, 2),
        },
        "assumed": {
            "stage1_center_front_of_vp_mm": round(yc, 2),
            "stage1_d_front_of_vp_mm": round(yc - half_diag, 2),
            "stage2_a1_x_mm": x2,
            "stage3_a2_x_mm": a2_x,
            "stage3_a2_front_of_vp_mm": -a2_y,
            "stage3_d2_front_of_vp_mm": round(-d2[1], 2),
        },
        "stage3_arc_radii": radii,
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'd2'",
            "TV: a2b2c2d2",
            "Angle with HP: θ ≈ 45°",
            "BD || HP, 45° to VP",
        ],
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": -16,
                "xmax": round(xyr[0] + 7.0, 2),
                "ymin": round(ext2_y - 6.0, 2),
                "ymax": round(z_c + 8.0, 2),
            },
        },
        "faculty_sheet": {
            "status": "MATCH",
            "note": "Matches q5_reference.pdf p.8: square with AC horizontal in stage 1; stage 2 rhombus a1c1=40 mm, b1d1=56.57 mm, theta=45°; stage 3 rhombus rotated with a2c2 at -45° to XY and b2d2 horizontal at +45° to VP.",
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
    # Draw Manim canvas & card guard overlays for instant visual verification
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
    rad = "; ".join(f"{k}: " + ", ".join(f"R{r} from {c}" for c, r in d.items()) for k, d in v.get("stage3_arc_radii", {}).items())
    return f"""# Ex.5 Q08 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view, top view, and the angle θ the plate makes with the ground (HP).
Result: θ = {v['derived']['theta']}° (from acos(40 / (40√2)) = 45.00°).
Both diagonal conditions hold simultaneously in 3D: diagonal BD is horizontal (z = 20 mm) and inclined at 45° to VP; the top view of diagonal AC (a2c2) is also inclined at 45° to VP.

Distances from VP are not given; assumed values:
- Stage 1 center distance in front of VP: {v['assumed']['stage1_center_front_of_vp_mm']} mm (corner d at {v['assumed']['stage1_d_front_of_vp_mm']} mm in front of VP)
- Stage 2 a1 at x = {v['assumed']['stage2_a1_x_mm']} mm
- Stage 3 a2 at x = {v['assumed']['stage3_a2_x_mm']} mm, {v['assumed']['stage3_a2_front_of_vp_mm']} mm in front of VP (corner d2 at {v['assumed']['stage3_d2_front_of_vp_mm']} mm in front of VP)

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
{pts}

Stage 3 compass radii: {rad}.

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
- `dim` from, to, text, label_at: aligned to segment.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {{from, to}}: open compass on those two points, carry to `centre`, then cut. `keep_open: true` reuses the open compass directly.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
"""


def main():
    syl = SYLLABUS.read_text(encoding="utf-8").split("--- EXERCISE 5")[1].split("--- EXERCISE 6")[0].splitlines()
    qtext = next(l for l in syl if l.startswith("8. ")).split(". ", 1)[1]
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
    print(json.dumps({"q08": st}, indent=1, ensure_ascii=False))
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
