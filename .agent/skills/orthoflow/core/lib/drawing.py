"""OrthoFlow BIS SP-46 drawing primitives and smart label placement."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from manim import Arc, Dot, Line, Rectangle, Text, Triangle, VGroup

from .qc import (
    aabb_to_segments_mm,
    bbox_clearance_units,
    check_angle_semantic,
    extract_segments_from_mobject,
)

CORE_DIR = Path(__file__).resolve().parents[1]
STYLE_TOKENS = json.loads((CORE_DIR / "style_tokens.json").read_text(encoding="utf-8"))

FONT_SANS: str = STYLE_TOKENS["font"]["family"]
COLOR_HB: str = STYLE_TOKENS["colors"]["hb"]
COLOR_2H: str = STYLE_TOKENS["colors"]["two_h"]
COLOR_XY: str = STYLE_TOKENS["colors"]["xy"]
COLOR_LOCUS: str = STYLE_TOKENS["colors"]["locus"]
COLOR_TEXT: str = STYLE_TOKENS["colors"]["text"]
STROKE_2H: float = float(STYLE_TOKENS["strokes"]["two_h"])


def make_text(
    content: str,
    font_size: int = 16,
    color: str = COLOR_TEXT,
    **kwargs,
) -> Text:
    """Create upright single-stroke sans-serif Text (no italics, no LaTeX)."""
    return Text(content, font=FONT_SANS, font_size=font_size, color=color, **kwargs)


def make_dash_dot_line(
    start: np.ndarray,
    end: np.ndarray,
    stroke_width: float = STROKE_2H,
    color: str = COLOR_LOCUS,
    dash_len: float | None = None,
    dot_len: float | None = None,
    gap_len: float | None = None,
) -> VGroup:
    """Build a BIS SP-46 thin dash-dot line segment group."""
    pat = STYLE_TOKENS["strokes"]["dash_dot_pattern"]
    d_len = float(pat["dash_len"] if dash_len is None else dash_len)
    pt_len = float(pat["dot_len"] if dot_len is None else dot_len)
    g_len = float(pat["gap_len"] if gap_len is None else gap_len)

    vec = end - start
    total = float(np.linalg.norm(vec))
    if total < 1e-6:
        return VGroup()
    unit = vec / total
    group = VGroup()
    pos = 0.0
    draw_dash = True
    while pos < total - 1e-6:
        seg_len = d_len if draw_dash else pt_len
        seg_end = min(pos + seg_len, total)
        p0 = start + unit * pos
        p1 = start + unit * seg_end
        group.add(Line(p0, p1, stroke_width=stroke_width, color=color))
        pos = seg_end + g_len
        draw_dash = not draw_dash
    return group


def make_dot_marker(
    pt: np.ndarray,
    fill_color: str,
    radius: float | None = None,
    stroke_width: float | None = None,
    stroke_color: str = COLOR_HB,
) -> Dot:
    """Create an ADTW circular point marker with crisp HB rim stroke."""
    r = float(STYLE_TOKENS["radii"]["dot_default"] if radius is None else radius)
    sw = float(STYLE_TOKENS["strokes"]["point_rim"] if stroke_width is None else stroke_width)
    return Dot(
        point=pt,
        radius=r,
        color=fill_color,
        fill_color=fill_color,
        fill_opacity=1.0,
        stroke_width=sw,
        stroke_color=stroke_color,
    )


def make_aligned_dim(
    p1_mm: tuple[float, float],
    p2_mm: tuple[float, float],
    offset_mm: float,
    label_text: str,
    mm_pt: Callable[[float, float], np.ndarray],
    scale: float,
    t_label: float = 0.5,
    font_size: int | None = None,
) -> tuple[VGroup, Text]:
    """Create a BIS SP-46 aligned dimension (extension lines, arrowheads, rotated label)."""
    fs = int(STYLE_TOKENS["font"]["sizes"]["dim_label"] if font_size is None else font_size)
    a = mm_pt(*p1_mm)
    b = mm_pt(*p2_mm)
    d = b - a
    length = float(np.linalg.norm(d))
    if length < 1e-6:
        return VGroup(), make_text(label_text, font_size=fs)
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

    lbl = make_text(label_text, font_size=fs, color=COLOR_TEXT)
    lbl.rotate(angle)
    lbl_pos = da + (db - da) * t_label + normal * (sign * 6.4 * scale)
    lbl.move_to(lbl_pos)
    return VGroup(ext1, ext2, dim_line, tip1, tip2), lbl


def make_sheet_frame(
    scale: float,
    title_text: str = "102ES ENGINEERING GRAPHICS",
    scale_text: str = "SCALE 1:1",
    sheet_w_mm: float = 560.0,
    sheet_h_mm: float = 390.0,
) -> VGroup:
    """Create an optional Half Imperial (390x560 mm) BIS SP-46 border and 135x50 mm title block."""
    max_w, max_h = 13.7, 7.6
    w = min(sheet_w_mm * scale, max_w)
    h = min(sheet_h_mm * scale, max_h)
    outer = Rectangle(width=w, height=h, stroke_width=1.6, stroke_color=COLOR_XY, fill_opacity=0.0)
    margin = min(10.0 * scale, 0.18)
    inner = Rectangle(
        width=w - 2.0 * margin,
        height=h - 2.0 * margin,
        stroke_width=1.2,
        stroke_color=COLOR_XY,
        fill_opacity=0.0,
    )
    tb_w = min(135.0 * scale, (w - 2.0 * margin) * 0.28)
    tb_h = min(50.0 * scale, (h - 2.0 * margin) * 0.14)
    tb = Rectangle(width=tb_w, height=tb_h, stroke_width=1.2, stroke_color=COLOR_XY, fill_opacity=0.0)
    tb.move_to(np.array([(w * 0.5 - margin) - tb_w * 0.5, -(h * 0.5 - margin) + tb_h * 0.5, 0.0]))
    tb_lbl = make_text(f"{title_text}\n{scale_text}", font_size=10, color=COLOR_TEXT, line_spacing=1.15)
    if tb_lbl.width > tb_w - 0.16:
        tb_lbl.scale_to_fit_width(tb_w - 0.16)
    tb_lbl.move_to(tb.get_center())
    return VGroup(outer, inner, tb, tb_lbl)


def place_smart_label(
    label_text: str,
    color: str,
    p1_mm: tuple[float, float],
    p2_mm: tuple[float, float],
    mm_pt: Callable[[float, float], np.ndarray],
    scale: float,
    labels_tracked: list[tuple[str, object]],
    strokes_tracked: dict[str, tuple[object, str | None]],
    exported_dots: dict[str, Dot],
    ui_mobs: list[object],
    angle_specs: dict[str, dict[str, object]],
    future_stroke_segs: list[tuple[float, float, float, float]] | None = None,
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

    all_segs: list[tuple[float, float, float, float]] = list(future_stroke_segs or [])
    for stroke_mob, _ in strokes_tracked.values():
        all_segs.extend(extract_segments_from_mobject(stroke_mob))

    def is_clear(cand: Text, anchor_mm: tuple[float, float]) -> bool:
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
        for ui_mob in ui_mobs:
            if ui_mob is not None and bbox_clearance_units(cand, ui_mob) / scale < 2.0:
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
                if is_clear(cand, (cx_mm, cy_mm)):
                    return cand, None

    mid_anchor = mm_pt(x1 + 0.55 * dx, y1 + 0.55 * dy)
    for side in (prefer_sign, -prefer_sign):
        for off_mm in (16.0, 20.0, 24.0):
            for t in (0.55, 0.70, 0.40):
                cx_mm = x1 + t * dx + side * off_mm * nx
                cy_mm = y1 + t * dy + side * off_mm * ny
                cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
                if is_clear(cand, (cx_mm, cy_mm)):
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


def place_angle_label_smart(
    angle_name: str,
    label_text: str,
    color: str,
    vertex_mm: tuple[float, float],
    r_mm: float,
    start_deg: float,
    sweep_deg: float,
    own_arc: Arc,
    mm_pt: Callable[[float, float], np.ndarray],
    scale: float,
    labels_tracked: list[tuple[str, object]],
    angle_specs: dict[str, dict[str, object]],
    future_stroke_segs: list[tuple[float, float, float, float]] | None = None,
    font_size: int = 14,
) -> tuple[Text, Line | None]:
    """Place an angle label outside other sectors and >=2 mm from strokes/labels, using a leader if needed."""
    vx, vy = vertex_mm
    mid_deg = start_deg + 0.5 * sweep_deg
    mid_rad = math.radians(mid_deg)
    opp_rad = math.radians(-mid_deg)
    all_future = list(future_stroke_segs or [])
    own_arc_segs = set(extract_segments_from_mobject(own_arc))
    other_segs = [s for s in all_future if s not in own_arc_segs]

    def is_clear(cand: Text, anchor_mm: tuple[float, float], check_segs: list[tuple[float, float, float, float]]) -> bool:
        if check_angle_semantic(angle_name, anchor_mm, angle_specs):
            return False
        if aabb_to_segments_mm(cand, check_segs, scale) < 2.0:
            return False
        for _, other_lbl in labels_tracked:
            if bbox_clearance_units(cand, other_lbl) / scale < 2.0:
                return False
        return True

    candidates_mm = [
        (vx + (r_mm + 6.0) * math.cos(mid_rad), vy + (r_mm + 6.0) * math.sin(mid_rad)),
        (vx + (r_mm + 10.0) * math.cos(mid_rad), vy + (r_mm + 10.0) * math.sin(mid_rad)),
        (vx + max(11.0, r_mm * 0.55) * math.cos(opp_rad), vy + max(11.0, r_mm * 0.55) * math.sin(opp_rad)),
        (vx + (r_mm * 0.65) * math.cos(opp_rad), vy + (r_mm * 0.65) * math.sin(opp_rad)),
    ]
    for cx_mm, cy_mm in candidates_mm:
        cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
        if is_clear(cand, (cx_mm, cy_mm), other_segs) and aabb_to_segments_mm(cand, all_future, scale) >= 2.0:
            return cand, None

    sign_y = 1.0 if sweep_deg >= 0 else -1.0
    if r_mm < 30.0:
        pocket_candidates_mm = (
            [
                (vx + 28.5, vy + 22.5),
                (vx + 28.5, vy + 34.0),
                (vx + 31.5, vy + 24.5),
                (vx + 13.5, vy + 28.0),
                (vx + 48.2, vy + 10.5),
            ]
            if sign_y > 0
            else [
                (vx + 27.5, vy - 32.5),
                (vx + 24.0, vy - 28.5),
                (vx + 13.5, vy - 28.0),
                (vx + 48.2, vy - 10.5),
            ]
        )
    else:
        pocket_candidates_mm = [
            (vx + 48.2, vy + sign_y * 10.5),
            (vx + 48.2, vy + sign_y * 15.0),
            (vx + 43.0, vy + sign_y * 12.0),
            (vx + 22.0, vy - sign_y * 9.5),
        ]

    arc_anchor = mm_pt(vx + r_mm * math.cos(mid_rad), vy + r_mm * math.sin(mid_rad))
    for cx_mm, cy_mm in pocket_candidates_mm:
        cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(cx_mm, cy_mm))
        if is_clear(cand, (cx_mm, cy_mm), all_future):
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
            end_pt = (
                cand.get_center() - (direction / norm) * (max(cand.width, cand.height) * 0.55)
                if norm > 1e-6
                else cand.get_center()
            )
            return cand, Line(best_pt, end_pt, stroke_width=STROKE_2H, color=color)

    cand = make_text(label_text, font_size=font_size, color=color).move_to(mm_pt(vx + 48.2, vy + sign_y * 12.0))
    return cand, Line(arc_anchor, cand.get_center(), stroke_width=STROKE_2H, color=color)
