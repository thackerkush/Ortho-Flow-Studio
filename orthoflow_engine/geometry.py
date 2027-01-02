"""Core drafting primitives, sheet transforms, and geometric distance utilities."""

from __future__ import annotations

import math
from typing import Callable

from pathlib import Path

import numpy as np
from manim import Arc, Create, DL, Dot, Line, Scene, Text, Triangle, UR, VGroup

from .tokens import ANGLE_KEY_TO_SYMBOL, format_question_label, load_arc_radii, load_tokens

_FONTS_REGISTERED = False
_REPO_ROOT = Path(__file__).resolve().parents[1]
_BUNDLED_FONT_DIR = _REPO_ROOT / "assets" / "fonts"
_BUNDLED_FONT_FILES = ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf")


def register_bundled_fonts() -> None:
    """Register bundled Liberation Sans fonts with manimpango; fail hard if unavailable."""
    global _FONTS_REGISTERED
    if _FONTS_REGISTERED:
        return
    import manimpango

    tok = load_tokens()
    family = str(tok["font"]["family"])
    for fname in _BUNDLED_FONT_FILES:
        fpath = _BUNDLED_FONT_DIR / fname
        if not fpath.is_file():
            raise RuntimeError(f"Bundled font missing: {fpath}")
        if not manimpango.register_font(str(fpath)):
            raise RuntimeError(f"manimpango.register_font failed for {fpath}")
    if family not in manimpango.list_fonts():
        raise RuntimeError(f"Font {family!r} is not registered in manimpango after loading {_BUNDLED_FONT_DIR}; no system-font fallback allowed.")
    _FONTS_REGISTERED = True


def compute_sheet_transform(
    verified: dict,
) -> tuple[float, float, float, Callable[[float, float], np.ndarray], Callable[[np.ndarray], tuple[float, float]]]:
    """Compute `(scale, x0, xy_y, mm_pt, pt_to_mm)` from `verified.json` and tokens."""
    layout_tok = load_tokens()["layout"]
    scale = float(verified["layout"]["scale_units_per_mm_max"])
    extent = verified["layout"]["extent_mm"]
    thresh = float(layout_tok["xmax_wide_threshold_mm"])
    xmax = float(extent["xmax"])
    locus_right_est_mm = (
        max(float(layout_tok["ref_max_x_min_mm"]), xmax + float(layout_tok["ref_max_x_extra_mm"]))
        + float(layout_tok["locus_label_width_est_mm"])
    )
    if xmax <= thresh:
        x0 = float(layout_tok["x0_compact"])
    else:
        x0 = max(
            float(layout_tok["x0_wide_min"]),
            min(float(layout_tok["x0_wide"]), float(layout_tok["drawing_zone_right_safe"]) - locus_right_est_mm * scale),
        )
    step_left = float(layout_tok["canvas_x_max"]) - float(layout_tok["card_corner_buff"]) - float(layout_tok["step_box_width"])
    max_fit_scale = (step_left - x0) / locus_right_est_mm
    if scale > max_fit_scale:
        scale = round(max_fit_scale, 4)
    xy_y = round(-0.5 * (float(extent["ymin"]) + float(extent["ymax"])) * scale, 4)

    def mm_pt(x_mm: float, y_mm: float) -> np.ndarray:
        return np.array([x0 + x_mm * scale, xy_y + y_mm * scale, 0.0])

    def pt_to_mm(pt_scene: np.ndarray) -> tuple[float, float]:
        return (float((pt_scene[0] - x0) / scale), float((pt_scene[1] - xy_y) / scale))

    return scale, x0, xy_y, mm_pt, pt_to_mm


def make_text(content: str, font_size: int = 16, color: str | None = None, **kwargs) -> Text:
    """Create upright single-stroke sans-serif Text (no italics, no LaTeX)."""
    register_bundled_fonts()
    tok = load_tokens()
    mob = Text(
        content,
        font=str(tok["font"]["family"]),
        font_size=font_size,
        color=color or str(tok["colors"]["text"]),
        **kwargs,
    )
    mob._orthoflow_text = content  # type: ignore[attr-defined]
    return mob


def make_dash_dot_line(
    start: np.ndarray,
    end: np.ndarray,
    stroke_width: float | None = None,
    color: str | None = None,
    dash_len: float | None = None,
    dot_len: float | None = None,
    gap_len: float | None = None,
) -> VGroup:
    """Build a BIS SP-46 thin dash-dot line segment group."""
    tok = load_tokens()
    loc = tok["locus"]
    sw = float(loc["stroke_width"] if stroke_width is None else stroke_width)
    col = str(loc["color"] if color is None else color)
    d_len = float(loc["dash_len"] if dash_len is None else dash_len)
    dt_len = float(loc["dot_len"] if dot_len is None else dot_len)
    g_len = float(loc["gap_len"] if gap_len is None else gap_len)

    vec = end - start
    total = float(np.linalg.norm(vec))
    if total < 1e-6:
        return VGroup()
    unit = vec / total
    group = VGroup()
    pos = 0.0
    draw_dash = True
    while pos < total - 1e-6:
        seg_len = d_len if draw_dash else dt_len
        seg_end = min(pos + seg_len, total)
        group.add(Line(start + unit * pos, start + unit * seg_end, stroke_width=sw, color=col))
        pos = seg_end + g_len
        draw_dash = not draw_dash
    return group


def make_point_dot(
    pt: np.ndarray,
    fill_color: str,
    radius: float | None = None,
    stroke_width: float | None = None,
    stroke_color: str | None = None,
) -> Dot:
    """Create an ADTW circular point marker with crisp HB rim stroke."""
    tok = load_tokens()
    r = float(tok["radii"]["dot_default"] if radius is None else radius)
    sw = float(tok["strokes"]["point_rim"] if stroke_width is None else stroke_width)
    sc = str(tok["colors"]["hb"] if stroke_color is None else stroke_color)
    z_dots = int(tok["layout"]["scene_z_order"]["dots"])
    return Dot(
        point=pt,
        radius=r,
        color=fill_color,
        fill_color=fill_color,
        fill_opacity=1.0,
        stroke_width=sw,
        stroke_color=sc,
    ).set_z_index(z_dots)


def make_aligned_dim(
    mm_pt: Callable[[float, float], np.ndarray],
    scale: float,
    p1_mm: tuple[float, float],
    p2_mm: tuple[float, float],
    offset_mm: float,
    label_text: str,
    t_label: float = 0.5,
    font_size: int | None = None,
) -> tuple[VGroup, Text]:
    """Create an aligned BIS SP-46 dimension group and text label."""
    tok = load_tokens()
    col_2h = str(tok["colors"]["two_h"])
    sw_2h = float(tok["strokes"]["two_h"])
    fs = int(tok["font"]["sizes"]["dim_label"] if font_size is None else font_size)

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

    ext1 = Line(a + ext_gap, da + ext_over, stroke_width=sw_2h, color=col_2h)
    ext2 = Line(b + ext_gap, db + ext_over, stroke_width=sw_2h, color=col_2h)
    dim_line = Line(da, db, stroke_width=sw_2h, color=col_2h)

    tip_len = 0.10
    tip1 = Triangle(fill_color=col_2h, fill_opacity=1.0, stroke_width=0).scale(0.045)
    tip1.rotate(math.atan2(-unit[1], -unit[0]) - math.pi / 2).move_to(da + unit * (tip_len * 0.45))
    tip2 = Triangle(fill_color=col_2h, fill_opacity=1.0, stroke_width=0).scale(0.045)
    tip2.rotate(math.atan2(unit[1], unit[0]) - math.pi / 2).move_to(db - unit * (tip_len * 0.45))

    angle = math.atan2(unit[1], unit[0])
    if angle > math.pi / 2:
        angle -= math.pi
    elif angle <= -math.pi / 2:
        angle += math.pi

    lbl = make_text(label_text, font_size=fs, color=str(tok["colors"]["text"]))
    lbl.rotate(angle)
    lbl.move_to(da + (db - da) * t_label + normal * (sign * 7.0 * scale))
    return VGroup(ext1, ext2, dim_line, tip1, tip2), lbl


def draw_active_stroke(
    scene: Scene,
    mob,
    canon_col: str,
    canon_w: float,
    hi_col: str | None = None,
    run_time: float = 0.85,
    settle_time: float = 0.35,
    extra_after=None,
) -> None:
    """Animate stroke creation with active highlight and settle to canonical weight/color."""
    tok = load_tokens()
    hi = str(tok["colors"]["accent"] if hi_col is None else hi_col)
    delta = float(tok["strokes"]["active_highlight_delta"])
    mob.set_stroke(color=hi, width=canon_w + delta)
    scene.play(Create(mob), run_time=run_time)
    anims = [mob.animate.set_stroke(color=canon_col, width=canon_w)] + ([extra_after] if extra_after is not None else [])
    scene.play(*anims, run_time=settle_time)


def build_compass_arc(spec: dict, coords: dict, mm_pt: Callable[[float, float], np.ndarray], scale: float) -> Arc:
    """Build a 2H continuous compass swing arc from `verified.json` arc spec."""
    tok = load_tokens()
    centre_mm = tuple(coords[spec["centre"]])
    from_mm = tuple(coords[spec["from"]])
    to_mm = tuple(coords[spec["to"]])
    ang_from = math.atan2(from_mm[1] - centre_mm[1], from_mm[0] - centre_mm[0])
    ang_to = math.atan2(to_mm[1] - centre_mm[1], to_mm[0] - centre_mm[0])
    return Arc(
        radius=float(spec["radius"]) * scale,
        start_angle=ang_from,
        angle=ang_to - ang_from,
        arc_center=mm_pt(*centre_mm),
        stroke_width=float(tok["strokes"]["two_h"]),
        color=str(tok["colors"]["two_h"]),
    )


def format_given_summary(verified: dict) -> str:
    """Format a compact GIVEN summary block from verified.json."""
    if "given_lines" in verified:
        hdr = f"GIVEN ({verified['exercise']} {format_question_label(verified['question'])})"
        return "\n".join([hdr, *[str(ln) for ln in verified["given_lines"]]])
    g = verified["given"]
    ends = verified.get("ends", ["a", "b"])
    p1_cap, p2_cap = str(ends[0]).upper(), str(ends[1]).upper()
    lines = [f"GIVEN ({verified['exercise']} {format_question_label(verified['question'])})"]
    if "TL" in g:
        lines.append(f"TL = {g['TL']} mm")
    if "theta" in g:
        lines.append(f"θ = {g['theta']}° to HP")
    if "phi" in g:
        lines.append(f"φ = {g['phi']}° to VP")
    if "alpha" in g:
        lines.append(f"α = {g['alpha']}° (FV)")
    if "beta" in g:
        lines.append(f"β = {g['beta']}° (TV)")
    if "FV" in g:
        lines.append(f"FV = {g['FV']} mm")
    if "TV" in g:
        lines.append(f"TV = {g['TV']} mm")
    if "dx" in g:
        lines.append(f"End proj = {g['dx']} mm")
    if "A" in g:
        a_info = g["A"]
        z = a_info.get("z", 0)
        y = a_info.get("y", 0)
        if z == 0 and y == 0:
            lines.append(f"{p1_cap}: in HP and in VP")
        else:
            z_str = "in HP" if z == 0 else (f"{abs(z)} mm above HP" if z > 0 else f"{abs(z)} mm below HP")
            y_str = "in VP" if y == 0 else (f"{abs(y)} mm in front of VP" if y > 0 else f"{abs(y)} mm behind VP")
            lines.append(f"{p1_cap}: {z_str},")
            lines.append(f"   {y_str}")
    if "B" in g:
        b_info = g["B"]
        b_parts: list[str] = []
        if "z" in b_info:
            bz = b_info["z"]
            b_parts.append("in HP" if bz == 0 else (f"{abs(bz)} mm above HP" if bz > 0 else f"{abs(bz)} mm below HP"))
        if "y" in b_info:
            by = b_info["y"]
            b_parts.append("in VP" if by == 0 else (f"{abs(by)} mm in front of VP" if by > 0 else f"{abs(by)} mm behind VP"))
        if len(b_parts) == 2:
            lines.append(f"{p2_cap}: {b_parts[0]},")
            lines.append(f"   {b_parts[1]}")
        elif len(b_parts) == 1:
            lines.append(f"{p2_cap}: {b_parts[0]}")
    return "\n".join(lines)


def format_result_lines(verified: dict) -> list[str]:
    """Format RESULT lines with B's HP/VP position grouped cleanly like GIVEN."""
    raw = list(verified["result_lines"])
    if verified.get("kind") == "points":
        return raw
    ends = verified.get("ends", ["a", "b"])
    p2_low, p2_cap = str(ends[1]).lower(), str(ends[1]).upper()
    prefix = f"{p2_low}:"
    out: list[str] = []
    i = 0
    while i < len(raw):
        cur = raw[i]
        if i + 1 < len(raw) and cur.lower().startswith(prefix) and raw[i + 1].lower().startswith(prefix):
            z_part = cur.split(":", 1)[1].strip()
            y_part = raw[i + 1].split(":", 1)[1].strip()
            out.append(f"{p2_cap}: {z_part},")
            out.append(f"   {y_part}")
            i += 2
        elif cur.startswith(prefix):
            out.append(f"{p2_cap}:" + cur[len(prefix):])
            i += 1
        else:
            out.append(cur)
            i += 1
    return out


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
    return math.hypot(max(0.0, ax0 - px, px - ax1), max(0.0, ay0 - py, py - ay1))


def _point_to_seg_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    vx, vy = x2 - x1, y2 - y1
    denom = vx * vx + vy * vy
    if denom < 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * vx + (py - y1) * vy) / denom))
    return math.hypot(px - (x1 + t * vx), py - (y1 + t * vy))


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
    edges = ((ax0, ay0, ax1, ay0), (ax1, ay0, ax1, ay1), (ax1, ay1, ax0, ay1), (ax0, ay1, ax0, ay0))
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
        p0, p1 = mob.get_start()[:2], mob.get_end()[:2]
        segs.append((float(p0[0]), float(p0[1]), float(p1[0]), float(p1[1])))
    elif isinstance(mob, Arc):
        n = 64
        pts = [mob.point_from_proportion(k / n)[:2] for k in range(n + 1)]
        for k in range(n):
            segs.append((float(pts[k][0]), float(pts[k][1]), float(pts[k + 1][0]), float(pts[k + 1][1])))
    elif isinstance(mob, Triangle):
        verts = mob.get_vertices()
        for k in range(len(verts)):
            p0, p1 = verts[k][:2], verts[(k + 1) % len(verts)][:2]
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


def segment_to_segment_dist(
    ax1: float, ay1: float, ax2: float, ay2: float,
    bx1: float, by1: float, bx2: float, by2: float,
) -> float:
    """Minimum 2D Euclidean distance between two line segments."""
    if _segments_intersect(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2):
        return 0.0
    return min(
        _point_to_seg_dist(ax1, ay1, bx1, by1, bx2, by2),
        _point_to_seg_dist(ax2, ay2, bx1, by1, bx2, by2),
        _point_to_seg_dist(bx1, by1, ax1, ay1, ax2, ay2),
        _point_to_seg_dist(bx2, by2, ax1, ay1, ax2, ay2),
    )


def polyline_min_dist_mm(
    segs_a: list[tuple[float, float, float, float]],
    segs_b: list[tuple[float, float, float, float]],
    scale: float,
) -> float:
    """Minimum 2D distance in mm between two sampled polylines."""
    if not segs_a or not segs_b:
        return float("inf")
    best = float("inf")
    for ax1, ay1, ax2, ay2 in segs_a:
        for bx1, by1, bx2, by2 in segs_b:
            d = segment_to_segment_dist(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2)
            if d == 0.0:
                return 0.0
            if d < best:
                best = d
    return best / scale


def find_arc_end_warnings(
    vertices_mm: dict[str, tuple[float, float]],
    sweeps_deg: dict[str, float],
    radii_map: dict[str, float],
    line_segs_mm: dict[str, tuple[float, float, float, float]],
    own_lines: dict[str, set[str]],
    warn_dist_mm: float,
) -> list[dict[str, object]]:
    """Return WARNING dicts for any arc endpoint within warn_dist_mm of a foreign line crossing."""
    warns: list[dict[str, object]] = []
    for k, r in radii_map.items():
        vx, vy = vertices_mm[k]
        sw_deg = sweeps_deg[k]
        own = own_lines.get(k, set())
        endpoints = (
            ("start", (vx + r, vy)),
            ("end", (vx + r * math.cos(math.radians(sw_deg)), vy + r * math.sin(math.radians(sw_deg)))),
        )
        for end_name, (px, py) in endpoints:
            for lk, (x1, y1, x2, y2) in line_segs_mm.items():
                if lk in own:
                    continue
                d = _point_to_seg_dist(px, py, x1, y1, x2, y2)
                if d < warn_dist_mm:
                    warns.append(
                        {
                            "arc": k,
                            "end": end_name,
                            "line": lk,
                            "dist_mm": round(d, 3),
                            "threshold_mm": warn_dist_mm,
                            "point_mm": [round(px, 2), round(py, 2)],
                        }
                    )
    return warns


def resolve_angle_arcs(
    problem_id: str,
    tok: dict,
    c_ap: tuple[float, float],
    c_a: tuple[float, float],
    pt_ap: np.ndarray,
    pt_a: np.ndarray,
    theta_deg: float,
    phi_deg: float,
    alpha_deg: float,
    beta_deg: float,
    scale: float,
    line_segs_mm: dict[str, tuple[float, float, float, float]] | None = None,
    own_lines: dict[str, set[str]] | None = None,
) -> tuple[dict[str, float], dict[str, Arc], dict[str, list[tuple[float, float, float, float]]], dict]:
    """Read precomputed arc radii from core/arc_radii.json (no search at render time)."""
    col, sw, ang_tok = tok["colors"], tok["strokes"], tok["angles"]
    warn_dist_mm = float(ang_tok.get("arc_end_foreign_warn_mm", 1.5))
    all_radii = load_arc_radii()
    if problem_id not in all_radii:
        raise RuntimeError(f"No precomputed arc radii for {problem_id} in core/arc_radii.json; run tools/solve_arcs.py")
    rec = all_radii[problem_id]
    rmap = {sym: float(rec[key]) for key, sym in ANGLE_KEY_TO_SYMBOL.items()}

    arcs = {
        "θ": Arc(radius=rmap["θ"] * scale, start_angle=0.0, angle=math.radians(theta_deg), arc_center=pt_ap, stroke_width=float(sw["two_h"]), color=str(col["angle"])),
        "φ": Arc(radius=rmap["φ"] * scale, start_angle=0.0, angle=math.radians(phi_deg), arc_center=pt_a, stroke_width=float(sw["two_h"]), color=str(col["angle"])),
        "α": Arc(radius=rmap["α"] * scale, start_angle=0.0, angle=math.radians(alpha_deg), arc_center=pt_ap, stroke_width=float(sw["two_h"]), color=str(col["accent"])),
        "β": Arc(radius=rmap["β"] * scale, start_angle=0.0, angle=math.radians(beta_deg), arc_center=pt_a, stroke_width=float(sw["two_h"]), color=str(col["accent"])),
    }
    segs = {k: extract_segments_from_mobject(a) for k, a in arcs.items()}
    names = list(segs.keys())
    min_gap = float("inf")
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            min_gap = min(min_gap, polyline_min_dist_mm(segs[names[i]], segs[names[j]], scale))

    vertices_mm = {"θ": c_ap, "φ": c_a, "α": c_ap, "β": c_a}
    sweeps_deg = {"θ": theta_deg, "φ": phi_deg, "α": alpha_deg, "β": beta_deg}
    warns = find_arc_end_warnings(vertices_mm, sweeps_deg, rmap, line_segs_mm or {}, own_lines or {}, warn_dist_mm)
    info = {
        "source": "arc_radii.json",
        "radii_mm": rmap,
        "min_arc_gap_mm": round(min_gap, 3),
        "score": rec.get("score", {}),
        "warnings": warns,
    }
    return rmap, arcs, segs, info


def prepare_ex4_bundle(verified: dict, mm_pt: Callable[[float, float], np.ndarray], scale: float) -> dict:
    """Build all static Manim geometry objects and angle specs for an Ex.4 line problem."""
    tok = load_tokens()
    col, sw, lay = tok["colors"], tok["strokes"], tok["layout"]
    p1, p2 = verified.get("ends", ["a", "b"])
    k_ap, k_bp, k_a, k_b = f"{p1}'", f"{p2}'", p1, p2
    k_b1p, k_b1, k_b2p, k_b2 = f"{p2}1'", f"{p2}1", f"{p2}2'", f"{p2}2"
    coords, derived, loci, arcs_spec = verified["coordinates_mm_xy_relative"], verified["derived"], verified["loci"], verified["arcs"]
    c_ap, c_bp, c_a, c_b = tuple(coords[k_ap]), tuple(coords[k_bp]), tuple(coords[k_a]), tuple(coords[k_b])
    c_b1p, c_b1, c_b2p, c_b2 = tuple(coords[k_b1p]), tuple(coords[k_b1]), tuple(coords[k_b2p]), tuple(coords[k_b2])
    pt_ap, pt_bp, pt_a, pt_b = mm_pt(*c_ap), mm_pt(*c_bp), mm_pt(*c_a), mm_pt(*c_b)
    pt_b1p, pt_b1, pt_b2p, pt_b2 = mm_pt(*c_b1p), mm_pt(*c_b1), mm_pt(*c_b2p), mm_pt(*c_b2)

    extent = verified["layout"]["extent_mm"]
    xmax_mm, ymax_mm, ymin_mm = float(extent["xmax"]), float(extent["ymax"]), float(extent["ymin"])
    xy_max_x = max(float(lay["xy_max_x_min_mm"]), xmax_mm + float(lay["xy_max_x_extra_mm"]))
    ref_max_x = max(float(lay["ref_max_x_min_mm"]), xmax_mm + float(lay["ref_max_x_extra_mm"]))
    locus_max_x = ref_max_x

    xy_left, xy_right = mm_pt(float(lay["xy_min_x_mm"]), 0.0), mm_pt(xy_max_x, 0.0)
    xy_line = Line(xy_left, xy_right, stroke_width=float(sw["xy"]), color=str(col["xy"]))
    proj_a = Line(mm_pt(c_ap[0], max(ymax_mm + 10.0, 45.0)), mm_pt(c_a[0], min(ymin_mm - 10.0, -45.0)), stroke_width=float(sw["two_h"]), color=str(col["two_h"]))
    has_ref_ap, has_ref_a = abs(c_ap[1]) > 0.1, abs(c_a[1]) > 0.1
    ref_ap = Line(pt_ap, mm_pt(ref_max_x, c_ap[1]), stroke_width=float(sw["two_h"]), color=str(col["two_h"]))
    ref_a = Line(pt_a, mm_pt(ref_max_x, c_a[1]), stroke_width=float(sw["two_h"]), color=str(col["two_h"]))
    tl_fv = Line(pt_ap, pt_b1p, stroke_width=float(sw["two_h"]), color=str(col["two_h"]))
    tl_tv = Line(pt_a, pt_b2, stroke_width=float(sw["two_h"]), color=str(col["two_h"]))

    locus_bp_name, locus_b_name = f"Locus of {k_bp}", f"Locus of {k_b}"
    locus_bp_y, locus_b_y = float(loci[locus_bp_name]["y"]), float(loci[locus_b_name]["y"])
    locus_bp_line = make_dash_dot_line(mm_pt(float(tok["locus"]["left_extent_mm"]), locus_bp_y), mm_pt(locus_max_x, locus_bp_y))
    locus_b_line = make_dash_dot_line(mm_pt(float(tok["locus"]["left_extent_mm"]), locus_b_y), mm_pt(locus_max_x, locus_b_y))
    proj_b1 = Line(pt_b1p, pt_b1, stroke_width=float(sw["two_h"]), color=str(col["two_h"]))
    proj_b2 = Line(pt_b2, pt_b2p, stroke_width=float(sw["two_h"]), color=str(col["two_h"]))
    compass_arcs = [build_compass_arc(s, coords, mm_pt, scale) for s in arcs_spec]
    fv_faint = Line(pt_ap, pt_bp, stroke_width=float(sw["two_h"]), color=str(col["two_h"]))
    tv_faint = Line(pt_a, pt_b, stroke_width=float(sw["two_h"]), color=str(col["two_h"]))
    proj_b_end = Line(pt_bp, pt_b, stroke_width=float(sw["two_h"]), color=str(col["two_h"]))

    sign_fv = 1.0 if (c_bp[1] - c_ap[1]) >= 0 else -1.0
    sign_tv = -1.0 if (c_b[1] - c_a[1]) <= 0 else 1.0
    theta_deg, phi_deg = sign_fv * float(derived["theta"]), sign_tv * float(derived["phi"])
    alpha_deg, beta_deg = sign_fv * float(derived["alpha"]), sign_tv * float(derived["beta"])
    line_segs_mm = {
        "xy": (float(lay["xy_min_x_mm"]), 0.0, xy_max_x, 0.0),
        "proj_a": (c_ap[0], max(ymax_mm + 10.0, 45.0), c_a[0], min(ymin_mm - 10.0, -45.0)),
        "tl_fv": (*c_ap, *c_b1p),
        "tl_tv": (*c_a, *c_b2),
        "locus_bp": (float(tok["locus"]["left_extent_mm"]), locus_bp_y, locus_max_x, locus_bp_y),
        "locus_b": (float(tok["locus"]["left_extent_mm"]), locus_b_y, locus_max_x, locus_b_y),
        "proj_b1": (*c_b1p, *c_b1),
        "proj_b2": (*c_b2, *c_b2p),
        "fv_faint": (*c_ap, *c_bp),
        "tv_faint": (*c_a, *c_b),
        "proj_b_end": (*c_bp, *c_b),
    }
    if has_ref_ap:
        line_segs_mm["ref_ap"] = (*c_ap, ref_max_x, c_ap[1])
    if has_ref_a:
        line_segs_mm["ref_a"] = (*c_a, ref_max_x, c_a[1])
    own_lines = {
        "θ": {"tl_fv", "proj_a", "ref_ap" if has_ref_ap else "xy"},
        "φ": {"tl_tv", "proj_a", "ref_a" if has_ref_a else "xy"},
        "α": {"fv_faint", "proj_a", "ref_ap" if has_ref_ap else "xy"},
        "β": {"tv_faint", "proj_a", "ref_a" if has_ref_a else "xy"},
    }
    radii_map, arcs_map, arc_segs, stagger_info = resolve_angle_arcs(
        str(verified["id"]), tok, c_ap, c_a, pt_ap, pt_a, theta_deg, phi_deg, alpha_deg, beta_deg, scale,
        line_segs_mm=line_segs_mm, own_lines=own_lines,
    )
    arc_theta, arc_phi, arc_alpha, arc_beta = arcs_map["θ"], arcs_map["φ"], arcs_map["α"], arcs_map["β"]
    r_th, r_ph, r_al, r_be = radii_map["θ"], radii_map["φ"], radii_map["α"], radii_map["β"]

    angle_specs = {
        "θ": {"vertex_mm": c_ap, "r_mm": r_th, "start_deg": 0.0, "sweep_deg": theta_deg},
        "φ": {"vertex_mm": c_a, "r_mm": r_ph, "start_deg": 0.0, "sweep_deg": phi_deg},
        "α": {"vertex_mm": c_ap, "r_mm": r_al, "start_deg": 0.0, "sweep_deg": alpha_deg},
        "β": {"vertex_mm": c_a, "r_mm": r_be, "start_deg": 0.0, "sweep_deg": beta_deg},
    }
    future_mobs = [xy_line, proj_a, tl_fv, tl_tv, locus_bp_line, locus_b_line, proj_b1, proj_b2, *compass_arcs, fv_faint, tv_faint, proj_b_end, arc_theta, arc_phi, arc_alpha, arc_beta]
    if has_ref_ap:
        future_mobs.append(ref_ap)
    if has_ref_a:
        future_mobs.append(ref_a)
    future_stroke_segs = [s for m in future_mobs for s in extract_segments_from_mobject(m)]
    return {
        "keys": (k_ap, k_bp, k_a, k_b, k_b1p, k_b1, k_b2p, k_b2),
        "coords": coords, "derived": derived, "arcs_spec": arcs_spec,
        "c": {"ap": c_ap, "bp": c_bp, "a": c_a, "b": c_b, "b1p": c_b1p, "b1": c_b1, "b2p": c_b2p, "b2": c_b2},
        "pt": {"ap": pt_ap, "bp": pt_bp, "a": pt_a, "b": pt_b, "b1p": pt_b1p, "b1": pt_b1, "b2p": pt_b2p, "b2": pt_b2},
        "spans": {"ymax": ymax_mm, "ymin": ymin_mm, "ref_max_x": ref_max_x, "locus_max_x": locus_max_x},
        "has_ref": {"ap": has_ref_ap, "a": has_ref_a},
        "mobs": {"xy_left": xy_left, "xy_right": xy_right, "xy_line": xy_line, "proj_a": proj_a, "ref_ap": ref_ap, "ref_a": ref_a, "tl_fv": tl_fv, "tl_tv": tl_tv, "locus_bp_line": locus_bp_line, "locus_b_line": locus_b_line, "proj_b1": proj_b1, "proj_b2": proj_b2, "compass_arcs": compass_arcs, "fv_faint": fv_faint, "tv_faint": tv_faint, "proj_b_end": proj_b_end, "arc_theta": arc_theta, "arc_phi": arc_phi, "arc_alpha": arc_alpha, "arc_beta": arc_beta},
        "loci": {"bp_name": locus_bp_name, "b_name": locus_b_name, "bp_y": locus_bp_y, "b_y": locus_b_y},
        "angles": {"theta": theta_deg, "phi": phi_deg, "alpha": alpha_deg, "beta": beta_deg, "r_theta": r_th, "r_phi": r_ph, "r_alpha": r_al, "r_beta": r_be, "r1": r_th, "r2": r_al},
        "stagger_info": stagger_info,
        "angle_specs": angle_specs,
        "arc_segs": arc_segs,
        "future_stroke_segs": future_stroke_segs,
    }

