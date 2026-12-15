"""Smart label placement and semantic angle-sector checks for OrthoFlow."""

from __future__ import annotations

import math
from typing import Callable

import numpy as np
from manim import Arc, Line, Text

from .geometry import (
    aabb_to_segments_mm,
    bbox_clearance_units,
    extract_segments_from_mobject,
    make_text,
)
from .tokens import load_tokens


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
        dx, dy = ax - vx, ay - vy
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
    future_stroke_segs: list[tuple[float, float, float, float]],
    angle_specs: dict[str, dict[str, object]],
    labels_tracked: list[tuple[str, Text]],
    problem_id: str,
    angle_label_fallbacks: list[dict[str, str]],
    font_size: int | None = None,
    fallback_text: str | None = None,
) -> tuple[Text, None]:
    """Place an angle label with NO leaders, trying full form first and falling back to symbol."""
    tok = load_tokens()
    fs = int(tok["font"]["sizes"]["angle_label"] if font_size is None else font_size)
    min_clr = float(tok["layout"]["label_clearance_min_mm"])

    vx, vy = vertex_mm
    own_arc_segs = set(extract_segments_from_mobject(own_arc))
    other_segs = [s for s in future_stroke_segs if s not in own_arc_segs]

    def is_clear(cand: Text, anchor_mm: tuple[float, float], check_segs: list[tuple[float, float, float, float]]) -> bool:
        if check_angle_semantic(angle_name, anchor_mm, angle_specs):
            return False
        if aabb_to_segments_mm(cand, check_segs, scale) < min_clr:
            return False
        for _, other_lbl in labels_tracked:
            if bbox_clearance_units(cand, other_lbl) / scale < min_clr:
                return False
        return True

    sign_y = 1.0 if sweep_deg >= 0 else -1.0
    candidates_mm: list[tuple[float, float]] = []
    candidate_radii = [r_mm + dr for dr in (5.5, 8.5, 11.5, -7.5, -10.5) if r_mm + dr >= 8.0]
    for extra_r in (40.5, 42.5, 44.5, 47.0, 52.0):
        if extra_r > r_mm + 11.5:
            candidate_radii.append(extra_r)
    for rr in candidate_radii:
        for frac in (0.50, 0.36, 0.66, 0.25, 0.78):
            ang = math.radians(start_deg + frac * sweep_deg)
            candidates_mm.append((vx + rr * math.cos(ang), vy + rr * math.sin(ang)))
    for opp_r in (max(11.0, r_mm * 0.50), 15.0, 21.0, 27.0):
        for frac in (0.45, 0.30, 0.62):
            ang = math.radians(-(start_deg + frac * sweep_deg))
            candidates_mm.append((vx + opp_r * math.cos(ang), vy + opp_r * math.sin(ang)))
    for dx_p in (13.5, 18.0, 24.0, 30.0):
        candidates_mm.append((vx + dx_p, vy - sign_y * 5.2))
        candidates_mm.append((vx + dx_p, vy + sign_y * 5.8))

    def try_place(txt: str) -> Text | None:
        for cx_mm, cy_mm in candidates_mm:
            cand = make_text(txt, font_size=fs, color=color).move_to(mm_pt(cx_mm, cy_mm))
            if is_clear(cand, (cx_mm, cy_mm), other_segs) and aabb_to_segments_mm(cand, future_stroke_segs, scale) >= min_clr:
                return cand
        return None

    placed = try_place(label_text)
    if placed is not None:
        return placed, None

    chosen_text = label_text
    if fallback_text and fallback_text != label_text:
        angle_label_fallbacks.append({"label": angle_name, "problem_id": str(problem_id)})
        chosen_text = fallback_text
        placed_fb = try_place(chosen_text)
        if placed_fb is not None:
            return placed_fb, None

    best_cand = make_text(chosen_text, font_size=fs, color=color).move_to(mm_pt(vx + 16.0, vy - sign_y * 5.2))
    best_score = -1.0
    for cx_mm, cy_mm in candidates_mm:
        cand = make_text(chosen_text, font_size=fs, color=color).move_to(mm_pt(cx_mm, cy_mm))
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
    label_text: str,
    color: str,
    p1_mm: tuple[float, float],
    p2_mm: tuple[float, float],
    mm_pt: Callable[[float, float], np.ndarray],
    scale: float,
    future_stroke_segs: list[tuple[float, float, float, float]],
    strokes_tracked: dict[str, tuple[object, str | None]],
    angle_specs: dict[str, dict[str, object]],
    labels_tracked: list[tuple[str, Text]],
    exported_dots: dict[str, object],
    ui_mobs: tuple[object, ...],
    font_size: int = 14,
    prefer_sign: float = 1.0,
) -> tuple[Text, Line | None]:
    """Place a view/TL label along a segment with >=2 mm clearance and outside angle sectors."""
    tok = load_tokens()
    sw_2h = float(tok["strokes"]["two_h"])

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
        for ui_mob in ui_mobs:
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
                    return cand, Line(seg_anchor, end_pt, stroke_width=sw_2h, color=color)

    cand = make_text(label_text, font_size=font_size, color=color).move_to(
        mm_pt(x1 + 0.55 * dx + prefer_sign * 18.0 * nx, y1 + 0.55 * dy + prefer_sign * 18.0 * ny)
    )
    return cand, Line(mid_anchor, cand.get_center(), stroke_width=sw_2h, color=color)
