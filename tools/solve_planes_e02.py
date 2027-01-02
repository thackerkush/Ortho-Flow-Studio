#!/usr/bin/env python3
"""Ex.5 Extra 2 (ex5_e02) hexagonal lamina solver (PLANE_EXTRA_HEX_DIAG).

First Angle, mm, XY-relative (+y above XY).
ONLY writes owned files:
  - problems/ex5/e02/verified.json
  - problems/ex5/e02/spec.md
  - problems/ex5/e02/ref.png
Prints proposed _index.json and tools/step_text/ex5_steps.json entries to stdout
without modifying any shared files.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import textwrap

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Distinct readable vertex colors on white (#FFFFFF)
COL = {
    "a": "#16A34A",  # green
    "b": "#0284C7",  # blue
    "c": "#D81B60",  # magenta
    "d": "#D97706",  # amber
    "e": "#7C3AED",  # violet
    "f": "#0D9488",  # teal
    "O": "#D97706",  # amber (pivot)
}

# Measured Manim 0.22.1 text metrics at reference scale 0.056
REF_SCALE = 0.056
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05
LOCUS_CH_W, LOCUS_H = 1.65, 2.75

QUESTION_TEXT = (
    "A thin hexagonal lamina of 30 mm side is resting on H.P. on one of its corner. "
    "Draw the projections of lamina when diagonal through resting corner is inclined "
    "at 30° to both the H.P. and the V.P."
)

SCALE = 0.041
ORIGIN = [-6.25, 1.05]

# UI card exclusion rects in Manim scene units: (xmin, ymin, xmax, ymax)
CARD_RECTS = {
    "Given": (-6.95, 1.88, -3.55, 3.85),   # top-left card
    "STEP": (3.60, 1.50, 6.95, 3.85),      # top-right card
    "RESULT": (3.60, -3.85, 6.95, -1.90),  # bottom-right card
}
CANVAS_RECT = (-6.98, -3.88, 6.98, 3.88)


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


def arc(name, c, r, mid, half=7.0, measure=None, keep_open=False):
    if measure is not None:
        m_len = dist(measure[0], measure[1])
        assert abs(m_len - r) <= 1e-4, f"{name}: measured {m_len:.5f} != radius {r:.5f}"
    extra = {} if measure is None else {
        "measure": {"from": R2(measure[0]), "to": R2(measure[1])},
        "keep_open": keep_open,
    }
    return {
        **extra,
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
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return dist(p, (a[0] + t * dx, a[1] + t * dy))


def cross(p1, p2, p3, p4):
    o = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < -1e-9 and o(p3, p4, p1) * o(p3, p4, p2) < -1e-9


def seg_box(a, b, bx):
    sx0, sx1 = (a[0], b[0]) if a[0] < b[0] else (b[0], a[0])
    sy0, sy1 = (a[1], b[1]) if a[1] < b[1] else (b[1], a[1])
    dx = max(bx[0] - sx1, 0.0, sx0 - bx[2])
    dy = max(bx[1] - sy1, 0.0, sy0 - bx[3])
    if dx * dx + dy * dy >= 2.2 * 2.2:
        return math.hypot(dx, dy)
    cs = [(bx[0], bx[1]), (bx[2], bx[1]), (bx[2], bx[3]), (bx[0], bx[3])]
    edges = list(zip(cs, cs[1:] + cs[:1]))
    if p_box(a, bx) == 0 or p_box(b, bx) == 0 or any(cross(a, b, c, d) for c, d in edges):
        return 0.0
    return min(min(p_box(a, bx), p_box(b, bx)), min(p_seg(c, a, b) for c in cs))


def label_dims_mm(text, kind, K):
    if kind == "dot":
        w = CH_W * sum(ch.isalnum() for ch in text) + PRIME_W * text.count("'")
        return w * K, LBL_H * K
    if kind == "text":
        w = max(CH_W * len(text), 2.8)
        return w * K, 3.1 * K
    if kind == "locus":
        w = LOCUS_CH_W * len(text)
        return w * K, LOCUS_H * K
    if kind == "angle":
        if len(text) == 1:
            return 2.6 * K, 3.4 * K
        if text.startswith("θ"):
            return 8.9 * K, 2.7 * K
        return 9.3 * K, 3.2 * K
    raise ValueError(kind)


def place_labels(steps, K, fixed_angle_labels=None, fixed_locus_labels=None, tight_fallbacks=None):
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []
    tight_used = []

    def ok(bx, c, anchor):
        if any(seg_box(p, q, bx) < 2.1 for p, q in segs):
            return False
        if any(p_box(d, bx) - DOT_R * K < 2.1 for d in dots):
            return False
        if any(box_box(bx, obx) < 2.1 for _, obx in placed):
            return False
        if anchor is not None:
            for p, q in segs:
                if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q):
                    return False
        return True

    def search(origin, w, h, anchor, label):
        cands = [polar(origin, r / 2, t) for r in range(6, 46) for t in range(0, 360, 5)]
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 9.5:
                continue
            if ok(bx, c, anchor):
                placed.append((label, bx))
                return R2(c)
        best = (-999.0, None, "")
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 9.5:
                continue
            gs = min(seg_box(p, q, bx) for p, q in segs)
            gd = min(p_box(d, bx) - DOT_R * K for d in dots)
            gb = min((box_box(bx, obx) for _, obx in placed), default=99.0)
            crossed = any(p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q) for p, q in segs) if anchor else False
            g = min(gs, gd, gb)
            if g > best[0] and not crossed:
                best = (g, R2(c), f"seg={gs:.2f},dot={gd:.2f},box={gb:.2f}")
        raise SystemExit(f"no clear label position for {label} (best={best})")

    # 1. Fixed texts (X, Y)
    for o in acts:
        if o["op"] == "text":
            w, h = label_dims_mm(o["text"], "text", K)
            bx = box(o["at"], w, h)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append((o["name"], bx))

    # 2. Dimension labels (horizontal above, vertical rotated left)
    for o in acts:
        if o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:
                o["label_at"] = R2([o["from"][0] - 4.0 * K, (o["from"][1] + o["to"][1]) / 2])
                bx = box(o["label_at"], 2.7 * K, 3.9 * K)
            else:
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 3.6 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            placed.append((o["name"], bx))

    # 3. Locus labels
    for o in acts:
        if o["op"] == "locus":
            w, h = label_dims_mm(o["label"], "locus", K)
            if fixed_locus_labels and o["name"] in fixed_locus_labels:
                o["label_at"] = R2(fixed_locus_labels[o["name"]])
            bx = box(o["label_at"], w, h)
            gap_s = min(seg_box(p, q, bx) for p, q in segs)
            gap_d = min(p_box(d, bx) - DOT_R * K for d in dots) if dots else 99.0
            gap_b = min((box_box(bx, obx) for _, obx in placed), default=99.0)
            if min(gap_s, gap_d, gap_b) < 2.1:
                raise SystemExit(
                    f"locus label {o['label']!r} clearance too small: seg={gap_s:.2f}, dot={gap_d:.2f}, box={gap_b:.2f}"
                )
            placed.append((o["label"], bx))

    # 4. Angle labels
    for o in acts:
        if o["op"] == "angle":
            w, h = label_dims_mm(o["text"], "angle", K)
            if fixed_angle_labels and o["name"] in fixed_angle_labels:
                c = fixed_angle_labels[o["name"]]
                bx = box(c, w, h)
                if not ok(bx, c, None):
                    gs = min(seg_box(p, q, bx) for p, q in segs)
                    gd = min(p_box(d, bx) - DOT_R * K for d in dots)
                    gb = min((box_box(bx, obx) for _, obx in placed), default=99.0)
                    raise SystemExit(f"fixed angle label {o['name']} at {c} collides: seg={gs:.2f}, dot={gd:.2f}, box={gb:.2f}")
                o["label_at"] = R2(c)
                placed.append((o["name"], bx))
                continue
            v, r0 = o["vertex"], o["radius"]
            grid = []
            mid_a = (o["start_deg"] + o["end_deg"]) / 2.0
            a_lo, a_hi = o["start_deg"] + 1.0, o["end_deg"] - 1.0
            rr = r0 + 2.0
            while rr <= r0 + 12.0 + 1e-6:
                aa = a_lo
                while aa <= a_hi + 1e-6:
                    c = polar(v, rr, aa)
                    score = abs(rr - r0 - 5.0) + abs(aa - mid_a) / 15.0
                    grid.append((score, c))
                    aa += 0.5
                rr += 0.5
            for _, c in sorted(grid):
                bx = box(c, w, h)
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append((o["name"], bx))
                    break
            assert "label_at" in o, f"no clear angle label for {o['name']}"

    # 5. Point labels (most crowded first)
    crowd_key = lambda o: (
        -1000 if o["name"] in ("b1'f1'", "c1'e1'", "a2", "a2'", "d2", "d2'") else 0,
        -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 9.0),
    )
    prefer_angle = {
        "b2": -135.0,
        "c2": -90.0,
        "d2": -20.0,
        "e2": 20.0,
        "f2": 90.0,
        "a2": 135.0,
        "b2'": -110.0,
        "c2'": -70.0,
        "d2'": 45.0,
        "e2'": 90.0,
        "f2'": 135.0,
        "a2'": 180.0,
    }
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd_key):
        w, h = label_dims_mm(o["label"], "dot", K)
        if tight_fallbacks and o["name"] in tight_fallbacks:
            try:
                o["label_at"] = search(o["at"], w, h, o["at"], o["label"])
                continue
            except SystemExit:
                tc = tight_fallbacks[o["name"]]
                bx = box(tc, w, h)
                gs = min(seg_box(p, q, bx) for p, q in segs)
                gd = min(p_box(d, bx) - DOT_R * K for d in dots)
                gb = min((box_box(bx, obx) for _, obx in placed), default=99.0)
                ed = p_box(o["at"], bx)
                assert ed <= 9.5, f"tight label {o['name']} edge {ed:.2f} > 9.5"
                o["label_at"] = R2(tc)
                placed.append((o["label"], bx))
                tight_used.append({
                    "label": o["name"],
                    "at": o["label_at"],
                    "min_stroke_gap_mm": round(gs, 2),
                    "min_dot_gap_mm": round(gd, 2),
                    "min_label_gap_mm": round(gb, 2),
                    "edge_dist_mm": round(ed, 2),
                })
                continue
        if o["name"] in prefer_angle:
            pa = prefer_angle[o["name"]]
            cands_pref = [polar(o["at"], r / 2, t) for r in range(6, 46) for t in range(0, 360, 5)]
            def _key(c):
                da = abs(((ang(o["at"], c) - pa + 180.0) % 360.0) - 180.0)
                return (0 if da <= 45.0 else 1, round(dist(o["at"], c), 2), da)
            chosen = None
            for c in sorted(cands_pref, key=_key):
                bx = box(c, w, h)
                if p_box(o["at"], bx) > 9.5:
                    continue
                if ok(bx, c, o["at"]):
                    placed.append((o["label"], bx))
                    chosen = R2(c)
                    break
            o["label_at"] = chosen if chosen is not None else search(o["at"], w, h, o["at"], o["label"])
        else:
            o["label_at"] = search(o["at"], w, h, o["at"], o["label"])

    return placed, tight_used


def verify_layout_and_clearances(v, placed, K, scale, origin, tight_used=None):
    tight_names = {t["label"] for t in (tight_used or [])}
    ox, oy = origin
    to_scene = lambda p: (ox + p[0] * scale, oy + p[1] * scale)

    def rect_in_rect(inner, outer):
        return inner[0] >= outer[0] and inner[1] >= outer[1] and inner[2] <= outer[2] and inner[3] <= outer[3]

    def rects_overlap(a, b):
        return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

    acts = [o for s in v["steps"] for o in s["actions"]]
    segs = [sg for o in acts for sg in segments(o)]

    layout_issues = []
    for name, bx in placed:
        s_lo = to_scene((bx[0], bx[1]))
        s_hi = to_scene((bx[2], bx[3]))
        sbx = (s_lo[0], s_lo[1], s_hi[0], s_hi[1])
        if not rect_in_rect(sbx, CANVAS_RECT):
            layout_issues.append(f"label {name!r} outside canvas: {tuple(round(x, 2) for x in sbx)}")
        for cname, crect in CARD_RECTS.items():
            if rects_overlap(sbx, crect):
                layout_issues.append(f"label {name!r} hits {cname} card: {tuple(round(x, 2) for x in sbx)}")

    for o in acts:
        pts = []
        if o["op"] == "dot":
            pts = [o["at"]]
        elif o["op"] in ("line", "dim", "locus"):
            pts = [o["from"], o["to"]]
        elif o["op"] == "darken":
            pts = o["points"]
        elif o["op"] in ("arc", "angle"):
            c = o.get("centre", o.get("vertex"))
            pts = [polar(c, o["radius"], o["start_deg"] + (o["end_deg"] - o["start_deg"]) * i / 8) for i in range(9)]
        for p in pts:
            sp = to_scene(p)
            if not (CANVAS_RECT[0] <= sp[0] <= CANVAS_RECT[2] and CANVAS_RECT[1] <= sp[1] <= CANVAS_RECT[3]):
                layout_issues.append(f"{o['name']} point {p} outside canvas: {tuple(round(x, 2) for x in sp)}")
            for cname, crect in CARD_RECTS.items():
                if crect[0] <= sp[0] <= crect[2] and crect[1] <= sp[1] <= crect[3]:
                    layout_issues.append(f"{o['name']} point {p} hits {cname} card: {tuple(round(x, 2) for x in sp)}")

    min_dot_gap = 999.0
    max_lbl_edge = 0.0
    for o in acts:
        if o["op"] == "dot":
            w, h = label_dims_mm(o["label"], "dot", K)
            bx = box(o["label_at"], w, h)
            ed = p_box(o["at"], bx)
            max_lbl_edge = max(max_lbl_edge, ed)
            if ed > 9.5:
                layout_issues.append(f"dot {o['name']} label edge too far: {ed:.2f} mm")
            gs = min(seg_box(p, q, bx) for p, q in segs)
            min_dot_gap = min(min_dot_gap, gs)
            if gs < 2.09 and o["name"] not in tight_names:
                layout_issues.append(f"dot {o['name']} label stroke gap {gs:.2f} mm < 2.1")
            for p, q in segs:
                if p_seg(o["at"], p, q) > 0.3 and cross(o["at"], o["label_at"], p, q):
                    layout_issues.append(f"dot {o['name']} sightline crossed by {p}->{q}")

    for o in acts:
        if o["op"] == "arc" and "measure" in o:
            m = o["measure"]
            d = dist(m["from"], m["to"])
            if abs(d - o["radius"]) > 0.05:
                layout_issues.append(f"arc {o['name']}: |measure({d:.3f}) - radius({o['radius']})| > 0.05")

    xs, ys = [], []
    for _, bx in placed:
        xs.extend([bx[0], bx[2]])
        ys.extend([bx[1], bx[3]])
    for p, q in segs:
        xs.extend([p[0], q[0]])
        ys.extend([p[1], q[1]])
    extent = {
        "xmin": round(min(xs) - 2.0, 2),
        "xmax": round(max(xs) + 2.0, 2),
        "ymin": round(min(ys) - 2.0, 2),
        "ymax": round(max(ys) + 2.0, 2),
    }

    if layout_issues:
        raise SystemExit(f"Layout verification failed for {v['id']}:\n  - " + "\n  - ".join(layout_issues))
    return extent, round(min_dot_gap, 2), round(max_lbl_edge, 2)


def build_e02():
    s = 30.0
    diag = 2.0 * s  # 60.0 mm
    theta = 30.0    # plane & diagonal to HP
    phi = 30.0      # true diagonal to VP
    h = s * math.sqrt(3.0) / 2.0  # 25.980762 mm
    c30, s30 = math.cos(math.radians(theta)), math.sin(math.radians(theta))
    app_diag = diag * c30         # 51.961524 mm

    K = REF_SCALE / SCALE

    # Stage horizontal anchors & TV centerline
    x1 = 0.0
    x2 = 82.0
    x3 = 180.0
    y_c = -34.0  # TV diagonal a-d level (top edge f-e at -8.02 mm, clearing XY)

    # Stage 1 TV: regular hexagon resting flat on HP, corner a on left, diagonal ad parallel to XY
    T1 = {
        "a": [x1, y_c],
        "b": [x1 + s / 2, y_c - h],
        "c": [x1 + 3 * s / 2, y_c - h],
        "d": [x1 + 2 * s, y_c],
        "e": [x1 + 3 * s / 2, y_c + h],
        "f": [x1 + s / 2, y_c + h],
    }
    # Stage 1 FV: straight line on XY (corner a in HP)
    F1 = {k: [T1[k][0], 0.0] for k in "abcdef"}

    # Stage 2 FV: tilted upward at theta = 30° to HP from a1' on XY
    F2 = {k: [x2 + (T1[k][0] - x1) * c30, (T1[k][0] - x1) * s30] for k in "abcdef"}
    # Stage 2 TV: projected down from Stage 2 FV and across from Stage 1 TV
    T2 = {k: [F2[k][0], T1[k][1]] for k in "abcdef"}

    # Stage 3 TV: CONSTRUCTION-FIRST
    # True diagonal 60 mm at phi = 30° below h23_a from pivot O (at a2) sets Locus of d2.
    # Apparent diagonal a1d1 = 51.96 mm cuts Locus of d2 at d2, defining apparent angle beta.
    dz_vp = diag * math.sin(math.radians(phi))          # 30.0 mm
    beta_deg = math.degrees(math.asin(dz_vp / app_diag))  # 35.264390°
    rot_deg = -beta_deg
    cr, sr = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))

    T3 = {}
    for k in "abcdef":
        u, w = T2[k][0] - T2["a"][0], T2[k][1] - T2["a"][1]
        T3[k] = [x3 + u * cr - w * sr, y_c + u * sr + w * cr]
    # Stage 3 FV: projected up from Stage 3 TV and across from Stage 2 FV
    F3 = {k: [T3[k][0], F2[k][1]] for k in "abcdef"}

    # Common Stage 2 TV compass radii for Stage 3 transfer
    r_ab = dist(T2["a"], T2["b"])  # = r_af = r_dc = r_de = 29.047375 mm
    r_ac = dist(T2["a"], T2["c"])  # = r_ae = r_db = r_df = 46.837485 mm
    assert abs(r_ab - dist(T2["a"], T2["f"])) < 1e-9
    assert abs(r_ab - dist(T2["d"], T2["c"])) < 1e-9
    assert abs(r_ab - dist(T2["d"], T2["e"])) < 1e-9
    assert abs(r_ac - dist(T2["a"], T2["e"])) < 1e-9
    assert abs(r_ac - dist(T2["d"], T2["b"])) < 1e-9
    assert abs(r_ac - dist(T2["d"], T2["f"])) < 1e-9

    d_true = polar(T3["a"], diag, -phi)
    assert abs(d_true[1] - T3["d"][1]) < 1e-6

    xy_l = -8.5
    xy_r = max(max(T3[k][0] for k in "abcdef"), d_true[0]) + 10.0
    dim_y = T1["b"][1] - 10.5

    steps = []
    # B1: XY reference line
    steps.append((
        "B1",
        "Draw the reference line XY and mark X and Y.",
        [
            line("XY", [xy_l, 0.0], [xy_r, 0.0], "xy"),
            {"op": "text", "name": "X", "text": "X", "at": R2([xy_l - 4.4 * K, 0.0])},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xy_r + 4.4 * K, 0.0])},
        ],
    ))

    # P1: Stage 1 base edge bc = 30 mm below XY
    steps.append((
        "P1",
        "Assume lamina flat on HP. Draw bc = 30 mm parallel to XY.",
        [
            line("s1_bc", T1["b"], T1["c"]),
            dot("b", T1["b"]),
            dot("c", T1["c"]),
            line("ext_b", T1["b"], [T1["b"][0], dim_y - 2.0]),
            line("ext_c", T1["c"], [T1["c"][0], dim_y - 2.0]),
            {"op": "dim", "name": "dim_side", "from": R2([T1["b"][0], dim_y]), "to": R2([T1["c"][0], dim_y]), "text": "30", "align": "aligned"},
        ],
    ))

    # P2: Protractor 120° at b and c, cut 30 mm arcs for a and d
    steps.append((
        "P2",
        "At b and c, set 120° with protractor. Cut 30 mm arcs for a and d.",
        [
            protractor("p_b", T1["b"], 0, 120),
            line("s1_ba", T1["b"], T1["a"]),
            arc("s1_arc_a", T1["b"], s, 120, measure=(T1["b"], T1["c"]), keep_open=True),
            dot("a", T1["a"]),
            protractor("p_c", T1["c"], 180, 60),
            line("s1_cd", T1["c"], T1["d"]),
            arc("s1_arc_d", T1["c"], s, 60, measure=(T1["b"], T1["c"]), keep_open=False),
            dot("d", T1["d"]),
        ],
    ))

    # P3: Complete hexagon with f and e, diagonal ad, darken
    steps.append((
        "P3",
        "Mark f and e at 30 mm from a and d. Join diagonal ad and darken.",
        [
            line("s1_diag", T1["a"], T1["d"]),
            protractor("p_a", T1["a"], 0, 60),
            line("s1_af", T1["a"], T1["f"]),
            arc("s1_arc_f", T1["a"], s, 60, measure=(T1["b"], T1["c"]), keep_open=True),
            dot("f", T1["f"]),
            protractor("p_d", T1["d"], 180, 120),
            line("s1_de", T1["d"], T1["e"]),
            arc("s1_arc_e", T1["d"], s, 120, measure=(T1["b"], T1["c"]), keep_open=False),
            dot("e", T1["e"]),
            line("s1_fe", T1["f"], T1["e"]),
            darken("s1_tv", [T1[k] for k in "abcdef"]),
        ],
    ))

    # P4: Project up to XY for Stage 1 FV
    steps.append((
        "P4",
        "Project up to XY to get a', b'f', c'e' and d'. Darken front view.",
        [
            line("p1_a", T1["a"], F1["a"]),
            line("p1_bf", T1["b"], F1["b"]),
            line("p1_ce", T1["c"], F1["c"]),
            line("p1_d", T1["d"], F1["d"]),
            dot("a'", F1["a"]),
            dot("b'f'", F1["b"]),
            dot("c'e'", F1["c"]),
            dot("d'", F1["d"]),
            darken("s1_fv", [F1["a"], F1["d"]], False),
        ],
    ))

    # P5: Stage 2 FV tilted at theta = 30° to HP
    steps.append((
        "P5",
        "Stage 2: draw a 30° line above XY from a1'. Cut stage 1 distances.",
        [
            dot("a1'", F2["a"]),
            protractor("p_theta", F2["a"], 0, theta),
            line("s2_ref", F2["a"], polar(F2["a"], diag + 7.0, theta)),
            arc("s2_arc_bf", F2["a"], dist(F1["a"], F1["b"]), theta, measure=(F1["a"], F1["b"])),
            dot("b1'f1'", F2["b"]),
            arc("s2_arc_ce", F2["a"], dist(F1["a"], F1["c"]), theta, measure=(F1["a"], F1["c"])),
            dot("c1'e1'", F2["c"]),
            arc("s2_arc_d", F2["a"], dist(F1["a"], F1["d"]), theta, measure=(F1["a"], F1["d"])),
            dot("d1'", F2["d"]),
            darken("s2_fv", [F2["a"], F2["d"]], False),
            angle("theta", F2["a"], 0, theta, 56.0, "θ=30°"),
        ],
    ))

    # P6: Project down from Stage 2 FV and across from Stage 1 TV
    steps.append((
        "P6",
        "Project down from stage 2 and across from stage 1 to mark a1 to f1.",
        [
            line("p2_a", F2["a"], [T2["a"][0], T2["a"][1] - 2.0]),
            line("p2_bf", F2["f"], [T2["b"][0], T2["b"][1] - 2.0]),
            line("p2_ce", F2["e"], [T2["c"][0], T2["c"][1] - 2.0]),
            line("p2_d", F2["d"], [T2["d"][0], T2["d"][1] - 2.0]),
            line("h12_fe", T1["e"], [T2["e"][0] + 2.0, T1["e"][1]]),
            line("h12_ad", T1["d"], [T2["d"][0] + 2.0, T1["d"][1]]),
            line("h12_bc", T1["c"], [T2["c"][0] + 2.0, T1["c"][1]]),
            dot("a1", T2["a"]),
            dot("b1", T2["b"]),
            dot("c1", T2["c"]),
            dot("d1", T2["d"]),
            dot("e1", T2["e"]),
            dot("f1", T2["f"]),
        ],
    ))

    # P7: Join and darken Stage 2 TV
    steps.append((
        "P7",
        "Join and darken a1b1c1d1e1f1. Diagonal a1d1 = 51.96 mm.",
        [
            line("s2_diag", T2["a"], T2["d"]),
            darken("s2_tv", [T2[k] for k in "abcdef"]),
        ],
    ))

    # P8: Stage 3 CONSTRUCTION-FIRST — true diagonal 60 mm at phi = 30° to VP + Locus of d2
    loc_x0 = T3["d"][0] - 8.0
    loc_x1 = d_true[0] + 6.0
    loc_y = T3["d"][1]
    loc_lbl_w, _ = label_dims_mm("Locus of d2", "locus", K)
    fixed_loci = {
        "s3_locus_d": [loc_x1 + 3.0 + loc_lbl_w / 2.0, loc_y],
    }

    steps.append((
        "P8",
        "Stage 3: draw true diagonal 60 mm at 30° to VP and Locus of d2.",
        [
            line("h23_a", T2["d"], [d_true[0] + 6.0, T2["a"][1]]),
            dot("a2", T3["a"]),
            protractor("p_phi", T3["a"], 0, -phi),
            line("s3_true_diag", T3["a"], d_true),
            arc("s3_arc_true", T3["a"], diag, -phi, measure=(T1["a"], T1["d"])),
            locus("s3_locus_d", [loc_x0, loc_y], [loc_x1, loc_y], "Locus of d2", fixed_loci["s3_locus_d"]),
            angle("phi", T3["a"], -phi, 0, 59.0, "φ=30°"),
        ],
    ))

    # P9: Cut apparent diagonal a1d1 = 51.96 mm from pivot onto Locus of d2 -> d2, measure β
    steps.append((
        "P9",
        "Cut a1d1 from a2 onto Locus of d2 for d2. Measure angle β.",
        [
            arc("s3_arc_d", T3["a"], app_diag, -beta_deg, measure=(T2["a"], T2["d"])),
            dot("d2", T3["d"]),
            line("s3_diag", T3["a"], T3["d"]),
            protractor("p_beta", T3["a"], 0, -beta_deg),
            angle("beta", T3["a"], -beta_deg, 0, 31.0, "β"),
        ],
    ))

    # P10: Transfer Stage 2 TV vertices onto a2d2 via 2 compass openings
    steps.append((
        "P10",
        "From a2 and d2, cut arcs from stage 2 TV to mark b2, c2, e2, f2.",
        [
            arc("s3_arc_b_a", T3["a"], r_ab, ang(T3["a"], T3["b"]), measure=(T2["a"], T2["b"]), keep_open=True),
            arc("s3_arc_f_a", T3["a"], r_ab, ang(T3["a"], T3["f"]), measure=(T2["a"], T2["b"]), keep_open=True),
            arc("s3_arc_c_d", T3["d"], r_ab, ang(T3["d"], T3["c"]), measure=(T2["a"], T2["b"]), keep_open=True),
            arc("s3_arc_e_d", T3["d"], r_ab, ang(T3["d"], T3["e"]), measure=(T2["a"], T2["b"]), keep_open=False),
            arc("s3_arc_c_a", T3["a"], r_ac, ang(T3["a"], T3["c"]), measure=(T2["a"], T2["c"]), keep_open=True),
            arc("s3_arc_e_a", T3["a"], r_ac, ang(T3["a"], T3["e"]), measure=(T2["a"], T2["c"]), keep_open=True),
            arc("s3_arc_b_d", T3["d"], r_ac, ang(T3["d"], T3["b"]), measure=(T2["a"], T2["c"]), keep_open=True),
            arc("s3_arc_f_d", T3["d"], r_ac, ang(T3["d"], T3["f"]), measure=(T2["a"], T2["c"]), keep_open=False),
            dot("b2", T3["b"]),
            dot("c2", T3["c"]),
            dot("e2", T3["e"]),
            dot("f2", T3["f"]),
        ],
    ))

    # P11: Darken final TV
    steps.append((
        "P11",
        "Join and darken a2b2c2d2e2f2. This is the final top view.",
        [
            darken("s3_tv", [T3[k] for k in "abcdef"]),
        ],
    ))

    # P12: Project up from Stage 3 TV and across from Stage 2 FV
    h_xmax = max(T3[k][0] for k in "abcdef") + 3.0
    steps.append((
        "P12",
        "Project up from stage 3 and across from stage 2 for a2' to f2'.",
        [
            line(f"p3_{k}", T3[k], [T3[k][0], F3[k][1] + (2.0 if k != "a" else 0.0)]) for k in "abcdef"
        ] + [
            line("h23_bf", F2["b"], [h_xmax, F2["b"][1]]),
            line("h23_ce", F2["c"], [h_xmax, F2["c"][1]]),
            line("h23_d", F2["d"], [h_xmax, F2["d"][1]]),
        ] + [
            {**dot(f"{k}2'", F3[k]), "mask_strokes": ["h23_ce", "h23_d"]} if k == "c" else dot(f"{k}2'", F3[k])
            for k in "abcdef"
        ],
    ))

    # B7: Darken final FV
    steps.append((
        "B7",
        "Join and darken a2'b2'c2'd2'e2'f2'. This is the final front view.",
        [
            darken("s3_fv", [F3[k] for k in "abcdef"]),
        ],
    ))

    fixed_angles = {
        "theta": [F2["a"][0] + 64.5, 15.0],
        "phi": [T3["a"][0] + 67.0, T3["a"][1] - 16.0],
        "beta": [T3["a"][0] + 35.0, T3["a"][1] - 10.5],
    }

    tight_fb = {
        "c2'": [F3["c"][0] - 6.5, (F2["c"][1] + F2["d"][1]) / 2.0],
    }
    placed, tight_used = place_labels(
        steps, K, fixed_angle_labels=fixed_angles, fixed_locus_labels=fixed_loci, tight_fallbacks=tight_fb
    )
    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}

    for sid, txt, _ in steps:
        lines = textwrap.wrap(txt, width=52)
        assert len(lines) <= 2, f"{sid} wraps to {len(lines)} lines at wrap=52: {lines}"

    # Independent 3D verification: X=x, Y=-y_tv (front of VP), Z=y_fv (above HP)
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in "abcdef"}
    sides = [math.dist(P[p], P[q]) for p, q in ("ab", "bc", "cd", "de", "ef", "fa")]
    u = [P["b"][i] - P["a"][i] for i in range(3)]
    w = [P["f"][i] - P["a"][i] for i in range(3)]
    n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
    n_len = math.hypot(*n)
    coplanar = all(
        abs(sum((P[k][i] - P["a"][i]) * n[i] for i in range(3)) / n_len) < 1e-6 for k in "abcdef"
    )
    diag_3d_len = math.dist(P["a"], P["d"])
    diag_3d_hp = math.degrees(math.asin(abs(P["d"][2] - P["a"][2]) / diag_3d_len))
    diag_3d_vp = math.degrees(math.asin(abs(P["d"][1] - P["a"][1]) / diag_3d_len))
    beta_exact = math.degrees(math.asin(math.tan(math.radians(phi))))

    checks = {
        "sides_30": all(abs(x - s) < 1e-6 for x in sides),
        "diag_60": abs(diag_3d_len - diag) < 1e-6,
        "coplanar": coplanar,
        "A_on_HP": abs(P["a"][2]) < 1e-9,
        "diag_to_HP_30": abs(diag_3d_hp - theta) < 1e-6,
        "diag_to_VP_30": abs(diag_3d_vp - phi) < 1e-6,
        "tv_diag_length_51_96": abs(dist(T3["a"], T3["d"]) - app_diag) < 1e-6,
        "beta_35_26": abs(-ang(T3["a"], T3["d"]) - beta_exact) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
    }
    checks["pass"] = all(checks.values())

    v = {
        "schema_version": "1.0",
        "id": "ex5_e02",
        "exercise": "Ex.5",
        "question": "E2",
        "tag": "e02",
        "kind": "planes",
        "route": "PLANE_EXTRA_HEX_DIAG",
        "title": "Projections of planes, E2",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": QUESTION_TEXT,
        "given": {"side": 30, "theta": 30, "phi": 30},
        "given_lines": [
            "Hexagon, side = 30 mm",
            "Corner A on HP",
            "Diag. AD at θ = 30° to HP",
            "Diag. AD at φ = 30° to VP",
        ],
        "derived": {
            "true_diagonal_mm": round(diag, 2),
            "apparent_diagonal_mm": round(app_diag, 2),
            "theta": 30,
            "phi": 30,
            "beta": round(beta_deg, 2),
        },
        "assumed": {
            "stage1_center_front_of_vp_mm": round(-y_c, 2),
            "stage2_a1_x_mm": x2,
            "stage3_pivot_O_mm": R2(T3["a"]),
        },
        "stage3_arc_radii": {
            "a1b1_a1f1_d1c1_d1e1": round(r_ab, 2),
            "a1c1_a1e1_d1b1_d1f1": round(r_ac, 2),
            "a1d1_apparent_diag": round(app_diag, 2),
            "ad_true_diag": round(diag, 2),
        },
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'd2'e2'f2'",
            "TV: a2b2c2d2e2f2",
            f"β ≈ {beta_deg:.0f}° (measured)",
            "a2d2 = 51.96 mm",
        ],
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {},
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "checks": checks,
    }

    extent, min_gap, max_edge = verify_layout_and_clearances(v, placed, K, SCALE, ORIGIN, tight_used=tight_used)
    v["layout"]["extent_mm"] = extent
    v["layout_metrics"] = {"min_dot_label_stroke_gap_mm": min_gap, "max_dot_label_edge_dist_mm": max_edge}
    if tight_used:
        v["layout_metrics"]["tight_labels"] = tight_used
    step_texts = {i: t for i, t, _ in steps}
    return v, step_texts


def plot(v, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Rectangle

    scale = v["layout"]["scale_units_per_mm_max"]
    ox, oy = v["layout"]["origin_units"]
    fig, ax = plt.subplots(figsize=(14.22, 8.0), dpi=100)
    ax.add_patch(Rectangle((-7.11, -4.0), 14.22, 8.0, fill=False, ec="#CBD5E1", lw=1.0, ls="--"))
    for cname, (x0, y0, x1, y1) in CARD_RECTS.items():
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=True, fc="#F1F5F9", ec="#94A3B8", lw=0.9, ls=":"))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, cname, ha="center", va="center", fontsize=10, color="#64748B")

    sx = lambda p: (ox + p[0] * scale, oy + p[1] * scale)
    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                p1, p2 = sx(o["from"]), sx(o["to"])
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                        color="#1E293B" if o["class"] == "xy" else "#94A3B8",
                        lw=1.6 if o["class"] == "xy" else 0.75)
            elif k == "locus":
                p1, p2 = sx(o["from"]), sx(o["to"])
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#B91C1C", lw=1.1, ls="-.")
                lp = sx(o["label_at"])
                ax.text(lp[0], lp[1], o["label"], ha="center", va="center", fontsize=9, color="#B91C1C")
            elif k == "darken":
                pts = o["points"] + ([o["points"][0]] if o["closed"] else [])
                spts = [sx(p) for p in pts]
                ax.plot(*zip(*spts), color="#0F172A", lw=2.0)
            elif k in ("arc", "angle"):
                c = sx(o.get("centre", o.get("vertex")))
                r = o["radius"] * scale
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=o["start_deg"], theta2=o["end_deg"],
                                 color="#7C3AED" if k == "angle" else "#D97706", lw=0.9))
            elif k == "dim":
                p1, p2 = sx(o["from"]), sx(o["to"])
                ax.annotate("", p2, p1, arrowprops=dict(arrowstyle="<->", lw=0.8, shrinkA=0, shrinkB=0, color="#64748B"))
                lp = sx(o["label_at"])
                ax.text(lp[0], lp[1], o["text"], rotation=90 if o["from"][0] == o["to"][0] else 0,
                        ha="center", va="center", fontsize=9)
            elif k == "dot":
                p = sx(o["at"])
                ax.plot(p[0], p[1], "o", ms=5.5, color=o["color"], mec="#0F172A", mew=0.6, zorder=5)
            if k in ("dot", "angle"):
                lp = sx(o["label_at"])
                ax.text(lp[0], lp[1], o.get("label", o.get("text")), ha="center", va="center",
                        fontsize=8.5 if k == "angle" else 9,
                        color="#7C3AED" if k == "angle" else "#111827")
            if k == "text":
                lp = sx(o["at"])
                ax.text(lp[0], lp[1], o["text"], ha="center", va="center", fontsize=10, color="#111827")

    ax.set_aspect("equal")
    ax.set_xlim(-7.25, 7.25)
    ax.set_ylim(-4.15, 4.15)
    ax.axis("off")
    ax.set_title(v["title"], fontsize=13)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def spec(v, st):
    def names(al):
        return ", ".join(o["name"] for o in al)

    rows = "\n".join(f"| {s['id']} | {st[s['id']]} | {names(s['actions'])} |" for s in v["steps"])
    pts = "\n".join(f"| {k} | {p[0]} | {p[1]} |" for k, p in v["coordinates_mm_xy_relative"].items())
    rads = "\n".join(f"- `{k}`: {val} mm" for k, val in v["stage3_arc_radii"].items())
    return f"""# Ex.5 {v['question']} — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view and top view. Corner A rests on HP (`z = 0`).
Initial distance of diagonal AD in front of VP is assumed at {v['assumed']['stage1_center_front_of_vp_mm']} mm so the hexagon clears XY cleanly.

## 2. Verified Coordinates & Compass Radii
| Point | x | y |
|---|---|---|
{pts}

Stage 3 compass radii:
{rads}

Layout: `scale_units_per_mm_max = {v['layout']['scale_units_per_mm_max']}`, `origin_units = {v['layout']['origin_units']}`.
Min dot-label stroke clearance: `{v['layout_metrics']['min_dot_label_stroke_gap_mm']} mm` (>= 2.1 mm).
Max dot-label edge distance: `{v['layout_metrics']['max_dot_label_edge_dist_mm']} mm` (<= 9.5 mm).

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: {"; ".join(v['result_lines'])}

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at: thin chain dash-dot red locus line (`#B91C1C`).
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {{from, to}}: open the compass
  on those two points, carry it to `centre` without changing the opening, then cut.
  `keep_open: true`: the next arc uses the same opening without re-measuring.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex (`a` `#16A34A`, `b` `#0284C7`, `c` `#D81B60`, `d` `#D97706`, `e` `#7C3AED`, `f` `#0D9488`).
"""


def main():
    v, st = build_e02()
    d = ROOT / "problems" / "ex5" / v["tag"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "verified.json").write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    (d / "spec.md").write_bytes(spec(v, st).encode("utf-8"))
    if "--no-png" not in sys.argv:
        plot(v, d / "ref.png")

    index_entry = {
        "id": v["id"],
        "question": v["question"],
        "tag": v["tag"],
        "route": v["route"],
        "status": v["status"],
        "qc_pass": v["checks"]["pass"],
    }
    print(f"=== {v['id']} ===")
    print("checks:", json.dumps(v["checks"]))
    print("layout:", json.dumps(v["layout"]))
    print("metrics:", json.dumps(v["layout_metrics"]))
    print("steps_count:", len(v["steps"]))
    print("\n--- PROPOSED _index.json ENTRY ---")
    print(json.dumps(index_entry, indent=2, ensure_ascii=False))
    print("\n--- PROPOSED tools/step_text/ex5_steps.json['e02'] ---")
    print(json.dumps(st, indent=2, ensure_ascii=False))
    return 0 if v["checks"]["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
