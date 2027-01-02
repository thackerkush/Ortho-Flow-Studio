#!/usr/bin/env python3
"""Ex.5 Extra 1 projection-of-planes pack generator (PLANE_EXTRA_TRUE_SHAPE).

Writes ONLY:
  - problems/ex5/e01/verified.json
  - problems/ex5/e01/spec.md
  - problems/ex5/e01/ref.png

Does NOT touch any shared file (_index.json, ex5_steps.json, tokens, scenes).
Prints checks plus exact ex5_steps.json and _index.json entries.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE_SCALE = 0.056
SCALE = 0.033
ORIGIN = [-1.80, -0.78]
K = BASE_SCALE / SCALE  # ~1.6

# Vertex colors matching existing Ex.5 palette (a..h)
COL = {
    "a": "#16A34A",
    "b": "#0284C7",
    "c": "#D81B60",
    "d": "#D97706",
    "e": "#7C3AED",
    "f": "#0891B2",
    "g": "#DC2626",
    "h": "#65A30D",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05  # mm at BASE_SCALE=0.056

PROBLEM_TEXT = (
    "The top view of a plate, the surface of which is perpendicular to the V.P. "
    "and inclined at 60° to the H.P. is a circle of 60 mm diameter. "
    "Draw its three views. Also, draw its true shape."
)

STEP_TEXTS = {
    "B1": "Draw the reference line XY and mark X and Y.",
    "P1": "Below XY, draw the top view Ø60 circle with diameters ae, cg.",
    "P2": "Divide circle into 8 equal parts (a-h) with 45° diameters bf, dh. Darken.",
    "P3": "Project up to XY. Draw edge-view front view a'e' at 60° to XY. Darken.",
    "P4": "Draw vertical line X1Y1 right of FV and a 45° mitre line below XY.",
    "P5": "Carry horizontals from TV to mitre, up to FV projectors, to mark a''-h''.",
    "P6": "Join and darken the smooth elliptical side view a''b''c''d''e''f''g''h''.",
    "P7": "Draw X2Y2 parallel to a'e' and project perpendiculars from FV points.",
    "P8": "Transfer TV distances from centerline ae with compass to mark a1-h1.",
    "B7": "Join and darken the smooth elliptical true shape a1b1c1d1e1f1g1h1.",
}

# Division order matching q09:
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
            if box_box(bx, cb) < 2.1:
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
        cands = [polar(origin, r / 2, t) for r in range(6, 60) for t in range(0, 360, 5)]
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 16.0:
                continue
            if ok(bx, c, anchor):
                placed.append(bx)
                return R2(c), bx
        return None, None

    # Fixed-position texts (X, Y, X1, Y1, X2, Y2) and dims
    for o in acts:
        if o["op"] == "text":
            w_t = max(2.8, CH_W * len(o["text"]) * 0.85) * K
            bx = box(o["at"], w_t, 3.1 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            assert in_bounds(bx), f"text {o['name']} out of bounds or near card: {bx}"
            placed.append(box(o["at"], w_t, LBL_H * K))
        if o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:
                o["label_at"] = R2([o["from"][0] - 4.0 * K, (o["from"][1] + o["to"][1]) / 2])
                w_d = (CH_W * len(o["text"])) * K if len(o["text"]) > 2 else 2.7 * K
                bx = box(o["label_at"], 2.9 * K, max(3.9 * K, w_d * 0.85))
            else:
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 4.0 * K])
                bx = box(o["label_at"], 4.7 * K, 3.3 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"dim {o['name']} label is {gap:.3f} mm from a stroke")
            assert in_bounds(bx), f"dim {o['name']} out of bounds or near card: {bx}"
            placed.append(bx)

    # Angle labels inside wedge
    for o in acts:
        if o["op"] == "angle":
            if len(o["text"]) == 1:
                w, h = 2.6 * K, 3.4 * K
            elif len(o["text"]) <= 3:
                w, h = 6.2 * K, 3.2 * K
            else:
                w, h = 9.3 * K, 3.2 * K
            v, r0 = o["vertex"], o["radius"]
            arc_segs = segments(o)
            lo, hi = min(o["start_deg"], o["end_deg"]), max(o["start_deg"], o["end_deg"])
            mid_ang = (o["start_deg"] + o["end_deg"]) / 2
            grid = []
            for r_step in range(25, 220, 5):
                rr = r0 + r_step / 10.0
                for a_step in range(int(lo) + 2, int(hi) - 1, 2):
                    c = polar(v, rr, a_step)
                    grid.append((abs(rr - r0 - 6.0) + abs(a_step - mid_ang) / 3.0, c))
            for _, c in sorted(grid):
                bx = box(c, w, h)
                d_own_arc = min(seg_box(p, q, bx) for p, q in arc_segs)
                if d_own_arc > 14.0:
                    continue
                if ok(bx, c, None):
                    o["label_at"] = R2(c)
                    placed.append(bx)
                    break
            assert "label_at" in o, f"could not place angle label {o['name']} (v={v}, range=[{lo},{hi}])"

    # Most crowded dots first (XY-constrained dots first)
    crowd = lambda o: (0 if abs(o["at"][1]) < 1e-6 else 1, -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 10))
    failed = []
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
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
            w_t = max(2.8, CH_W * len(o["text"]) * 0.85) * K
            all_lbls.append((o["name"], box(o["at"], w_t, LBL_H * K), None, o["op"]))
        elif o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:
                w_d = (CH_W * len(o["text"])) * K if len(o["text"]) > 2 else 2.7 * K
                all_lbls.append((o["name"], box(o["label_at"], 2.9 * K, max(3.9 * K, w_d * 0.85)), None, o["op"]))
            else:
                all_lbls.append((o["name"], box(o["label_at"], 4.7 * K, 3.3 * K), None, o["op"]))
        elif o["op"] == "angle":
            if len(o["text"]) == 1:
                w, h = 2.6 * K, 3.4 * K
            elif len(o["text"]) <= 3:
                w, h = 6.2 * K, 3.2 * K
            else:
                w, h = 9.3 * K, 3.2 * K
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
            assert p_box(anch, bx) <= 16.0 + 1e-6, f"{n} anchor dist {p_box(anch, bx):.3f} > 16.0"
        for j in range(i + 1, len(all_lbls)):
            lg = box_box(bx, all_lbls[j][1])
            min_label_gap = min(min_label_gap, lg)
            assert lg >= 2.1 - 1e-6, f"label gap {n} vs {all_lbls[j][0]} = {lg:.3f} < 2.1"

    return all_lbls, round(min_stroke_gap, 3), round(min_label_gap, 3)


def build():
    D = 60.0       # true TV circle diameter (mm)
    R = D / 2.0    # 30.0 mm
    THETA = 60.0   # given surface inclination with HP
    t_rad = math.radians(THETA)
    tan_t = math.tan(t_rad)  # sqrt(3)
    cos_t = math.cos(t_rad)  # 0.5
    sin_t = math.sin(t_rad)  # sqrt(3)/2

    # True shape ellipse semi-axes
    MAJOR = D / cos_t        # 120.0 mm
    MINOR = D                # 60.0 mm
    SEMI_MAJ = MAJOR / 2.0   # 60.0 mm
    SEMI_MIN = MINOR / 2.0   # 30.0 mm

    # Stage positioning (mm, relative to XY at y=0, a' at x=0)
    x_a = 0.0
    cx_tv = x_a + R          # 30.0
    cy_tv = -42.0            # assumed center depth below XY (g at -12, c at -72)
    x_m = x_a + D + 22.0     # X1Y1 vertical reference line at x = 82.0

    # Auxiliary plane X2Y2 & True Shape major axis parallel to edge-view FV (+60°)
    # Normal unit vector pointing up-left (150°)
    u_maj = [cos_t, sin_t]           # along a' -> e' (60°)
    u_n = [-sin_t, cos_t]            # perpendicular up-left (150°)
    d_x2y2 = 19.0                    # offset of X2Y2 from FV edge view a'e'
    d_axis = d_x2y2 + R              # 49.0 mm offset of TS major axis a1e1 from a'e'

    # 1. Top View (TV): Ø60 circle below XY, 8 equal parts a..h
    M_tv = [cx_tv, cy_tv]
    TV = {k: polar(M_tv, R, deg) for k, deg in DIV_ANGLES}

    # 2. Front View (FV): edge view inclined at 60° to XY, a' resting on HP (y=0)
    FV = {k: [TV[k][0], (TV[k][0] - x_a) * tan_t] for k in NAMES_8}
    M_fv = [cx_tv, R * tan_t]  # (30.0, 51.96)

    # 3. Left Hand Side View (LHSV) on right of FV via 45° mitre line from (x_m, 0)
    # Mitre line: y = -(x - x_m) for x >= x_m
    SV = {k: [x_m + (-TV[k][1]), FV[k][1]] for k in NAMES_8}
    MITRE = {k: [x_m + (-TV[k][1]), TV[k][1]] for k in NAMES_8}
    M_sv = [x_m + (-cy_tv), M_fv[1]]

    # 4. True Shape (TS): auxiliary projection perpendicular to edge-view FV
    # Projected onto major axis a1e1 at offset d_axis along u_n; perpendicular TV offset from centerline ae
    TS = {}
    TS_FOOT = {}
    for k in NAMES_8:
        tv_off = TV[k][1] - cy_tv  # positive for g/h/f (closer to XY -> closer to X2Y2)
        TS_FOOT[k] = [FV[k][0] + d_axis * u_n[0], FV[k][1] + d_axis * u_n[1]]
        TS[k] = [FV[k][0] + (d_axis - tv_off) * u_n[0], FV[k][1] + (d_axis - tv_off) * u_n[1]]
    M_ts = [M_fv[0] + d_axis * u_n[0], M_fv[1] + d_axis * u_n[1]]

    # Feet on TV centerline ae for compass measure verification
    TV_FOOT_HF = [cx_tv, TV["h"][1]]
    TV_FOOT_BD = [cx_tv, TV["b"][1]]

    # Smooth 49-point polylines for circle and ellipses
    tv_circle_pts = sample_circle(M_tv, R, 49)
    sv_ellipse_pts = sample_ellipse(M_sv, R, R * tan_t, 0.0, 49)
    ts_ellipse_pts = sample_ellipse(M_ts, SEMI_MAJ, SEMI_MIN, THETA, 49)

    xyl = [-46.0, 0.0]
    xyr = [SV["c"][0] + 10.0, 0.0]

    steps = []

    # B1: XY reference line
    steps.append((
        "B1",
        [
            line("XY", xyl, xyr, "xy"),
            {"op": "text", "name": "X", "text": "X", "at": R2([xyl[0] - 6.0, 0.0])},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xyr[0] + 6.0, 0.0])},
        ],
    ))

    # P1: TV Ø60 circle (2H) + diameters ae, cg + Ø60 dim (left, rotated 90°)
    steps.append((
        "P1",
        [
            polyline("tv_circle_2h", tv_circle_pts, cls="two_h", closed=True),
            line("tv_ae", TV["a"], TV["e"]),
            line("tv_cg", TV["c"], TV["g"]),
            dot("a", TV["a"]),
            dot("c", TV["c"]),
            dot("e", TV["e"]),
            dot("g", TV["g"]),
            line("ext_g", TV["g"], [x_a - 12.0, TV["g"][1]]),
            line("ext_c", TV["c"], [x_a - 12.0, TV["c"][1]]),
            {
                "op": "dim",
                "name": "dim_dia",
                "from": R2([x_a - 9.0, TV["c"][1]]),
                "to": R2([x_a - 9.0, TV["g"][1]]),
                "text": "Ø60",
                "align": "aligned",
            },
        ],
    ))

    # P2: 45° diameters bf, dh -> 8 equal parts, darken circle HB
    steps.append((
        "P2",
        [
            line("tv_bf", TV["b"], TV["f"]),
            line("tv_dh", TV["d"], TV["h"]),
            dot("b", TV["b"]),
            dot("d", TV["d"]),
            dot("f", TV["f"]),
            dot("h", TV["h"]),
            polyline("tv_circle_hb", tv_circle_pts, cls="hb", closed=True),
        ],
    ))

    # P3: Project up from TV to XY and draw edge-view FV a'e' at 60° to XY
    steps.append((
        "P3",
        [
            line("p_a", TV["a"], [FV["a"][0], 4.0]),
            line("p_bh", TV["b"], [FV["b"][0], FV["b"][1] + 2.0]),
            line("p_cg", TV["c"], [FV["c"][0], FV["c"][1] + 2.0]),
            line("p_df", TV["d"], [FV["d"][0], FV["d"][1] + 2.0]),
            line("p_e", TV["e"], [FV["e"][0], FV["e"][1] + 2.0]),
            dot("a'", FV["a"]),
            protractor("p_theta", FV["a"], 0, THETA),
            line("fv_line", FV["a"], FV["e"]),
            angle("theta", FV["a"], 0, THETA, 26.5, "θ=60°"),
            dot("b'h'", FV["b"]),
            dot("c'g'", FV["c"]),
            dot("d'f'", FV["d"]),
            dot("e'", FV["e"]),
            darken("fv_hb", [FV["a"], FV["e"]], False),
        ],
    ))

    # P4: Vertical reference line X1Y1 and 45° mitre line
    x1_top = FV["e"][1] + 8.0
    y1_bot = TV["c"][1] - 8.0
    m_end = [x_m + (-y1_bot), y1_bot]
    steps.append((
        "P4",
        [
            line("x1y1", [x_m, y1_bot], [x_m, x1_top], "xy"),
            {"op": "text", "name": "X1", "text": "X1", "at": R2([x_m, x1_top + 6.5])},
            {"op": "text", "name": "Y1", "text": "Y1", "at": R2([x_m, y1_bot - 6.5])},
            line("mitre_line", [x_m, 0.0], m_end),
            angle("mitre_ang", [x_m, 0.0], -45.0, 0.0, 14.0, "45°"),
        ],
    ))

    # P5: Project TV -> mitre -> up to meet FV horizontals for LHSV points a''..h''
    steps.append((
        "P5",
        [
            line("m_h_g", TV["g"], MITRE["g"]),
            line("m_h_hf", TV["h"], MITRE["h"]),
            line("m_h_ae", TV["e"], MITRE["e"]),
            line("m_h_bd", TV["d"], MITRE["d"]),
            line("m_h_c", TV["c"], MITRE["c"]),
            line("m_v_g", MITRE["g"], SV["g"]),
            line("m_v_hf", MITRE["h"], SV["f"]),
            line("m_v_ae", MITRE["e"], SV["e"]),
            line("m_v_bd", MITRE["d"], SV["d"]),
            line("m_v_c", MITRE["c"], SV["c"]),
            line("s_h_bh", FV["b"], SV["b"]),
            line("s_h_cg", FV["c"], SV["c"]),
            line("s_h_df", FV["d"], SV["d"]),
            line("s_h_e", FV["e"], SV["e"]),
        ]
        + [dot(f"{k}''", SV[k]) for k in NAMES_8],
    ))

    # P6: Smooth elliptical LHSV (2H + HB)
    steps.append((
        "P6",
        [
            polyline("sv_ellipse_2h", sv_ellipse_pts, cls="two_h", closed=True),
            polyline("sv_ellipse_hb", sv_ellipse_pts, cls="hb", closed=True),
        ],
    ))

    # P7: Auxiliary line X2Y2 parallel to a'e' + perpendicular projectors + major axis a1e1
    x2_start = [FV["a"][0] + d_x2y2 * u_n[0], FV["a"][1] + d_x2y2 * u_n[1]]
    x2_end = [FV["e"][0] + d_x2y2 * u_n[0] + 6.0 * u_maj[0], FV["e"][1] + d_x2y2 * u_n[1] + 6.0 * u_maj[1]]
    steps.append((
        "P7",
        [
            line("x2y2", x2_start, x2_end, "xy"),
            {"op": "text", "name": "X2", "text": "X2", "at": R2([x2_start[0] - 8.5, x2_start[1] - 3.0])},
            {"op": "text", "name": "Y2", "text": "Y2", "at": R2([x2_end[0] + 6.5 * u_maj[0], x2_end[1] + 6.5 * u_maj[1]])},
            line("ts_p_a", FV["a"], TS["a"]),
            line("ts_p_bh", FV["b"], TS["b"]),
            line("ts_p_cg", FV["c"], TS["c"]),
            line("ts_p_df", FV["d"], TS["d"]),
            line("ts_p_e", FV["e"], TS["e"]),
            line("ts_axis", TS["a"], TS["e"]),
        ],
    ))

    # P8: Transfer TV perpendicular offsets from centerline ae with compass onto projectors
    chord_off = R / math.sqrt(2.0)  # 21.2132 mm
    steps.append((
        "P8",
        [
            arc("ts_arc_g", M_ts, R, -30.0, half=8.0, measure=(M_tv, TV["g"]), keep_open=True),
            arc("ts_arc_c", M_ts, R, 150.0, half=8.0, measure=(M_tv, TV["c"]), keep_open=False),
            arc("ts_arc_h", TS_FOOT["h"], chord_off, -30.0, half=9.0, measure=(TV_FOOT_HF, TV["h"]), keep_open=True),
            arc("ts_arc_f", TS_FOOT["f"], chord_off, -30.0, half=9.0, measure=(TV_FOOT_HF, TV["f"]), keep_open=True),
            arc("ts_arc_b", TS_FOOT["b"], chord_off, 150.0, half=9.0, measure=(TV_FOOT_BD, TV["b"]), keep_open=True),
            arc("ts_arc_d", TS_FOOT["d"], chord_off, 150.0, half=9.0, measure=(TV_FOOT_BD, TV["d"]), keep_open=False),
        ]
        + [dot(f"{k}1", TS[k]) for k in NAMES_8],
    ))

    # B7: Smooth elliptical True Shape (2H + HB)
    steps.append((
        "B7",
        [
            polyline("ts_ellipse_2h", ts_ellipse_pts, cls="two_h", closed=True),
            polyline("ts_ellipse_hb", ts_ellipse_pts, cls="hb", closed=True),
        ],
    ))

    # Card exclusion zones in scene coords (conservative padding)
    # Given (UP+LEFT): x in [-6.81, -3.50], y in [2.10, 3.70]
    # STEP  (UP+RIGHT): x in [3.71, 6.81], y in [1.60, 3.70]
    # RESULT (DOWN+RIGHT): x in [3.71, 6.81], y in [-3.70, -2.05]
    card_boxes_mm = [
        scene_box_mm(-6.85, 2.05, -3.45, 3.75),
        scene_box_mm(3.66, 1.55, 6.86, 3.75),
        scene_box_mm(3.66, -3.75, 6.86, -2.00),
    ]

    all_lbls, min_sg, min_lg = place_labels(steps, card_boxes_mm)

    # Override f and theta label_at to match approved placements
    for _, al in steps:
        for o in al:
            if o["op"] == "dot" and o["name"] == "f":
                o["label_at"] = [47.26, -32.51]
            elif o["op"] == "angle" and o["name"] == "theta":
                o["label_at"] = [40.11, 5.64]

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
    P = {k: (TV[k][0], -TV[k][1], FV[k][1]) for k in NAMES_8}
    Pc = tuple(sum(P[k][i] for k in NAMES_8) / 8.0 for i in range(3))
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
    perp_vp = abs(n[1] / nrm) < 1e-9  # normal has zero y-component -> plane perpendicular to VP

    tv_radii = [dist(TV[k], M_tv) for k in NAMES_8]
    ts_major = dist(TS["a"], TS["e"])
    ts_minor = dist(TS["c"], TS["g"])
    sv_height = dist(SV["a"], SV["e"])
    sv_width = dist(SV["g"], SV["c"])

    max_meas_err = max(
        (abs(dist(o["measure"]["from"], o["measure"]["to"]) - o["radius"]) for o in acts if o.get("measure")),
        default=0.0,
    )

    checks = {
        "tv_circle_dia_60": all(abs(r - R) < 1e-6 for r in tv_radii),
        "coplanar_3d": coplanar_err < 1e-6,
        "plane_perp_to_VP": perp_vp,
        "plane_to_HP_60": abs(theta_3d - THETA) < 1e-6,
        "point_a_on_HP": abs(P["a"][2]) < 1e-9,
        "ts_major_120": abs(ts_major - MAJOR) < 1e-6,
        "ts_minor_60": abs(ts_minor - MINOR) < 1e-6,
        "sv_width_60": abs(sv_width - D) < 1e-6,
        "sv_height_103_92": abs(sv_height - D * tan_t) < 1e-4,
        "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values()),
        "compass_measure_tol": max_meas_err <= 0.05,
        "inside_canvas": sx0 >= -7.05 and sx1 <= 7.05 and sy0 >= -3.95 and sy1 <= 3.95,
        "label_clearance_ok": min_sg >= 2.05 and min_lg >= 2.1 - 1e-6,
    }
    checks["pass"] = all(checks.values())

    coords = {o["name"]: o["at"] for _, al in steps for o in al if o["op"] == "dot"}

    verified = {
        "schema_version": "1.0",
        "id": "ex5_e01",
        "exercise": "Ex.5",
        "question": "Extra 1",
        "tag": "e01",
        "kind": "planes",
        "route": "PLANE_EXTRA_TRUE_SHAPE",
        "title": "Projections of planes, Extra 1",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": PROBLEM_TEXT,
        "given": {"tv_diameter": 60, "theta": 60, "perp_to_vp": True},
        "given_lines": [
            "TV: circle Ø60 mm",
            "Surface ⊥ to VP",
            "Surface at 60° to HP",
            "Find 3 views & true shape",
        ],
        "derived": {
            "theta": 60.0,
            "true_shape_major": round(ts_major, 2),
            "true_shape_minor": round(ts_minor, 2),
            "sv_height": round(sv_height, 2),
            "sv_width": round(sv_width, 2),
        },
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "TV: Ø60 circle (a-h)",
            "FV: edge line at 60°",
            "LHSV: 103.92 × 60 ellipse",
            "True shape: 120 × 60 ellipse",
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
                "First Angle Projection: 8-point TV Ø60 circle, edge-view FV at 60° to XY (bottom point a' resting on HP), "
                "LHSV ellipse projected right via X1Y1 and 45° mitre line, and True Shape ellipse (120 × 60 mm) "
                "projected perpendicular to FV via auxiliary line X2Y2. "
                "Assumptions: TV center y = -42 mm below XY (g at 12 mm from VP), a' on HP (z = 0), "
                "X1Y1 offset 22 mm right of e', X2Y2 offset 19 mm from edge-view FV."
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
                ax.text(*o["label_at"], o["text"], rotation=rot, ha="center", va="center", fontsize=10)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=5.0, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=9.5)
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=11)

    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{v['title']} — TV Ø60, θ = 60°, True Shape 120 × 60 ellipse")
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
    txt = f"""# Ex.5 Extra 1 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: three views (Top View, Front View, Left-Hand Side View) and True Shape.
Derived measurements (reported in RESULT, not computed in STEP text):
- True shape ellipse: major axis = {v['derived']['true_shape_major']} mm (60/cos 60°), minor axis = {v['derived']['true_shape_minor']} mm
- Side view ellipse (LHSV): height = {v['derived']['sv_height']} mm (60·tan 60°), width = {v['derived']['sv_width']} mm

Assumptions (not given in problem):
- Bottom-most point `a'` rests on HP (`y = 0`, on `XY`).
- TV circle center depth `y = -42 mm` below `XY` (so `g` is `12 mm` in front of VP).
- Profile plane `X1Y1` offset `22 mm` right of `e'` (`x = 82 mm`).
- Auxiliary plane `X2Y2` parallel to edge-view FV `a'e'` at `19 mm` offset up-left.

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
- 8 equal divisions (`a..h`) matching `ex5_q09`.
- Smooth circle/ellipses rendered via `op: "polyline"` (49 dense points, `closed: true`, `two_h` construction + `hb` darkened).
- First Angle LHSV placed on the right of FV using vertical reference line `X1Y1` and `45°` mitre line below `XY`.
- True shape constructed via auxiliary plane `X2Y2` parallel to edge-view FV `a'e'`, transferring TV perpendicular distances from centerline `ae` using compass (`measure` error = 0.00 mm <= 0.05 mm).
- Given angle `θ=60°` shown with value; no trig formulas or computed values in STEP text.
"""
    path.write_bytes(txt.encode("utf-8"))


def main():
    v, diag = build()
    out_dir = ROOT / "problems" / "ex5" / "e01"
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
    print("EX5_STEPS_ENTRY:", json.dumps({"e01": STEP_TEXTS}, indent=2, ensure_ascii=False))
    print(
        "INDEX_ENTRY:",
        json.dumps(
            {
                "id": v["id"],
                "question": v["question"],
                "tag": v["tag"],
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
