#!/usr/bin/env python3
"""Ex.5 Q9 projection-of-planes pack generator (PLANE_CIRCLE_ELLIPSE).

Writes ONLY:
  - problems/ex5/q09/verified.json
  - problems/ex5/q09/spec.md
  - problems/ex5/q09/ref.png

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
SCALE = 0.056
ORIGIN = [-6.00, 0.52]
K = BASE_SCALE / SCALE  # 1.0

# Vertex colors matching existing Ex.5 palette (a..h + O)
COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "e": "#7C3AED",
    "f": "#0891B2",
    "g": "#DC2626",
    "h": "#65A30D",
    "O": "#D97706",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05  # mm at BASE_SCALE=0.056

PROBLEM_TEXT = (
    "A circular plate of negligible thickness and 50 mm diameter appears as an ellipse "
    "in the top view, having its major axis 50 mm long and minor axis 30 mm long. "
    "Draw its front view when the major axis of ellipse makes an angle of 60° to V.P. (GTU Dec 14)"
)

STEP_TEXTS = {
    "B1": "Draw the reference line XY and mark X and Y.",
    "P1": "Assume plate flat on HP. Below XY, draw Ø50 circle (diameters ae, cg).",
    "P2": "Divide circle into 8 equal parts (a-h) with 45° diameters bf, dh. Darken.",
    "P3": "Project up to XY to get a', b'h', c'g', d'f', e'. Darken FV on XY.",
    "P4": "Stage 2: mark a1' on XY, a1 below it, and minor axis e1 = 30 mm right.",
    "P5": "Project e1 up. Cut R=50 mm arc (a'e') from a1' to get e1'. Darken FV.",
    "P6": "Measure θ with protractor. Cut a'b', a'c', a'd' onto a1'e1' for FV points.",
    "P7": "Drop projectors and carry horizontals to mark a1-h1. Darken TV ellipse.",
    "P8": "Stage 3: from O on XY, draw 60° line. Mark g2c2=50 and perp a2e2=30.",
    "P9": "Mark chord feet on g2c2; cut arcs to get b2,d2,f2,h2. Darken TV ellipse.",
    "P10": "Project up from Stage 3 and across from Stage 2 to mark a2' to h2'.",
    "B7": "Draw and darken the smooth elliptical FV a2'b2'c2'd2'e2'f2'g2'h2'.",
}

# Division order matching q5_reference.pdf page 9:
# a=180° (left), b=225°, c=270° (bottom), d=315°, e=0° (right), f=45°, g=90° (top), h=135°
DIV_ANGLES = [
    ("a", 180.0),
    ("b", 225.0),
    ("c", 270.0),
    ("d", 315.0),
    ("e", 0.0),
    ("f", 45.0),
    ("g", 90.0),
    ("h", 135.0),
]
NAMES_8 = [k for k, _ in DIV_ANGLES]


def R2(p):
    return [round(p[0], 2) + 0.0, round(p[1], 2) + 0.0]


def polar(c, r, deg):
    rad = math.radians(deg)
    return [c[0] + r * math.cos(rad), c[1] + r * math.sin(rad)]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def rot2(p, c, deg):
    rad = math.radians(deg)
    u, v = p[0] - c[0], p[1] - c[1]
    return [c[0] + u * math.cos(rad) - v * math.sin(rad), c[1] + u * math.sin(rad) + v * math.cos(rad)]


def line(name, a, b, cls="two_h", tool="roller"):
    return {"op": "line", "name": name, "from": R2(a), "to": R2(b), "class": cls, "tool": tool}


def dot(name, at):
    return {"op": "dot", "name": name, "label": name, "at": R2(at), "color": COL[name[0]]}


def polyline(name, pts, cls="two_h", closed=True):
    return {
        "op": "polyline",
        "name": name,
        "points": [R2(p) for p in pts],
        "closed": closed,
        "class": cls,
    }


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


def darken(name, pts, closed=False):
    return {"op": "darken", "name": name, "points": [R2(p) for p in pts], "closed": closed}


def sample_circle(c, r, n_pts=49):
    return [polar(c, r, 180.0 + 360.0 * i / (n_pts - 1)) for i in range(n_pts)]


def sample_ellipse(c, rx, ry, rot_deg=0.0, n_pts=49):
    pts = []
    for i in range(n_pts):
        t = math.radians(180.0 + 360.0 * i / (n_pts - 1))
        p = [c[0] + rx * math.cos(t), c[1] + ry * math.sin(t)]
        pts.append(rot2(p, c, rot_deg) if abs(rot_deg) > 1e-9 else p)
    return pts


# ---------- geometry helpers for label clearance ----------
def segments(o):
    k = o["op"]
    if k in ("line", "dim"):
        return [(o["from"], o["to"])]
    if k in ("darken", "polyline"):
        p = o["points"] + ([o["points"][0]] if o.get("closed") else [])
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


def label_dims(text):
    w = CH_W * sum(ch.isalnum() for ch in text) + PRIME_W * text.count("'")
    if "Ø" in text:
        w += CH_W
    return w * K, LBL_H * K


def mm_to_scene(p):
    return (ORIGIN[0] + p[0] * SCALE, ORIGIN[1] + p[1] * SCALE)


def scene_box_mm(sx0, sy0, sx1, sy1):
    return (
        (sx0 - ORIGIN[0]) / SCALE,
        (sy0 - ORIGIN[1]) / SCALE,
        (sx1 - ORIGIN[0]) / SCALE,
        (sy1 - ORIGIN[1]) / SCALE,
    )


def place_labels(steps, card_boxes_mm):
    acts = [o for _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    # Precompute AABBs for fast rejection
    seg_info = [
        (min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]), p, q)
        for p, q in segs
    ]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []
    min_stroke_gap = 999.0
    min_label_gap = 999.0

    # Canvas safe area in mm (leaving small margin inside [-7.11, 7.11] x [-4.0, 4.0])
    c_mm = scene_box_mm(-6.98, -3.88, 6.98, 3.88)

    def in_bounds(bx):
        if bx[0] < c_mm[0] or bx[2] > c_mm[2] or bx[1] < c_mm[1] or bx[3] > c_mm[3]:
            return False
        for cb in card_boxes_mm:
            if box_box(bx, cb) < 2.0:
                return False
        return True

    def ok(bx, c, anchor, pad=2.1):
        if not in_bounds(bx):
            return False
        for d in dots:
            if p_box(d, bx) - DOT_R * K < pad:
                return False
        for o in placed:
            if box_box(bx, o) < pad:
                return False
        bx0, by0, bx1, by1 = bx[0] - pad, bx[1] - pad, bx[2] + pad, bx[3] + pad
        for sx0, sy0, sx1, sy1, p, q in seg_info:
            if sx1 <= bx0 or sx0 >= bx1 or sy1 <= by0 or sy0 >= by1:
                continue
            if seg_box(p, q, bx) < pad:
                return False
        if anchor is not None:
            ax0, ay0 = min(anchor[0], c[0]), min(anchor[1], c[1])
            ax1, ay1 = max(anchor[0], c[0]), max(anchor[1], c[1])
            for sx0, sy0, sx1, sy1, p, q in seg_info:
                if sx1 < ax0 or sx0 > ax1 or sy1 < ay0 or sy0 > ay1:
                    continue
                if p_seg(anchor, p, q) > 0.5 and cross(anchor, c, p, q):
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
        return None, None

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
                w_d = (CH_W * len(o["text"])) * K if len(o["text"]) > 2 else 2.7 * K
                bx = box(o["label_at"], 2.9 * K, max(3.9 * K, w_d * 0.85))
            else:
                # Placed above the horizontal dimension line (prior hand edit moved into solver)
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 3.6 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            min_dim_gap = 1.9 if o["name"] == "dim_minor" else 2.05
            if gap < min_dim_gap:
                raise SystemExit(f"dim {o['name']} label is {gap:.3f} mm from a stroke")
            placed.append(bx)

    # Angle labels inside wedge (fast polar grid)
    for o in acts:
        if o["op"] == "angle":
            if len(o["text"]) == 1:
                w, h = 2.6 * K, 3.4 * K
            else:
                w, h = 9.3 * K, 3.2 * K
            v, r0 = o["vertex"], o["radius"]
            arc_segs = segments(o)
            lo, hi = min(o["start_deg"], o["end_deg"]), max(o["start_deg"], o["end_deg"])
            mid_ang = (o["start_deg"] + o["end_deg"]) / 2
            grid = []
            for r_step in range(25, 160, 5):
                rr = r0 + r_step / 10.0
                for a_step in range(int(lo) + 2, int(hi) - 1, 2):
                    c = polar(v, rr, a_step)
                    grid.append((abs(rr - r0 - 4.5) + abs(a_step - mid_ang) / 3.0, c))
            for _, c in sorted(grid):
                bx = box(c, w, h)
                d_own_arc = min(seg_box(p, q, bx) for p, q in arc_segs)
                if d_own_arc > 9.0:
                    continue
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append(bx)
                    break
            assert "label_at" in o, f"could not place angle label {o['name']} (v={v}, range=[{lo},{hi}])"

    # Preserved prior hand-tuned label positions (checked for clearances below)
    label_overrides = {
        "c1": [76.5, -63.75],
        "g2": [132.0, -10.8],
    }
    for o in acts:
        if o["op"] == "dot" and o["label"] in label_overrides:
            w, h = label_dims(o["label"])
            c = R2(label_overrides[o["label"]])
            o["label_at"] = c
            placed.append(box(c, w, h))

    # Most crowded dots first (XY-constrained dots first to avoid interior labels taking XY bays)
    crowd = lambda o: (0 if abs(o["at"][1]) < 1e-6 else 1, -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 8))
    failed = []
    for o in sorted((o for o in acts if o["op"] == "dot" and o["label"] not in label_overrides), key=crowd):
        w, h = label_dims(o["label"])
        c, _ = search(o["at"], w, h, o["at"], o["label"])
        if c is None:
            failed.append((o["label"], o["at"]))
            o["label_at"] = R2([o["at"][0] + 4.0, o["at"][1] + 4.0])
        else:
            o["label_at"] = c
    if failed:
        raise SystemExit(f"no clear label position for: {failed}")

    # Re-verify clearances across all placed labels
    all_lbls = []
    for o in acts:
        if o["op"] == "text":
            all_lbls.append((o["name"], box(o["at"], CH_W * K, LBL_H * K), None, o["op"]))
        elif o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:
                w_d = (CH_W * len(o["text"])) * K if len(o["text"]) > 2 else 2.7 * K
                all_lbls.append((o["name"], box(o["label_at"], 2.9 * K, max(3.9 * K, w_d * 0.85)), None, o["op"]))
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
        if op != "dim":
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
    D = 50.0       # true circle diameter (mm)
    R = D / 2.0    # 25.0 mm
    MINOR = 30.0   # given TV ellipse minor axis (mm)
    RX2 = MINOR / 2.0  # 15.0 mm semi-minor
    RY2 = R            # 25.0 mm semi-major
    PHI = 60.0     # given major axis angle to VP (XY)
    THETA = math.degrees(math.acos(MINOR / D))  # 53.13010235° derived inclination with HP

    x1 = 0.0
    cx1 = x1 + R         # 25.0
    cy = -35.0           # assumed center depth below XY (mm); keeps g/g1 >= 2.1 mm clear of XY
    x2 = 68.0            # Stage 2 resting point a1 on XY
    cx2 = x2 + RX2       # 83.0
    cx3 = 140.0          # Stage 3 center x
    cy3 = -39.0          # Stage 3 center y (gives clear gap between XY/a2' and g2, and O vs p3_h)

    # Stage 1: Ø50 circle flat on HP, divided into 8 equal parts a..h
    M1 = [cx1, cy]
    T1 = {k: polar(M1, R, deg) for k, deg in DIV_ANGLES}
    F1 = {k: [T1[k][0], 0.0] for k in NAMES_8}

    # Stage 2: TV ellipse (major c1g1=50 vertical, minor a1e1=30 horizontal)
    # Tilted FV: a1' on XY, e1' at height sqrt(50^2 - 30^2) = 40.0 mm
    M2 = [cx2, cy]
    cos_t = MINOR / D       # 0.6 exact
    sin_t = math.sqrt(1.0 - cos_t * cos_t)  # 0.8 exact
    F2 = {}
    T2 = {}
    for k, deg in DIV_ANGLES:
        d_from_a = T1[k][0] - T1["a"][0]
        xf = x2 + d_from_a * cos_t
        yf = d_from_a * sin_t
        F2[k] = [xf, yf]
        T2[k] = [xf, T1[k][1]]

    # Stage 3: rotate Stage 2 TV CCW by +30° so major axis g2->c2 goes at -60° to XY
    # Matches q5_reference.pdf page 9 (g2 upper-left, c2 lower-right, a2 lower-left, e2 upper-right).
    M3 = [cx3, cy3]
    ROT_DEG = 90.0 - PHI  # +30°
    T3 = {k: rot2([cx3 + (T2[k][0] - cx2), cy3 + (T2[k][1] - cy)], M3, ROT_DEG) for k in NAMES_8}
    F3 = {k: [T3[k][0], F2[k][1]] for k in NAMES_8}

    # Major axis g2c2 extended to meet XY at O (angle -60° below +X)
    O = [cx3 + cy3 / math.tan(math.radians(PHI)), 0.0]
    # Direction vectors along major and minor axes in Stage 3
    u_maj = [math.cos(math.radians(-PHI)), math.sin(math.radians(-PHI))]   # g2 -> c2
    u_min = [math.cos(math.radians(ROT_DEG)), math.sin(math.radians(ROT_DEG))]  # a2 -> e2

    # Chord foot points on Stage 2 and Stage 3 major axes for b,d and f,h
    foot_off = R / math.sqrt(2.0)         # 17.6777 mm along major axis
    chord_half = RX2 / math.sqrt(2.0)     # 10.6066 mm perpendicular to major axis
    foot_up_2 = [cx2, cy + foot_off]      # midpoint of h1-f1
    foot_dn_2 = [cx2, cy - foot_off]      # midpoint of b1-d1
    foot_up_3 = [M3[0] - foot_off * u_maj[0], M3[1] - foot_off * u_maj[1]]  # midpoint of h2-f2
    foot_dn_3 = [M3[0] + foot_off * u_maj[0], M3[1] + foot_off * u_maj[1]]  # midpoint of b2-d2

    # Dense 49-point polylines for smooth circle and ellipses
    c1_pts = sample_circle(M1, R, 49)
    e2_pts = sample_ellipse(M2, RX2, RY2, 0.0, 49)
    e3_pts = sample_ellipse(M3, RX2, RY2, ROT_DEG, 49)
    f3_pts = [
        [
            rot2([cx3 + RX2 * math.cos(math.radians(180.0 + 360.0 * i / 48)),
                  cy3 + RY2 * math.sin(math.radians(180.0 + 360.0 * i / 48))], M3, ROT_DEG)[0],
            (R + R * math.cos(math.radians(180.0 + 360.0 * i / 48))) * sin_t,
        ]
        for i in range(49)
    ]

    xyl = [-13.0, 0.0]
    xyr = [T3["d"][0] + 9.0, 0.0]

    steps = []

    # B1: XY reference line
    steps.append((
        "B1",
        [
            line("XY", xyl, xyr, "xy"),
            {"op": "text", "name": "X", "text": "X", "at": R2([xyl[0] - 4.0, 0.0])},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xyr[0] + 4.0, 0.0])},
        ],
    ))

    # P1: Stage 1 Ø50 circle (2H) + diameters ae, cg + Ø50 dimension
    steps.append((
        "P1",
        [
            polyline("s1_circle_2h", c1_pts, cls="two_h", closed=True),
            line("s1_ae", T1["a"], T1["e"]),
            line("s1_cg", T1["c"], T1["g"]),
            dot("a", T1["a"]),
            dot("c", T1["c"]),
            dot("e", T1["e"]),
            dot("g", T1["g"]),
            line("ext_g", T1["g"], [x1 - 9.0, T1["g"][1]]),
            line("ext_c", T1["c"], [x1 - 9.0, T1["c"][1]]),
            {"op": "dim", "name": "dim_dia", "from": R2([x1 - 7.0, T1["c"][1]]), "to": R2([x1 - 7.0, T1["g"][1]]), "text": "Ø50", "align": "aligned"},
        ],
    ))

    # P2: 45° diameters bf, dh -> 8 equal parts, darken circle HB
    steps.append((
        "P2",
        [
            line("s1_bf", T1["b"], T1["f"]),
            line("s1_dh", T1["d"], T1["h"]),
            dot("b", T1["b"]),
            dot("d", T1["d"]),
            dot("f", T1["f"]),
            dot("h", T1["h"]),
            polyline("s1_circle_hb", c1_pts, cls="hb", closed=True),
        ],
    ))

    # P3: Stage 1 FV on XY
    steps.append((
        "P3",
        [
            line("p1_a", T1["a"], [F1["a"][0], 5.5]),
            line("p1_bh", T1["b"], [F1["b"][0], 5.5]),
            line("p1_cg", T1["c"], [F1["c"][0], 5.5]),
            line("p1_df", T1["d"], [F1["d"][0], 5.5]),
            line("p1_e", T1["e"], [F1["e"][0], 5.5]),
            dot("a'", F1["a"]),
            dot("b'h'", F1["b"]),
            dot("c'g'", F1["c"]),
            dot("d'f'", F1["d"]),
            dot("e'", F1["e"]),
            darken("s1_fv", [F1["a"], F1["e"]], False),
        ],
    ))

    # P4: Stage 2 resting edge a1' on XY, a1 below it, minor axis e1 = 30 mm right
    steps.append((
        "P4",
        [
            dot("a1'", F2["a"]),
            line("p2_a", F2["a"], [x2, T2["c"][1] - 4.0]),
            line("h12_ae", T1["e"], [T2["e"][0] + 3.0, cy]),
            dot("a1", T2["a"]),
            dot("e1", T2["e"]),
            line("ext_a1", T2["a"], [T2["a"][0], T2["c"][1] - 15.5]),
            line("ext_e1", T2["e"], [T2["e"][0], T2["c"][1] - 15.5]),
            {"op": "dim", "name": "dim_minor", "from": R2([T2["a"][0], T2["c"][1] - 13.5]), "to": R2([T2["e"][0], T2["c"][1] - 13.5]), "text": "30", "align": "aligned"},
        ],
    ))

    # P5: Project e1 up, cut R=50 mm arc (measured from a'e') from a1' onto projector to get e1'
    steps.append((
        "P5",
        [
            line("p2_e", [T2["e"][0], T2["c"][1] - 4.0], [F2["e"][0], F2["e"][1] + 5.0]),
            arc("s2_arc_e", F2["a"], D, THETA, half=7.0, measure=(F1["a"], F1["e"])),
            dot("e1'", F2["e"]),
            line("s2_fv_line", F2["a"], F2["e"]),
            darken("s2_fv", [F2["a"], F2["e"]], False),
        ],
    ))

    # P6: Measure theta (symbol only!) with protractor; transfer a'b', a'c', a'd' onto a1'e1'
    steps.append((
        "P6",
        [
            protractor("p_theta", F2["a"], 0, THETA),
            angle("theta", F2["a"], 0, THETA, 18.0, "θ"),
            arc("s2_arc_b", F2["a"], dist(F1["a"], F1["b"]), THETA, half=9.0, measure=(F1["a"], F1["b"])),
            arc("s2_arc_c", F2["a"], dist(F1["a"], F1["c"]), THETA, half=7.0, measure=(F1["a"], F1["c"])),
            arc("s2_arc_d", F2["a"], dist(F1["a"], F1["d"]), THETA, half=6.0, measure=(F1["a"], F1["d"])),
            dot("b1'h1'", F2["b"]),
            dot("c1'g1'", F2["c"]),
            dot("d1'f1'", F2["d"]),
        ],
    ))

    # P7: Drop projectors from Stage 2 FV, carry horizontals from Stage 1, mark a1..h1 & darken ellipse
    steps.append((
        "P7",
        [
            line("p2_bh", F2["b"], [T2["b"][0], T2["b"][1] - 4.0]),
            line("p2_cg", F2["c"], [T2["c"][0], T2["c"][1] - 4.0]),
            line("p2_df", F2["d"], [T2["d"][0], T2["d"][1] - 4.0]),
            line("h12_g", T1["g"], [T2["g"][0] + 3.0, T1["g"][1]]),
            line("h12_hf", T1["h"], [T2["f"][0] + 3.0, T1["h"][1]]),
            line("h12_bd", T1["b"], [T2["d"][0] + 3.0, T1["b"][1]]),
            line("h12_c", T1["c"], [T2["c"][0] + 3.0, T1["c"][1]]),
            dot("b1", T2["b"]),
            dot("c1", T2["c"]),
            dot("d1", T2["d"]),
            dot("f1", T2["f"]),
            dot("g1", T2["g"]),
            dot("h1", T2["h"]),
            polyline("s2_ellipse_2h", e2_pts, cls="two_h", closed=True),
            polyline("s2_ellipse_hb", e2_pts, cls="hb", closed=True),
        ],
    ))

    # P8: Stage 3 major axis at 60° below XY from O; mark g2, c2 (R=25 from M3) and perp a2, e2 (R=15 from M3)
    ref_len = dist(O, T3["c"]) + 11.0
    steps.append((
        "P8",
        [
            dot("O", O),
            protractor("p_phi", O, 0, -PHI),
            line("s3_ref", O, polar(O, ref_len, -PHI)),
            arc("s3_arc_g", M3, R, 120.0, half=8.0, measure=(M2, T2["g"]), keep_open=True),
            arc("s3_arc_c", M3, R, -60.0, half=8.0, measure=(M2, T2["g"]), keep_open=False),
            dot("g2", T3["g"]),
            dot("c2", T3["c"]),
            line("s3_ref_horiz", T3["c"], [T3["c"][0] + 15.0, T3["c"][1]]),
            angle("phi", T3["c"], -PHI, 0, 7.5, "φ=60°"),
            line("s3_minor_axis", T3["a"], T3["e"]),
            arc("s3_arc_a", M3, RX2, 210.0, half=8.0, measure=(M2, T2["a"]), keep_open=True),
            arc("s3_arc_e", M3, RX2, 30.0, half=8.0, measure=(M2, T2["a"]), keep_open=False),
            dot("a2", T3["a"]),
            dot("e2", T3["e"]),
        ],
    ))

    # P9: Locate b2, d2, f2, h2 via chord feet on g2c2 and perpendicular compass arcs (10.61 mm)
    steps.append((
        "P9",
        [
            arc("s3_arc_fu", M3, foot_off, 120.0, half=7.0, measure=(M2, foot_up_2), keep_open=True),
            arc("s3_arc_fd", M3, foot_off, -60.0, half=7.0, measure=(M2, foot_up_2), keep_open=False),
            line("s3_chord_hf", T3["h"], T3["f"]),
            line("s3_chord_bd", T3["b"], T3["d"]),
            arc("s3_arc_h", foot_up_3, chord_half, 210.0, half=9.0, measure=(foot_up_2, T2["h"]), keep_open=True),
            arc("s3_arc_f", foot_up_3, chord_half, 30.0, half=9.0, measure=(foot_up_2, T2["h"]), keep_open=True),
            arc("s3_arc_b", foot_dn_3, chord_half, 210.0, half=9.0, measure=(foot_up_2, T2["h"]), keep_open=True),
            arc("s3_arc_d", foot_dn_3, chord_half, 30.0, half=9.0, measure=(foot_up_2, T2["h"]), keep_open=False),
            dot("b2", T3["b"]),
            dot("d2", T3["d"]),
            dot("f2", T3["f"]),
            dot("h2", T3["h"]),
            polyline("s3_ellipse_2h", e3_pts, cls="two_h", closed=True),
            polyline("s3_ellipse_hb", e3_pts, cls="hb", closed=True),
        ],
    ))

    # P10: Project up from Stage 3 and across from Stage 2 to mark a2' to h2'
    max_x_f3 = max(F3[k][0] for k in NAMES_8) + 4.0
    steps.append((
        "P10",
        [line(f"p3_{k}", T3[k], [F3[k][0], F3[k][1] + (3.0 if k != "a" else 2.0)]) for k in NAMES_8]
        + [
            line("h23_bh", F2["b"], [max_x_f3, F2["b"][1]]),
            line("h23_cg", F2["c"], [max_x_f3, F2["c"][1]]),
            line("h23_df", F2["d"], [max_x_f3, F2["d"][1]]),
            line("h23_e", F2["e"], [max_x_f3, F2["e"][1]]),
        ]
        + [dot(f"{k}2'", F3[k]) for k in NAMES_8],
    ))

    # B7: Smooth elliptical final front view (HB)
    steps.append((
        "B7",
        [
            polyline("s3_fv_2h", f3_pts, cls="two_h", closed=True),
            polyline("s3_fv_hb", f3_pts, cls="hb", closed=True),
        ],
    ))

    # Approximate card exclusion zones in scene coords (conservative padding)
    # Given (UP+LEFT): x in [-6.81, -3.50], y in [2.10, 3.70]
    # STEP  (UP+RIGHT): x in [3.71, 6.81], y in [1.60, 3.70]
    # RESULT (DOWN+RIGHT): x in [3.71, 6.81], y in [-3.70, -2.05]
    card_boxes_mm = [
        scene_box_mm(-6.85, 2.05, -3.45, 3.75),
        scene_box_mm(3.66, 1.55, 6.86, 3.75),
        scene_box_mm(3.66, -3.75, 6.86, -2.00),
    ]

    all_lbls, min_sg, min_lg = place_labels(steps, card_boxes_mm)

    # Check drawing extent in scene units against canvas & cards
    acts = [o for _, al in steps for o in al]
    all_pts = []
    for o in acts:
        for sg in segments(o):
            all_pts.extend(sg)
        if o["op"] == "dot":
            all_pts.append(o["at"])
        if o["op"] == "text":
            all_pts.append(o["at"])
    for _, bx, _, _ in all_lbls:
        all_pts.extend([(bx[0], bx[1]), (bx[2], bx[3])])
    xmin_mm = min(p[0] for p in all_pts)
    xmax_mm = max(p[0] for p in all_pts)
    ymin_mm = min(p[1] for p in all_pts)
    ymax_mm = max(p[1] for p in all_pts)
    sx0, sy0 = mm_to_scene((xmin_mm, ymin_mm))
    sx1, sy1 = mm_to_scene((xmax_mm, ymax_mm))

    # Independent 3D verification checks
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in NAMES_8}
    Pc = tuple(sum(P[k][i] for k in NAMES_8) / 8.0 for i in range(3))
    radii_3d = [math.dist(P[k], Pc) for k in NAMES_8]
    u = [P["e"][i] - P["a"][i] for i in range(3)]
    v = [P["g"][i] - P["c"][i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    nrm = math.hypot(*n)
    coplanar_err = max(abs(sum((P[k][i] - Pc[i]) * n[i] for i in range(3)) / nrm) for k in NAMES_8)
    theta_3d = math.degrees(math.acos(abs(n[2]) / nrm))
    major_tv = dist(T3["c"], T3["g"])
    minor_tv = dist(T3["a"], T3["e"])
    major_phi = abs(ang(T3["g"], T3["c"]))
    # Verify compass measure tolerances
    max_meas_err = max(
        (abs(dist(o["measure"]["from"], o["measure"]["to"]) - o["radius"]) for o in acts if o.get("measure")),
        default=0.0,
    )

    checks = {
        "circle_dia_50_3d": all(abs(r - R) < 1e-6 for r in radii_3d),
        "coplanar_3d": coplanar_err < 1e-6,
        "point_a_on_HP": abs(P["a"][2]) < 1e-9,
        "plane_to_HP_53_13": abs(theta_3d - math.degrees(math.acos(30.0 / 50.0))) < 1e-6,
        "tv_major_50": abs(major_tv - D) < 1e-6,
        "tv_minor_30": abs(minor_tv - MINOR) < 1e-6,
        "major_to_VP_60": abs(major_phi - PHI) < 1e-6,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
        "compass_measure_tol": max_meas_err <= 0.05,
        "inside_canvas": sx0 >= -7.05 and sx1 <= 7.05 and sy0 >= -3.95 and sy1 <= 3.95,
        "label_clearance_ok": min_sg >= 2.05 and min_lg >= 2.1 - 1e-6,
    }
    checks["pass"] = all(checks.values())

    coords = {o["name"]: o["at"] for _, al in steps for o in al if o["op"] == "dot"}

    verified = {
        "schema_version": "1.0",
        "id": "ex5_q09",
        "exercise": "Ex.5",
        "question": 9,
        "tag": "q09",
        "kind": "planes",
        "route": "PLANE_CIRCLE_ELLIPSE",
        "title": "Projections of planes, Q9",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": PROBLEM_TEXT,
        "given": {"diameter": 50, "major_axis": 50, "minor_axis": 30, "phi": 60},
        "given_lines": [
            "Circle Ø50 mm",
            "TV: ellipse 50 x 30 mm",
            "Major axis at 60° to VP",
            "Negligible thickness (on HP)",
        ],
        "derived": {
            "theta": round(THETA, 2),
            "phi": 60,
            "stage2_fv_height": 40.0,
        },
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "FV: a2'-h2' (ellipse)",
            "TV: a2-h2 (50 x 30)",
            f"θ ≈ {round(THETA)}° (measured)",
            "Major axis 60° to VP",
        ],
        "frame_path": [sid for sid, _ in steps],
        "steps": [{"id": sid, "actions": al} for sid, al in steps],
        "layout": {
            "scale_units_per_mm_max": SCALE,
            "origin_units": ORIGIN,
            "extent_mm": {
                "xmin": round(xmin_mm, 2),
                "xmax": round(xmax_mm, 2),
                "ymin": round(ymin_mm, 2),
                "ymax": round(ymax_mm, 2),
            },
        },
        "faculty_sheet": {
            "status": "MATCH",
            "note": (
                "8-point division (a..h), stage order (circle on HP -> ellipse TV with minor axis 30 "
                "-> major axis inclined 60° to VP), and final elliptical FV matched against "
                "q5_reference.pdf page 9. Circle center depth (32 mm below XY) and stage gaps are assumed."
            ),
        },
        "tolerance": {"mm": 0.1, "deg": 0.1},
        "checks": checks,
    }
    diagnostics = {
        "min_stroke_gap_mm": min_sg,
        "min_label_gap_mm": min_lg,
        "max_measure_err_mm": round(max_meas_err, 5),
        "scene_extent": [round(sx0, 2), round(sx1, 2), round(sy0, 2), round(sy1, 2)],
        "K": round(K, 4),
    }
    return verified, diagnostics


def plot(v, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc, Rectangle

    fig, ax = plt.subplots(figsize=(19, 10.7), dpi=100)
    sc = v["layout"]["scale_units_per_mm_max"]
    ox, oy = v["layout"]["origin_units"]

    # Draw approximate canvas and card exclusion zones lightly for visual check
    cx0, cy0 = (-7.11 - ox) / sc, (-4.0 - oy) / sc
    cw, ch = 14.22 / sc, 8.0 / sc
    ax.add_patch(Rectangle((cx0, cy0), cw, ch, fill=False, ec="#CBD5E1", lw=1.0, ls="--"))
    for (sx0, sy0, sx1, sy1, lbl) in [
        (-6.81, 2.10, -3.50, 3.70, "GIVEN"),
        (3.71, 1.60, 6.81, 3.70, "STEP"),
        (3.71, -3.70, 6.81, -2.05, "RESULT"),
    ]:
        bx0, by0, bx1, by1 = scene_box_mm(sx0, sy0, sx1, sy1)
        ax.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fc="#F1F5F9", ec="#94A3B8", lw=0.8, ls=":"))
        ax.text((bx0 + bx1) / 2, (by0 + by1) / 2, lbl, ha="center", va="center", fontsize=10, color="#64748B")

    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line":
                ax.plot(
                    *zip(o["from"], o["to"]),
                    color="#1E293B" if o["class"] == "xy" else "#94A3B8",
                    lw=1.8 if o["class"] == "xy" else 0.75,
                )
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else [])
                ax.plot(*zip(*p), color="#0F172A", lw=2.3)
            elif k == "polyline":
                p = o["points"] + ([o["points"][0]] if o.get("closed") else [])
                is_hb = o.get("class") == "hb"
                ax.plot(*zip(*p), color="#0F172A" if is_hb else "#94A3B8", lw=2.3 if is_hb else 0.8)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex"))
                r = o["radius"]
                ax.add_patch(
                    Arc(c, 2 * r, 2 * r, theta1=o["start_deg"], theta2=o["end_deg"],
                        color="#7C3AED" if k == "angle" else "#D97706", lw=1.0)
                )
            elif k == "dim":
                ax.annotate("", o["to"], o["from"], arrowprops=dict(arrowstyle="<->", lw=0.8, shrinkA=0, shrinkB=0))
                rot = 90 if abs(o["from"][0] - o["to"][0]) < 1e-9 else 0
                ax.text(*o["label_at"], o["text"], rotation=rot, ha="center", va="center", fontsize=11)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=5.5, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=10.5)
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=12)

    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{v['title']} — θ = {v['derived']['theta']}° (derived), Ø50 / minor 30 / φ=60°")
    ax.set_xlim(cx0 - 4, cx0 + cw + 4)
    ax.set_ylim(cy0 - 4, cy0 + ch + 4)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def write_spec(v, path):
    rows = "\n".join(
        f"| {s['id']} | {STEP_TEXTS[s['id']]} | {', '.join(o['name'] for o in s['actions'])} |"
        for s in v["steps"]
    )
    pts = "\n".join(f"| {k} | {p[0]} | {p[1]} |" for k, p in v["coordinates_mm_xy_relative"].items())
    txt = f"""# Ex.5 Q09 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view (ellipse) when major axis makes 60° to VP. Also measured: θ = {v['derived']['theta']}° (acos(30/50) = 53.1301°).
Assumed distances (not given in problem): circle center y = -32 mm below XY; stage x positions (0..50, x2=68, cx3=140).

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
{pts}

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: {"; ".join(v['result_lines'])}

### Notes
- 8 equal divisions (`a..h`) matching `q5_reference.pdf` page 9.
- Smooth circle/ellipses rendered via `op: "polyline"` (49 dense points, `closed: true`, `two_h` construction + `hb` darkened).
- Only given values dimensioned on drawing (`Ø50`, `30` minor axis, `φ=60°`). Derived inclination `θ` shown as symbol only on drawing; numeric value `53.13°` in RESULT.
- Compass transfers include `measure: {{from, to}}` with |dist - r| <= 0.05 mm.
"""
    path.write_bytes(txt.encode("utf-8"))


def main():
    v, diag = build()
    out_dir = ROOT / "problems" / "ex5" / "q09"
    out_dir.mkdir(parents=True, exist_ok=True)
    vj = out_dir / "verified.json"
    sm = out_dir / "spec.md"
    rp = out_dir / "ref.png"
    vj.write_bytes((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    write_spec(v, sm)
    if "--no-png" not in sys.argv:
        plot(v, rp)

    print("WROTE:", vj, sm, rp, sep="\n  ")
    print("CHECKS:", json.dumps(v["checks"], indent=2))
    print("DIAGNOSTICS:", json.dumps(diag, indent=2))
    print("LAYOUT:", json.dumps({"scale": SCALE, "origin": ORIGIN, "extent_mm": v["layout"]["extent_mm"]}, indent=2))
    print("EX5_STEPS_ENTRY:", json.dumps({"q09": STEP_TEXTS}, indent=2, ensure_ascii=False))
    print(
        "INDEX_ENTRY:",
        json.dumps(
            {
                "id": v["id"],
                "question": v["question"],
                "route": v["route"],
                "status": v["status"],
                "qc_pass": v["checks"]["pass"],
                "faculty_sheet": v["faculty_sheet"]["status"],
            },
            indent=2,
        ),
    )
    return 0 if v["checks"]["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
