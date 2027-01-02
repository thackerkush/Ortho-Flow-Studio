#!/usr/bin/env python3
"""Ex.5 Q3(a) & Q3(b) hexagonal plane solver (PLANE_CORNER_VP).

First Angle, mm, XY-relative (+y above XY).
ONLY writes owned files:
  - problems/ex5/q03a/{verified.json,spec.md,ref.png}
  - problems/ex5/q03b/{verified.json,spec.md,ref.png}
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
    "O": "#D97706",  # amber (ref origin)
}

# Measured Manim 0.22.1 text metrics at reference scale 0.056
REF_SCALE = 0.056
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05
LOCUS_CH_W, LOCUS_H = 1.65, 2.75  # font_size 15 (vs 18 for point labels)

QUESTION_TEXT = (
    "A regular hexagonal plane figure of side 25 mm, has a corner in the VP "
    "such that its surface is making an angle of 30° with the VP. Draw the "
    "projections of plane when (a) the front view of the diagonal passing "
    "through the corner is inclined at 40° to the H.P. (b) the diagonal "
    "passing through the corner is inclined at 40° to the H.P."
)

# Layout tuning per part (chosen so drawing + all labels clear canvas & UI cards)
SCALE_A, ORIGIN_A = 0.049, [-6.05, -1.32]
SCALE_B, ORIGIN_B = 0.049, [-6.05, -1.32]

# UI card exclusion rects in Manim scene units: (xmin, ymin, xmax, ymax)
# From .agent/skills/orthoflow/core/style_tokens.json (with small safety margin)
CARD_RECTS = {
    "Given": (-6.95, 1.88, -3.55, 3.85),   # top-left card (scaled 0.95, buff 0.30)
    "STEP": (3.60, 1.50, 6.95, 3.85),      # top-right 3.10 x 2.10, buff 0.30
    "RESULT": (3.60, -3.85, 6.95, -1.90),  # bottom-right min_w 3.10, buff 0.30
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


def dot(name, at, mask_strokes=None):
    d = {"op": "dot", "name": name, "label": name, "at": R2(at), "color": COL[name[0]]}
    if mask_strokes:
        d["mask_strokes"] = list(mask_strokes)
    return d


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
    # Fast AABB prefilter (returns >= 2.1 early when clearly separated)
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
        if text.startswith(("θ", "α")):
            return 8.9 * K, 2.7 * K
        return 9.3 * K, 3.2 * K
    raise ValueError(kind)


def place_labels(steps, K, fixed_angle_labels=None, fixed_locus_labels=None, tight_fallbacks=None):
    """Place all labels with >= 2.1 mm clearance from strokes, dots, and other labels.

    `tight_fallbacks`: optional dict {dot_name: (x, y)} used ONLY when a dot is
    geometrically trapped between adjacent vertical projectors with no >= 2.1 mm
    position; recorded explicitly in the returned tight list.
    """
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []  # list of (name, bx)
    tight_used = []

    def ok(bx, c, anchor, ignore_seg_owner=None):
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
        # Debug best near-miss
        best = (-999.0, None, "")
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 9.5:
                continue
            gs = min(seg_box(p, q, bx) for p, q in segs)
            gd = min(p_box(d, bx) - DOT_R * K for d in dots)
            gb = min((box_box(bx, obx) for _, obx in placed), default=99.0)
            crossed = [(R2(p), R2(q)) for p, q in segs if anchor is not None and p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q)]
            g = min(gs, gd, gb)
            if g > best[0] and not crossed:
                best = (g, R2(c), f"seg={gs:.2f},dot={gd:.2f},box={gb:.2f}")
        raise SystemExit(f"no clear label position for {label} (best={best})")

    # 1. Fixed-position texts (X, Y)
    for o in acts:
        if o["op"] == "text":
            w, h = label_dims_mm(o["text"], "text", K)
            bx = box(o["at"], w, h)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append((o["name"], bx))

    # 2. Dimension labels (aligned: horizontal above line, vertical rotated left of line)
    for o in acts:
        if o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:
                o["label_at"] = R2([o["from"][0] - 4.0 * K, (o["from"][1] + o["to"][1]) / 2])
                bx = box(o["label_at"], 2.7 * K, 3.9 * K)
            else:
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 3.6 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            placed.append((o["name"], bx))

    # 3. Locus labels (fixed if requested, otherwise to the right of locus line end)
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

    # 4. Angle labels (keep inside wedge, within 2..9 mm of arc)
    for o in acts:
        if o["op"] == "angle":
            w, h = label_dims_mm(o["text"], "angle", K)
            if fixed_angle_labels and o["name"] in fixed_angle_labels:
                c = fixed_angle_labels[o["name"]]
                bx = box(c, w, h)
                assert ok(bx, c, None), f"fixed angle label {o['name']} at {c} collides"
                o["label_at"] = R2(c)
                placed.append((o["name"], bx))
                continue
            v, r0 = o["vertex"], o["radius"]
            grid = []
            mid_a = (o["start_deg"] + o["end_deg"]) / 2.0
            a_lo, a_hi = o["start_deg"] + 1.0, o["end_deg"] - 1.0
            rr = r0 + 2.0
            while rr <= r0 + 9.0 + 1e-6:
                aa = a_lo
                while aa <= a_hi + 1e-6:
                    c = polar(v, rr, aa)
                    score = abs(rr - r0 - 4.5) + abs(aa - mid_a) / 15.0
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

    # 5. Point labels (most crowded first; place interior-constrained TV dots first)
    crowd_key = lambda o: (
        -1000 if o["name"] in ("e2", "b1f1", "c1e1") else 0,
        -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 9.0),
    )
    prefer_angle = {
        "b2": -20.0,   # outside right of Stage 3 TV (keeps interior pocket free for e2)
        "c2": 10.0,    # outside right
        "d2": -80.0,   # outside below
        "f2": 195.0,   # outside left
    }
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd_key):
        w, h = label_dims_mm(o["label"], "dot", K)
        if o["name"] in prefer_angle:
            pa = prefer_angle[o["name"]]
            # Re-rank candidates by angular closeness to preferred direction, then radius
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
            if tight_fallbacks and o["name"] in tight_fallbacks:
                try:
                    o["label_at"] = search(o["at"], w, h, o["at"], o["label"])
                except SystemExit:
                    tc = tight_fallbacks[o["name"]]
                    bx = box(tc, w, h)
                    gs = min(seg_box(p, q, bx) for p, q in segs)
                    gd = min(p_box(d, bx) - DOT_R * K for d in dots)
                    gb = min((box_box(bx, obx) for _, obx in placed), default=99.0)
                    ed = p_box(o["at"], bx)
                    assert ed <= 9.5, f"tight label {o['name']} edge {ed:.2f} > 9.5"
                    assert not any(p_seg(o["at"], p, q) > 0.3 and cross(o["at"], tc, p, q) for p, q in segs), (
                        f"tight label {o['name']} sightline crossed"
                    )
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
            else:
                o["label_at"] = search(o["at"], w, h, o["at"], o["label"])

    return placed, tight_used


def verify_layout_and_clearances(v, placed, K, scale, origin, tight_used=None):
    """Verify canvas bounds, UI card avoidance, label clearances, sightlines, compass & step wrapping."""
    tight_names = {t["label"] for t in (tight_used or [])}
    ox, oy = origin
    to_scene = lambda p: (ox + p[0] * scale, oy + p[1] * scale)

    def rect_in_rect(inner, outer):
        return inner[0] >= outer[0] and inner[1] >= outer[1] and inner[2] <= outer[2] and inner[3] <= outer[3]

    def rects_overlap(a, b):
        return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

    acts = [o for s in v["steps"] for o in s["actions"]]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]

    # Check canvas & card avoidance for all labels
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

    # Check canvas & card avoidance for all strokes & dots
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

    # Re-verify point label edge distances & sightlines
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

    # Re-verify compass measure tolerances
    for o in acts:
        if o["op"] == "arc" and "measure" in o:
            m = o["measure"]
            d = dist(m["from"], m["to"])
            if abs(d - o["radius"]) > 0.05:
                layout_issues.append(f"arc {o['name']}: |measure({d:.3f}) - radius({o['radius']})| > 0.05")

    # Compute tight extent_mm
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


def build_q03(part: str):
    """Build verified.json and step texts for Ex.5 Q3(a) or Q3(b)."""
    assert part in ("a", "b")
    s = 25.0
    diag = 2.0 * s  # 50.0 mm
    phi = 30.0      # plane surface to VP
    theta = 40.0    # FV diag (a) or true diag (b) to HP
    h = s * math.sqrt(3.0) / 2.0  # 21.650635 mm
    c30, s30 = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    app_diag = diag * c30         # 43.30127 mm

    scale, origin = (SCALE_A, ORIGIN_A) if part == "a" else (SCALE_B, ORIGIN_B)
    K = REF_SCALE / scale

    # Stage horizontal anchors (mm)
    x1 = 0.0
    x2 = 60.0
    z0 = 32.0   # height of horizontal diagonal a'd' above XY (b',c' at 10.35 mm, f',e' at 53.65 mm)

    # Stage 1 FV: true hexagon, corner a' on left, d' on right, a'd' horizontal
    F1 = {
        "a": [x1, z0],
        "b": [x1 + s / 2, z0 - h],
        "c": [x1 + 3 * s / 2, z0 - h],
        "d": [x1 + 2 * s, z0],
        "e": [x1 + 3 * s / 2, z0 + h],
        "f": [x1 + s / 2, z0 + h],
    }
    # Stage 1 TV: on XY (corner a in VP -> distance to VP = 0)
    T1 = {k: [F1[k][0], 0.0] for k in "abcdef"}

    # Stage 2 TV: line inclined downward at phi = 30° to XY from a1 on XY
    T2 = {k: [x2 + (F1[k][0] - x1) * c30, -(F1[k][0] - x1) * s30] for k in "abcdef"}
    # Stage 2 FV: projected up from Stage 2 TV and across from Stage 1 FV
    F2 = {k: [T2[k][0], F1[k][1]] for k in "abcdef"}

    # Stage 3 FV rotation angle
    if part == "a":
        rot_deg = theta  # 40° (front view diagonal inclination given)
        alpha_deg = None
        x3 = 140.0
        a2_y = 25.0
    else:
        # True-length rotation: true diag 50 at 40° to HP sets Locus of d2' height = 50*sin(40°)
        dz = diag * math.sin(math.radians(theta))
        rot_deg = math.degrees(math.asin(dz / app_diag))  # 47.921486°
        alpha_deg = rot_deg
        x3 = 142.0
        a2_y = 17.5

    cr, sr = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    F3 = {}
    for k in "abcdef":
        u, w = F2[k][0] - F2["a"][0], F2[k][1] - F2["a"][1]
        F3[k] = [x3 + u * cr - w * sr, a2_y + u * sr + w * cr]
    # Stage 3 TV: project vertically down from F3 and horizontally across from T2
    T3 = {k: [F3[k][0], T2[k][1]] for k in "abcdef"}

    # Common Stage 1 & 2 distances for compass transfer
    r_ab = dist(F2["a"], F2["b"])  # = r_af = r_dc = r_de = 24.2061 mm
    r_ac = dist(F2["a"], F2["c"])  # = r_ae = r_db = r_df = 39.0312 mm
    assert abs(r_ab - dist(F2["a"], F2["f"])) < 1e-9
    assert abs(r_ab - dist(F2["d"], F2["c"])) < 1e-9
    assert abs(r_ab - dist(F2["d"], F2["e"])) < 1e-9
    assert abs(r_ac - dist(F2["a"], F2["e"])) < 1e-9
    assert abs(r_ac - dist(F2["d"], F2["b"])) < 1e-9
    assert abs(r_ac - dist(F2["d"], F2["f"])) < 1e-9

    # XY extent
    xy_l = -8.5
    xy_r = max(F3[k][0] for k in "abcdef") + 8.0
    if part == "b":
        d_true = polar(F3["a"], diag, theta)
        xy_r = max(xy_r, d_true[0] + 8.5)
    dim_y = F1["f"][1] + 5.0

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

    # P1: Stage 1 base edge b'c' = 25 mm above XY
    steps.append((
        "P1",
        "Assume plane parallel to VP. Draw b'c' = 25 mm above XY.",
        [
            line("s1_bc", F1["b"], F1["c"]),
            dot("b'", F1["b"]),
            dot("c'", F1["c"]),
        ],
    ))

    # P2: Protractor 120° at b' and c', cut 25 mm arcs to mark a' and d'
    steps.append((
        "P2",
        "At b' and c', set 120° with protractor. Cut 25 mm arcs to get a', d'.",
        [
            protractor("p_b", F1["b"], 0, 120),
            line("s1_ba", F1["b"], F1["a"]),
            arc("s1_arc_a", F1["b"], s, 120, measure=(F1["b"], F1["c"]), keep_open=True),
            dot("a'", F1["a"]),
            protractor("p_c", F1["c"], 180, 60),
            line("s1_cd", F1["c"], F1["d"]),
            arc("s1_arc_d", F1["c"], s, 60, measure=(F1["b"], F1["c"]), keep_open=False),
            dot("d'", F1["d"]),
        ],
    ))

    # P3: Complete hexagon with f' and e', darken, and dimension side 25 mm above f'e'
    steps.append((
        "P3",
        "Mark f' and e' at 25 mm from a' and d'. Darken hexagon a'b'c'd'e'f'.",
        [
            line("s1_diag", F1["a"], F1["d"]),
            protractor("p_a", F1["a"], 0, 60),
            line("s1_af", F1["a"], F1["f"]),
            arc("s1_arc_f", F1["a"], s, 60, measure=(F1["b"], F1["c"]), keep_open=True),
            dot("f'", F1["f"]),
            protractor("p_d", F1["d"], 180, 120),
            line("s1_de", F1["d"], F1["e"]),
            arc("s1_arc_e", F1["d"], s, 120, measure=(F1["b"], F1["c"]), keep_open=False),
            dot("e'", F1["e"]),
            line("s1_fe", F1["f"], F1["e"]),
            darken("s1_fv", [F1[k] for k in "abcdef"]),
            line("ext_f", F1["f"], [F1["f"][0], dim_y + 2.0]),
            line("ext_e", F1["e"], [F1["e"][0], dim_y + 2.0]),
            {"op": "dim", "name": "dim_side", "from": R2([F1["f"][0], dim_y]), "to": R2([F1["e"][0], dim_y]), "text": "25", "align": "aligned"},
        ],
    ))

    # P4: Project down to XY for Stage 1 TV (corner a in VP -> on XY)
    steps.append((
        "P4",
        "Project down to XY to get a, bf, ce and d. Darken the top view.",
        [
            line("p1_a", F1["a"], T1["a"]),
            line("p1_bf", F1["f"], T1["b"]),
            line("p1_ce", F1["e"], T1["c"]),
            line("p1_d", F1["d"], T1["d"]),
            dot("a", T1["a"]),
            dot("bf", T1["b"]),
            dot("ce", T1["c"]),
            dot("d", T1["d"]),
            darken("s1_tv", [T1["a"], T1["d"]], False),
        ],
    ))

    # P5: Stage 2 TV inclined at phi = 30° downward from XY
    steps.append((
        "P5",
        "Stage 2: draw a 30° line below XY from a1. Cut stage 1 distances.",
        [
            dot("a1", T2["a"]),
            protractor("p_phi", T2["a"], 0, -phi),
            line("s2_ref", T2["a"], polar(T2["a"], diag + 7.0, -phi)),
            arc("s2_arc_bf", T2["a"], dist(T1["a"], T1["b"]), -phi, measure=(T1["a"], T1["b"])),
            dot("b1f1", T2["b"]),
            arc("s2_arc_ce", T2["a"], dist(T1["a"], T1["c"]), -phi, measure=(T1["a"], T1["c"])),
            dot("c1e1", T2["c"]),
            arc("s2_arc_d", T2["a"], dist(T1["a"], T1["d"]), -phi, measure=(T1["a"], T1["d"])),
            dot("d1", T2["d"]),
            darken("s2_tv", [T2["a"], T2["d"]], False),
            angle("phi", T2["a"], -phi, 0, 54.0, "φ=30°"),
        ],
    ))

    # P6: Project up from Stage 2 TV and across from Stage 1 FV
    steps.append((
        "P6",
        "Project up from stage 2 and across from stage 1 to mark a1' to f1'.",
        [
            line("p2_a", T2["a"], [F2["a"][0], F2["a"][1] + 2.0]),
            line("p2_bf", T2["b"], [F2["f"][0], F2["f"][1] + 2.0]),
            line("p2_ce", T2["c"], [F2["e"][0], F2["e"][1] + 2.0]),
            line("p2_d", T2["d"], [F2["d"][0], F2["d"][1] + 2.0]),
            line("h12_fe", F1["e"], [F2["e"][0] + 2.0, F1["e"][1]]),
            line("h12_ad", F1["d"], [F2["d"][0] + 2.0, F1["d"][1]]),
            line("h12_bc", F1["c"], [F2["c"][0] + 2.0, F1["c"][1]]),
            dot("a1'", F2["a"]),
            dot("b1'", F2["b"]),
            dot("c1'", F2["c"]),
            dot("d1'", F2["d"]),
            dot("e1'", F2["e"]),
            dot("f1'", F2["f"]),
        ],
    ))

    # P7: Join and darken Stage 2 FV
    steps.append((
        "P7",
        "Join and darken a1'b1'c1'd1'e1'f1'. Diagonal a1'd1' = 43.30 mm.",
        [
            line("s2_diag", F2["a"], F2["d"]),
            darken("s2_fv", [F2[k] for k in "abcdef"]),
        ],
    ))

    fixed_angles = {}
    fixed_loci = {}

    if part == "a":
        O = [x3 - a2_y / math.tan(math.radians(theta)), 0.0]
        # P8: Stage 3 FV diagonal at theta = 40° to XY
        steps.append((
            "P8",
            "Stage 3: draw 40° line from O on XY. Cut a1'd1' from a2' to get d2'.",
            [
                dot("O", O),
                protractor("p_theta", O, 0, theta),
                line("s3_line", O, polar(O, dist(O, F3["d"]) + 6.0, theta)),
                dot("a2'", F3["a"]),
                arc("s3_arc_d", F3["a"], app_diag, theta, measure=(F2["a"], F2["d"])),
                dot("d2'", F3["d"]),
                angle("alpha", O, 0, theta, 10.0, "α=40°"),
            ],
        ))
        p_transfer_id, p_darken_fv_id, p_proj_tv_id = "P9", "P10", "P11"
    else:
        d_true = polar(F3["a"], diag, theta)
        loc_x0 = F3["d"][0] - 8.0
        loc_x1 = d_true[0] + 6.0
        loc_y = F3["d"][1]
        assert abs(d_true[1] - loc_y) < 1e-6
        loc_lbl_w, _ = label_dims_mm("Locus of d2'", "locus", K)
        fixed_loci["s3_locus_d"] = [loc_x1 + 2.8 + loc_lbl_w / 2.0, loc_y]

        # P8: True diagonal 50 mm at 40° to HP + Locus of d2'
        steps.append((
            "P8",
            "Stage 3: draw true diagonal 50 mm at 40° to HP and Locus of d2'.",
            [
                line("s3_href", [F3["a"][0] - 5.0, F3["a"][1]], [F3["a"][0] + 44.0, F3["a"][1]]),
                dot("a2'", F3["a"], mask_strokes=["p3_a", "p3_f"]),
                protractor("p_theta", F3["a"], 0, theta),
                line("s3_true_diag", F3["a"], d_true),
                arc("s3_arc_true", F3["a"], diag, theta, measure=(F1["a"], F1["d"])),
                locus("s3_locus_d", [loc_x0, loc_y], [loc_x1, loc_y], "Locus of d2'", fixed_loci["s3_locus_d"]),
                angle("theta", F3["a"], 0, theta, 14.0, "θ=40°"),
            ],
        ))
        # P9: Cut apparent diagonal 43.30 mm onto Locus of d2', measure alpha
        steps.append((
            "P9",
            "Cut a1'd1' from a2' onto Locus of d2' for d2'. Measure angle α.",
            [
                arc("s3_arc_d", F3["a"], app_diag, alpha_deg, measure=(F2["a"], F2["d"])),
                dot("d2'", F3["d"]),
                line("s3_diag", F3["a"], F3["d"]),
                protractor("p_alpha", F3["a"], 0, alpha_deg),
                angle("alpha", F3["a"], 0, alpha_deg, 30.0, "α"),
            ],
        ))
        fixed_angles["theta"] = [F3["a"][0] + 21.2, F3["a"][1] + 3.7]
        fixed_angles["alpha"] = [F3["a"][0] + 21.5, F3["a"][1] + 9.6]
        p_transfer_id, p_darken_fv_id, p_proj_tv_id = "P10", "P11", "P12"

    # Transfer Stage 2 FV vertices onto a2'd2' with 2 compass openings (keep_open=True)
    steps.append((
        p_transfer_id,
        "From a2' and d2', cut arcs from stage 2 FV to mark b2', c2', e2', f2'.",
        [
            arc("s3_arc_b_a", F3["a"], r_ab, ang(F3["a"], F3["b"]), measure=(F2["a"], F2["b"]), keep_open=True),
            arc("s3_arc_f_a", F3["a"], r_ab, ang(F3["a"], F3["f"]), measure=(F2["a"], F2["b"]), keep_open=True),
            arc("s3_arc_c_d", F3["d"], r_ab, ang(F3["d"], F3["c"]), measure=(F2["a"], F2["b"]), keep_open=True),
            arc("s3_arc_e_d", F3["d"], r_ab, ang(F3["d"], F3["e"]), measure=(F2["a"], F2["b"]), keep_open=False),
            arc("s3_arc_c_a", F3["a"], r_ac, ang(F3["a"], F3["c"]), measure=(F2["a"], F2["c"]), keep_open=True),
            arc("s3_arc_e_a", F3["a"], r_ac, ang(F3["a"], F3["e"]), measure=(F2["a"], F2["c"]), keep_open=True),
            arc("s3_arc_b_d", F3["d"], r_ac, ang(F3["d"], F3["b"]), measure=(F2["a"], F2["c"]), keep_open=True),
            arc("s3_arc_f_d", F3["d"], r_ac, ang(F3["d"], F3["f"]), measure=(F2["a"], F2["c"]), keep_open=False),
            dot("b2'", F3["b"]),
            dot("c2'", F3["c"]),
            dot("e2'", F3["e"]),
            dot("f2'", F3["f"]),
        ],
    ))

    # Join and darken Stage 3 FV
    steps.append((
        p_darken_fv_id,
        "Join and darken a2'b2'c2'd2'e2'f2'. This is the final front view.",
        [
            darken("s3_fv", [F3[k] for k in "abcdef"]),
        ],
    ))

    # Project vertically down from Stage 3 FV and horizontally from Stage 2 TV
    h_xmax = max(F3[k][0] for k in "abcdef") + 3.0
    steps.append((
        p_proj_tv_id,
        "Project down from stage 3 and across from stage 2 to get a2 to f2.",
        [
            line(f"p3_{k}", F3[k], [F3[k][0], T3[k][1] - (2.0 if k != "a" else 0.0)]) for k in "abcdef"
        ] + [
            line("h23_bf", T2["b"], [h_xmax, T2["b"][1]]),
            line("h23_ce", T2["c"], [h_xmax, T2["c"][1]]),
            line("h23_d", T2["d"], [h_xmax, T2["d"][1]]),
        ] + [
            dot(f"{k}2", T3[k], mask_strokes=["p3_a", "p3_f"] if (part == "b" and k == "a") else None) for k in "abcdef"
        ],
    ))

    # B7: Darken final TV
    steps.append((
        "B7",
        "Join and darken a2b2c2d2e2f2. This is the required top view.",
        [
            darken("s3_tv", [T3[k] for k in "abcdef"]),
        ],
    ))

    # Place labels and verify
    tight_fb = {}
    if part == "b":
        # Geometric theorem: in Q3(b) (side=25, phi=30°, alpha=47.92°), vertical projectors
        # p3_f (-8.81 mm) and p3_e (+5.71 mm) flank p3_a (0) horizontally across the full height
        # between f2' and f2, so neither a2' nor a2 has a position clearing both p3_f and p3_a
        # by >= 2.1 mm at scale <= 0.056. Centering each between p3_f and p3_a maximizes the
        # symmetric gap (a2' below s3_href; a2 above XY).
        x_mid_fa = (F3["f"][0] + F3["a"][0]) / 2.0
        tight_fb["a2'"] = [x_mid_fa, F3["a"][1] - 4.5]
        tight_fb["a2"] = [x_mid_fa, 4.5]
    placed, tight_used = place_labels(
        steps, K, fixed_angle_labels=fixed_angles, fixed_locus_labels=fixed_loci, tight_fallbacks=tight_fb
    )
    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}

    # Check step text wrapping at wrap=52
    for sid, txt, _ in steps:
        lines = textwrap.wrap(txt, width=52)
        assert len(lines) <= 2, f"{part}/{sid} wraps to {len(lines)} lines at wrap=52: {lines}"

    # Independent 3D verification
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in "abcdef"}
    sides = [math.dist(P[p], P[q]) for p, q in ("ab", "bc", "cd", "de", "ef", "fa")]
    u = [P["b"][i] - P["a"][i] for i in range(3)]
    w = [P["f"][i] - P["a"][i] for i in range(3)]
    n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
    n_len = math.hypot(*n)
    coplanar = all(
        abs(sum((P[k][i] - P["a"][i]) * n[i] for i in range(3)) / n_len) < 1e-6 for k in "abcdef"
    )
    plane_to_vp = math.degrees(math.acos(abs(n[1]) / n_len))
    diag_3d_len = math.dist(P["a"], P["d"])
    diag_3d_hp = math.degrees(math.asin(abs(P["d"][2] - P["a"][2]) / diag_3d_len))
    diag_fv_hp = ang(F3["a"], F3["d"])

    checks = {
        "sides_25": all(abs(x - s) < 1e-6 for x in sides),
        "coplanar": coplanar,
        "plane_to_VP_30": abs(plane_to_vp - phi) < 1e-6,
        "A_in_VP": abs(P["a"][1]) < 1e-9,
        "fv_diag_length_43_30": abs(dist(F3["a"], F3["d"]) - app_diag) < 1e-6,
        "all_in_first_quadrant": all(p[1] > -1e-9 and p[2] > 0 for p in P.values()),
    }
    if part == "a":
        checks["fv_diag_to_HP_40"] = abs(diag_fv_hp - theta) < 1e-6
    else:
        alpha_exact = math.degrees(math.asin(math.sin(math.radians(theta)) / math.cos(math.radians(phi))))
        checks["true_diag_50"] = abs(diag_3d_len - diag) < 1e-6
        checks["true_diag_to_HP_40"] = abs(diag_3d_hp - theta) < 1e-6
        checks["alpha_47_92"] = abs(diag_fv_hp - alpha_exact) < 1e-6
    checks["pass"] = all(checks.values())

    tag = f"q03{part}"
    pid = f"ex5_{tag}"
    q_label = f"3({part})"
    if part == "a":
        given = {"side": 25, "phi": 30, "alpha": 40}
        given_lines = ["Hexagon, side = 25 mm", "Corner A in VP", "Plane at φ = 30° to VP", "FV diag AD at α = 40° to HP"]
        derived = {"phi": 30, "alpha": 40, "apparent_diagonal_mm": round(app_diag, 2)}
        result_lines = ["FV: a2'b2'c2'd2'e2'f2'", "TV: a2b2c2d2e2f2", "a1'd1' = 43.30 mm", "FV AD at 40° to HP"]
        sheet_note = (
            "Method and shape match page 3(a) of q5_reference.pdf. "
            "Note on comparison note 'Q3b FV diagonal 47.9': 47.92° (≈ 48°) is the apparent angle α in Q3(b), "
            "not a diagonal length (the apparent FV diagonal length in both (a) and (b) is 50*cos(30°) = 43.30 mm)."
        )
    else:
        given = {"side": 25, "phi": 30, "theta": 40}
        given_lines = ["Hexagon, side = 25 mm", "Corner A in VP", "Plane at φ = 30° to VP", "True diag AD at θ = 40° to HP"]
        derived = {"phi": 30, "theta": 40, "alpha": round(alpha_deg, 2), "apparent_diagonal_mm": round(app_diag, 2)}
        result_lines = ["FV: a2'b2'c2'd2'e2'f2'", "TV: a2b2c2d2e2f2", f"α ≈ {alpha_deg:.0f}° (measured)", "a2'd2' = 43.30 mm"]
        sheet_note = (
            "Method and shape match page 3(b) of q5_reference.pdf (true-length rotation with Locus of d2'). "
            "Note on comparison note 'Q3b FV diagonal 47.9': analytically "
            "α = asin(50*sin(40°)/(50*cos(30°))) = 47.92° (≈ 47.9°) is the APPARENT FV inclination angle α, NOT the diagonal length! "
            "The foreshortened FV diagonal length is 50*cos(30°) = 43.30 mm. "
            "Layout note: projectors p3_f (-8.81 mm) and p3_e (+5.71 mm) flank p3_a (0), so labels a2' (1.18 mm gap) "
            "and a2 (1.72 mm gap) are centered in the widest corridor between p3_f and p3_a."
        )

    radii_info = {
        "a1'b1'_a1'f1'_d1'c1'_d1'e1'": round(r_ab, 2),
        "a1'c1'_a1'e1'_d1'b1'_d1'f1'": round(r_ac, 2),
        "a1'd1'_apparent_diag": round(app_diag, 2),
    }
    if part == "b":
        radii_info["a'd'_true_diag"] = round(diag, 2)

    v = {
        "schema_version": "1.0",
        "id": pid,
        "exercise": "Ex.5",
        "question": q_label,
        "tag": tag,
        "kind": "planes",
        "route": "PLANE_CORNER_VP",
        "title": f"Projections of planes, Q{q_label}",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": QUESTION_TEXT,
        "given": given,
        "given_lines": given_lines,
        "derived": derived,
        "stage3_arc_radii": radii_info,
        "coordinates_mm_xy_relative": coords,
        "result_lines": result_lines,
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": scale,
            "origin_units": origin,
            "extent_mm": {},
        },
        "faculty_sheet": {"status": "MATCH", "note": sheet_note},
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "checks": checks,
    }

    extent, min_gap, max_edge = verify_layout_and_clearances(v, placed, K, scale, origin, tight_used=tight_used)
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
    # Draw canvas & UI card guides lightly for visual layout sanity check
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
    return f"""# Ex.5 Q{v['question']} — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view and top view. Corner A lies in VP (distance from VP = 0 mm, no zero dimension shown).
Initial height of diagonal a'd' above XY is assumed at 32 mm so the hexagon clears XY cleanly.

### Verification note on "Q3b FV diagonal 47.9"
- Foreshortened FV diagonal length in both Q3(a) and Q3(b): `50 × cos(30°) = 43.30 mm`.
- In Q3(b), analytically `α = asin(50 × sin(40°) / (50 × cos(30°))) = 47.92°` (≈ `47.9°`) — this is the **apparent FV inclination angle α**, NOT a diagonal length.

### Tight-cell note (Q3(b))
{("None — every label clears all strokes, dots, and other labels by >= 2.1 mm." if not v["layout_metrics"].get("tight_labels") else "Projectors `p3_f` (`-8.81 mm`) and `p3_e` (`+5.71 mm`) flank `p3_a` (`0`) horizontally across the full height from `f2'` to `f2`, so no position clears both `p3_f` and `p3_a` by >= 2.1 mm at `scale <= 0.056`. Tight labels centered in that corridor: " + ", ".join(f"`{t['label']}` at `{t['at']}` (stroke gap `{t['min_stroke_gap_mm']} mm`, edge `{t['edge_dist_mm']} mm`)" for t in v["layout_metrics"]["tight_labels"]) + ".")}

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
    out = ROOT / "problems" / "ex5"
    step_entries = {}
    index_entries = []
    bad = 0

    for part in ("a", "b"):
        v, st = build_q03(part)
        d = out / v["tag"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "verified.json").write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
        (d / "spec.md").write_bytes(spec(v, st).encode("utf-8"))
        if "--no-png" not in sys.argv:
            plot(v, d / "ref.png")
        step_entries[v["tag"]] = st
        index_entries.append({
            "id": v["id"],
            "question": v["question"],
            "tag": v["tag"],
            "route": v["route"],
            "status": v["status"],
            "qc_pass": v["checks"]["pass"],
            "faculty_sheet": v["faculty_sheet"]["status"],
        })
        bad += not v["checks"]["pass"]
        print(f"=== {v['id']} ===")
        print("checks:", json.dumps(v["checks"]))
        print("layout:", json.dumps(v["layout"]))
        print("metrics:", json.dumps(v["layout_metrics"]))
        print("steps_count:", len(v["steps"]))

    print("\n--- PROPOSED _index.json ENTRIES ---")
    print(json.dumps(index_entries, indent=2, ensure_ascii=False))
    print("\n--- PROPOSED tools/step_text/ex5_steps.json ENTRIES ---")
    print(json.dumps(step_entries, indent=2, ensure_ascii=False))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
