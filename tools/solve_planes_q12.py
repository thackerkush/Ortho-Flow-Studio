#!/usr/bin/env python3
"""Ex.5 Q12(a) & Q12(b) 30°-60° set-square solver (PLANE_SETSQUARE_HP).

First Angle, mm, XY-relative (+y above XY).
ONLY writes owned files:
  - problems/ex5/q12a/{verified.json,spec.md,ref.png}
  - problems/ex5/q12b/{verified.json,spec.md,ref.png}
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
SYLLABUS = ROOT / "docs" / "102es_syllabus_rules.txt"

# Distinct readable vertex colors on white (#FFFFFF)
COL = {
    "a": "#16A34A",  # green
    "b": "#0284C7",  # blue
    "c": "#D81B60",  # magenta
    "O": "#D97706",  # amber (ref origin)
}

# Measured Manim 0.22.1 text metrics at reference scale 0.056
REF_SCALE = 0.056
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05
LOCUS_CH_W, LOCUS_H = 1.65, 2.75

# Layout parameters (tuned to keep >=0.2u clear of GIVEN/STEP/RESULT cards and canvas edges)
LAYOUT = {
    "q12a": {"scale": 0.037, "origin": [-6.05, 0.25]},
    "q12b": {"scale": 0.036, "origin": [-6.10, 0.25]},
}

# Canvas & card guard rects in Manim units (from .agent/skills/orthoflow/core/style_tokens.json)
CANVAS = (-7.11, -4.0, 7.11, 4.0)
CARD_RECTS = {
    "GIVEN": (-7.11, 1.90, -3.65, 4.0),
    "STEP": (3.65, 1.55, 7.11, 4.0),
    "RESULT": (3.65, -4.0, 7.11, -1.95),
}

# Active globals set per problem
SCALE = 0.038
ORIGIN = [-6.00, 0.25]
K = REF_SCALE / SCALE


def set_layout(tag: str) -> None:
    global SCALE, ORIGIN, K
    cfg = LAYOUT[tag]
    SCALE = float(cfg["scale"])
    ORIGIN = list(cfg["origin"])
    K = REF_SCALE / SCALE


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
        assert abs(m_len - r) < 1e-4, f"{name}: measured {m_len:.6f} != radius {r:.6f}"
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
    return {
        "op": "protractor",
        "name": name,
        "vertex": R2(v),
        "start_deg": round(float(s), 2),
        "end_deg": round(float(e), 2),
    }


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


def label_dims(text: str, kind: str = "dot") -> tuple[float, float]:
    if kind == "locus":
        return (LOCUS_CH_W * len(text) * K, LOCUS_H * K)
    if kind == "angle":
        if len(text) == 1:
            return (2.6 * K, 3.4 * K)
        return (9.3 * K, 3.2 * K)
    if kind == "text":
        return (CH_W * K, LBL_H * K)
    w = CH_W * sum(ch.isalnum() for ch in text) + PRIME_W * text.count("'")
    return (w * K, LBL_H * K)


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


def to_manim(pt_mm):
    return (ORIGIN[0] + pt_mm[0] * SCALE, ORIGIN[1] + pt_mm[1] * SCALE)


def box_mm_to_manim(bx):
    x1, y1 = to_manim((bx[0], bx[1]))
    x2, y2 = to_manim((bx[2], bx[3]))
    return (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))


def rect_inside_canvas(r, margin=0.06):
    return (
        r[0] >= CANVAS[0] + margin
        and r[1] >= CANVAS[1] + margin
        and r[2] <= CANVAS[2] - margin
        and r[3] <= CANVAS[3] - margin
    )


def rects_overlap(a, b):
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


def place_labels(steps, tag: str, overrides: dict[str, list[float]] | None = None):
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []

    def ok(bx, c, anchor, check_cross=True, max_gap=11.0):
        if any(seg_box(p, q, bx) < 2.1 for p, q in segs):
            return False
        if any(p_box(d, bx) - DOT_R * K < 2.1 for d in dots):
            return False
        if any(box_box(bx, o) < 2.1 for o in placed):
            return False
        if check_cross and anchor is not None:
            for p, q in segs:
                if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q):
                    return False
        if anchor is not None and p_box(anchor, bx) > max_gap:
            return False
        rm = box_mm_to_manim(bx)
        if not rect_inside_canvas(rm, margin=0.08):
            return False
        if any(rects_overlap(rm, cr) for cr in CARD_RECTS.values()):
            return False
        return True

    def search(origin, w, h, anchor, label, max_r_mm=22.0, max_gap=11.5):
        cands = [polar(origin, r / 2, t) for r in range(6, int(max_r_mm * 2) + 1, 2) for t in range(0, 360, 10)]
        for c in cands:
            bx = box(c, w, h)
            if ok(bx, c, anchor, check_cross=True, max_gap=max_gap):
                placed.append(bx)
                return R2(c)
        # Fallback allowing slightly wider gap without crossing
        for c in cands:
            bx = box(c, w, h)
            if ok(bx, c, anchor, check_cross=True, max_gap=16.0):
                placed.append(bx)
                return R2(c)
        raise SystemExit(f"[{tag}] no clear label position for {label} at {origin}")

    # Fixed-position texts (X, Y)
    for o in acts:
        if o["op"] == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"[{tag}] text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append(box(o["at"], CH_W * K, LBL_H * K))

    # Fixed-position dims (strictly vertical or horizontal)
    for o in acts:
        if o["op"] == "dim":
            p1, p2 = o["from"], o["to"]
            if abs(p2[0] - p1[0]) < 1e-9:
                o["label_at"] = R2([p1[0] - 4.0 * K, (p1[1] + p2[1]) / 2])
                bx = box(o["label_at"], 2.7 * K, 3.9 * K)
            elif abs(p2[1] - p1[1]) < 1e-9:
                o["label_at"] = R2([(p1[0] + p2[0]) / 2, p1[1] + 3.6 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            else:
                raise SystemExit(f"[{tag}] dim {o['name']} must be strictly horizontal or vertical")
            placed.append(bx)

    # Fixed-position locus labels (verify clearance!)
    for o in acts:
        if o["op"] == "locus" and o.get("label"):
            w, h = label_dims(o["label"], "locus")
            bx = box(o["label_at"], w, h)
            sg = min(seg_box(p, q, bx) for p, q in segs)
            dg = min(p_box(d, bx) - DOT_R * K for d in dots)
            if sg < 2.05 or dg < 2.05:
                # Auto-nudge along/below locus if needed
                fx, fy = o["from"]
                tx, ty = o["to"]
                found = None
                for dy in (-5.5, 5.5, -6.5, 6.5, -7.5, 7.5):
                    for frac in (0.78, 0.72, 0.65, 0.25, 0.20, 0.85, 0.50):
                        c = [fx + (tx - fx) * frac, fy + dy]
                        cbx = box(c, w, h)
                        if ok(cbx, c, None, check_cross=False):
                            found = (c, cbx)
                            break
                    if found:
                        break
                if not found:
                    raise SystemExit(f"[{tag}] locus {o['name']} label {o['label']} clearance failed (sg={sg:.2f}, dg={dg:.2f})")
                o["label_at"] = R2(found[0])
                bx = found[1]
            placed.append(bx)

    # Angle labels: strictly inside their sector
    for o in acts:
        if o["op"] == "angle":
            w, h = label_dims(o["text"], "angle")
            v, r0 = o["vertex"], o["radius"]
            s_deg, e_deg = min(o["start_deg"], o["end_deg"]), max(o["start_deg"], o["end_deg"])
            mid_deg = (s_deg + e_deg) / 2.0
            grid = []
            for rr_step in range(int(r0 + 2.0), int(r0 + 18.0) + 1):
                rr = float(rr_step)
                for a_off in range(-25, 26, 2):
                    a = mid_deg + a_off
                    if not (s_deg + 1.5 < a < e_deg - 1.5):
                        continue
                    c = polar(v, rr, a)
                    score = abs(rr - (r0 + 5.0)) + abs(a - mid_deg) / 10.0
                    grid.append((score, c))
            found = None
            for _, c in sorted(grid):
                bx = box(c, w, h)
                if ok(bx, c, None, check_cross=False):
                    found = (c, bx)
                    break
            if not found:
                for rr_step in range(max(8, int(r0 - 12.0)), int(r0 + 28.0) + 1):
                    rr = float(rr_step)
                    for a_off in range(-30, 31, 2):
                        a = mid_deg + a_off
                        if not (s_deg + 0.5 < a < e_deg - 0.5):
                            continue
                        c = polar(v, rr, a)
                        bx = box(c, w, h)
                        if ok(bx, c, None, check_cross=False):
                            found = (c, bx)
                            break
                    if found:
                        break
            assert found is not None, f"[{tag}] no clear angle label for {o['name']} ({o['text']})"
            o["label_at"] = R2(found[0])
            placed.append(found[1])

    # Dot labels: apply explicit overrides first, then most crowded dots
    overrides = overrides or {}
    crowd = lambda o: -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 8)
    for o in (o for o in acts if o["op"] == "dot" and o["name"] in overrides):
        t = o["label"]
        w, h = label_dims(t, "dot")
        o["label_at"] = R2(overrides[o["name"]])
        placed.append(box(o["label_at"], w, h))
    for o in sorted((o for o in acts if o["op"] == "dot" and o["name"] not in overrides), key=crowd):
        t = o["label"]
        w, h = label_dims(t, "dot")
        o["label_at"] = search(o["at"], w, h, o["at"], t)

    # Clearance audit summary
    all_lbls = []
    for o in acts:
        k = o["op"]
        if k == "dot":
            w, h = label_dims(o["label"], "dot")
            all_lbls.append((o["name"], box(o["label_at"], w, h), o["at"]))
        elif k == "angle":
            w, h = label_dims(o["text"], "angle")
            all_lbls.append((o["name"], box(o["label_at"], w, h), None))
        elif k == "text":
            w, h = label_dims(o["text"], "text")
            all_lbls.append((o["name"], box(o["at"], w, h), None))
        elif k == "locus" and o.get("label"):
            w, h = label_dims(o["label"], "locus")
            all_lbls.append((o["name"], box(o["label_at"], w, h), None))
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
        if k in ("line", "dim", "locus"):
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


def common_stages_1_and_2(x1: float, x2: float, d_a: float):
    """Build Stage 1 (flat on HP, ab perp to VP) and Stage 2 (isosceles TV, a1b1 = b1c1 = 50)."""
    ab = 50.0
    bc = ab * math.sqrt(3.0)       # 86.60254038 mm
    ac = 2.0 * ab                  # 100.0 mm
    ac_tv = ab * math.sqrt(2.0)    # 70.71067812 mm
    z_c = math.sqrt(bc * bc - ab * ab)  # 70.71067812 mm
    theta = math.degrees(math.acos(ab / bc))  # 54.73561032 deg

    # Stage 1: a closer to XY, b further from XY, c right of b
    a = [x1, -d_a]
    b = [x1, -d_a - ab]
    c = [x1 + bc, -d_a - ab]
    T1 = {"a": a, "b": b, "c": c}
    F1 = {"ab": [x1, 0.0], "c": [x1 + bc, 0.0]}

    # Stage 2: TV is isosceles right triangle with a1b1 = b1c1 = 50 mm
    a1 = [x2, -d_a]
    b1 = [x2, -d_a - ab]
    c1 = [x2 + ab, -d_a - ab]
    T2 = {"a": a1, "b": b1, "c": c1}
    F2 = {"ab": [x2, 0.0], "c": [x2 + ab, z_c]}

    return {
        "ab": ab,
        "bc": bc,
        "ac": ac,
        "ac_tv": ac_tv,
        "z_c": z_c,
        "theta": theta,
        "T1": T1,
        "F1": F1,
        "T2": T2,
        "F2": F2,
    }


def add_stage1_stage2_steps(steps: list, g: dict, x1: float):
    ab, bc, theta = g["ab"], g["bc"], g["theta"]
    a, b, c = g["T1"]["a"], g["T1"]["b"], g["T1"]["c"]
    a1, b1, c1 = g["T2"]["a"], g["T2"]["b"], g["T2"]["c"]
    F1_ab, F1_c = g["F1"]["ab"], g["F1"]["c"]
    F2_ab, F2_c = g["F2"]["ab"], g["F2"]["c"]

    steps.append((
        "P1",
        "Flat on HP, ab perp to VP: draw ab = 50 mm below XY.",
        [
            line("s1_ab", a, b),
            dot("a", a),
            dot("b", b),
            line("ext_a", a, [x1 - 9.0, a[1]]),
            line("ext_b", b, [x1 - 9.0, b[1]]),
            {"op": "dim", "name": "dim_ab", "from": R2([x1 - 7.0, a[1]]), "to": R2([x1 - 7.0, b[1]]), "text": "50", "align": "aligned"},
        ],
    ))

    steps.append((
        "P2",
        "At a set 60° and draw horizontal from b for c. Darken abc.",
        [
            protractor("p_s1_a", a, -90, -30),
            line("s1_ac", a, c),
            line("s1_bc", b, c),
            dot("c", c),
            angle("ang_60", a, -90, -30, 14, "60°"),
            angle("ang_30", c, 150, 180, 26, "30°"),
            darken("s1_tv", [a, b, c]),
        ],
    ))

    steps.append((
        "P3",
        "Project up to XY to mark a'b' and c'. Darken front view.",
        [
            line("p1_ab", b, [a[0], 5.0]),
            line("p1_c", c, [c[0], 5.0]),
            dot("a'b'", F1_ab),
            dot("c'", F1_c),
            darken("s1_fv", [F1_ab, F1_c], False),
        ],
    ))

    steps.append((
        "P4",
        "Stage 2: mark a1'b1' on XY, project down; carry a, b across.",
        [
            dot("a1'b1'", F2_ab),
            line("p2_ab", F2_ab, b1),
            line("h12_a", a, a1),
            line("h12_b", c, b1),
            dot("a1", a1),
            dot("b1", b1),
            line("s2_ab", a1, b1),
        ],
    ))

    steps.append((
        "P5",
        "Cut R = a1b1 = 50 mm from b1 on horizontal for c1. Darken.",
        [
            arc("s2_arc_c", b1, ab, 0.0, half=8.0, measure=(a1, b1)),
            dot("c1", c1),
            line("s2_bc", b1, c1),
            line("s2_ac", a1, c1),
            darken("s2_tv", [a1, b1, c1]),
        ],
    ))

    steps.append((
        "P6",
        "Project c1 up; cut R = a'c' from a1'b1' for c1'. Measure θ.",
        [
            line("p2_c", c1, [c1[0], F2_c[1] + 5.0]),
            arc("s2_arc_c1p", F2_ab, bc, theta, half=8.0, measure=(F1_ab, F1_c)),
            dot("c1'", F2_c),
            darken("s2_fv", [F2_ab, F2_c], False),
            protractor("p_theta", F2_ab, 0, theta),
            angle("theta", F2_ab, 0, theta, 16, "θ"),
        ],
    ))


def verify_3d(T3: dict, F3: dict, g: dict, part: str, phi_given: float, beta_expected: float | None):
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in "abc"}

    def vec(p, q):
        return [P[q][i] - P[p][i] for i in range(3)]

    def dot3(u, v):
        return sum(u[i] * v[i] for i in range(3))

    d_ab = math.dist(P["a"], P["b"])
    d_bc = math.dist(P["b"], P["c"])
    d_ac = math.dist(P["a"], P["c"])
    u = vec("b", "a")
    v = vec("b", "c")
    nz = u[0] * v[1] - u[1] * v[0]
    nrm = math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], nz)
    theta_3d = math.degrees(math.acos(abs(nz) / nrm))
    ac_vec = vec("a", "c")
    ac_true_vp = math.degrees(math.atan2(abs(ac_vec[1]), math.hypot(ac_vec[0], ac_vec[2])))
    ac_tv_vp = abs(ang(T3["a"], T3["c"]))

    checks = {
        "side_ab_50": abs(d_ab - g["ab"]) < 1e-6,
        "side_bc_86_60": abs(d_bc - g["bc"]) < 1e-6,
        "hyp_ac_100": abs(d_ac - g["ac"]) < 1e-6,
        "right_angle_at_b": abs(dot3(u, v)) < 1e-6,
        "ab_in_hp": abs(P["a"][2]) < 1e-9 and abs(P["b"][2]) < 1e-9,
        "tv_isosceles": abs(dist(T3["a"], T3["b"]) - dist(T3["b"], T3["c"])) < 1e-6,
        "tv_legs_50": abs(dist(T3["a"], T3["b"]) - 50.0) < 1e-6 and abs(dist(T3["b"], T3["c"]) - 50.0) < 1e-6,
        "tv_hyp_70_71": abs(dist(T3["a"], T3["c"]) - g["ac_tv"]) < 1e-6,
        "plane_to_hp_54_74": abs(theta_3d - g["theta"]) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
    }
    if part == "a":
        checks["tv_hyp_40_to_vp"] = abs(ac_tv_vp - phi_given) < 1e-6
    else:
        checks["true_hyp_40_to_vp"] = abs(ac_true_vp - phi_given) < 1e-6
        checks["apparent_beta_65_38"] = abs(ac_tv_vp - beta_expected) < 1e-6
    return checks


def compass_openings_ok(steps: list) -> bool:
    for _, _, al in steps:
        for o in al:
            if o["op"] == "arc" and "measure" in o:
                m = o["measure"]
                if abs(dist(m["from"], m["to"]) - o["radius"]) > 0.03:
                    print("COMPASS MISMATCH:", o["name"], dist(m["from"], m["to"]), o["radius"])
                    return False
    return True


def build_q12a(qtext: str):
    tag = "q12a"
    set_layout(tag)
    x1, x2, d_a = 0.0, 104.0, 16.0
    phi = 40.0
    g = common_stages_1_and_2(x1, x2, d_a)
    ab, bc, ac, ac_tv, z_c, theta = g["ab"], g["bc"], g["ac"], g["ac_tv"], g["z_c"], g["theta"]
    a1, b1, c1 = g["T2"]["a"], g["T2"]["b"], g["T2"]["c"]
    F2_c = g["F2"]["c"]

    # Stage 3(a): TV of hypotenuse a2c2 inclined at phi=40° to VP
    # Match q5_reference.pdf (a): a2 near XY, b2 below-right of a2 (-85°), c2 down-right (-40°)
    a2 = [190.0, -16.0]
    c2 = polar(a2, ac_tv, -phi)       # (+54.17, -45.45) relative to a2
    b2 = polar(a2, ab, -phi - 45.0)   # (+4.36, -49.81) relative to a2
    T3 = {"a": a2, "b": b2, "c": c2}
    F3 = {"a": [a2[0], 0.0], "b": [b2[0], 0.0], "c": [c2[0], z_c]}
    # Line through a2 at -phi meets XY at O (LEFT of a2 since y_a2 < 0 and slope < 0)
    O = [a2[0] - a2[1] / math.tan(math.radians(-phi)), 0.0]

    xyl, xyr = [-10.0, 0.0], [c2[0] + 10.0, 0.0]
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

    add_stage1_stage2_steps(steps, g, x1)

    steps.append((
        "P7",
        "Stage 3: from O on XY draw 40° line; cut a1c1 for a2, c2.",
        [
            dot("O", O),
            protractor("p_phi", O, 0, -phi),
            line("s3_ref", O, polar(O, dist(O, c2) + 6.0, -phi)),
            dot("a2", a2),
            arc("s3_arc_c2", a2, ac_tv, -phi, half=8.0, measure=(a1, c1)),
            dot("c2", c2),
            angle("beta", O, -phi, 0, 32, "β=40°"),
        ],
    ))

    steps.append((
        "P8",
        "From a2, c2 cut R = a1b1 arcs to mark b2. Darken a2b2c2.",
        [
            arc("s3_arc_b_a", a2, ab, ang(a2, b2), half=8.0, measure=(a1, b1), keep_open=True),
            arc("s3_arc_b_c", c2, ab, ang(c2, b2), half=8.0, measure=(a1, b1), keep_open=False),
            dot("b2", b2),
            line("s3_ab", a2, b2),
            line("s3_bc", b2, c2),
            darken("s3_tv", [a2, b2, c2]),
        ],
    ))

    steps.append((
        "P9",
        "Project up from stage 3 and across from stage 2 for FV.",
        [
            line("p3_a", a2, [a2[0], 5.0]),
            line("p3_b", b2, [b2[0], 5.0]),
            line("p3_c", c2, [c2[0], F3["c"][1] + 5.0]),
            line("h23_c", F2_c, [F3["c"][0] + 4.0, F2_c[1]]),
            dot("a2'", F3["a"]),
            dot("b2'", F3["b"]),
            dot("c2'", F3["c"]),
        ],
    ))

    steps.append((
        "B7",
        "Join and darken a2'b2'c2'. Side a2'b2' lies on XY (HP).",
        [
            darken("s3_fv", [F3["a"], F3["b"], F3["c"]]),
        ],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    lbl_stats = place_labels(steps, tag)
    oob, card_hits = check_bounds_and_cards(steps)
    checks = verify_3d(T3, F3, g, "a", phi, None)
    checks["compass_openings_exact"] = compass_openings_ok(steps)
    checks["inside_canvas"] = len(oob) == 0
    checks["clear_of_cards"] = len(card_hits) == 0
    checks["step_count_ok"] = len(steps) <= 14
    checks["step_lines_ok"] = all(len(textwrap.wrap(t, width=52)) <= 2 for _, t, _ in steps)
    checks["pass"] = all(checks.values())

    radii = {
        "c2": {"a2": round(ac_tv, 2)},
        "b2": {"a2": round(ab, 2), "c2": round(ab, 2)},
    }
    verified = {
        "schema_version": "1.0",
        "id": "ex5_q12a",
        "exercise": "Ex.5",
        "question": "12(a)",
        "tag": tag,
        "kind": "planes",
        "route": "PLANE_SETSQUARE_HP",
        "title": "Projections of planes, Q12(a)",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": qtext,
        "given": {"shortest_side": 50, "set_square_deg": [30, 60, 90], "beta": 40},
        "given_lines": [
            "30°-60° set-square, AB = 50 mm",
            "Side AB in HP, TV isosceles",
            "TV of hyp. AC at 40° to VP",
            "Find inclination θ with HP",
        ],
        "derived": {
            "bc_mm": round(bc, 2),
            "true_hypotenuse_mm": round(ac, 2),
            "tv_hypotenuse_mm": round(ac_tv, 2),
            "c_height_mm": round(z_c, 2),
            "theta": round(theta, 2),
            "beta": 40,
        },
        "assumed": {
            "stage1_a_front_of_vp_mm": d_a,
            "stage1_b_front_of_vp_mm": d_a + ab,
            "stage2_a1_x_mm": x2,
            "stage3_a2_x_mm": a2[0],
            "stage3_a2_front_of_vp_mm": -a2[1],
            "stage3_b2_front_of_vp_mm": round(-b2[1], 2),
            "stage3_c2_front_of_vp_mm": round(-c2[1], 2),
        },
        "stage3_arc_radii": radii,
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'",
            "TV: a2b2c2",
            f"θ ≈ {round(theta)}° (with HP)",
            "TV hyp. a2c2 at 40° to VP",
        ],
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": -18.0,
                "xmax": round(xyr[0] + 8.0, 2),
                    "ymin": round(min(g["T1"]["b"][1], b2[1], c2[1]) - 6.0, 2),
                "ymax": round(z_c + 8.0, 2),
            },
        },
        "faculty_sheet": {
            "status": "MATCH",
            "note": (
                "Matches q5_reference.pdf p.12(a): Stage 1 right triangle ab=50, bc=86.60, ac=100; "
                "Stage 2 isosceles right TV a1b1=b1c1=50 mm (note: a1c1=b1c1 is impossible with ab perp to VP "
                "and right angle at B), TV hyp a1c1=70.71 mm, θ=54.74°; Stage 3(a) TV hyp a2c2 at β=40° to VP."
            ),
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "label_stats": lbl_stats,
        "checks": checks,
    }
    return verified, {i: t for i, t, _ in steps}, oob, card_hits


def build_q12b(qtext: str):
    tag = "q12b"
    set_layout(tag)
    x1, x2, d_a = 0.0, 104.0, 16.0
    phi = 40.0
    g = common_stages_1_and_2(x1, x2, d_a)
    ab, bc, ac, ac_tv, z_c, theta = g["ab"], g["bc"], g["ac"], g["ac_tv"], g["z_c"], g["theta"]
    a1, b1, c1 = g["T2"]["a"], g["T2"]["b"], g["T2"]["c"]
    F2_c = g["F2"]["c"]

    # Stage 3(b): TRUE hypotenuse AC = 100 mm inclined at phi=40° to VP
    # Apparent TV angle beta = asin(100 * sin(40°) / 70.7107) = 65.37568° ≈ 65.4°
    y_drop = ac * math.sin(math.radians(phi))          # 64.27876 mm
    beta = math.degrees(math.asin(y_drop / ac_tv))     # 65.37568°

    a2 = [176.0, -16.0]
    c2_tl = polar(a2, ac, -phi)                        # (+76.60, -64.28) relative to a2
    c2 = polar(a2, ac_tv, -beta)                       # (+29.46, -64.28) relative to a2
    # Match q5_reference.pdf (b): b2 rotated +45° from a2->c2 so b2' is right of c2' and TL crosses triangle
    b2 = polar(a2, ab, -beta + 45.0)                   # (+46.87, -17.41) relative to a2
    T3 = {"a": a2, "b": b2, "c": c2}
    F3 = {"a": [a2[0], 0.0], "b": [b2[0], 0.0], "c": [c2[0], z_c]}

    loc_xl = a2[0] - 8.0
    loc_xr = c2_tl[0] + 8.0
    loc_y = c2_tl[1]
    loc_lbl_at = [c2_tl[0] - 24.0, loc_y - 5.2]

    xyl, xyr = [-10.0, 0.0], [c2_tl[0] + 8.0, 0.0]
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

    add_stage1_stage2_steps(steps, g, x1)

    steps.append((
        "P7",
        "Stage 3: mark a2; draw TL = 100 mm (ac) at 40° to VP.",
        [
            line("h12_a_ext", a1, [c2_tl[0], a2[1]]),
            dot("a2", a2),
            protractor("p_phi", a2, 0, -phi),
            line("s3_tl", a2, c2_tl),
            arc("s3_arc_tl", a2, ac, -phi, half=6.0, measure=(g["T1"]["a"], g["T1"]["c"])),
            angle("phi", a2, -phi, 0, 56, "φ=40°"),
        ],
    ))

    steps.append((
        "P8",
        "Draw Locus of c2 parallel to XY through end of TL.",
        [
            locus("locus_c2", [loc_xl, loc_y], [loc_xr, loc_y], "Locus of c2", loc_lbl_at),
        ],
    ))

    steps.append((
        "P9",
        "From a2 cut R = a1c1 onto Locus of c2 for c2. Measure β.",
        [
            arc("s3_arc_c2", a2, ac_tv, -beta, half=7.0, measure=(a1, c1)),
            dot("c2", c2),
            line("s3_ac", a2, c2),
            protractor("p_beta", a2, 0, round(-beta, 2)),
            angle("beta", a2, round(-beta, 2), 0, 18, "β"),
        ],
    ))

    steps.append((
        "P10",
        "From a2, c2 cut R = a1b1 arcs to mark b2. Darken a2b2c2.",
        [
            arc("s3_arc_b_a", a2, ab, ang(a2, b2), half=8.0, measure=(a1, b1), keep_open=True),
            arc("s3_arc_b_c", c2, ab, ang(c2, b2), half=8.0, measure=(a1, b1), keep_open=False),
            dot("b2", b2),
            line("s3_ab", a2, b2),
            line("s3_bc", b2, c2),
            darken("s3_tv", [a2, b2, c2]),
        ],
    ))

    steps.append((
        "P11",
        "Project up from stage 3 and across from stage 2 for FV.",
        [
            line("p3_a", a2, [a2[0], 5.0]),
            line("p3_b", b2, [b2[0], 5.0]),
            line("p3_c", c2, [c2[0], F3["c"][1] + 5.0]),
            line("h23_c", F2_c, [F3["b"][0] + 4.0, F2_c[1]]),
            dot("a2'", F3["a"]),
            dot("b2'", F3["b"]),
            dot("c2'", F3["c"]),
        ],
    ))

    steps.append((
        "B7",
        "Join and darken a2'b2'c2'. Side a2'b2' lies on XY (HP).",
        [
            darken("s3_fv", [F3["a"], F3["b"], F3["c"]]),
        ],
    ))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    lbl_stats = place_labels(
        steps,
        tag,
        overrides={
            "c'": [80.5, 5.5],
            "a1'b1'": [96.5, 9.5],
        },
    )
    oob, card_hits = check_bounds_and_cards(steps)
    checks = verify_3d(T3, F3, g, "b", phi, beta)
    checks["locus_c2_exact"] = abs(c2[1] - loc_y) < 1e-6 and abs(c2_tl[1] - loc_y) < 1e-6
    checks["compass_openings_exact"] = compass_openings_ok(steps)
    checks["inside_canvas"] = len(oob) == 0
    checks["clear_of_cards"] = len(card_hits) == 0
    checks["step_count_ok"] = len(steps) <= 14
    checks["step_lines_ok"] = all(len(textwrap.wrap(t, width=52)) <= 2 for _, t, _ in steps)
    checks["pass"] = all(checks.values())

    radii = {
        "c2_tl": {"a2": round(ac, 2)},
        "c2": {"a2": round(ac_tv, 2)},
        "b2": {"a2": round(ab, 2), "c2": round(ab, 2)},
    }
    verified = {
        "schema_version": "1.0",
        "id": "ex5_q12b",
        "exercise": "Ex.5",
        "question": "12(b)",
        "tag": tag,
        "kind": "planes",
        "route": "PLANE_SETSQUARE_HP",
        "title": "Projections of planes, Q12(b)",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": qtext,
        "given": {"shortest_side": 50, "set_square_deg": [30, 60, 90], "phi": 40},
        "given_lines": [
            "30°-60° set-square, AB = 50 mm",
            "Side AB in HP, TV isosceles",
            "True hyp. AC at 40° to VP",
            "Find inclination θ with HP",
        ],
        "derived": {
            "bc_mm": round(bc, 2),
            "true_hypotenuse_mm": round(ac, 2),
            "tv_hypotenuse_mm": round(ac_tv, 2),
            "c_height_mm": round(z_c, 2),
            "theta": round(theta, 2),
            "phi": 40,
            "beta": round(beta, 2),
        },
        "assumed": {
            "stage1_a_front_of_vp_mm": d_a,
            "stage1_b_front_of_vp_mm": d_a + ab,
            "stage2_a1_x_mm": x2,
            "stage3_a2_x_mm": a2[0],
            "stage3_a2_front_of_vp_mm": -a2[1],
            "stage3_b2_front_of_vp_mm": round(-b2[1], 2),
            "stage3_c2_front_of_vp_mm": round(-c2[1], 2),
        },
        "stage3_arc_radii": radii,
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'b2'c2'",
            "TV: a2b2c2",
            f"θ ≈ {round(theta)}° (with HP)",
            f"β ≈ {round(beta)}° (TV hyp. to VP)",
        ],
        "frame_path": [i for i, _, _ in steps],
        "steps": [{"id": i, "actions": al} for i, _, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": -18.0,
                "xmax": round(xyr[0] + 8.0, 2),
                "ymin": round(loc_y - 10.0, 2),
                "ymax": round(z_c + 8.0, 2),
            },
        },
        "faculty_sheet": {
            "status": "MATCH",
            "note": (
                "Matches q5_reference.pdf p.12(b): Stage 2 isosceles right TV a1b1=b1c1=50 mm, "
                "TV hyp a1c1=70.71 mm, θ=54.74°; Stage 3(b) Locus of c2 from TL=100 mm at φ=40° to VP; "
                "apparent TV angle β = asin(100*sin(40°)/70.7107) = 65.38° ≈ 65.4°. "
                "Note: the target shorthand '12b TV hypotenuse 65.4' refers to the apparent angle β (65.4°), "
                "NOT the TV hypotenuse length (which is 70.71 mm)."
            ),
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "label_stats": lbl_stats,
        "checks": checks,
    }
    return verified, {i: t for i, t, _ in steps}, oob, card_hits


def plot(v, path, tag: str):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Rectangle

    set_layout(tag)
    fig, ax = plt.subplots(figsize=(16, 9), dpi=120)
    for cname, cr in CARD_RECTS.items():
        x0 = (cr[0] - ORIGIN[0]) / SCALE
        y0 = (cr[1] - ORIGIN[1]) / SCALE
        w = (cr[2] - cr[0]) / SCALE
        h = (cr[3] - cr[1]) / SCALE
        ax.add_patch(Rectangle(
            (x0, y0), w, h,
            facecolor="#F5F3FF" if cname == "STEP" else "#F8FAFC",
            edgecolor="#7C3AED" if cname == "STEP" else "#0284C7",
            lw=1.0, ls="--", alpha=0.6,
        ))
        ax.text(x0 + w / 2, y0 + h / 2, cname, ha="center", va="center", fontsize=11, color="#64748B", alpha=0.8)

    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                ax.plot(*zip(o["from"], o["to"]),
                        color="#1E293B" if o["class"] == "xy" else "#94A3B8",
                        lw=1.6 if o["class"] == "xy" else 0.8)
            elif k == "locus":
                ax.plot(*zip(o["from"], o["to"]), color="#B91C1C", lw=1.1, ls="-.")
                if o.get("label") and o.get("label_at"):
                    ax.text(*o["label_at"], o["label"], ha="center", va="center", fontsize=9, color="#B91C1C")
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else [])
                ax.plot(*zip(*p), color="#0F172A", lw=2.2)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex"))
                r = o["radius"]
                ax.add_patch(Arc(
                    c, 2 * r, 2 * r,
                    theta1=min(o["start_deg"], o["end_deg"]),
                    theta2=max(o["start_deg"], o["end_deg"]),
                    color="#7C3AED" if k == "angle" else "#D97706", lw=1.2,
                ))
            elif k == "dim":
                p1, p2 = o["from"], o["to"]
                ax.annotate("", p2, p1, arrowprops=dict(arrowstyle="<->", lw=0.8, shrinkA=0, shrinkB=0, color="#64748B"))
                rot = 90 if abs(p2[0] - p1[0]) < 1e-9 else 0
                ax.text(*o["label_at"], o["text"], rotation=rot, ha="center", va="center", fontsize=10)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=6, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(
                    *o["label_at"], o.get("label", o.get("text")),
                    ha="center", va="center", fontsize=9.5,
                    color="#7C3AED" if k == "angle" else "#111827",
                )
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
    beta_line = ""
    if "beta" in v["derived"]:
        beta_line = (
            f"\nApparent TV angle of hypotenuse: **β = {v['derived']['beta']}°** "
            f"(from asin(100·sin 40° / 70.7107) = 65.3757° ≈ 65.4°).\n"
            "\n> **Faculty note:** The shorthand `12b TV hypotenuse 65.4` refers to the **apparent TV angle β = 65.4°**, "
            "NOT the TV hypotenuse length (which remains `a1c1 = 70.71 mm`).\n"
        )
    return f"""# Ex.5 Q{v['question']} — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view, top view, and the inclination θ of the set-square with the H.P.

### Key Geometry
- True 30°-60°-90° set-square: `AB = 50.00 mm`, `BC = 50√3 = 86.60 mm`, hypotenuse `AC = 100.00 mm` (right angle at `B`).
- Stage 2 isosceles TV: with `ab` kept perpendicular to VP and `∠abc = 90°`, the **only** possible isosceles TV is **`a1b1 = b1c1 = 50.00 mm`** (not `a1c1 = b1c1`, which is impossible for a right triangle).
- Foreshortened TV hypotenuse: `a1c1 = 50√2 = 70.71 mm`.
- Inclination with H.P.: **θ = {v['derived']['theta']}°** (`acos(50 / 86.6025) = acos(1/√3) = 54.7356° ≈ 54.7°`).
- Height of C above HP: `z_c = 70.71 mm`.{beta_line}

Distances from VP are not given; assumed values:
- Stage 1 `a` in front of VP: {v['assumed']['stage1_a_front_of_vp_mm']} mm (`b` at {v['assumed']['stage1_b_front_of_vp_mm']} mm)
- Stage 2 `a1` at x = {v['assumed']['stage2_a1_x_mm']} mm
- Stage 3 `a2` at x = {v['assumed']['stage3_a2_x_mm']} mm, {v['assumed']['stage3_a2_front_of_vp_mm']} mm in front of VP (`b2` at {v['assumed']['stage3_b2_front_of_vp_mm']} mm, `c2` at {v['assumed']['stage3_c2_front_of_vp_mm']} mm)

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

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at: thin chain dash-dot red, parallel to XY.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: strictly vertical/horizontal, aligned system.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc with optional `measure` {{from, to}} and `keep_open`.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader (only given angles carry values).
- `text` at.

Colours: a=#16A34A, b=#0284C7, c=#D81B60, O=#D97706. Projectors are 2H continuous. No hidden edges.
"""


def main():
    syl = SYLLABUS.read_text(encoding="utf-8").split("--- EXERCISE 5")[1].split("--- EXERCISE 6")[0].splitlines()
    qtext = next(l for l in syl if l.startswith("12. ")).split(". ", 1)[1]

    def dump(p, o, ind=2):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes((json.dumps(o, indent=ind, ensure_ascii=False) + "\n").encode("utf-8"))

    step_entries = {}
    index_entries = []
    bad = 0
    for builder, tag in ((build_q12a, "q12a"), (build_q12b, "q12b")):
        v, st, oob, hits = builder(qtext)
        out_dir = ROOT / "problems" / "ex5" / tag
        dump(out_dir / "verified.json", v)
        (out_dir / "spec.md").write_bytes(spec_md(v, st).encode("utf-8"))
        if "--no-png" not in sys.argv:
            plot(v, out_dir / "ref.png", tag)
        step_entries[tag] = st
        index_entries.append({
            "id": v["id"],
            "question": v["question"],
            "route": v["route"],
            "status": v["status"],
            "qc_pass": v["checks"]["pass"],
            "faculty_sheet": v["faculty_sheet"]["status"],
        })
        print(f"=== {v['id']} ===")
        print("checks:", json.dumps(v["checks"]))
        print("label_stats:", json.dumps(v["label_stats"]))
        print("oob:", oob, "card_hits:", hits)
        bad += not v["checks"]["pass"]

    print("\n--- PROPOSED ex5_steps.json entries ---")
    print(json.dumps(step_entries, indent=1, ensure_ascii=False))
    print("\n--- PROPOSED _index.json entries ---")
    print(json.dumps(index_entries, indent=2, ensure_ascii=False))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
