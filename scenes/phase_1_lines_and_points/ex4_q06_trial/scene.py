"""Manim CE (Cairo) scene for 102ES Ex.4 Q6 pilot (double-inclined line)."""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
from manim import (
    Arc,
    Create,
    DL,
    DOWN,
    Dot,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    RIGHT,
    RoundedRectangle,
    Scene,
    Text,
    Triangle,
    UP,
    UR,
    VGroup,
    Write,
    config,
)

# Enforce Cairo renderer and clean white drafting sheet
config.renderer = "cairo"
config.background_color = "#FFFFFF"

SCENE_DIR = Path(__file__).resolve().parent
VERIFIED_PATH = SCENE_DIR / "verified.json"

SCALE = 0.05  # Manim units per mm (126.57 mm height = 6.33 u <= 80% of 8.0 u frame)
X0 = -0.80  # x=0 mm (end-A projector)
XY_Y = 0.20  # Fixed XY reference line y-coordinate
FONT_SANS = "Arial"

# BIS SP-46 / edg-adtw-core v1.0 frozen palette & stroke weights
COLOR_HB = "#0F172A"
COLOR_2H = "#64748B"
COLOR_XY = "#1E293B"
COLOR_LOCUS = "#B91C1C"
COLOR_ACCENT = "#0284C7"
COLOR_ANGLE = "#7C3AED"
COLOR_TEXT = "#111827"
COLOR_BOX_BG = "#F8FAFC"

STROKE_HB = 4.0
STROKE_2H = 1.5
STROKE_XY = 2.0

STOP_ORDER = ["B1", "B2", "B3T", "B3P", "B4", "B5", "B6", "B7"]
STOP_ALIASES = {
    "B3-theta": "B3T",
    "B3-θ": "B3T",
    "B3-phi": "B3P",
    "B3-φ": "B3P",
}


def mm_pt(x_mm: float, y_mm: float) -> np.ndarray:
    """Convert XY-relative millimetre coordinates into Manim 3D scene coords."""
    return np.array([X0 + x_mm * SCALE, XY_Y + y_mm * SCALE, 0.0])


def make_text(content: str, font_size: int = 16, color: str = COLOR_TEXT, **kwargs) -> Text:
    """Create upright single-stroke sans-serif Text (no italics, no LaTeX)."""
    return Text(content, font=FONT_SANS, font_size=font_size, color=color, **kwargs)


def make_dash_dot_line(
    start: np.ndarray,
    end: np.ndarray,
    stroke_width: float = STROKE_2H,
    color: str = COLOR_LOCUS,
    dash_len: float = 0.24,
    dot_len: float = 0.03,
    gap_len: float = 0.07,
) -> VGroup:
    """Build a BIS SP-46 thin dash-dot line segment group."""
    vec = end - start
    total = float(np.linalg.norm(vec))
    if total < 1e-6:
        return VGroup()
    unit = vec / total
    group = VGroup()
    pos = 0.0
    draw_dash = True
    while pos < total - 1e-6:
        seg_len = dash_len if draw_dash else dot_len
        seg_end = min(pos + seg_len, total)
        p0 = start + unit * pos
        p1 = start + unit * seg_end
        group.add(Line(p0, p1, stroke_width=stroke_width, color=color))
        pos = seg_end + gap_len
        draw_dash = not draw_dash
    return group


def make_aligned_dim(
    p1_mm: tuple[float, float],
    p2_mm: tuple[float, float],
    offset_mm: float,
    label_text: str,
    t_label: float = 0.5,
    font_size: int = 15,
) -> tuple[VGroup, Text]:
    """Create a 2H aligned dimension (extension lines, arrows, upright Text)."""
    a = mm_pt(*p1_mm)
    b = mm_pt(*p2_mm)
    d = b - a
    length = float(np.linalg.norm(d))
    unit = d / length
    normal = np.array([unit[1], -unit[0], 0.0])
    off_vec = normal * (offset_mm * SCALE)

    sign = 1.0 if offset_mm >= 0 else -1.0
    da = a + off_vec
    db = b + off_vec
    ext_gap = normal * (sign * 2.0 * SCALE)
    ext_over = normal * (sign * 2.5 * SCALE)

    ext1 = Line(a + ext_gap, da + ext_over, stroke_width=STROKE_2H, color=COLOR_2H)
    ext2 = Line(b + ext_gap, db + ext_over, stroke_width=STROKE_2H, color=COLOR_2H)
    dim_line = Line(da, db, stroke_width=STROKE_2H, color=COLOR_2H)

    tip_len = 0.10
    tip1 = Triangle(fill_color=COLOR_2H, fill_opacity=1.0, stroke_width=0).scale(0.045)
    tip1.rotate(math.atan2(-unit[1], -unit[0]) - math.pi / 2).move_to(da + unit * (tip_len * 0.45))
    tip2 = Triangle(fill_color=COLOR_2H, fill_opacity=1.0, stroke_width=0).scale(0.045)
    tip2.rotate(math.atan2(unit[1], unit[0]) - math.pi / 2).move_to(db - unit * (tip_len * 0.45))

    angle = math.atan2(unit[1], unit[0])
    if angle > math.pi / 2:
        angle -= math.pi
    elif angle <= -math.pi / 2:
        angle += math.pi

    lbl = make_text(label_text, font_size=font_size, color=COLOR_TEXT)
    lbl.rotate(angle)
    lbl_pos = da + (db - da) * t_label + normal * (sign * 6.4 * SCALE)
    lbl.move_to(lbl_pos)

    geom = VGroup(ext1, ext2, dim_line, tip1, tip2)
    return geom, lbl


def bbox_clearance_units(mob_a, mob_b) -> float:
    """Compute Euclidean separation between 2D axis-aligned bounding boxes."""
    ax0, ay0 = mob_a.get_corner(DL)[:2]
    ax1, ay1 = mob_a.get_corner(UR)[:2]
    bx0, by0 = mob_b.get_corner(DL)[:2]
    bx1, by1 = mob_b.get_corner(UR)[:2]
    dx = max(0.0, ax0 - bx1, bx0 - ax1)
    dy = max(0.0, ay0 - by1, by0 - ay1)
    return math.hypot(dx, dy)


def _point_to_aabb_dist(px: float, py: float, ax0: float, ay0: float, ax1: float, ay1: float) -> float:
    dx = max(0.0, ax0 - px, px - ax1)
    dy = max(0.0, ay0 - py, py - ay1)
    return math.hypot(dx, dy)


def _point_to_seg_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    vx, vy = x2 - x1, y2 - y1
    denom = vx * vx + vy * vy
    if denom < 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * vx + (py - y1) * vy) / denom))
    cx, cy = x1 + t * vx, y1 + t * vy
    return math.hypot(px - cx, py - cy)


def _segments_intersect(ax: float, ay: float, bx: float, by: float, cx: float, cy: float, dx: float, dy: float) -> bool:
    def ccw(p1x: float, p1y: float, p2x: float, p2y: float, p3x: float, p3y: float) -> float:
        return (p2x - p1x) * (p3y - p1y) - (p2y - p1y) * (p3x - p1x)

    d1 = ccw(cx, cy, dx, dy, ax, ay)
    d2 = ccw(cx, cy, dx, dy, bx, by)
    d3 = ccw(ax, ay, bx, by, cx, cy)
    d4 = ccw(ax, ay, bx, by, dx, dy)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True
    return False


def aabb_to_segment_dist(
    ax0: float, ay0: float, ax1: float, ay1: float, x1: float, y1: float, x2: float, y2: float
) -> float:
    """Exact minimum 2D distance between an axis-aligned box and a line segment."""
    if max(x1, x2) < ax0 - 1e-9 or min(x1, x2) > ax1 + 1e-9 or max(y1, y2) < ay0 - 1e-9 or min(y1, y2) > ay1 + 1e-9:
        pass
    if (ax0 <= x1 <= ax1 and ay0 <= y1 <= ay1) or (ax0 <= x2 <= ax1 and ay0 <= y2 <= ay1):
        return 0.0
    edges = (
        (ax0, ay0, ax1, ay0),
        (ax1, ay0, ax1, ay1),
        (ax1, ay1, ax0, ay1),
        (ax0, ay1, ax0, ay0),
    )
    for ex1, ey1, ex2, ey2 in edges:
        if _segments_intersect(x1, y1, x2, y2, ex1, ey1, ex2, ey2):
            return 0.0

    best = min(
        _point_to_aabb_dist(x1, y1, ax0, ay0, ax1, ay1),
        _point_to_aabb_dist(x2, y2, ax0, ay0, ax1, ay1),
    )
    for cx, cy in ((ax0, ay0), (ax1, ay0), (ax1, ay1), (ax0, ay1)):
        best = min(best, _point_to_seg_dist(cx, cy, x1, y1, x2, y2))
    return best


def extract_segments_from_mobject(mob) -> list[tuple[float, float, float, float]]:
    """Extract 2D line segments from a Line, Arc, Triangle, or VGroup."""
    segs: list[tuple[float, float, float, float]] = []
    if isinstance(mob, Line):
        p0 = mob.get_start()[:2]
        p1 = mob.get_end()[:2]
        segs.append((float(p0[0]), float(p0[1]), float(p1[0]), float(p1[1])))
    elif isinstance(mob, Arc):
        n = 64
        pts = [mob.point_from_proportion(k / n)[:2] for k in range(n + 1)]
        for k in range(n):
            segs.append((float(pts[k][0]), float(pts[k][1]), float(pts[k + 1][0]), float(pts[k + 1][1])))
    elif isinstance(mob, Triangle):
        verts = mob.get_vertices()
        for k in range(len(verts)):
            p0 = verts[k][:2]
            p1 = verts[(k + 1) % len(verts)][:2]
            segs.append((float(p0[0]), float(p0[1]), float(p1[0]), float(p1[1])))
    elif isinstance(mob, VGroup):
        for sub in mob.submobjects:
            segs.extend(extract_segments_from_mobject(sub))
    return segs


def aabb_to_segments_mm(mob: Text, segments: list[tuple[float, float, float, float]]) -> float:
    """Minimum distance in mm from a label's bounding box to a list of stroke segments."""
    if not segments:
        return float("inf")
    ax0, ay0 = mob.get_corner(DL)[:2]
    ax1, ay1 = mob.get_corner(UR)[:2]
    best = float("inf")
    for x1, y1, x2, y2 in segments:
        d = aabb_to_segment_dist(float(ax0), float(ay0), float(ax1), float(ay1), x1, y1, x2, y2)
        if d < best:
            best = d
            if best == 0.0:
                break
    return best / SCALE


def pt_to_mm(pt_scene: np.ndarray) -> tuple[float, float]:
    """Convert Manim scene coordinates back to XY-relative millimetres."""
    return (float((pt_scene[0] - X0) / SCALE), float((pt_scene[1] - XY_Y) / SCALE))


def check_angle_semantic(
    label_name: str,
    anchor_mm: tuple[float, float],
    angle_specs: dict[str, dict[str, object]],
) -> list[dict[str, object]]:
    """Return semantic violations if anchor_mm lies inside another angle arc's sector AND radius."""
    ax, ay = anchor_mm
    violations: list[dict[str, object]] = []
    for other_name, spec in angle_specs.items():
        if other_name == label_name:
            continue
        vx, vy = spec["vertex_mm"]  # type: ignore[misc]
        r_mm = float(spec["r_mm"])  # type: ignore[arg-type]
        start_deg = float(spec["start_deg"])  # type: ignore[arg-type]
        sweep_deg = float(spec["sweep_deg"])  # type: ignore[arg-type]
        dx = ax - vx
        dy = ay - vy
        dist = math.hypot(dx, dy)
        ang = math.degrees(math.atan2(dy, dx))
        lo = min(start_deg, start_deg + sweep_deg)
        hi = max(start_deg, start_deg + sweep_deg)
        if dist <= r_mm + 1e-6 and (lo - 1e-6) <= ang <= (hi + 1e-6):
            violations.append(
                {
                    "label": label_name,
                    "inside_arc": other_name,
                    "dist_mm": round(dist, 3),
                    "arc_r_mm": r_mm,
                    "angle_deg": round(ang, 2),
                    "sector_deg": [round(lo, 2), round(hi, 2)],
                }
            )
    return violations


def place_angle_label(
    angle_name: str,
    label_text: str,
    color: str,
    vertex_mm: tuple[float, float],
    r_mm: float,
    start_deg: float,
    sweep_deg: float,
    all_stroke_segs: list[tuple[float, float, float, float]],
    own_arc: Arc,
    existing_labels: list[tuple[str, Text]],
    angle_specs: dict[str, dict[str, object]],
    font_size: int = 14,
) -> tuple[Text, Line | None]:
    """Place angle label by trying (a) r+6 mm, (b) r+10 mm, (c) opposite side of baseline, (d) leader."""
    vx, vy = vertex_mm
    mid_deg = start_deg + 0.5 * sweep_deg
    mid_rad = math.radians(mid_deg)
    opp_rad = math.radians(-mid_deg)

    own_arc_segs = set(extract_segments_from_mobject(own_arc))
    other_segs = [s for s in all_stroke_segs if s not in own_arc_segs]

    def is_clear(
        cand: Text,
        anchor_mm: tuple[float, float],
        check_segs: list[tuple[float, float, float, float]],
    ) -> bool:
        if check_angle_semantic(angle_name, anchor_mm, angle_specs):
            return False
        if aabb_to_segments_mm(cand, check_segs) < 2.0:
            return False
        for _, other_lbl in existing_labels:
            if bbox_clearance_units(cand, other_lbl) / SCALE < 2.0:
                return False
        return True

    # (a) outside its arc on the bisector at r + 6 mm
    # (b) outside its arc on the bisector at r + 10 mm
    # (c) opposite side of the baseline through the vertex
    candidates_mm = [
        (vx + (r_mm + 6.0) * math.cos(mid_rad), vy + (r_mm + 6.0) * math.sin(mid_rad)),
        (vx + (r_mm + 10.0) * math.cos(mid_rad), vy + (r_mm + 10.0) * math.sin(mid_rad)),
        (vx + max(11.0, r_mm * 0.55) * math.cos(opp_rad), vy + max(11.0, r_mm * 0.55) * math.sin(opp_rad)),
        (vx + (r_mm * 0.65) * math.cos(opp_rad), vy + (r_mm * 0.65) * math.sin(opp_rad)),
    ]

    for cx_mm, cy_mm in candidates_mm:
        cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
        if is_clear(cand, (cx_mm, cy_mm), other_segs) and aabb_to_segments_mm(cand, all_stroke_segs) >= 2.0:
            return cand, None

    # (d) Clear pocket with a thin 2H leader line (1.5) to its own arc
    sign_y = 1.0 if sweep_deg >= 0 else -1.0
    if r_mm < 30.0:
        pocket_candidates_mm = [
            (vx + 31.5, vy + sign_y * 24.5),
            (vx + 13.5, vy + sign_y * 28.0),
            (vx + 48.2, vy + sign_y * 10.5),
            (vx + 48.2, vy + sign_y * 15.0),
        ]
    else:
        pocket_candidates_mm = [
            (vx + 48.2, vy + sign_y * 10.5),
            (vx + 48.2, vy + sign_y * 15.0),
            (vx + 22.0, vy - sign_y * 9.5),
            (vx + 16.0, vy + sign_y * 32.0),
            (vx + 28.0, vy + sign_y * 5.0),
        ]
    arc_anchor = mm_pt(vx + r_mm * math.cos(mid_rad), vy + r_mm * math.sin(mid_rad))
    for cx_mm, cy_mm in pocket_candidates_mm:
        cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
        if is_clear(cand, (cx_mm, cy_mm), all_stroke_segs):
            best_pt = arc_anchor
            best_d = float("inf")
            for k in range(25):
                pt = own_arc.point_from_proportion(k / 24.0)
                d = float(np.linalg.norm(pt - cand.get_center()))
                if d < best_d:
                    best_d = d
                    best_pt = pt
            direction = cand.get_center() - best_pt
            norm = float(np.linalg.norm(direction))
            if norm > 1e-6:
                unit_dir = direction / norm
                end_pt = cand.get_center() - unit_dir * (max(cand.width, cand.height) * 0.55)
                leader = Line(best_pt, end_pt, stroke_width=STROKE_2H, color=color)
            else:
                leader = None
            return cand, leader

    cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(vx + 48.2, vy + sign_y * 12.0))
    return cand, Line(arc_anchor, cand.get_left(), stroke_width=STROKE_2H, color=color)


class Ex4Q06Scene(Scene):
    """Stepwise First-Angle orthographic construction for 102ES Ex.4 Q6."""

    def construct(self) -> None:
        verified = json.loads(VERIFIED_PATH.read_text(encoding="utf-8"))
        raw_stop = os.environ.get("STOP_AT", "B7").strip()
        stop_at = STOP_ALIASES.get(raw_stop, raw_stop)
        if stop_at not in STOP_ORDER:
            raise ValueError(f"Invalid STOP_AT={raw_stop!r}; expected one of {STOP_ORDER}")
        stop_idx = STOP_ORDER.index(stop_at)

        coords = verified["coords_mm_xy_relative"]
        pt_ap = mm_pt(*coords["a'"])
        pt_bp = mm_pt(*coords["b'"])
        pt_a = mm_pt(*coords["a"])
        pt_b = mm_pt(*coords["b"])
        pt_b1p = mm_pt(*coords["b1'"])
        pt_b1 = mm_pt(*coords["b1"])
        pt_b2 = mm_pt(*coords["b2"])
        pt_b2p = mm_pt(*coords["b2'"])

        # Precompute complete B7 structural strokes so angle labels stay clear across all frames
        xy_left = mm_pt(-25.0, 0.0)
        xy_right = mm_pt(96.0, 0.0)
        xy_line = Line(xy_left, xy_right, stroke_width=STROKE_XY, color=COLOR_XY)
        proj_a = Line(mm_pt(0.0, 72.0), mm_pt(0.0, -76.0), stroke_width=STROKE_2H, color=COLOR_2H)
        ref_ap = Line(pt_ap, mm_pt(85.0, 20.0), stroke_width=STROKE_2H, color=COLOR_2H)
        tl_fv = Line(pt_ap, pt_b1p, stroke_width=STROKE_2H, color=COLOR_2H)
        ref_a = Line(pt_a, mm_pt(85.0, -10.0), stroke_width=STROKE_2H, color=COLOR_2H)
        tl_tv = Line(pt_a, pt_b2, stroke_width=STROKE_2H, color=COLOR_2H)
        locus_bp_line = make_dash_dot_line(mm_pt(-5.0, 60.0), mm_pt(84.0, 60.0))
        locus_b_line = make_dash_dot_line(mm_pt(-5.0, -66.57), mm_pt(84.0, -66.57))
        proj_b1 = Line(pt_b1p, pt_b1, stroke_width=STROKE_2H, color=COLOR_2H)
        proj_b2 = Line(pt_b2, pt_b2p, stroke_width=STROKE_2H, color=COLOR_2H)
        compass_arc_fv = Arc(
            radius=verified["FV"] * SCALE,
            start_angle=0.0,
            angle=math.radians(verified["alpha"]),
            arc_center=pt_ap,
            stroke_width=STROKE_2H,
            color=COLOR_2H,
        )
        compass_arc_tv = Arc(
            radius=verified["TV"] * SCALE,
            start_angle=0.0,
            angle=-math.radians(verified["beta"]),
            arc_center=pt_a,
            stroke_width=STROKE_2H,
            color=COLOR_2H,
        )
        fv_faint = Line(pt_ap, pt_bp, stroke_width=STROKE_2H, color=COLOR_2H)
        tv_faint = Line(pt_a, pt_b, stroke_width=STROKE_2H, color=COLOR_2H)
        proj_b_end = Line(pt_bp, pt_b, stroke_width=STROKE_2H, color=COLOR_2H)

        # FIX 2 nested arcs: alpha/beta inner (r=20 mm), theta/phi outer (r=34 mm)
        arc_theta = Arc(
            radius=34.0 * SCALE,
            start_angle=0.0,
            angle=math.radians(30.0),
            arc_center=pt_ap,
            stroke_width=STROKE_2H,
            color=COLOR_ANGLE,
        )
        arc_phi = Arc(
            radius=34.0 * SCALE,
            start_angle=0.0,
            angle=-math.radians(45.0),
            arc_center=pt_a,
            stroke_width=STROKE_2H,
            color=COLOR_ANGLE,
        )
        arc_alpha = Arc(
            radius=20.0 * SCALE,
            start_angle=0.0,
            angle=math.radians(verified["alpha"]),
            arc_center=pt_ap,
            stroke_width=STROKE_2H,
            color=COLOR_ACCENT,
        )
        arc_beta = Arc(
            radius=20.0 * SCALE,
            start_angle=0.0,
            angle=-math.radians(verified["beta"]),
            arc_center=pt_a,
            stroke_width=STROKE_2H,
            color=COLOR_ACCENT,
        )

        angle_specs = {
            "θ": {"vertex_mm": tuple(coords["a'"]), "r_mm": 34.0, "start_deg": 0.0, "sweep_deg": 30.0},
            "φ": {"vertex_mm": tuple(coords["a"]), "r_mm": 34.0, "start_deg": 0.0, "sweep_deg": -45.0},
            "α": {"vertex_mm": tuple(coords["a'"]), "r_mm": 20.0, "start_deg": 0.0, "sweep_deg": float(verified["alpha"])},
            "β": {"vertex_mm": tuple(coords["a"]), "r_mm": 20.0, "start_deg": 0.0, "sweep_deg": -float(verified["beta"])},
        }

        future_stroke_segs: list[tuple[float, float, float, float]] = []
        for m in (
            xy_line, proj_a, ref_ap, tl_fv, ref_a, tl_tv,
            locus_bp_line, locus_b_line, proj_b1, proj_b2,
            compass_arc_fv, compass_arc_tv, fv_faint, tv_faint, proj_b_end,
            arc_theta, arc_phi, arc_alpha, arc_beta,
        ):
            future_stroke_segs.extend(extract_segments_from_mobject(m))

        labels_tracked: list[tuple[str, Text]] = []
        # Map stroke key -> (mobject, leader_owner_label_name_or_None)
        strokes_tracked: dict[str, tuple[object, str | None]] = {}
        hb_items: list[str] = []
        two_h_items: list[str] = []
        dash_dot_items: list[str] = []
        dashed_hidden_items: list[str] = []
        geometry_for_overlap: list = []
        result_box_corner = "none"

        def reg_label(name: str, mob: Text) -> Text:
            labels_tracked.append((name, mob))
            return mob

        def unreg_label(name: str) -> None:
            nonlocal labels_tracked
            labels_tracked = [(n, m) for n, m in labels_tracked if n != name]

        def reg_stroke(key: str, mob: object, leader_for: str | None = None) -> None:
            strokes_tracked[key] = (mob, leader_for)

        def unreg_stroke(key: str) -> None:
            strokes_tracked.pop(key, None)

        # ------------------------------------------------------------------
        # B1: Givens (top-left) & XY reference line
        # ------------------------------------------------------------------
        given_txt = make_text(
            "GIVEN (102ES Ex.4 Q6)\n"
            "TL = 80 mm\n"
            "θ = 30° to HP\n"
            "φ = 45° to VP\n"
            "A: 20 mm above HP,\n"
            "   10 mm in front of VP",
            font_size=15,
            color=COLOR_TEXT,
            line_spacing=1.15,
        )
        given_box = RoundedRectangle(
            corner_radius=0.08,
            width=given_txt.width + 0.30,
            height=given_txt.height + 0.24,
            stroke_width=1.2,
            stroke_color=COLOR_2H,
            fill_color=COLOR_BOX_BG,
            fill_opacity=1.0,
        )
        given_group = VGroup(given_box, given_txt).to_corner(UP + LEFT, buff=0.35)
        reg_label("Given", given_txt)

        x_lbl = reg_label("X", make_text("X", font_size=18, color=COLOR_TEXT).next_to(xy_left, LEFT, buff=0.14))
        y_lbl = reg_label("Y", make_text("Y", font_size=18, color=COLOR_TEXT).next_to(xy_right, RIGHT, buff=0.14))
        reg_stroke("xy_line", xy_line)
        two_h_items.append("XY (2.0, #1E293B)")
        geometry_for_overlap.extend([given_group, xy_line])

        self.play(FadeIn(given_group), Create(xy_line), run_time=1.0)
        self.play(Write(x_lbl), Write(y_lbl), run_time=0.6)
        self.wait(2.0)
        if stop_idx == 0:
            self._finalize_qc(stop_at, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner)
            return

        # ------------------------------------------------------------------
        # B2: End-A projector + plot a', a + aligned dimensions (20, 10)
        # ------------------------------------------------------------------
        dot_ap = Dot(pt_ap, radius=0.045, color=COLOR_2H)
        dot_a = Dot(pt_a, radius=0.045, color=COLOR_2H)
        lbl_ap = reg_label("a'", make_text("a'", font_size=18, color=COLOR_TEXT).move_to(mm_pt(-5.6, 15.0)))
        lbl_a = reg_label("a", make_text("a", font_size=18, color=COLOR_TEXT).move_to(mm_pt(-5.6, -5.0)))

        dim20_g, dim20_lbl = make_aligned_dim((0.0, 0.0), (0.0, 20.0), offset_mm=-14.5, label_text="20", font_size=15)
        dim10_g, dim10_lbl = make_aligned_dim((0.0, -10.0), (0.0, 0.0), offset_mm=-14.5, label_text="10", font_size=15)
        reg_label("20", dim20_lbl)
        reg_label("10", dim10_lbl)
        reg_stroke("proj_a", proj_a)
        reg_stroke("dim_20", dim20_g)
        reg_stroke("dim_10", dim10_g)
        two_h_items.extend(["proj_a (1.5)", "dim_20 (1.5)", "dim_10 (1.5)"])
        geometry_for_overlap.extend([proj_a, dot_ap, dot_a, dim20_g, dim10_g])

        self.play(Create(proj_a), FadeIn(dot_ap), run_time=0.9)
        self.play(FadeIn(dot_a), Write(lbl_ap), run_time=0.7)
        self.play(Write(lbl_a), Create(dim20_g), run_time=0.8)
        self.play(FadeIn(dim20_lbl), Create(dim10_g), run_time=0.8)
        self.play(FadeIn(dim10_lbl), run_time=0.5)
        self.wait(1.7)
        if stop_idx == 1:
            self._finalize_qc(stop_at, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner)
            return

        # ------------------------------------------------------------------
        # B3T: Horizontal ref at a', protractor sets theta=30 deg, TL=80 -> b1'
        # ------------------------------------------------------------------
        dot_b1p = Dot(pt_b1p, radius=0.04, color=COLOR_2H)
        lbl_b1p = reg_label("b1'", make_text("b1'", font_size=18, color=COLOR_TEXT).move_to(pt_b1p + np.array([0.26, 0.26, 0.0])))

        dim80_fv_g, dim80_fv_lbl = make_aligned_dim(
            tuple(coords["a'"]),
            tuple(coords["b1'"]),
            offset_mm=-8.5,
            label_text="80",
            t_label=0.50,
            font_size=15,
        )
        reg_label("80_fv", dim80_fv_lbl)
        reg_stroke("ref_ap", ref_ap)
        reg_stroke("tl_fv", tl_fv)
        reg_stroke("arc_theta", arc_theta)
        reg_stroke("dim80_fv", dim80_fv_g)

        lbl_theta, leader_theta = place_angle_label(
            "θ",
            "θ=30°",
            COLOR_ANGLE,
            tuple(coords["a'"]),
            34.0,
            0.0,
            30.0,
            future_stroke_segs,
            arc_theta,
            labels_tracked,
            angle_specs,
        )
        reg_label("θ", lbl_theta)
        if leader_theta is not None:
            reg_stroke("leader_theta", leader_theta, leader_for="θ")
            geometry_for_overlap.append(leader_theta)

        two_h_items.extend(["ref_ap (1.5)", "TL_a'b1' (1.5)", "arc_theta (1.5)", "dim80_fv (1.5)"])
        geometry_for_overlap.extend([ref_ap, tl_fv, dot_b1p, arc_theta])

        self.play(Create(ref_ap), Create(tl_fv), run_time=1.0)
        self.play(FadeIn(dot_b1p), Write(lbl_b1p), run_time=0.7)
        if leader_theta is not None:
            self.play(Create(arc_theta), Create(leader_theta), run_time=0.8)
            self.play(Write(lbl_theta), run_time=0.6)
        else:
            self.play(Create(arc_theta), Write(lbl_theta), run_time=0.8)
        self.play(Create(dim80_fv_g), FadeIn(dim80_fv_lbl), run_time=0.8)
        self.wait(1.7)
        if stop_idx == 2:
            self._finalize_qc(stop_at, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner)
            return

        # ------------------------------------------------------------------
        # B3P: Horizontal ref at a, protractor sets phi=45 deg, TL=80 -> b2
        # ------------------------------------------------------------------
        dot_b2 = Dot(pt_b2, radius=0.04, color=COLOR_2H)
        lbl_b2 = reg_label("b2", make_text("b2", font_size=18, color=COLOR_TEXT).move_to(pt_b2 + np.array([0.28, -0.26, 0.0])))

        dim80_tv_g, dim80_tv_lbl = make_aligned_dim(
            tuple(coords["a"]),
            tuple(coords["b2"]),
            offset_mm=8.5,
            label_text="80",
            t_label=0.50,
            font_size=15,
        )
        reg_label("80_tv", dim80_tv_lbl)
        reg_stroke("ref_a", ref_a)
        reg_stroke("tl_tv", tl_tv)
        reg_stroke("arc_phi", arc_phi)
        reg_stroke("dim80_tv", dim80_tv_g)

        lbl_phi, leader_phi = place_angle_label(
            "φ",
            "φ=45°",
            COLOR_ANGLE,
            tuple(coords["a"]),
            34.0,
            0.0,
            -45.0,
            future_stroke_segs,
            arc_phi,
            labels_tracked,
            angle_specs,
        )
        reg_label("φ", lbl_phi)
        if leader_phi is not None:
            reg_stroke("leader_phi", leader_phi, leader_for="φ")
            geometry_for_overlap.append(leader_phi)

        two_h_items.extend(["ref_a (1.5)", "TL_ab2 (1.5)", "arc_phi (1.5)", "dim80_tv (1.5)"])
        geometry_for_overlap.extend([ref_a, tl_tv, dot_b2, arc_phi])

        self.play(Create(ref_a), Create(tl_tv), run_time=1.0)
        self.play(FadeIn(dot_b2), Write(lbl_b2), run_time=0.7)
        if leader_phi is not None:
            self.play(Create(arc_phi), Create(leader_phi), run_time=0.8)
            self.play(Write(lbl_phi), run_time=0.6)
        else:
            self.play(Create(arc_phi), Write(lbl_phi), run_time=0.8)
        self.play(Create(dim80_tv_g), FadeIn(dim80_tv_lbl), run_time=0.8)
        self.wait(1.7)
        if stop_idx == 3:
            self._finalize_qc(stop_at, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner)
            return

        # ------------------------------------------------------------------
        # B4: Fade out temporary TL ("80") dims, then draw Locus of b' & Locus of b
        # ------------------------------------------------------------------
        self.play(
            FadeOut(dim80_fv_g, dim80_fv_lbl),
            FadeOut(dim80_tv_g, dim80_tv_lbl),
            run_time=0.6,
        )
        unreg_label("80_fv")
        unreg_label("80_tv")
        unreg_stroke("dim80_fv")
        unreg_stroke("dim80_tv")
        two_h_items = [x for x in two_h_items if not x.startswith("dim80_")]

        lbl_locus_bp = reg_label(
            "Locus of b'",
            make_text("Locus of b'", font_size=15, color=COLOR_LOCUS).next_to(mm_pt(88.0, 60.0), RIGHT, buff=0.10),
        )
        lbl_locus_b = reg_label(
            "Locus of b",
            make_text("Locus of b", font_size=15, color=COLOR_LOCUS).move_to(mm_pt(71.0, -61.5)),
        )
        reg_stroke("locus_bp", locus_bp_line)
        reg_stroke("locus_b", locus_b_line)
        dash_dot_items.extend(["Locus of b' (1.5, #B91C1C)", "Locus of b (1.5, #B91C1C)"])
        geometry_for_overlap.extend([locus_bp_line, locus_b_line])

        self.play(Create(locus_bp_line), Write(lbl_locus_bp), run_time=1.0)
        self.play(Create(locus_b_line), Write(lbl_locus_b), run_time=1.0)
        self.wait(1.5)
        if stop_idx == 4:
            self._finalize_qc(stop_at, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner)
            return

        # ------------------------------------------------------------------
        # B5: Vertical projectors (b1'->b1, b2->b2') + unlabelled compass arcs (2H continuous!)
        # ------------------------------------------------------------------
        dot_b1 = Dot(pt_b1, radius=0.04, color=COLOR_2H)
        dot_b2p = Dot(pt_b2p, radius=0.04, color=COLOR_2H)
        lbl_b1 = reg_label("b1", make_text("b1", font_size=18, color=COLOR_TEXT).move_to(pt_b1 + np.array([0.28, -0.26, 0.0])))
        lbl_b2p = reg_label("b2'", make_text("b2'", font_size=18, color=COLOR_TEXT).move_to(pt_b2p + np.array([0.30, -0.26, 0.0])))

        reg_stroke("proj_b1", proj_b1)
        reg_stroke("proj_b2", proj_b2)
        reg_stroke("compass_arc_fv", compass_arc_fv)
        reg_stroke("compass_arc_tv", compass_arc_tv)
        two_h_items.extend([
            "proj_b1'->b1 (1.5)",
            "proj_b2->b2' (1.5)",
            "unlabelled_compass_arc_FV (1.5 continuous)",
            "unlabelled_compass_arc_TV (1.5 continuous)",
        ])
        geometry_for_overlap.extend([proj_b1, proj_b2, dot_b1, dot_b2p, compass_arc_fv, compass_arc_tv])

        self.play(Create(proj_b1), FadeIn(dot_b1), run_time=0.9)
        self.play(Write(lbl_b1), Create(proj_b2), run_time=0.9)
        self.play(FadeIn(dot_b2p), Write(lbl_b2p), run_time=0.7)
        self.play(Create(compass_arc_fv), Create(compass_arc_tv), run_time=1.2)
        self.wait(1.7)
        if stop_idx == 5:
            self._finalize_qc(stop_at, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner)
            return

        # ------------------------------------------------------------------
        # B6: Mark b', b + faint 2H FV/TV + vertical end-projector b'-b
        # ------------------------------------------------------------------
        dot_bp = Dot(pt_bp, radius=0.045, color=COLOR_2H)
        dot_b = Dot(pt_b, radius=0.045, color=COLOR_2H)
        lbl_bp = reg_label("b'", make_text("b'", font_size=18, color=COLOR_TEXT).move_to(pt_bp + np.array([-0.26, 0.26, 0.0])))
        lbl_b = reg_label("b", make_text("b", font_size=18, color=COLOR_TEXT).move_to(pt_b + np.array([-0.24, -0.26, 0.0])))
        reg_stroke("fv_faint", fv_faint)
        reg_stroke("tv_faint", tv_faint)
        reg_stroke("proj_b_end", proj_b_end)
        two_h_items.extend(["proj_b'-b (1.5)"])
        geometry_for_overlap.extend([dot_bp, dot_b, fv_faint, tv_faint, proj_b_end])

        self.play(FadeIn(dot_bp), Write(lbl_bp), run_time=0.7)
        self.play(FadeIn(dot_b), Write(lbl_b), run_time=0.7)
        self.play(Create(fv_faint), Create(tv_faint), run_time=0.9)
        self.play(Create(proj_b_end), run_time=0.8)
        self.wait(1.5)
        if stop_idx == 6:
            self._finalize_qc(stop_at, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner)
            return

        # ------------------------------------------------------------------
        # B7: Final Darkening — re-stroke ONLY a'b' and ab (and endpoints) to HB 4.0 #0F172A
        # ------------------------------------------------------------------
        fv_hb = Line(pt_ap, pt_bp, stroke_width=STROKE_HB, color=COLOR_HB)
        tv_hb = Line(pt_a, pt_b, stroke_width=STROKE_HB, color=COLOR_HB)
        hb_dots = VGroup(
            Dot(pt_ap, radius=0.055, color=COLOR_HB),
            Dot(pt_bp, radius=0.055, color=COLOR_HB),
            Dot(pt_a, radius=0.055, color=COLOR_HB),
            Dot(pt_b, radius=0.055, color=COLOR_HB),
        )
        unreg_stroke("fv_faint")
        unreg_stroke("tv_faint")
        reg_stroke("fv_hb", fv_hb)
        reg_stroke("tv_hb", tv_hb)
        hb_items.extend(["a'b' FV (4.0, #0F172A)", "ab TV (4.0, #0F172A)", "endpoints a',b',a,b (HB)"])

        reg_stroke("arc_alpha", arc_alpha)
        reg_stroke("arc_beta", arc_beta)
        two_h_items.extend(["arc_alpha (1.5)", "arc_beta (1.5)"])

        lbl_alpha, leader_alpha = place_angle_label(
            "α",
            "α",
            COLOR_ACCENT,
            tuple(coords["a'"]),
            20.0,
            0.0,
            verified["alpha"],
            future_stroke_segs,
            arc_alpha,
            labels_tracked,
            angle_specs,
        )
        reg_label("α", lbl_alpha)
        if leader_alpha is not None:
            reg_stroke("leader_alpha", leader_alpha, leader_for="α")
            geometry_for_overlap.append(leader_alpha)

        lbl_beta, leader_beta = place_angle_label(
            "β",
            "β",
            COLOR_ACCENT,
            tuple(coords["a"]),
            20.0,
            0.0,
            -verified["beta"],
            future_stroke_segs,
            arc_beta,
            labels_tracked,
            angle_specs,
        )
        reg_label("β", lbl_beta)
        if leader_beta is not None:
            reg_stroke("leader_beta", leader_beta, leader_for="β")
            geometry_for_overlap.append(leader_beta)

        result_txt = make_text(
            "RESULT\n"
            "FV (a'b') = 56.57 mm\n"
            "TV (ab)   = 69.28 mm\n"
            "α = 45.00°\n"
            "β = 54.74°\n"
            "B: 60 mm above HP\n"
            "B: 66.57 mm in front of VP",
            font_size=15,
            color=COLOR_TEXT,
            line_spacing=1.15,
        )
        result_box = RoundedRectangle(
            corner_radius=0.08,
            width=result_txt.width + 0.30,
            height=result_txt.height + 0.24,
            stroke_width=1.4,
            stroke_color=COLOR_HB,
            fill_color=COLOR_BOX_BG,
            fill_opacity=1.0,
        )
        result_group = VGroup(result_box, result_txt).to_corner(DOWN + RIGHT, buff=0.35)

        margin_units = 2.0 * SCALE
        br_overlaps = any(
            bbox_clearance_units(result_group, m) < margin_units
            for m in [*geometry_for_overlap, *(lbl for _, lbl in labels_tracked)]
        )
        if br_overlaps:
            result_group.to_corner(DOWN + LEFT, buff=0.35)
            result_box_corner = "bottom-left"
        else:
            result_box_corner = "bottom-right"
        reg_label("RESULT", result_txt)

        self.play(Create(fv_hb), Create(tv_hb), run_time=1.1)
        self.play(FadeIn(hb_dots), Create(arc_alpha), run_time=0.8)
        if leader_alpha is not None:
            self.play(Create(leader_alpha), Write(lbl_alpha), run_time=0.7)
        else:
            self.play(Write(lbl_alpha), run_time=0.6)
        self.play(Create(arc_beta), FadeIn(result_group), run_time=0.9)
        if leader_beta is not None:
            self.play(Create(leader_beta), Write(lbl_beta), run_time=0.7)
        else:
            self.play(Write(lbl_beta), run_time=0.6)
        self.wait(2.5)

        self._finalize_qc(
            stop_at,
            labels_tracked,
            strokes_tracked,
            angle_specs,
            hb_items,
            two_h_items,
            dash_dot_items,
            dashed_hidden_items,
            result_box_corner,
        )

    def _finalize_qc(
        self,
        stop_at: str,
        labels_tracked: list[tuple[str, Text]],
        strokes_tracked: dict[str, tuple[object, str | None]],
        angle_specs: dict[str, dict[str, object]],
        hb_items: list[str],
        two_h_items: list[str],
        dash_dot_items: list[str],
        dashed_hidden_items: list[str],
        result_box_corner: str,
    ) -> None:
        """Compute label-label, label-stroke, and semantic angle checks; emit qc_report.json."""
        min_label_label_mm = float("inf")
        label_label_violations: list[dict[str, object]] = []

        for i in range(len(labels_tracked)):
            name_i, mob_i = labels_tracked[i]
            for j in range(i + 1, len(labels_tracked)):
                name_j, mob_j = labels_tracked[j]
                dist_mm = bbox_clearance_units(mob_i, mob_j) / SCALE
                if dist_mm < min_label_label_mm:
                    min_label_label_mm = dist_mm
                if dist_mm < 2.0:
                    label_label_violations.append(
                        {"pair": [name_i, name_j], "clearance_mm": round(dist_mm, 3)}
                    )

        if min_label_label_mm == float("inf"):
            min_label_label_mm = 0.0

        # Pre-extract segments per stroke key
        stroke_segments: dict[str, tuple[list[tuple[float, float, float, float]], str | None]] = {
            key: (extract_segments_from_mobject(mob), owner)
            for key, (mob, owner) in strokes_tracked.items()
        }

        min_label_stroke_mm = float("inf")
        label_stroke_violations: list[dict[str, object]] = []
        for lbl_name, lbl_mob in labels_tracked:
            for stroke_key, (segs, leader_owner) in stroke_segments.items():
                if leader_owner is not None and leader_owner == lbl_name:
                    continue  # Ignore only the label's own leader line
                dist_mm = aabb_to_segments_mm(lbl_mob, segs)
                if dist_mm < min_label_stroke_mm:
                    min_label_stroke_mm = dist_mm
                if dist_mm < 2.0:
                    label_stroke_violations.append(
                        {"pair": [lbl_name, stroke_key], "clearance_mm": round(dist_mm, 3)}
                    )

        if min_label_stroke_mm == float("inf"):
            min_label_stroke_mm = 0.0

        semantic_violations: list[dict[str, object]] = []
        for lbl_name, lbl_mob in labels_tracked:
            if lbl_name in angle_specs:
                anchor_mm = pt_to_mm(lbl_mob.get_center())
                semantic_violations.extend(check_angle_semantic(lbl_name, anchor_mm, angle_specs))

        all_violations = label_label_violations + label_stroke_violations + semantic_violations
        report = {
            "stop_at": stop_at,
            "label_count": len(labels_tracked),
            "min_clearance_mm": round(min(min_label_label_mm, min_label_stroke_mm), 3),
            "min_label_label_mm": round(min_label_label_mm, 3),
            "min_label_stroke_mm": round(min_label_stroke_mm, 3),
            "violations": all_violations,
            "label_label_violations": label_label_violations,
            "label_stroke_violations": label_stroke_violations,
            "semantic_violations": semantic_violations,
            "line_class_check": {
                "hb_4_0": hb_items,
                "two_h_1_5_continuous": two_h_items,
                "dash_dot_1_5_loci": dash_dot_items,
                "dashed_3_0_hidden": dashed_hidden_items,
            },
            "result_box_corner": result_box_corner,
        }
        report_path = SCENE_DIR / "qc_report.json"
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if all_violations:
            raise RuntimeError(
                f"QC check failed at {stop_at}: {all_violations}"
            )
