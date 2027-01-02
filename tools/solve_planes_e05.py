#!/usr/bin/env python3
"""Ex.5 Extra 5 projection-of-planes pack generator (PLANE_EXTRA_CIRCLE_AB).

Classic theta + phi = 90° (30° + 60° = 90°) circle problem:
  A circle of 75 mm diameter has end A of diameter AB in HP and end B in VP,
  and the surface is inclined at 30° to HP and 60° to VP.

Because 30° + 60° = 90°, the plane is perpendicular to the Profile Plane (PP).
Solved using First Angle Projection with:
  - Left-Hand Side View (edge view a''b'' = 75 mm at 30° to XY and 60° to X1Y1)
  - 45° mitre line in the 4th quadrant (connecting TV depths to Side View)
  - Auxiliary semicircle (R = 37.5 mm) on a''b'' divided into 4 equal parts (8 circle points)
  - Smooth elliptical FV (75 x 37.5 mm) and TV (75 x 64.95 mm)

Writes ONLY:
  - problems/ex5/e05/verified.json
  - problems/ex5/e05/spec.md
  - problems/ex5/e05/ref.png

Does NOT touch any shared file (_index.json, ex5_steps.json, tokens, scenes).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE_SCALE = 0.056
SCALE = 0.048
ORIGIN = [-4.25, 0.48]
K = BASE_SCALE / SCALE  # scale factor for physical text/dot sizes in mm

COL = {
    "a": "#16A34A",  # HP end A
    "b": "#DC2626",  # VP end B
    "1": "#0284C7",
    "2": "#D81B60",
    "3": "#D97706",
    "4": "#7C3AED",
    "5": "#0891B2",
    "6": "#65A30D",
    "O": "#475569",
    "m": "#475569",
    "p": "#9333EA",
}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05  # mm at BASE_SCALE=0.056

PROBLEM_TEXT = (
    "Draw a projection of a circle of 75 mm diameter having the end A of the "
    "diameter AB in the H.P. and the end B in the V.P. and the surface inclined "
    "at 30° to the H.P. and at 60° to the V.P."
)

STEP_TEXTS = {
    "B1": "Draw XY and vertical profile line X1Y1 intersecting at O.",
    "P1": "From O, draw the 45° mitre line into the lower-right quadrant.",
    "P2": "Draw edge view a''b'' = 75 mm at 30° to XY and 60° to X1Y1 (a'' on XY, b'' on X1Y1).",
    "P3": "On a''b'', draw auxiliary semicircle (R=37.5) and divide into 4 equal parts.",
    "P4": "Project a''..b'' left for FV; step off semicircle chord widths across center axis.",
    "P5": "Darken the smooth elliptical Front View (75 × 37.5 mm).",
    "P6": "Project a''..b'' down to 45° mitre line and across left into the TV zone.",
    "P7": "Drop vertical projectors from FV to meet depth lines; mark a, 1–6, b.",
    "B7": "Draw and darken the smooth elliptical Top View (75 × 64.95 mm).",
}

# 8 points around circle: t = -90° is A (in HP), t = +90° is B (in VP)
# Order around ellipse: a, 1, 2, 3, b, 4, 5, 6
CIRCLE_POINTS = [
    ("a", -90.0),
    ("1", -45.0),
    ("2", 0.0),
    ("3", 45.0),
    ("b", 90.0),
    ("4", 135.0),
    ("5", 180.0),
    ("6", 225.0),
]
NAMES_8 = [k for k, _ in CIRCLE_POINTS]


def R2(p):
    return [round(p[0], 2) + 0.0, round(p[1], 2) + 0.0]


def polar(c, r, deg):
    rad = math.radians(deg)
    return [c[0] + r * math.cos(rad), c[1] + r * math.sin(rad)]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def line(name, a, b, cls="two_h", tool="roller"):
    return {"op": "line", "name": name, "from": R2(a), "to": R2(b), "class": cls, "tool": tool}


def dot(name, at, color_key=None):
    ck = color_key if color_key else name[0]
    return {"op": "dot", "name": name, "label": name, "at": R2(at), "color": COL[ck]}


def polyline(name, pts, cls="two_h", closed=True):
    return {
        "op": "polyline",
        "name": name,
        "points": [R2(p) for p in pts],
        "closed": closed,
        "class": cls,
    }


def arc(name, c, r, start_deg, end_deg, measure=None, keep_open=False):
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
        "start_deg": round(start_deg, 2),
        "end_deg": round(end_deg, 2),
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


def sample_ellipse(c, rx, ry, n_pts=49):
    return [
        [
            c[0] + rx * math.cos(math.radians(-90.0 + 360.0 * i / (n_pts - 1))),
            c[1] + ry * math.sin(math.radians(-90.0 + 360.0 * i / (n_pts - 1))),
        ]
        for i in range(n_pts)
    ]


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
    if "°" in text:
        w += 1.0
    if "=" in text:
        w += 1.6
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

    c_mm = scene_box_mm(-6.98, -3.88, 6.98, 3.88)

    def in_bounds(bx):
        if bx[0] < c_mm[0] or bx[2] > c_mm[2] or bx[1] < c_mm[1] or bx[3] > c_mm[3]:
            return False
        for cb in card_boxes_mm:
            if box_box(bx, cb) < 2.1:
                return False
        return True

    def ok(bx, c, anchor, pad=2.12):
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

    def search(origin, w, h, anchor):
        cands = [polar(origin, r / 2, t) for r in range(6, 56) for t in range(0, 360, 5)]
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 15.0:
                continue
            if ok(bx, c, anchor):
                placed.append(bx)
                return R2(c), bx
        return None, None

    # Fixed texts (X, Y, X1, Y1)
    for o in acts:
        if o["op"] == "text":
            w, h = label_dims(o["text"])
            bx = box(o["at"], w, h)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05:
                raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
            placed.append(bx)
        elif o["op"] == "dim":
            # Horizontal dim label ABOVE dim line; vertical dim label LEFT of dim line (90°).
            dx = o["to"][0] - o["from"][0]
            dy = o["to"][1] - o["from"][1]
            if abs(dx) < 1e-6:
                o["label_at"] = R2([o["from"][0] - 4.3 * K, (o["from"][1] + o["to"][1]) / 2])
                bx = box(o["label_at"], 3.2 * K, 5.2 * K)
            elif abs(dy) < 1e-6:
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 4.0 * K])
                bx = box(o["label_at"], 5.2 * K, 3.3 * K)
            else:
                # Aligned dimension (e.g., 75 on edge view): offset along outward normal (up-right)
                L = math.hypot(dx, dy)
                nx, ny = -dy / L, dx / L
                if ny < 0:
                    nx, ny = -nx, -ny
                mx, my = (o["from"][0] + o["to"][0]) / 2, (o["from"][1] + o["to"][1]) / 2
                o["label_at"] = R2([mx + nx * 4.2 * K, my + ny * 4.2 * K])
                bx = box(o["label_at"], 6.0 * K, 4.0 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.0:
                raise SystemExit(f"dim {o['name']} label at {o['label_at']} is {gap:.3f} mm from a stroke")
            placed.append(bx)

    # Angle labels inside wedge
    for o in acts:
        if o["op"] == "angle":
            w, h = label_dims(o["text"])
            if o["name"] == "phi":
                c = [110.0, 9.4]
                bx = box(c, w, h)
                d_own_arc = min(seg_box(p, q, bx) for p, q in segments(o))
                assert 2.0 <= d_own_arc <= 9.0, f"phi own_arc_mm {d_own_arc:.2f} out of [2.0, 9.0]"
                o["label_at"] = R2(c)
                placed.append(bx)
                continue
            v, r0 = o["vertex"], o["radius"]
            arc_segs = segments(o)
            lo, hi = min(o["start_deg"], o["end_deg"]), max(o["start_deg"], o["end_deg"])
            mid_ang = (o["start_deg"] + o["end_deg"]) / 2
            grid = []
            for r_step in list(range(-200, -15, 5)) + list(range(25, 220, 5)):
                rr = r0 + r_step / 10.0
                if rr < 6.0:
                    continue
                for a_step in range(int(lo) + 2, int(hi) - 1, 2):
                    c = polar(v, rr, a_step)
                    grid.append((abs(rr - r0 + 8.0 if r_step < 0 else rr - r0 - 5.5) + abs(a_step - mid_ang) / 3.0, c))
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

    # Place crowded dots first (tight SV double-prime labels before open dots)
    crowd = lambda o: (0 if (abs(o["at"][1]) < 1e-6 or o["name"] in ("1''6''", "3''4''", "a'", "b'", "a''", "b''", "a", "b")) else 1,
                       -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 8))
    failed = []
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
        w, h = label_dims(o["label"])
        c, _ = search(o["at"], w, h, o["at"])
        if c is None:
            failed.append((o["label"], o["at"]))
            o["label_at"] = R2([o["at"][0] + 4.0, o["at"][1] + 4.0])
        else:
            o["label_at"] = c
    if failed:
        raise SystemExit(f"no clear label position for: {failed}")

    # Re-verify clearances
    all_lbls = []
    for o in acts:
        if o["op"] == "text":
            w, h = label_dims(o["text"])
            all_lbls.append((o["name"], box(o["at"], w, h), None, o["op"]))
        elif o["op"] == "dim":
            dx = o["to"][0] - o["from"][0]
            dy = o["to"][1] - o["from"][1]
            if abs(dx) < 1e-6:
                all_lbls.append((o["name"], box(o["label_at"], 3.2 * K, 5.2 * K), None, o["op"]))
            elif abs(dy) < 1e-6:
                all_lbls.append((o["name"], box(o["label_at"], 5.2 * K, 3.3 * K), None, o["op"]))
            else:
                all_lbls.append((o["name"], box(o["label_at"], 6.0 * K, 4.0 * K), None, o["op"]))
        elif o["op"] == "angle":
            w, h = label_dims(o["text"])
            all_lbls.append((o["name"], box(o["label_at"], w, h), None, o["op"]))
        elif o["op"] == "dot":
            w, h = label_dims(o["label"])
            all_lbls.append((o["name"], box(o["label_at"], w, h), o["at"], o["op"]))

    for i, (n, bx, anch, op) in enumerate(all_lbls):
        sg = min(seg_box(p, q, bx) for p, q in segs)
        min_stroke_gap = min(min_stroke_gap, sg)
        for j in range(i + 1, len(all_lbls)):
            lg = box_box(bx, all_lbls[j][1])
            min_label_gap = min(min_label_gap, lg)

    return all_lbls, round(min_stroke_gap, 3), round(min_label_gap, 3)


def build():
    D = 75.0
    R = D / 2.0  # 37.5 mm
    THETA = 30.0  # inclination to HP
    PHI = 60.0    # inclination to VP
    ct = math.cos(math.radians(THETA))  # 0.8660254
    st = math.sin(math.radians(THETA))  # 0.5000000

    # Layout coordinates (mm, XY at y=0, +y above XY)
    # FV & TV centered at x_c = 37.5 -> span [0, 75]
    # Profile plane line X1Y1 at x_pp = 92.0 (17 mm gap from FV/TV)
    # Side view edge: b'' on X1Y1 at (92.0, 37.5), a'' on XY at (92.0 + 64.95, 0) = (156.95, 0)
    x_c = 37.5
    x_pp = 92.0
    O = [x_pp, 0.0]

    # Exact 3D coordinates of the 8 circle points:
    # (X, Y_depth_front_of_VP, Z_height_above_HP)
    P3D = {}
    FV = {}
    TV = {}
    SV = {}
    for name, deg in CIRCLE_POINTS:
        t = math.radians(deg)
        X = x_c + R * math.cos(t)
        Y = R * ct * (1.0 - math.sin(t))  # 0 at B, 64.9519 at A
        Z = R * st * (1.0 + math.sin(t))  # 0 at A, 37.5 at B
        P3D[name] = (X, Y, Z)
        FV[name] = [X, Z]
        TV[name] = [X, -Y]
        SV[name] = [x_pp + Y, Z]

    # Auxiliary semicircle BELOW a''b'' (normal pointing down-left: angle -120°)
    m_sv = [(SV["a"][0] + SV["b"][0]) / 2.0, (SV["a"][1] + SV["b"][1]) / 2.0]
    # Semicircle arc goes from -30° (a'') through -120° to -210° (b'') around m_sv
    semi_pts = [polar(m_sv, R, -30.0 - 180.0 * i / 36) for i in range(37)]
    # 4 equal divisions on semicircle -> intermediate angles -75°, -120°, -165°
    p1 = polar(m_sv, R, -75.0)   # corresponds to 1'', 6'' (t = -45°)
    p2 = polar(m_sv, R, -120.0)  # corresponds to 2'', 5'' (t = 0°)
    p3 = polar(m_sv, R, -165.0)  # corresponds to 3'', 4'' (t = +45°)

    # Chord half-widths from semicircle
    hw_1 = dist(SV["1"], p1)  # 26.52 mm
    hw_2 = dist(m_sv, p2)     # 37.50 mm

    # Mitre line points (y_depth -> (x_pp + y_depth, -y_depth))
    mitre_end = [x_pp + P3D["a"][1], -P3D["a"][1]]
    def mitre_pt(name):
        Y = P3D[name][1]
        return [x_pp + Y, -Y]

    # Smooth 49-point ellipses for FV and TV
    fv_center = [x_c, R * st]
    tv_center = [x_c, -R * ct]
    fv_ellipse_pts = sample_ellipse(fv_center, R, R * st, 49)
    tv_ellipse_pts = sample_ellipse(tv_center, R, R * ct, 49)

    xyl = [-12.0, 0.0]
    xyr = [SV["a"][0] + 38.0, 0.0]
    x1y1_top = [x_pp, 52.0]
    x1y1_bot = [x_pp, -74.0]

    steps = []

    # B1: XY and X1Y1 reference lines
    steps.append((
        "B1",
        [
            line("XY", xyl, xyr, "xy"),
            {"op": "text", "name": "X", "text": "X", "at": R2([xyl[0] - 4.0, 0.0])},
            {"op": "text", "name": "Y", "text": "Y", "at": R2([xyr[0] + 4.0, 0.0])},
            line("X1Y1", x1y1_bot, x1y1_top, "xy"),
            {"op": "text", "name": "X1", "text": "X1", "at": R2([x_pp, x1y1_top[1] + 4.5])},
            {"op": "text", "name": "Y1", "text": "Y1", "at": R2([x_pp, x1y1_bot[1] - 4.5])},
            dot("O", O, "O"),
        ],
    ))

    # P1: 45° mitre line
    steps.append((
        "P1",
        [
            protractor("p_mitre", O, 0, -45),
            line("mitre_line", O, mitre_end, "two_h"),
            angle("ang_mitre", O, -45, 0, 14.0, "45°"),
        ],
    ))

    # P2: Edge view a''b'' = 75 mm at 30° to HP (XY) and 60° to VP (X1Y1)
    # Light 2H trace extension past a'' allows clean leaderless θ=30° label below XY (zero projector clutter)
    steps.append((
        "P2",
        [
            protractor("p_theta", SV["a"], 180, 150),
            line("sv_edge_2h", SV["a"], SV["b"], "two_h"),
            line("sv_edge_ext", SV["a"], polar(SV["a"], 38.0, -30.0), "two_h"),
            darken("sv_edge_hb", [SV["a"], SV["b"]], False),
            dot("a''", SV["a"]),
            dot("b''", SV["b"]),
            angle("phi", SV["b"], -90, -30, 24.0, "φ=60°"),
            angle("theta", SV["a"], -30, 0, 22.0, "θ=30°"),
        ],
    ))

    # P3: Auxiliary semicircle on a''b'' divided into 4 equal parts
    steps.append((
        "P3",
        [
            polyline("sv_semi", semi_pts, cls="two_h", closed=False),
            line("sv_rad_p1", m_sv, p1),
            line("sv_rad_p2", m_sv, p2),
            line("sv_rad_p3", m_sv, p3),
            line("sv_perp_1", p1, SV["1"]),
            line("sv_perp_2", p2, SV["2"]),
            line("sv_perp_3", p3, SV["3"]),
            dot("p1", p1, "p"),
            dot("p2", p2, "p"),
            dot("p3", p3, "p"),
            dot("1''6''", SV["1"], "1"),
            dot("2''5''", SV["2"], "2"),
            dot("3''4''", SV["3"], "3"),
        ],
    ))

    # P4: Project horizontally left from SV into FV; compass-transfer chord half-widths across center axis
    steps.append((
        "P4",
        [
            line("fv_axis", [x_c, -4.0], [x_c, FV["b"][1] + 5.0]),
            line("h_sv_fv_16", SV["1"], [FV["6"][0] - 4.0, FV["1"][1]]),
            line("h_sv_fv_25", SV["2"], [FV["5"][0] - 4.0, FV["2"][1]]),
            line("h_sv_fv_34", SV["3"], [FV["4"][0] - 4.0, FV["3"][1]]),
            line("h_sv_fv_b", SV["b"], [x_c - 6.0, FV["b"][1]]),
            dot("a'", FV["a"]),
            dot("b'", FV["b"]),
            arc("fv_arc_2", [x_c, FV["2"][1]], hw_2, -8, 8, measure=(m_sv, p2), keep_open=True),
            arc("fv_arc_5", [x_c, FV["5"][1]], hw_2, 172, 188, measure=(m_sv, p2), keep_open=False),
            arc("fv_arc_1", [x_c, FV["1"][1]], hw_1, -10, 10, measure=(SV["1"], p1), keep_open=True),
            arc("fv_arc_6", [x_c, FV["6"][1]], hw_1, 170, 190, measure=(SV["1"], p1), keep_open=True),
            arc("fv_arc_3", [x_c, FV["3"][1]], hw_1, -10, 10, measure=(SV["1"], p1), keep_open=True),
            arc("fv_arc_4", [x_c, FV["4"][1]], hw_1, 170, 190, measure=(SV["1"], p1), keep_open=False),
            dot("1'", FV["1"]),
            dot("2'", FV["2"]),
            dot("3'", FV["3"]),
            dot("4'", FV["4"]),
            dot("5'", FV["5"]),
            dot("6'", FV["6"]),
        ],
    ))

    # P5: Darken smooth elliptical Front View
    steps.append((
        "P5",
        [
            polyline("fv_ellipse_2h", fv_ellipse_pts, cls="two_h", closed=True),
            polyline("fv_ellipse_hb", fv_ellipse_pts, cls="hb", closed=True),
        ],
    ))

    # P6: Drop vertical projectors from SV to 45° mitre line, carry horizontals left to TV
    steps.append((
        "P6",
        [
            line("p_sv_m_16", SV["1"], mitre_pt("1")),
            line("p_sv_m_25", SV["2"], mitre_pt("2")),
            line("p_sv_m_34", SV["3"], mitre_pt("3")),
            line("p_sv_m_a", SV["a"], mitre_pt("a")),
            line("h_m_tv_34", mitre_pt("3"), [TV["4"][0] - 4.0, TV["3"][1]]),
            line("h_m_tv_25", mitre_pt("2"), [TV["5"][0] - 4.0, TV["2"][1]]),
            line("h_m_tv_16", mitre_pt("1"), [TV["6"][0] - 4.0, TV["1"][1]]),
            line("h_m_tv_a", mitre_pt("a"), [x_c - 6.0, TV["a"][1]]),
        ],
    ))

    # P7: Drop vertical projectors from FV to meet depth lines; mark TV points a, 1-6, b
    steps.append((
        "P7",
        [
            line("p_fv_tv_ab", FV["b"], [x_c, TV["a"][1] - 4.0]),
            line("p_fv_tv_13", FV["3"], [FV["1"][0], TV["1"][1] - 4.0]),
            line("p_fv_tv_2", FV["2"], [FV["2"][0], TV["2"][1] - 4.0]),
            line("p_fv_tv_46", FV["4"], [FV["6"][0], TV["6"][1] - 4.0]),
            line("p_fv_tv_5", FV["5"], [FV["5"][0], TV["5"][1] - 4.0]),
            dot("a", TV["a"]),
            dot("1", TV["1"]),
            dot("2", TV["2"]),
            dot("3", TV["3"]),
            dot("b", TV["b"]),
            dot("4", TV["4"]),
            dot("5", TV["5"]),
            dot("6", TV["6"]),
        ],
    ))

    # B7: Darken smooth elliptical Top View + Ø75 major axis dimension below TV
    dim_y = -78.0
    steps.append((
        "B7",
        [
            polyline("tv_ellipse_2h", tv_ellipse_pts, cls="two_h", closed=True),
            polyline("tv_ellipse_hb", tv_ellipse_pts, cls="hb", closed=True),
            line("ext_5", TV["5"], [TV["5"][0], dim_y - 2.5]),
            line("ext_2", TV["2"], [TV["2"][0], dim_y - 2.5]),
            {"op": "dim", "name": "dim_dia", "from": R2([TV["5"][0], dim_y]), "to": R2([TV["2"][0], dim_y]), "text": "Ø75", "align": "aligned"},
        ],
    ))

    # Card exclusion zones in scene coords
    card_boxes_mm = [
        scene_box_mm(-6.85, 2.05, -3.45, 3.75),  # GIVEN
        scene_box_mm(3.66, 1.55, 6.86, 3.75),    # STEP
        scene_box_mm(3.66, -3.75, 6.86, -2.00),  # RESULT
    ]

    all_lbls, min_sg, min_lg = place_labels(steps, card_boxes_mm)

    # Check overall drawing extent
    acts = [o for _, al in steps for o in al]
    all_pts = []
    for o in acts:
        for sg in segments(o):
            all_pts.extend(sg)
        if o["op"] in ("dot", "text"):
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
    Pc = tuple(sum(P3D[k][i] for k in NAMES_8) / 8.0 for i in range(3))
    radii_3d = [math.dist(P3D[k], Pc) for k in NAMES_8]
    u = [P3D["2"][i] - P3D["5"][i] for i in range(3)]
    v = [P3D["b"][i] - P3D["a"][i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    nrm = math.hypot(*n)
    coplanar_err = max(abs(sum((P3D[k][i] - Pc[i]) * n[i] for i in range(3)) / nrm) for k in NAMES_8)
    theta_3d = math.degrees(math.acos(abs(n[2]) / nrm))
    phi_3d = math.degrees(math.acos(abs(n[1]) / nrm))
    ab_len = math.dist(P3D["a"], P3D["b"])
    fv_major = dist(FV["2"], FV["5"])
    fv_minor = dist(FV["a"], FV["b"])
    tv_major = dist(TV["2"], TV["5"])
    tv_minor = dist(TV["a"], TV["b"])
    max_meas_err = max(
        (abs(dist(o["measure"]["from"], o["measure"]["to"]) - o["radius"]) for o in acts if o.get("measure")),
        default=0.0,
    )

    checks = {
        "circle_dia_75_3d": all(abs(r - R) < 1e-6 for r in radii_3d),
        "coplanar_3d": coplanar_err < 1e-6,
        "plane_to_HP_30": abs(theta_3d - THETA) < 1e-6,
        "plane_to_VP_60": abs(phi_3d - PHI) < 1e-6,
        "end_A_in_HP": abs(P3D["a"][2]) < 1e-9,
        "end_B_in_VP": abs(P3D["b"][1]) < 1e-9,
        "diameter_AB_75": abs(ab_len - D) < 1e-6,
        "fv_major_75": abs(fv_major - D) < 1e-6,
        "fv_minor_37_5": abs(fv_minor - 37.5) < 1e-6,
        "tv_major_75": abs(tv_major - D) < 1e-6,
        "tv_minor_64_95": abs(tv_minor - D * ct) < 1e-6,
        "all_in_first_quadrant": all(p[1] >= -1e-9 and p[2] >= -1e-9 for p in P3D.values()),
        "compass_measure_tol": max_meas_err <= 0.05,
        "inside_canvas": sx0 >= -7.05 and sx1 <= 7.05 and sy0 >= -3.95 and sy1 <= 3.95,
        "label_clearance_ok": min_sg >= 1.95 and min_lg >= 2.1,
    }
    checks["pass"] = all(checks.values())

    coords = {o["name"]: o["at"] for _, al in steps for o in al if o["op"] == "dot"}

    verified = {
        "schema_version": "1.0",
        "id": "ex5_e05",
        "exercise": "Ex.5",
        "question": "E5",
        "tag": "e05",
        "kind": "planes",
        "route": "PLANE_EXTRA_CIRCLE_AB",
        "title": "Projections of planes, Extra 5",
        "title_suffix": "Projection of Planes",
        "status": "AWAITING_FACULTY_CONFIRM",
        "projection": "first_angle",
        "units": "mm",
        "problem_text": PROBLEM_TEXT,
        "given": {"diameter": 75, "theta": 30, "phi": 60, "A_in": "HP", "B_in": "VP"},
        "given_lines": [
            "Circle Ø75 mm",
            "End A of AB in HP",
            "End B of AB in VP",
            "Surface: 30° to HP, 60° to VP",
        ],
        "derived": {
            "theta": 30.0,
            "phi": 60.0,
            "theta_plus_phi": 90.0,
            "fv_major": 75.0,
            "fv_minor": 37.5,
            "tv_major": 75.0,
            "tv_minor": round(D * ct, 2),
        },
        "coordinates_mm_xy_relative": coords,
        "result_lines": [
            "SV: a''b'' edge = 75 mm",
            "FV: ellipse 75 × 37.5 mm",
            "TV: ellipse 75 × 64.95 mm",
            "A in HP, B in VP (θ+φ=90°)",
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
            "status": "UNCHECKED",
            "note": (
                "Classic N.D. Bhatt θ + φ = 90° (30° + 60° = 90°) circle problem. "
                "Plane is perpendicular to the Profile Plane, so Left-Hand Side View shows "
                "true straight edge a''b'' = 75 mm at 30° to HP and 60° to VP with a'' on XY "
                "and b'' on X1Y1. Assumed: center x_c = 37.5 mm, X1Y1 at x = 92 mm."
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
                dx = o["to"][0] - o["from"][0]
                dy = o["to"][1] - o["from"][1]
                rot = math.degrees(math.atan2(dy, dx))
                if rot > 90:
                    rot -= 180
                elif rot < -90:
                    rot += 180
                ax.text(*o["label_at"], o["text"], rotation=rot, ha="center", va="center", fontsize=11)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=5.5, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=10.5)
            if k == "text":
                ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=12)

    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"{v['title']} — Ø75, A in HP, B in VP, θ=30°, φ=60° (θ+φ=90°)")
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
    txt = f"""# Ex.5 Extra 5 — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view and top view of the circle.
Because `θ + φ = 30° + 60° = 90°`, the plane is perpendicular to the Profile Plane (PP).
In the Left-Hand Side View (on PP), the circle appears as a true straight edge `a''b'' = 75 mm` inclined at `30°` to HP (`XY`) and `60°` to VP (`X1Y1`), with `a''` on `XY` and `b''` on `X1Y1`.
Assumed: FV/TV center x = 37.5 mm; profile line `X1Y1` at x = 92.0 mm.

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
- Auxiliary semicircle (R = 37.5 mm) below `a''b''` divided into 4 equal parts gives 8 circle points (`a, 1, 2, 3, b, 4, 5, 6`).
- Smooth ellipses rendered via `op: "polyline"` (49 dense points, `closed: true`, `two_h` construction + `hb` darkened).
- Compass transfers include `measure: {{from, to}}` with |dist - r| <= 0.05 mm.
- Horizontal/aligned dim labels placed cleanly clear of strokes; given angles labelled `θ=30°` and `φ=60°`.
"""
    path.write_bytes(txt.encode("utf-8"))


def main():
    v, diag = build()
    out_dir = ROOT / "problems" / "ex5" / "e05"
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
    print("EX5_STEPS_ENTRY:", json.dumps({"e05": STEP_TEXTS}, indent=2, ensure_ascii=False))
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
