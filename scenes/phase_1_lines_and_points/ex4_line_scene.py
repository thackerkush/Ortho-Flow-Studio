"""Generic Manim CE (Cairo) scene builder for 102ES Ex.4 line problems.

Reads ALL coordinates, derived values, loci, arcs, result lines, scale, and
frame_path strictly from problems/ex4/qNN/verified.json (single source of truth).
No geometry is computed or altered in scene code.
"""

from __future__ import annotations

import json
import math
import os
import sys
import textwrap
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
    PI,
    RIGHT,
    Rectangle,
    Rotate,
    RoundedRectangle,
    Scene,
    Text,
    Transform,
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

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scenes.assets.adtw_instruments import (  # noqa: E402
    build_compass_at,
    build_protractor,
    build_roller_scale,
    place_roller_along,
)

DEFAULT_PROBLEM_PATH = REPO_ROOT / "problems" / "ex4" / "q06" / "verified.json"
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
COLOR_STEP_BG = "#F5F3FF"
COLOR_VIEW_TL = "#475569"

# ADTW Distinct Point Marker Palette
COLOR_PT_A = "#16A34A"       # End A reference points (a', a): ADTW Green
COLOR_PT_A_FINAL = "#22C55E" # Final highlight green for a', a
COLOR_PT_TL = "#D81B60"      # TL endpoints (b1', b2): ADTW Magenta
COLOR_PT_AUX = "#D97706"     # Projected auxiliary feet (b1, b2'): ADTW Amber
COLOR_PT_B = "#0284C7"       # Solved endpoints (b', b): ADTW Cobalt

STROKE_HB = 4.0
STROKE_2H = 1.5
STROKE_XY = 2.0

STOP_ALIASES = {
    "B3T": "B3-θ",
    "B3-theta": "B3-θ",
    "B3P": "B3-φ",
    "B3-phi": "B3-φ",
    "B3B": "B3-β",
    "B3-beta": "B3-β",
}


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


def make_point_dot(
    pt: np.ndarray,
    fill_color: str,
    radius: float = 0.058,
    stroke_width: float = 1.8,
    stroke_color: str = COLOR_HB,
) -> Dot:
    """Create an ADTW circular point marker with crisp HB rim stroke."""
    return Dot(
        point=pt,
        radius=radius,
        color=fill_color,
        fill_color=fill_color,
        fill_opacity=1.0,
        stroke_width=stroke_width,
        stroke_color=stroke_color,
    ).set_z_index(6)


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
    return ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0))


def aabb_to_segment_dist(
    ax0: float, ay0: float, ax1: float, ay1: float, x1: float, y1: float, x2: float, y2: float
) -> float:
    """Exact minimum 2D distance between an axis-aligned box and a line segment."""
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


def aabb_to_segments_mm(mob: Text, segments: list[tuple[float, float, float, float]], scale: float) -> float:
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
    return best / scale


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


def format_given_summary(verified: dict) -> str:
    """Format a compact GIVEN summary block from verified.json."""
    g = verified["given"]
    lines = [f"GIVEN ({verified['exercise']} Q{verified['question']})"]
    if "TL" in g:
        lines.append(f"TL = {g['TL']} mm")
    if "theta" in g:
        lines.append(f"θ = {g['theta']}° to HP")
    if "phi" in g:
        lines.append(f"φ = {g['phi']}° to VP")
    if "FV" in g:
        lines.append(f"FV = {g['FV']} mm")
    if "TV" in g:
        lines.append(f"TV = {g['TV']} mm")
    if "A" in g:
        a_info = g["A"]
        z = a_info.get("z", 0)
        y = a_info.get("y", 0)
        if z == 0 and y == 0:
            lines.append("A: in HP and in VP")
        else:
            z_str = "in HP" if z == 0 else (f"{abs(z)} mm above HP" if z > 0 else f"{abs(z)} mm below HP")
            y_str = "in VP" if y == 0 else (f"{abs(y)} mm in front of VP" if y > 0 else f"{abs(y)} mm behind VP")
            lines.append(f"A: {z_str},")
            lines.append(f"   {y_str}")
    return "\n".join(lines)


def format_result_lines(verified: dict) -> list[str]:
    """Format RESULT lines with B's HP/VP position grouped cleanly like GIVEN."""
    raw = list(verified["result_lines"])
    out: list[str] = []
    i = 0
    while i < len(raw):
        cur = raw[i]
        if i + 1 < len(raw) and cur.lower().startswith("b:") and raw[i + 1].lower().startswith("b:"):
            z_part = cur.split(":", 1)[1].strip()
            y_part = raw[i + 1].split(":", 1)[1].strip()
            out.append(f"B: {z_part},")
            out.append(f"   {y_part}")
            i += 2
        elif cur.startswith("b:"):
            out.append("B:" + cur[2:])
            i += 1
        else:
            out.append(cur)
            i += 1
    return out


class Ex4LineScene(Scene):
    """Generic stepwise First-Angle scene reading problems/ex4/qNN/verified.json."""

    def __init__(self, problem_path: str | Path | None = None, **kwargs) -> None:
        super().__init__(**kwargs)
        env_path = os.environ.get("PROBLEM_PATH")
        self.problem_path = Path(problem_path or env_path or DEFAULT_PROBLEM_PATH)
        if not self.problem_path.is_absolute():
            self.problem_path = REPO_ROOT / self.problem_path

    def construct(self) -> None:
        verified = json.loads(self.problem_path.read_text(encoding="utf-8"))
        scale = float(verified["layout"]["scale_units_per_mm_max"])
        extent = verified["layout"]["extent_mm"]

        # Center drawing extent vertically; reserve left column for GIVEN and right column for STEPS/RESULT
        xy_y = round(-0.5 * (float(extent["ymin"]) + float(extent["ymax"])) * scale, 4)
        x0 = -1.55 if float(extent["xmax"]) <= 75.0 else -1.85

        def mm_pt(x_mm: float, y_mm: float) -> np.ndarray:
            return np.array([x0 + x_mm * scale, xy_y + y_mm * scale, 0.0])

        def pt_to_mm(pt_scene: np.ndarray) -> tuple[float, float]:
            return (float((pt_scene[0] - x0) / scale), float((pt_scene[1] - xy_y) / scale))

        def make_aligned_dim(
            p1_mm: tuple[float, float],
            p2_mm: tuple[float, float],
            offset_mm: float,
            label_text: str,
            t_label: float = 0.5,
            font_size: int = 15,
        ) -> tuple[VGroup, Text]:
            a = mm_pt(*p1_mm)
            b = mm_pt(*p2_mm)
            d = b - a
            length = float(np.linalg.norm(d))
            unit = d / length
            normal = np.array([unit[1], -unit[0], 0.0])
            off_vec = normal * (offset_mm * scale)

            sign = 1.0 if offset_mm >= 0 else -1.0
            da = a + off_vec
            db = b + off_vec
            ext_gap = normal * (sign * 2.0 * scale)
            ext_over = normal * (sign * 2.5 * scale)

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
            lbl_pos = da + (db - da) * t_label + normal * (sign * 6.4 * scale)
            lbl.move_to(lbl_pos)
            return VGroup(ext1, ext2, dim_line, tip1, tip2), lbl

        frame_path: list[str] = list(verified["frame_path"])
        env_stop = os.environ.get("STOP_AT", "").strip()
        raw_stop = env_stop or frame_path[-1]
        stop_at = STOP_ALIASES.get(raw_stop, raw_stop)
        if stop_at not in frame_path:
            raise ValueError(f"Invalid STOP_AT={raw_stop!r}; expected one of {frame_path}")
        stop_idx = frame_path.index(stop_at)

        out_dir_env = os.environ.get("OUT_DIR")
        out_dir = Path(out_dir_env) if out_dir_env else (REPO_ROOT / "scenes" / "phase_1_lines_and_points" / verified["id"])
        out_dir.mkdir(parents=True, exist_ok=True)

        p1, p2 = verified.get("ends", ["a", "b"])
        k_ap, k_bp = f"{p1}'", f"{p2}'"
        k_a, k_b = p1, p2
        k_b1p, k_b1 = f"{p2}1'", f"{p2}1"
        k_b2p, k_b2 = f"{p2}2'", f"{p2}2"

        coords = verified["coordinates_mm_xy_relative"]
        derived = verified["derived"]
        loci = verified["loci"]
        arcs_spec = verified["arcs"]

        c_ap = tuple(coords[k_ap])
        c_bp = tuple(coords[k_bp])
        c_a = tuple(coords[k_a])
        c_b = tuple(coords[k_b])
        c_b1p = tuple(coords[k_b1p])
        c_b1 = tuple(coords[k_b1])
        c_b2p = tuple(coords[k_b2p])
        c_b2 = tuple(coords[k_b2])

        pt_ap, pt_bp = mm_pt(*c_ap), mm_pt(*c_bp)
        pt_a, pt_b = mm_pt(*c_a), mm_pt(*c_b)
        pt_b1p, pt_b1 = mm_pt(*c_b1p), mm_pt(*c_b1)
        pt_b2p, pt_b2 = mm_pt(*c_b2p), mm_pt(*c_b2)

        xmax_mm = float(extent["xmax"])
        ymax_mm = float(extent["ymax"])
        ymin_mm = float(extent["ymin"])
        xy_min_x = -22.0
        xy_max_x = max(84.0, xmax_mm + 16.0)
        ref_max_x = max(76.0, xmax_mm + 8.0)
        locus_max_x = max(76.0, xmax_mm + 8.0)

        xy_left = mm_pt(xy_min_x, 0.0)
        xy_right = mm_pt(xy_max_x, 0.0)
        xy_line = Line(xy_left, xy_right, stroke_width=STROKE_XY, color=COLOR_XY)
        proj_a = Line(
            mm_pt(c_ap[0], max(ymax_mm + 10.0, 45.0)),
            mm_pt(c_a[0], min(ymin_mm - 10.0, -45.0)),
            stroke_width=STROKE_2H,
            color=COLOR_2H,
        )

        has_ref_ap = abs(c_ap[1]) > 0.1
        has_ref_a = abs(c_a[1]) > 0.1
        ref_ap = Line(pt_ap, mm_pt(ref_max_x, c_ap[1]), stroke_width=STROKE_2H, color=COLOR_2H)
        ref_a = Line(pt_a, mm_pt(ref_max_x, c_a[1]), stroke_width=STROKE_2H, color=COLOR_2H)
        tl_fv = Line(pt_ap, pt_b1p, stroke_width=STROKE_2H, color=COLOR_2H)
        tl_tv = Line(pt_a, pt_b2, stroke_width=STROKE_2H, color=COLOR_2H)

        locus_bp_name = f"Locus of {k_bp}"
        locus_b_name = f"Locus of {k_b}"
        locus_bp_y = float(loci[locus_bp_name]["y"])
        locus_b_y = float(loci[locus_b_name]["y"])
        locus_bp_line = make_dash_dot_line(mm_pt(-5.0, locus_bp_y), mm_pt(locus_max_x, locus_bp_y))
        locus_b_line = make_dash_dot_line(mm_pt(-5.0, locus_b_y), mm_pt(locus_max_x, locus_b_y))

        proj_b1 = Line(pt_b1p, pt_b1, stroke_width=STROKE_2H, color=COLOR_2H)
        proj_b2 = Line(pt_b2, pt_b2p, stroke_width=STROKE_2H, color=COLOR_2H)

        def build_compass_arc(spec: dict) -> Arc:
            centre_mm = tuple(coords[spec["centre"]])
            from_mm = tuple(coords[spec["from"]])
            to_mm = tuple(coords[spec["to"]])
            ang_from = math.atan2(from_mm[1] - centre_mm[1], from_mm[0] - centre_mm[0])
            ang_to = math.atan2(to_mm[1] - centre_mm[1], to_mm[0] - centre_mm[0])
            sweep = ang_to - ang_from
            return Arc(
                radius=float(spec["radius"]) * scale,
                start_angle=ang_from,
                angle=sweep,
                arc_center=mm_pt(*centre_mm),
                stroke_width=STROKE_2H,
                color=COLOR_2H,
            )

        compass_arcs = [build_compass_arc(s) for s in arcs_spec]
        fv_faint = Line(pt_ap, pt_bp, stroke_width=STROKE_2H, color=COLOR_2H)
        tv_faint = Line(pt_a, pt_b, stroke_width=STROKE_2H, color=COLOR_2H)
        proj_b_end = Line(pt_bp, pt_b, stroke_width=STROKE_2H, color=COLOR_2H)

        sign_fv = 1.0 if (c_bp[1] - c_ap[1]) >= 0 else -1.0
        sign_tv = -1.0 if (c_b[1] - c_a[1]) <= 0 else 1.0
        theta_deg = sign_fv * float(derived["theta"])
        phi_deg = sign_tv * float(derived["phi"])
        alpha_deg = sign_fv * float(derived["alpha"])
        beta_deg = sign_tv * float(derived["beta"])

        arc_theta = Arc(radius=20.0 * scale, start_angle=0.0, angle=math.radians(theta_deg), arc_center=pt_ap, stroke_width=STROKE_2H, color=COLOR_ANGLE)
        arc_phi = Arc(radius=20.0 * scale, start_angle=0.0, angle=math.radians(phi_deg), arc_center=pt_a, stroke_width=STROKE_2H, color=COLOR_ANGLE)
        arc_alpha = Arc(radius=36.0 * scale, start_angle=0.0, angle=math.radians(alpha_deg), arc_center=pt_ap, stroke_width=STROKE_2H, color=COLOR_ACCENT)
        arc_beta = Arc(radius=36.0 * scale, start_angle=0.0, angle=math.radians(beta_deg), arc_center=pt_a, stroke_width=STROKE_2H, color=COLOR_ACCENT)

        angle_specs = {
            "θ": {"vertex_mm": c_ap, "r_mm": 20.0, "start_deg": 0.0, "sweep_deg": theta_deg},
            "φ": {"vertex_mm": c_a, "r_mm": 20.0, "start_deg": 0.0, "sweep_deg": phi_deg},
            "α": {"vertex_mm": c_ap, "r_mm": 36.0, "start_deg": 0.0, "sweep_deg": alpha_deg},
            "β": {"vertex_mm": c_a, "r_mm": 36.0, "start_deg": 0.0, "sweep_deg": beta_deg},
        }

        future_stroke_segs: list[tuple[float, float, float, float]] = []
        future_mobs = [
            xy_line, proj_a, tl_fv, tl_tv, locus_bp_line, locus_b_line,
            proj_b1, proj_b2, *compass_arcs, fv_faint, tv_faint, proj_b_end,
            arc_theta, arc_phi, arc_alpha, arc_beta,
        ]
        if has_ref_ap:
            future_mobs.append(ref_ap)
        if has_ref_a:
            future_mobs.append(ref_a)
        for m in future_mobs:
            future_stroke_segs.extend(extract_segments_from_mobject(m))

        labels_tracked: list[tuple[str, Text]] = []
        strokes_tracked: dict[str, tuple[object, str | None]] = {}
        exported_dots: dict[str, Dot] = {}
        hb_items: list[str] = []
        two_h_items: list[str] = []
        dash_dot_items: list[str] = []
        dashed_hidden_items: list[str] = []
        geometry_for_overlap: list = []
        result_box_corner = "none"
        temp_dim_mobs: list[tuple[str, object, str, Text]] = []

        roller_proto = build_roller_scale(
            scale_units_per_mm=scale,
            length_mm=max(140.0, (ymax_mm - ymin_mm) + 14.0),
            width=0.74,
        )

        def pose_roller(
            p_start: np.ndarray,
            p_end: np.ndarray,
            flip_side: bool = False,
            zero_at_start: bool = True,
        ) -> VGroup:
            return place_roller_along(
                roller_proto,
                p_start,
                p_end,
                flip_side=flip_side,
                zero_at_start=zero_at_start,
                edge_gap=0.045,
            )

        roller_park = pose_roller(
            np.array([-6.60, -3.34, 0.0]),
            np.array([-1.10, -3.34, 0.0]),
            flip_side=True,
            zero_at_start=True,
        )
        roller_park.scale(0.56).to_corner(DOWN + LEFT, buff=0.22)
        roller_park.set_z_index(12)
        active_roller: VGroup | None = None

        def move_roller(target: VGroup, run_time: float = 0.65) -> None:
            nonlocal active_roller
            target.set_z_index(12)
            if active_roller is None:
                active_roller = target
                self.play(FadeIn(active_roller), run_time=run_time)
            else:
                self.play(Transform(active_roller, target), run_time=run_time)

        def park_roller(run_time: float = 0.55) -> None:
            if active_roller is not None:
                move_roller(roller_park.copy(), run_time=run_time)

        def draw_active_stroke(
            mob,
            canonical_color: str,
            canonical_width: float,
            hi_color: str = COLOR_ACCENT,
            run_time: float = 0.85,
            settle_time: float = 0.35,
            extra_after=None,
        ) -> None:
            mob.set_stroke(color=hi_color, width=canonical_width + 1.8)
            self.play(Create(mob), run_time=run_time)
            if extra_after is not None:
                self.play(
                    mob.animate.set_stroke(color=canonical_color, width=canonical_width),
                    extra_after,
                    run_time=settle_time,
                )
            else:
                self.play(
                    mob.animate.set_stroke(color=canonical_color, width=canonical_width),
                    run_time=settle_time,
                )

        def reg_label(name: str, mob) -> object:
            labels_tracked.append((name, mob))
            return mob

        def unreg_label(name: str) -> None:
            nonlocal labels_tracked
            labels_tracked = [(n, m) for n, m in labels_tracked if n != name]

        def reg_stroke(key: str, mob: object, leader_for: str | None = None) -> None:
            strokes_tracked[key] = (mob, leader_for)

        def unreg_stroke(key: str) -> None:
            strokes_tracked.pop(key, None)

        # Right-side STEPS card (fixed width, top-right, above RESULT box): 1 detailed step at a time
        steps_box = RoundedRectangle(
            corner_radius=0.08,
            width=3.10,
            height=2.10,
            stroke_width=1.3,
            stroke_color=COLOR_ANGLE,
            fill_color=COLOR_STEP_BG,
            fill_opacity=1.0,
        ).to_corner(UP + RIGHT, buff=0.30)
        steps_content_mob: VGroup | None = None
        full_step_records: list[tuple[int, str]] = []
        total_steps = len(frame_path)

        def show_step(step_num: int, detail_text: str) -> None:
            nonlocal steps_content_mob
            full_step_records.append((step_num, detail_text))
            hdr_mob = make_text(
                f"STEP {step_num} of {total_steps}",
                font_size=14,
                color=COLOR_ANGLE,
            )
            wrapped_detail = "\n".join(textwrap.wrap(detail_text, width=32))
            body_mob = make_text(
                wrapped_detail,
                font_size=13,
                color=COLOR_TEXT,
                line_spacing=1.24,
            )
            max_w = steps_box.width - 0.34
            if body_mob.width > max_w:
                body_mob.scale_to_fit_width(max_w)
            max_body_h = steps_box.height - 0.72
            if body_mob.height > max_body_h:
                body_mob.scale_to_fit_height(max_body_h)

            hdr_mob.move_to(steps_box.get_top() + DOWN * 0.25).align_to(steps_box, LEFT).shift(RIGHT * 0.17)
            body_mob.next_to(hdr_mob, DOWN, buff=0.16).align_to(hdr_mob, LEFT)
            new_content = VGroup(hdr_mob, body_mob)

            unreg_label("STEPS")
            reg_label("STEPS", new_content)
            if steps_content_mob is None:
                self.play(FadeIn(new_content), run_time=0.45)
            else:
                self.play(FadeOut(steps_content_mob), FadeIn(new_content), run_time=0.45)
            steps_content_mob = new_content

        def place_angle_label_smart(
            angle_name: str,
            label_text: str,
            color: str,
            vertex_mm: tuple[float, float],
            r_mm: float,
            start_deg: float,
            sweep_deg: float,
            own_arc: Arc,
            font_size: int = 14,
        ) -> tuple[Text, Line | None]:
            vx, vy = vertex_mm
            mid_deg = start_deg + 0.5 * sweep_deg
            mid_rad = math.radians(mid_deg)
            opp_rad = math.radians(-mid_deg)
            own_arc_segs = set(extract_segments_from_mobject(own_arc))
            other_segs = [s for s in future_stroke_segs if s not in own_arc_segs]

            def is_clear(cand: Text, anchor_mm: tuple[float, float], check_segs: list[tuple[float, float, float, float]]) -> bool:
                if check_angle_semantic(angle_name, anchor_mm, angle_specs):
                    return False
                if aabb_to_segments_mm(cand, check_segs, scale) < 2.0:
                    return False
                for _, other_lbl in labels_tracked:
                    if bbox_clearance_units(cand, other_lbl) / scale < 2.0:
                        return False
                return True

            sign_y = 1.0 if sweep_deg >= 0 else -1.0
            candidates_mm: list[tuple[float, float]] = []
            # 1. Near own arc: outer & inter-arc radial offsets across angular fractions (no pointer)
            for dr in (5.5, 8.5, 11.5, -7.5, -10.5):
                rr = r_mm + dr
                if rr < 8.0:
                    continue
                for frac in (0.50, 0.36, 0.66, 0.25, 0.78):
                    ang = math.radians(start_deg + frac * sweep_deg)
                    candidates_mm.append((vx + rr * math.cos(ang), vy + rr * math.sin(ang)))
            # 2. Opposite side of reference line near vertex (clean pocket without pointer)
            for opp_r in (max(11.0, r_mm * 0.50), 15.0, 21.0, 27.0):
                for frac in (0.45, 0.30, 0.62):
                    ang = math.radians(-(start_deg + frac * sweep_deg))
                    candidates_mm.append((vx + opp_r * math.cos(ang), vy + opp_r * math.sin(ang)))
            for dx_p in (13.5, 18.0, 24.0, 30.0):
                candidates_mm.append((vx + dx_p, vy - sign_y * 5.2))
                candidates_mm.append((vx + dx_p, vy + sign_y * 5.8))

            for cx_mm, cy_mm in candidates_mm:
                cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
                if is_clear(cand, (cx_mm, cy_mm), other_segs) and aabb_to_segments_mm(cand, future_stroke_segs, scale) >= 2.0:
                    return cand, None

            # Fallback: pick candidate with maximum clearance (still no leader pointer)
            best_cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(vx + 16.0, vy - sign_y * 5.2))
            best_score = -1.0
            for cx_mm, cy_mm in candidates_mm:
                cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
                if check_angle_semantic(angle_name, (cx_mm, cy_mm), angle_specs):
                    continue
                d_seg = aabb_to_segments_mm(cand, future_stroke_segs, scale)
                d_lbl = min((bbox_clearance_units(cand, ol) / scale for _, ol in labels_tracked), default=99.0)
                score = min(d_seg, d_lbl)
                if score > best_score:
                    best_score = score
                    best_cand = cand
            return best_cand, None

        def place_segment_label_smart(
            label_key: str,
            label_text: str,
            color: str,
            p1_mm: tuple[float, float],
            p2_mm: tuple[float, float],
            font_size: int = 14,
            prefer_sign: float = 1.0,
        ) -> tuple[Text, Line | None]:
            """Place a view/TL label along a segment with >=2 mm clearance and outside angle sectors."""
            x1, y1 = p1_mm
            x2, y2 = p2_mm
            dx, dy = x2 - x1, y2 - y1
            seg_len = math.hypot(dx, dy)
            ux, uy = (1.0, 0.0) if seg_len < 1e-6 else (dx / seg_len, dy / seg_len)
            nx, ny = -uy, ux

            all_segs: list[tuple[float, float, float, float]] = list(future_stroke_segs)
            for stroke_mob, _ in strokes_tracked.values():
                all_segs.extend(extract_segments_from_mobject(stroke_mob))

            def is_seg_lbl_clear(cand: Text, anchor_mm: tuple[float, float]) -> bool:
                c_pos = cand.get_center()
                if abs(c_pos[0]) + cand.width * 0.5 > 6.6 or abs(c_pos[1]) + cand.height * 0.5 > 3.7:
                    return False
                if check_angle_semantic("__view_label__", anchor_mm, angle_specs):
                    return False
                if aabb_to_segments_mm(cand, all_segs, scale) < 2.2:
                    return False
                for _, other_lbl in labels_tracked:
                    if bbox_clearance_units(cand, other_lbl) / scale < 2.2:
                        return False
                for dot_mob in exported_dots.values():
                    if bbox_clearance_units(cand, dot_mob) / scale < 2.0:
                        return False
                for ui_mob in (given_intro, steps_box):
                    if bbox_clearance_units(cand, ui_mob) / scale < 2.0:
                        return False
                return True

            t_vals = (0.58, 0.65, 0.50, 0.72, 0.42, 0.78, 0.85, 0.34)
            offsets_mm = (6.5, 8.0, 9.5, 11.5, 5.5, 14.0)
            for side in (prefer_sign, -prefer_sign):
                for off_mm in offsets_mm:
                    for t in t_vals:
                        cx_mm = x1 + t * dx + side * off_mm * nx
                        cy_mm = y1 + t * dy + side * off_mm * ny
                        cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
                        if is_seg_lbl_clear(cand, (cx_mm, cy_mm)):
                            return cand, None

            # Leader fallback if every direct offset is crowded
            mid_anchor = mm_pt(x1 + 0.55 * dx, y1 + 0.55 * dy)
            for side in (prefer_sign, -prefer_sign):
                for off_mm in (16.0, 20.0, 24.0):
                    for t in (0.55, 0.70, 0.40):
                        cx_mm = x1 + t * dx + side * off_mm * nx
                        cy_mm = y1 + t * dy + side * off_mm * ny
                        cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
                        if is_seg_lbl_clear(cand, (cx_mm, cy_mm)):
                            seg_anchor = mm_pt(x1 + t * dx, y1 + t * dy)
                            direction = cand.get_center() - seg_anchor
                            norm = float(np.linalg.norm(direction))
                            end_pt = (
                                cand.get_center() - (direction / norm) * (max(cand.width, cand.height) * 0.55)
                                if norm > 1e-6
                                else cand.get_center()
                            )
                            return cand, Line(seg_anchor, end_pt, stroke_width=STROKE_2H, color=color)

            cand = make_text(label_text, font_size=font_size, color=color).move_to(
                mm_pt(x1 + 0.55 * dx + prefer_sign * 18.0 * nx, y1 + 0.55 * dy + prefer_sign * 18.0 * ny)
            )
            return cand, Line(mid_anchor, cand.get_center(), stroke_width=STROKE_2H, color=color)

        # ------------------------------------------------------------------
        # Intro: Display Question -> Show Given -> Dock Given Top-Left + Steps Right
        # ------------------------------------------------------------------
        title_lbl = make_text(
            f"{verified['exercise']} Q{verified['question']} — Projection of Straight Line",
            font_size=22,
            color=COLOR_ACCENT,
        ).shift(UP * 2.35)
        wrapped_q = "\n".join(textwrap.wrap(verified["problem_text"], width=62))
        q_txt = make_text(wrapped_q, font_size=17, color=COLOR_TEXT, line_spacing=1.25)
        q_box = RoundedRectangle(
            corner_radius=0.10,
            width=q_txt.width + 0.55,
            height=q_txt.height + 0.42,
            stroke_width=1.4,
            stroke_color=COLOR_ACCENT,
            fill_color=COLOR_BOX_BG,
            fill_opacity=1.0,
        )
        q_card = VGroup(q_box, q_txt).next_to(title_lbl, DOWN, buff=0.30)

        given_txt = make_text(format_given_summary(verified), font_size=15, color=COLOR_TEXT, line_spacing=1.15)
        given_box = RoundedRectangle(
            corner_radius=0.08,
            width=given_txt.width + 0.30,
            height=given_txt.height + 0.24,
            stroke_width=1.3,
            stroke_color=COLOR_ACCENT,
            fill_color=COLOR_BOX_BG,
            fill_opacity=1.0,
        )
        given_intro = VGroup(given_box, given_txt).next_to(q_card, DOWN, buff=0.35)

        self.play(Write(title_lbl), FadeIn(q_card), run_time=1.0)
        self.wait(1.2)
        self.play(FadeIn(given_intro), run_time=0.8)
        self.wait(1.2)

        # Move GIVEN summary to top-left, fade out question, reveal STEPS panel top-right
        self.play(FadeOut(title_lbl, q_card), run_time=0.6)
        self.play(
            given_intro.animate.scale(0.95).to_corner(UP + LEFT, buff=0.30),
            FadeIn(steps_box),
            run_time=1.0,
        )
        reg_label("Given", given_txt)
        geometry_for_overlap.extend([given_intro, steps_box])

        # Execute frames in exact frame_path order
        for idx, frame_id in enumerate(frame_path):
            step_num = idx + 1
            if frame_id == "B1":
                show_step(
                    step_num,
                    "Align roller scale horizontally near sheet center. Draw reference line XY (2H) and label X, Y.",
                )
                ruler_xy = pose_roller(xy_left, xy_right, flip_side=True, zero_at_start=False)
                x_lbl = reg_label("X", make_text("X", font_size=18, color=COLOR_TEXT).next_to(xy_left, LEFT, buff=0.14))
                y_lbl = reg_label("Y", make_text("Y", font_size=18, color=COLOR_TEXT).next_to(xy_right, RIGHT, buff=0.14))
                reg_stroke("xy_line", xy_line)
                two_h_items.append("XY (2.0, #1E293B)")
                geometry_for_overlap.append(xy_line)

                move_roller(ruler_xy, run_time=0.6)
                draw_active_stroke(xy_line, COLOR_XY, STROKE_XY, hi_color=COLOR_ACCENT, run_time=0.85, settle_time=0.35, extra_after=Write(x_lbl))
                self.play(Write(y_lbl), run_time=0.5)
                self.wait(1.0)

            elif frame_id == "B2":
                if abs(c_ap[1] - c_a[1]) < 0.1:
                    show_step(
                        step_num,
                        f"Set roller scale vertically on End-A projector. Plot {k_ap} and {k_a} directly on XY (z=0, y=0).",
                    )
                else:
                    z_desc = f"{abs(c_ap[1]):g} mm {'above' if c_ap[1] > 0 else 'below'} XY"
                    y_desc = f"{abs(c_a[1]):g} mm {'below' if c_a[1] < 0 else 'above'} XY"
                    show_step(
                        step_num,
                        f"Align roller scale vertically (0 at XY). Plot {k_ap} ({z_desc}) and {k_a} ({y_desc}).",
                    )
                ruler_proj_a = pose_roller(proj_a.get_end(), proj_a.get_start(), flip_side=True, zero_at_start=False)
                dot_ap = make_point_dot(pt_ap, COLOR_PT_A, radius=0.058, stroke_width=1.8)
                dot_a = make_point_dot(pt_a, COLOR_PT_A, radius=0.058, stroke_width=1.8)
                exported_dots[k_ap] = dot_ap
                exported_dots[k_a] = dot_a
                reg_stroke("proj_a", proj_a)
                two_h_items.append("proj_a (1.5)")
                geometry_for_overlap.extend([proj_a, dot_ap, dot_a])

                move_roller(ruler_proj_a, run_time=0.65)
                draw_active_stroke(proj_a, COLOR_2H, STROKE_2H, hi_color=COLOR_ACCENT, run_time=0.75, settle_time=0.35)

                if abs(c_ap[1]) > 0.1:
                    ruler_ap = pose_roller(mm_pt(c_ap[0], 0.0), pt_ap, flip_side=True, zero_at_start=True)
                    move_roller(ruler_ap, run_time=0.55)
                self.play(FadeIn(dot_ap), run_time=0.45)

                if abs(c_ap[1] - c_a[1]) < 0.1:
                    lbl_ap = reg_label(k_ap, make_text(k_ap, font_size=18, color=COLOR_TEXT).move_to(mm_pt(-8.0, 5.2)))
                    lbl_a = reg_label(k_a, make_text(k_a, font_size=18, color=COLOR_TEXT).move_to(mm_pt(-8.0, -5.2)))
                    park_roller(run_time=0.5)
                    self.play(FadeIn(dot_a), Write(lbl_ap), run_time=0.65)
                    self.play(Write(lbl_a), run_time=0.55)
                else:
                    lbl_ap = reg_label(k_ap, make_text(k_ap, font_size=18, color=COLOR_TEXT).move_to(mm_pt(-5.6, c_ap[1] - 5.0)))
                    lbl_a = reg_label(k_a, make_text(k_a, font_size=18, color=COLOR_TEXT).move_to(mm_pt(-5.6, c_a[1] + 5.0)))
                    if abs(c_a[1]) > 0.1:
                        ruler_a = pose_roller(mm_pt(c_a[0], 0.0), pt_a, flip_side=False, zero_at_start=True)
                        move_roller(ruler_a, run_time=0.55)
                    self.play(FadeIn(dot_a), Write(lbl_ap), run_time=0.6)
                    self.play(Write(lbl_a), run_time=0.5)
                    park_roller(run_time=0.5)
                    if abs(c_ap[1]) > 0.1:
                        d_g, d_lbl = make_aligned_dim((0.0, 0.0), c_ap, offset_mm=-14.5, label_text=f"{abs(c_ap[1]):g}")
                        reg_label(f"dim_{k_ap}", d_lbl)
                        reg_stroke(f"dim_{k_ap}", d_g)
                        two_h_items.append(f"dim_{abs(c_ap[1]):g} (1.5)")
                        geometry_for_overlap.append(d_g)
                        self.play(Create(d_g), FadeIn(d_lbl), run_time=0.75)
                    if abs(c_a[1]) > 0.1:
                        d_g, d_lbl = make_aligned_dim(c_a, (0.0, 0.0), offset_mm=-14.5, label_text=f"{abs(c_a[1]):g}")
                        reg_label(f"dim_{k_a}", d_lbl)
                        reg_stroke(f"dim_{k_a}", d_g)
                        two_h_items.append(f"dim_{abs(c_a[1]):g} (1.5)")
                        geometry_for_overlap.append(d_g)
                        self.play(Create(d_g), FadeIn(d_lbl), run_time=0.75)
                self.wait(0.9)

            elif frame_id == "B3-θ":
                show_step(
                    step_num,
                    f"Center protractor at {k_ap} to mark θ = {float(derived['theta']):g}°. Align roller scale (0 at {k_ap}) for TL = {float(derived['TL']):g} mm to {k_b1p}.",
                )
                dot_b1p = make_point_dot(pt_b1p, COLOR_PT_TL, radius=0.056, stroke_width=1.8)
                exported_dots[k_b1p] = dot_b1p
                lbl_b1p = reg_label(k_b1p, make_text(k_b1p, font_size=18, color=COLOR_TEXT).move_to(pt_b1p + np.array([0.26, 0.26, 0.0])))

                tl_val = float(derived["TL"])
                dim_fv_g, dim_fv_lbl = make_aligned_dim(c_ap, c_b1p, offset_mm=-8.5, label_text=f"{tl_val:g}")
                reg_label("TL_fv_dim", dim_fv_lbl)
                reg_stroke("TL_fv_dim", dim_fv_g)
                temp_dim_mobs.append(("TL_fv_dim", dim_fv_g, "TL_fv_dim", dim_fv_lbl))

                if has_ref_ap:
                    reg_stroke("ref_ap", ref_ap)
                    two_h_items.append("ref_ap (1.5)")
                    geometry_for_overlap.append(ref_ap)
                reg_stroke("tl_fv", tl_fv)
                reg_stroke("arc_theta", arc_theta)
                two_h_items.extend([f"TL_{k_ap}{k_b1p} (1.5)", "arc_theta (1.5)", "dim_TL_fv (1.5)"])
                geometry_for_overlap.extend([tl_fv, dot_b1p, arc_theta])

                theta_lbl_text = f"θ={float(derived['theta']):g}°" if abs(c_ap[1]) > 0.1 else "θ"
                lbl_theta, leader_theta = place_angle_label_smart("θ", theta_lbl_text, COLOR_ANGLE, c_ap, 20.0, 0.0, theta_deg, arc_theta)
                reg_label("θ", lbl_theta)
                if leader_theta is not None:
                    reg_stroke("leader_theta", leader_theta, leader_for="θ")
                    geometry_for_overlap.append(leader_theta)

                if has_ref_ap:
                    ruler_ref = pose_roller(pt_ap, mm_pt(ref_max_x, c_ap[1]), flip_side=True, zero_at_start=True)
                    move_roller(ruler_ref, run_time=0.6)
                    draw_active_stroke(ref_ap, COLOR_2H, STROKE_2H, hi_color=COLOR_ACCENT, run_time=0.7, settle_time=0.35)

                park_roller(run_time=0.5)

                # Center crosshair sits exactly at pt_ap; zero-gap rim tick & short ray
                prot_r = 1.60
                prot_fv = build_protractor(radius=prot_r, downward=(theta_deg < 0)).shift(pt_ap).set_z_index(10)
                t_rad = math.radians(theta_deg)
                t_dir = np.array([math.cos(t_rad), math.sin(t_rad), 0.0])
                rim_pt_t = pt_ap + t_dir * prot_r
                rim_tick_t = Line(rim_pt_t - t_dir * 0.10, rim_pt_t + t_dir * 0.08, stroke_width=2.8, color=COLOR_ACCENT).set_z_index(11)
                rim_ray_t = Line(pt_ap, rim_pt_t, stroke_width=2.2, color=COLOR_ACCENT).set_z_index(11)

                self.play(FadeIn(prot_fv), Create(arc_theta), run_time=0.85)
                self.play(Create(rim_ray_t), Create(rim_tick_t), run_time=0.6)

                ruler_tl = pose_roller(pt_ap, pt_b1p, flip_side=True, zero_at_start=True)
                ruler_tl.set_z_index(12)
                self.play(FadeOut(prot_fv), Transform(active_roller, ruler_tl), run_time=0.8)

                draw_active_stroke(
                    tl_fv,
                    COLOR_2H,
                    STROKE_2H,
                    hi_color=COLOR_ACCENT,
                    run_time=0.85,
                    settle_time=0.35,
                    extra_after=FadeOut(VGroup(rim_ray_t, rim_tick_t)),
                )
                self.play(FadeIn(dot_b1p), Write(lbl_theta), run_time=0.55)
                if leader_theta is not None:
                    self.play(Create(leader_theta), run_time=0.4)
                park_roller(run_time=0.5)
                self.play(Write(lbl_b1p), Create(dim_fv_g), run_time=0.65)
                self.play(FadeIn(dim_fv_lbl), run_time=0.45)
                self.wait(0.9)

            elif frame_id == "B3-φ":
                show_step(
                    step_num,
                    f"Center protractor at {k_a} to mark φ = {float(derived['phi']):g}°. Align roller scale (0 at {k_a}) for TL = {float(derived['TL']):g} mm to {k_b2}.",
                )
                dot_b2 = make_point_dot(pt_b2, COLOR_PT_TL, radius=0.056, stroke_width=1.8)
                exported_dots[k_b2] = dot_b2
                lbl_b2 = reg_label(k_b2, make_text(k_b2, font_size=18, color=COLOR_TEXT).move_to(pt_b2 + np.array([0.28, -0.26, 0.0])))

                tl_val = float(derived["TL"])
                dim_tv_g, dim_tv_lbl = make_aligned_dim(c_a, c_b2, offset_mm=8.5, label_text=f"{tl_val:g}")
                reg_label("TL_tv_dim", dim_tv_lbl)
                reg_stroke("TL_tv_dim", dim_tv_g)
                temp_dim_mobs.append(("TL_tv_dim", dim_tv_g, "TL_tv_dim", dim_tv_lbl))

                if has_ref_a:
                    reg_stroke("ref_a", ref_a)
                    two_h_items.append("ref_a (1.5)")
                    geometry_for_overlap.append(ref_a)
                reg_stroke("tl_tv", tl_tv)
                reg_stroke("arc_phi", arc_phi)
                two_h_items.extend([f"TL_{k_a}{k_b2} (1.5)", "arc_phi (1.5)", "dim_TL_tv (1.5)"])
                geometry_for_overlap.extend([tl_tv, dot_b2, arc_phi])

                phi_lbl_text = f"φ={float(derived['phi']):g}°" if abs(c_a[1]) > 0.1 else "φ"
                lbl_phi, leader_phi = place_angle_label_smart("φ", phi_lbl_text, COLOR_ANGLE, c_a, 20.0, 0.0, phi_deg, arc_phi)
                reg_label("φ", lbl_phi)
                if leader_phi is not None:
                    reg_stroke("leader_phi", leader_phi, leader_for="φ")
                    geometry_for_overlap.append(leader_phi)

                if has_ref_a:
                    ruler_ref_a = pose_roller(pt_a, mm_pt(ref_max_x, c_a[1]), flip_side=False, zero_at_start=True)
                    move_roller(ruler_ref_a, run_time=0.6)
                    draw_active_stroke(ref_a, COLOR_2H, STROKE_2H, hi_color=COLOR_ACCENT, run_time=0.7, settle_time=0.35)

                park_roller(run_time=0.5)

                prot_r = 1.60
                prot_tv = build_protractor(radius=prot_r, downward=(phi_deg < 0)).shift(pt_a).set_z_index(10)
                p_rad = math.radians(phi_deg)
                p_dir = np.array([math.cos(p_rad), math.sin(p_rad), 0.0])
                rim_pt_p = pt_a + p_dir * prot_r
                rim_tick_p = Line(rim_pt_p - p_dir * 0.10, rim_pt_p + p_dir * 0.08, stroke_width=2.8, color=COLOR_ACCENT).set_z_index(11)
                rim_ray_p = Line(pt_a, rim_pt_p, stroke_width=2.2, color=COLOR_ACCENT).set_z_index(11)

                self.play(FadeIn(prot_tv), Create(arc_phi), run_time=0.85)
                self.play(Create(rim_ray_p), Create(rim_tick_p), run_time=0.6)

                ruler_tl_tv = pose_roller(pt_a, pt_b2, flip_side=False, zero_at_start=True)
                ruler_tl_tv.set_z_index(12)
                self.play(FadeOut(prot_tv), Transform(active_roller, ruler_tl_tv), run_time=0.8)

                draw_active_stroke(
                    tl_tv,
                    COLOR_2H,
                    STROKE_2H,
                    hi_color=COLOR_ACCENT,
                    run_time=0.85,
                    settle_time=0.35,
                    extra_after=FadeOut(VGroup(rim_ray_p, rim_tick_p)),
                )
                self.play(FadeIn(dot_b2), Write(lbl_phi), run_time=0.55)
                if leader_phi is not None:
                    self.play(Create(leader_phi), run_time=0.4)
                park_roller(run_time=0.5)
                self.play(Write(lbl_b2), Create(dim_tv_g), run_time=0.65)
                self.play(FadeIn(dim_tv_lbl), run_time=0.45)
                self.wait(0.9)

            elif frame_id == "B4":
                show_step(
                    step_num,
                    f"Slide roller scale horizontally through {k_b1p} and {k_b2}. Draw thin dash-dot {locus_bp_name} and {locus_b_name}.",
                )
                if temp_dim_mobs:
                    fade_targets = []
                    for lbl_k, g_mob, strk_k, lbl_mob in temp_dim_mobs:
                        fade_targets.extend([g_mob, lbl_mob])
                        unreg_label(lbl_k)
                        unreg_stroke(strk_k)
                    self.play(FadeOut(*fade_targets), run_time=0.55)
                    two_h_items = [x for x in two_h_items if not x.startswith("dim_TL_")]
                    temp_dim_mobs.clear()

                lbl_locus_bp = reg_label(
                    locus_bp_name,
                    make_text(locus_bp_name, font_size=15, color=COLOR_LOCUS).next_to(mm_pt(locus_max_x + 2.0, locus_bp_y), RIGHT, buff=0.10),
                )
                lbl_locus_b = reg_label(
                    locus_b_name,
                    make_text(locus_b_name, font_size=15, color=COLOR_LOCUS).next_to(mm_pt(locus_max_x + 2.0, locus_b_y), RIGHT, buff=0.10),
                )
                reg_stroke("locus_bp", locus_bp_line)
                reg_stroke("locus_b", locus_b_line)
                dash_dot_items.extend([f"{locus_bp_name} (1.5, #B91C1C)", f"{locus_b_name} (1.5, #B91C1C)"])
                geometry_for_overlap.extend([locus_bp_line, locus_b_line])

                ruler_loc1 = pose_roller(mm_pt(-5.0, locus_bp_y), mm_pt(locus_max_x, locus_bp_y), flip_side=True, zero_at_start=False)
                move_roller(ruler_loc1, run_time=0.7)
                draw_active_stroke(locus_bp_line, COLOR_LOCUS, STROKE_2H, hi_color="#D97706", run_time=0.8, settle_time=0.35, extra_after=Write(lbl_locus_bp))

                ruler_loc2 = pose_roller(mm_pt(-5.0, locus_b_y), mm_pt(locus_max_x, locus_b_y), flip_side=True, zero_at_start=False)
                move_roller(ruler_loc2, run_time=0.7)
                draw_active_stroke(locus_b_line, COLOR_LOCUS, STROKE_2H, hi_color="#D97706", run_time=0.8, settle_time=0.35, extra_after=Write(lbl_locus_b))
                self.wait(0.9)

            elif frame_id == "B5":
                show_step(
                    step_num,
                    f"Project {k_b1p}→{k_b1} & {k_b2}→{k_b2p} with roller scale. Swing bow compass from {k_ap} and {k_a} to cut loci.",
                )
                dot_b1 = make_point_dot(pt_b1, COLOR_PT_AUX, radius=0.056, stroke_width=1.8)
                dot_b2p = make_point_dot(pt_b2p, COLOR_PT_AUX, radius=0.056, stroke_width=1.8)
                exported_dots[k_b1] = dot_b1
                exported_dots[k_b2p] = dot_b2p

                b1_offset = np.array([0.30, -0.26, 0.0]) if abs(c_b1[1]) < 0.1 else np.array([0.28, -0.26, 0.0])
                b2p_offset = np.array([0.28, 0.26, 0.0]) if abs(c_b2p[1]) < 0.1 else np.array([0.30, -0.26, 0.0])
                lbl_b1 = reg_label(k_b1, make_text(k_b1, font_size=18, color=COLOR_TEXT).move_to(pt_b1 + b1_offset))
                lbl_b2p = reg_label(k_b2p, make_text(k_b2p, font_size=18, color=COLOR_TEXT).move_to(pt_b2p + b2p_offset))

                reg_stroke("proj_b1", proj_b1)
                reg_stroke("proj_b2", proj_b2)
                for a_i, c_arc in enumerate(compass_arcs):
                    reg_stroke(f"compass_arc_{a_i}", c_arc)
                    two_h_items.append(f"unlabelled_compass_arc_{a_i} (1.5 continuous)")
                    geometry_for_overlap.append(c_arc)
                two_h_items.extend([f"proj_{k_b1p}->{k_b1} (1.5)", f"proj_{k_b2}->{k_b2p} (1.5)"])
                geometry_for_overlap.extend([proj_b1, proj_b2, dot_b1, dot_b2p])

                ruler_p1 = pose_roller(pt_b1, pt_b1p, flip_side=True, zero_at_start=False)
                move_roller(ruler_p1, run_time=0.65)
                draw_active_stroke(proj_b1, COLOR_2H, STROKE_2H, hi_color=COLOR_ACCENT, run_time=0.75, settle_time=0.35, extra_after=FadeIn(dot_b1))
                self.play(Write(lbl_b1), run_time=0.45)

                ruler_p2 = pose_roller(pt_b2, pt_b2p, flip_side=True, zero_at_start=False)
                move_roller(ruler_p2, run_time=0.65)
                draw_active_stroke(proj_b2, COLOR_2H, STROKE_2H, hi_color=COLOR_ACCENT, run_time=0.75, settle_time=0.35, extra_after=FadeIn(dot_b2p))
                self.play(Write(lbl_b2p), run_time=0.45)

                # Park roller cleanly in bottom-left margin before swinging bow compass
                park_roller(run_time=0.55)

                # Swing compass for each arc (max 2 animations: Rotate compass + Create arc)
                for spec, c_arc in zip(arcs_spec, compass_arcs):
                    piv = mm_pt(*coords[spec["centre"]])
                    frm = mm_pt(*coords[spec["from"]])
                    to_p = mm_pt(*coords[spec["to"]])
                    sweep = math.atan2(to_p[1] - piv[1], to_p[0] - piv[0]) - math.atan2(frm[1] - piv[1], frm[0] - piv[0])
                    comp = build_compass_at(piv, frm).set_z_index(11)
                    c_arc.set_stroke(color="#D97706", width=STROKE_2H + 1.8)
                    self.play(FadeIn(comp), run_time=0.4)
                    self.play(Rotate(comp, angle=sweep, about_point=piv), Create(c_arc), run_time=1.05)
                    self.play(c_arc.animate.set_stroke(color=COLOR_2H, width=STROKE_2H), FadeOut(comp), run_time=0.4)
                self.wait(0.9)

            elif frame_id == "B6":
                show_step(
                    step_num,
                    f"Locate intersections {k_bp}, {k_b} on loci; check vertical alignment with roller scale and draw faint 2H views.",
                )
                dot_bp = make_point_dot(pt_bp, COLOR_PT_B, radius=0.058, stroke_width=1.8)
                dot_b = make_point_dot(pt_b, COLOR_PT_B, radius=0.058, stroke_width=1.8)
                exported_dots[k_bp] = dot_bp
                exported_dots[k_b] = dot_b

                lbl_bp = reg_label(k_bp, make_text(k_bp, font_size=18, color=COLOR_TEXT).move_to(pt_bp + np.array([-0.26, 0.26, 0.0])))
                lbl_b = reg_label(k_b, make_text(k_b, font_size=18, color=COLOR_TEXT).move_to(pt_b + np.array([-0.24, -0.26, 0.0])))

                reg_stroke("fv_faint", fv_faint)
                reg_stroke("tv_faint", tv_faint)
                reg_stroke("proj_b_end", proj_b_end)
                two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                geometry_for_overlap.extend([dot_bp, dot_b, fv_faint, tv_faint, proj_b_end])

                self.play(FadeIn(dot_bp), Write(lbl_bp), run_time=0.55)
                self.play(FadeIn(dot_b), Write(lbl_b), run_time=0.55)

                ruler_end = pose_roller(pt_b, pt_bp, flip_side=True, zero_at_start=False)
                move_roller(ruler_end, run_time=0.65)
                draw_active_stroke(proj_b_end, COLOR_2H, STROKE_2H, hi_color=COLOR_ACCENT, run_time=0.75, settle_time=0.35)

                ruler_fv_faint = pose_roller(pt_ap, pt_bp, flip_side=True, zero_at_start=True)
                move_roller(ruler_fv_faint, run_time=0.6)
                draw_active_stroke(fv_faint, COLOR_2H, STROKE_2H, hi_color=COLOR_ACCENT, run_time=0.7, settle_time=0.35)

                ruler_tv_faint = pose_roller(pt_a, pt_b, flip_side=False, zero_at_start=True)
                move_roller(ruler_tv_faint, run_time=0.6)
                draw_active_stroke(tv_faint, COLOR_2H, STROKE_2H, hi_color=COLOR_ACCENT, run_time=0.7, settle_time=0.35)
                self.wait(0.9)

            elif frame_id == "B7":
                show_step(
                    step_num,
                    f"Align roller scale to darken final FV {k_ap}{k_bp} and TV {k_a}{k_b} (HB 4.0). Mark α, β and view labels FV, TV, TL.",
                )
                fv_hb = Line(pt_ap, pt_bp, stroke_width=STROKE_HB, color=COLOR_HB)
                tv_hb = Line(pt_a, pt_b, stroke_width=STROKE_HB, color=COLOR_HB)
                hb_dots = VGroup(
                    make_point_dot(pt_ap, COLOR_PT_A_FINAL, radius=0.062, stroke_width=2.4),
                    make_point_dot(pt_bp, COLOR_PT_B, radius=0.062, stroke_width=2.8),
                    make_point_dot(pt_a, COLOR_PT_A_FINAL, radius=0.062, stroke_width=2.4),
                    make_point_dot(pt_b, COLOR_PT_B, radius=0.062, stroke_width=2.8),
                ).set_z_index(6)
                unreg_stroke("fv_faint")
                unreg_stroke("tv_faint")
                reg_stroke("fv_hb", fv_hb)
                reg_stroke("tv_hb", tv_hb)
                hb_items.extend([f"{k_ap}{k_bp} FV (4.0, #0F172A)", f"{k_a}{k_b} TV (4.0, #0F172A)", "endpoints (HB)"])
                geometry_for_overlap.extend([fv_hb, tv_hb, hb_dots])

                reg_stroke("arc_alpha", arc_alpha)
                reg_stroke("arc_beta", arc_beta)
                two_h_items.extend(["arc_alpha (1.5)", "arc_beta (1.5)"])

                lbl_alpha, leader_alpha = place_angle_label_smart("α", "α", COLOR_ACCENT, c_ap, 36.0, 0.0, alpha_deg, arc_alpha)
                reg_label("α", lbl_alpha)
                if leader_alpha is not None:
                    reg_stroke("leader_alpha", leader_alpha, leader_for="α")
                    geometry_for_overlap.append(leader_alpha)

                lbl_beta, leader_beta = place_angle_label_smart("β", "β", COLOR_ACCENT, c_a, 36.0, 0.0, beta_deg, arc_beta)
                reg_label("β", lbl_beta)
                if leader_beta is not None:
                    reg_stroke("leader_beta", leader_beta, leader_for="β")
                    geometry_for_overlap.append(leader_beta)

                lbl_fv, leader_fv = place_segment_label_smart("FV", "FV", COLOR_HB, c_ap, c_bp, font_size=14, prefer_sign=1.0)
                reg_label("FV", lbl_fv)
                if leader_fv is not None:
                    reg_stroke("leader_FV", leader_fv, leader_for="FV")
                    geometry_for_overlap.append(leader_fv)

                lbl_tv, leader_tv = place_segment_label_smart("TV", "TV", COLOR_HB, c_a, c_b, font_size=14, prefer_sign=-1.0)
                reg_label("TV", lbl_tv)
                if leader_tv is not None:
                    reg_stroke("leader_TV", leader_tv, leader_for="TV")
                    geometry_for_overlap.append(leader_tv)

                lbl_tl_fv, leader_tl_fv = place_segment_label_smart("TL", "TL", COLOR_VIEW_TL, c_ap, c_b1p, font_size=13, prefer_sign=-1.0)
                reg_label("TL", lbl_tl_fv)
                if leader_tl_fv is not None:
                    reg_stroke("leader_TL", leader_tl_fv, leader_for="TL")
                    geometry_for_overlap.append(leader_tl_fv)

                lbl_tl_tv, leader_tl_tv = place_segment_label_smart("TL_tv", "TL", COLOR_VIEW_TL, c_a, c_b2, font_size=13, prefer_sign=1.0)
                reg_label("TL_tv", lbl_tl_tv)
                if leader_tl_tv is not None:
                    reg_stroke("leader_TL_tv", leader_tl_tv, leader_for="TL_tv")
                    geometry_for_overlap.append(leader_tl_tv)

                result_text_str = "RESULT\n" + "\n".join(format_result_lines(verified))
                result_txt = make_text(result_text_str, font_size=14, color=COLOR_TEXT, line_spacing=1.15)
                result_box = RoundedRectangle(
                    corner_radius=0.08,
                    width=max(3.10, result_txt.width + 0.30),
                    height=result_txt.height + 0.24,
                    stroke_width=1.4,
                    stroke_color=COLOR_HB,
                    fill_color=COLOR_BOX_BG,
                    fill_opacity=1.0,
                )
                result_group = VGroup(result_box, result_txt).to_corner(DOWN + RIGHT, buff=0.30)

                margin_units = 2.0 * scale
                br_overlaps = any(
                    bbox_clearance_units(result_group, m) < margin_units
                    for m in [*geometry_for_overlap, *(lbl for _, lbl in labels_tracked)]
                )
                if br_overlaps:
                    result_group.to_corner(DOWN + LEFT, buff=0.30)
                    result_box_corner = "bottom-left"
                else:
                    result_box_corner = "bottom-right"
                reg_label("RESULT", result_txt)

                ruler_fv = pose_roller(pt_ap, pt_bp, flip_side=True, zero_at_start=True)
                move_roller(ruler_fv, run_time=0.6)
                draw_active_stroke(fv_hb, COLOR_HB, STROKE_HB, hi_color=COLOR_ACCENT, run_time=0.85, settle_time=0.35)

                ruler_tv = pose_roller(pt_a, pt_b, flip_side=False, zero_at_start=True)
                move_roller(ruler_tv, run_time=0.65)
                draw_active_stroke(tv_hb, COLOR_HB, STROKE_HB, hi_color=COLOR_ACCENT, run_time=0.85, settle_time=0.35)

                if active_roller is not None:
                    self.play(FadeOut(active_roller), FadeIn(hb_dots), run_time=0.55)
                    active_roller = None
                else:
                    self.play(FadeIn(hb_dots), run_time=0.45)

                self.play(Create(arc_alpha), Create(arc_beta), run_time=0.8)
                if leader_alpha is not None:
                    self.play(Create(leader_alpha), Write(lbl_alpha), run_time=0.6)
                else:
                    self.play(Write(lbl_alpha), run_time=0.5)
                if leader_beta is not None:
                    self.play(Create(leader_beta), Write(lbl_beta), run_time=0.6)
                else:
                    self.play(Write(lbl_beta), run_time=0.5)

                if leader_fv is not None:
                    self.play(Create(leader_fv), Write(lbl_fv), run_time=0.5)
                else:
                    self.play(Write(lbl_fv), run_time=0.5)
                if leader_tv is not None:
                    self.play(Create(leader_tv), Write(lbl_tv), run_time=0.5)
                else:
                    self.play(Write(lbl_tv), run_time=0.5)

                if leader_tl_fv is not None:
                    self.play(Create(leader_tl_fv), Write(lbl_tl_fv), run_time=0.5)
                else:
                    self.play(Write(lbl_tl_fv), run_time=0.45)
                if leader_tl_tv is not None:
                    self.play(Create(leader_tl_tv), Write(lbl_tl_tv), run_time=0.5)
                else:
                    self.play(Write(lbl_tl_tv), run_time=0.45)

                # RESULT box appears ONLY after all construction steps finish
                self.play(FadeIn(result_group), run_time=0.8)
                self.wait(2.0)

            if idx == stop_idx:
                self._export_and_qc(
                    verified,
                    stop_at,
                    out_dir,
                    scale,
                    pt_to_mm,
                    exported_dots,
                    labels_tracked,
                    strokes_tracked,
                    angle_specs,
                    hb_items,
                    two_h_items,
                    dash_dot_items,
                    dashed_hidden_items,
                    result_box_corner,
                )
                if env_stop:
                    return

        # ------------------------------------------------------------------
        # 3-Slide White-Backdrop Presentation Ending (when STOP_AT is unset)
        # ------------------------------------------------------------------
        white_backdrop = Rectangle(
            width=15.0,
            height=9.0,
            stroke_width=0.0,
            fill_color="#FFFFFF",
            fill_opacity=1.0,
        ).set_z_index(20)

        # End Slide A: All 8 steps with FULL, UNABBREVIATED text in 2 balanced columns
        slide_a_title = make_text(
            f"{verified['exercise']} Q{verified['question']} — CONSTRUCTION STEPS SUMMARY",
            font_size=21,
            color=COLOR_ACCENT,
        ).move_to(np.array([0.0, 3.40, 0.0]))
        slide_a_rule = Line(
            np.array([-5.8, 3.12, 0.0]),
            np.array([5.8, 3.12, 0.0]),
            stroke_width=1.6,
            color=COLOR_ACCENT,
        )

        split_idx = (len(full_step_records) + 1) // 2
        card_w = 6.25
        card_h = 1.34
        col_x = (-3.32, 3.32)
        top_y = 2.25
        row_pitch = 1.50
        step_cards = VGroup()

        for rec_i, (s_num, s_full_text) in enumerate(full_step_records):
            col = 0 if rec_i < split_idx else 1
            row = rec_i if rec_i < split_idx else (rec_i - split_idx)
            cx = col_x[col]
            cy = top_y - row * row_pitch

            c_bg = RoundedRectangle(
                corner_radius=0.09,
                width=card_w,
                height=card_h,
                stroke_width=1.2,
                stroke_color=COLOR_ANGLE,
                fill_color=COLOR_STEP_BG,
                fill_opacity=1.0,
            ).move_to(np.array([cx, cy, 0.0]))
            c_hdr = make_text(
                f"STEP {s_num} of {total_steps}",
                font_size=13,
                color=COLOR_ANGLE,
            ).move_to(c_bg.get_top() + DOWN * 0.22).align_to(c_bg, LEFT).shift(RIGHT * 0.20)
            c_body = make_text(
                "\n".join(textwrap.wrap(s_full_text, width=52)),
                font_size=13,
                color=COLOR_TEXT,
                line_spacing=1.20,
            )
            if c_body.width > card_w - 0.42:
                c_body.scale_to_fit_width(card_w - 0.42)
            if c_body.height > card_h - 0.52:
                c_body.scale_to_fit_height(card_h - 0.52)
            c_body.next_to(c_hdr, DOWN, buff=0.11).align_to(c_hdr, LEFT)
            step_cards.add(VGroup(c_bg, c_hdr, c_body))

        slide_a_group = VGroup(slide_a_title, slide_a_rule, step_cards).set_z_index(21)

        self.play(FadeIn(white_backdrop), FadeIn(slide_a_group), run_time=0.8)
        self.wait(3.2)
        self.play(FadeOut(slide_a_group), run_time=0.6)

        # End Slide B: Split two-section rectangle (Left = GIVEN, Right = RESULT)
        slide_b_title = make_text(
            f"{verified['exercise']} Q{verified['question']} — GIVEN & RESULT",
            font_size=22,
            color=COLOR_HB,
        ).move_to(np.array([0.0, 3.05, 0.0]))

        panel_w = 11.60
        panel_h = 4.70
        panel_center = np.array([0.0, -0.25, 0.0])
        split_rect = RoundedRectangle(
            corner_radius=0.14,
            width=panel_w,
            height=panel_h,
            stroke_width=2.0,
            stroke_color=COLOR_HB,
            fill_color=COLOR_BOX_BG,
            fill_opacity=1.0,
        ).move_to(panel_center)
        split_divider = Line(
            panel_center + UP * (panel_h * 0.44),
            panel_center + DOWN * (panel_h * 0.44),
            stroke_width=1.6,
            color=COLOR_2H,
        )

        given_hdr_b = make_text("GIVEN", font_size=20, color=COLOR_ACCENT).move_to(
            np.array([-panel_w * 0.25, panel_center[1] + panel_h * 0.35, 0.0])
        )
        given_rule_b = Line(
            np.array([-panel_w * 0.43, given_hdr_b.get_bottom()[1] - 0.14, 0.0]),
            np.array([-panel_w * 0.07, given_hdr_b.get_bottom()[1] - 0.14, 0.0]),
            stroke_width=1.5,
            color=COLOR_ACCENT,
        )
        given_lines_only = format_given_summary(verified).split("\n", 1)[1]
        given_body_b = make_text(
            given_lines_only,
            font_size=17,
            color=COLOR_TEXT,
            line_spacing=1.42,
        )
        if given_body_b.width > panel_w * 0.42:
            given_body_b.scale_to_fit_width(panel_w * 0.42)
        given_body_b.next_to(given_rule_b, DOWN, buff=0.38)

        result_hdr_b = make_text("RESULT", font_size=20, color=COLOR_PT_A).move_to(
            np.array([panel_w * 0.25, panel_center[1] + panel_h * 0.35, 0.0])
        )
        result_rule_b = Line(
            np.array([panel_w * 0.07, result_hdr_b.get_bottom()[1] - 0.14, 0.0]),
            np.array([panel_w * 0.43, result_hdr_b.get_bottom()[1] - 0.14, 0.0]),
            stroke_width=1.5,
            color=COLOR_PT_A,
        )
        result_body_b = make_text(
            "\n".join(format_result_lines(verified)),
            font_size=17,
            color=COLOR_TEXT,
            line_spacing=1.35,
        )
        if result_body_b.width > panel_w * 0.42:
            result_body_b.scale_to_fit_width(panel_w * 0.42)
        result_body_b.next_to(result_rule_b, DOWN, buff=0.32)

        slide_b_group = VGroup(
            slide_b_title,
            split_rect,
            split_divider,
            given_hdr_b,
            given_rule_b,
            given_body_b,
            result_hdr_b,
            result_rule_b,
            result_body_b,
        ).set_z_index(21)

        self.play(FadeIn(slide_b_group), run_time=0.8)
        self.wait(2.8)
        self.play(FadeOut(slide_b_group), run_time=0.6)

        # End Slide C: Remove STEP box behind white backdrop, then fade out backdrop to reveal clean Final Figure
        self.remove(steps_box)
        if steps_content_mob is not None:
            self.remove(steps_content_mob)
        self.play(FadeOut(white_backdrop), run_time=0.8)
        self.wait(2.2)

    def _export_and_qc(
        self,
        verified: dict,
        stop_at: str,
        out_dir: Path,
        scale: float,
        pt_to_mm,
        exported_dots: dict[str, Dot],
        labels_tracked: list[tuple[str, Text]],
        strokes_tracked: dict[str, tuple[object, str | None]],
        angle_specs: dict[str, dict[str, object]],
        hb_items: list[str],
        two_h_items: list[str],
        dash_dot_items: list[str],
        dashed_hidden_items: list[str],
        result_box_corner: str,
    ) -> None:
        if len(exported_dots) == len(verified["coordinates_mm_xy_relative"]):
            actual = {
                "coordinates_mm_xy_relative": {
                    k: [round(v, 3) for v in pt_to_mm(dot.get_center())]
                    for k, dot in exported_dots.items()
                },
                "derived": verified["derived"],
            }
            (out_dir / "actual.json").write_text(json.dumps(actual, indent=2), encoding="utf-8")

        min_label_label_mm = float("inf")
        label_label_violations: list[dict[str, object]] = []
        for i in range(len(labels_tracked)):
            name_i, mob_i = labels_tracked[i]
            for j in range(i + 1, len(labels_tracked)):
                name_j, mob_j = labels_tracked[j]
                dist_mm = bbox_clearance_units(mob_i, mob_j) / scale
                if dist_mm < min_label_label_mm:
                    min_label_label_mm = dist_mm
                if dist_mm < 2.0:
                    label_label_violations.append({"pair": [name_i, name_j], "clearance_mm": round(dist_mm, 3)})
        if min_label_label_mm == float("inf"):
            min_label_label_mm = 0.0

        stroke_segments = {
            key: (extract_segments_from_mobject(mob), owner)
            for key, (mob, owner) in strokes_tracked.items()
        }
        min_label_stroke_mm = float("inf")
        label_stroke_violations: list[dict[str, object]] = []
        for lbl_name, lbl_mob in labels_tracked:
            for stroke_key, (segs, leader_owner) in stroke_segments.items():
                if leader_owner is not None and leader_owner == lbl_name:
                    continue
                dist_mm = aabb_to_segments_mm(lbl_mob, segs, scale)
                if dist_mm < min_label_stroke_mm:
                    min_label_stroke_mm = dist_mm
                if dist_mm < 2.0:
                    label_stroke_violations.append({"pair": [lbl_name, stroke_key], "clearance_mm": round(dist_mm, 3)})
        if min_label_stroke_mm == float("inf"):
            min_label_stroke_mm = 0.0

        semantic_violations: list[dict[str, object]] = []
        for lbl_name, lbl_mob in labels_tracked:
            if lbl_name in angle_specs:
                semantic_violations.extend(check_angle_semantic(lbl_name, pt_to_mm(lbl_mob.get_center()), angle_specs))

        all_violations = label_label_violations + label_stroke_violations + semantic_violations
        safe_tag = stop_at.replace("θ", "theta").replace("φ", "phi").replace("β", "beta")
        report = {
            "problem_id": verified["id"],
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
        (out_dir / f"qc_report_{safe_tag}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        if all_violations:
            raise RuntimeError(f"QC check failed at {stop_at}: {all_violations}")
