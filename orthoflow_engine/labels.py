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


def check_label_side(
    label_name: str,
    anchor_mm: tuple[float, float],
    spec: dict[str, object],
    wedge_margin_deg: float = 8.0,
) -> dict[str, object] | None:
    """Return a violation dict if anchor_mm is not on the arc's sweep side or extended wedge."""
    vx, vy = spec["vertex_mm"]  # type: ignore[misc]
    start_deg = float(spec["start_deg"])  # type: ignore[arg-type]
    sweep_deg = float(spec["sweep_deg"])  # type: ignore[arg-type]
    dx, dy = anchor_mm[0] - vx, anchor_mm[1] - vy
    if math.hypot(dx, dy) < 1e-9:
        return {"label": label_name, "reason": "at_vertex", "signed_angle_deg": 0.0}
    s_rad = math.radians(start_deg)
    ux = dx * math.cos(s_rad) + dy * math.sin(s_rad)
    vy_rot = -dx * math.sin(s_rad) + dy * math.cos(s_rad)
    sign = 1.0 if sweep_deg >= 0 else -1.0
    signed_ang = sign * math.degrees(math.atan2(vy_rot, ux))
    abs_sweep = abs(sweep_deg)
    on_sweep_halfplane = signed_ang >= -1e-6
    in_extended_wedge = (-wedge_margin_deg - 1e-6) <= signed_ang <= (abs_sweep + wedge_margin_deg + 1e-6)
    if not (on_sweep_halfplane or in_extended_wedge):
        return {
            "label": label_name,
            "signed_angle_deg": round(signed_ang, 2),
            "sweep_deg": round(sweep_deg, 2),
            "wedge_margin_deg": wedge_margin_deg,
        }
    return None


def check_angle_semantic(
    label_name: str,
    anchor_mm: tuple[float, float],
    angle_specs: dict[str, dict[str, object]],
) -> list[dict[str, object]]:
    """Return semantic violations if anchor_mm lies inside another angle arc's sector AND radius."""
    ax, ay = anchor_mm
    own_spec = angle_specs.get(label_name)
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
        if own_spec is not None:
            ovx, ovy = own_spec["vertex_mm"]  # type: ignore[misc]
            own_r = float(own_spec["r_mm"])  # type: ignore[arg-type]
            if math.hypot(vx - ovx, vy - ovy) < 1e-3 and r_mm > own_r + 1e-6:
                if dist < 0.5 * (own_r + r_mm):
                    continue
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
    arc_segs_by_name: dict[str, list[tuple[float, float, float, float]]] | None = None,
    is_given: bool | None = None,
    placement_violations: list[dict[str, object]] | None = None,
) -> tuple[Text, None]:
    """Place an angle label via cascade (a) wedge band -> (b) outer side -> (c) given symbol fallback -> (d) violation."""
    tok = load_tokens()
    fs = int(tok["font"]["sizes"]["angle_label"] if font_size is None else font_size)
    min_clr = float(tok["layout"]["label_clearance_min_mm"])
    max_arc_dist_mm = float(tok["angles"]["max_label_arc_dist_mm"])
    side_tol_deg = float(tok["angles"]["label_side_tolerance_deg"])
    bisector_off_mm = float(tok["angles"]["label_bisector_offset_mm"])

    given_flag = is_given if is_given is not None else bool(fallback_text and fallback_text != label_text)

    vx, vy = vertex_mm
    own_spec = angle_specs.get(angle_name, {"vertex_mm": vertex_mm, "r_mm": r_mm, "start_deg": start_deg, "sweep_deg": sweep_deg})
    own_arc_segs = extract_segments_from_mobject(own_arc)
    own_arc_set = set(own_arc_segs)
    other_segs = [s for s in future_stroke_segs if s not in own_arc_set]
    other_arc_segs = {
        k: segs for k, segs in (arc_segs_by_name or {}).items() if k != angle_name and segs
    }

    def is_clear(cand: Text, anchor_mm: tuple[float, float], check_segs: list[tuple[float, float, float, float]]) -> bool:
        if check_label_side(angle_name, anchor_mm, own_spec, side_tol_deg) is not None:
            return False
        if check_angle_semantic(angle_name, anchor_mm, angle_specs):
            return False
        if aabb_to_segments_mm(cand, check_segs, scale) < min_clr:
            return False
        for _, other_lbl in labels_tracked:
            if bbox_clearance_units(cand, other_lbl) / scale < min_clr:
                return False
        return True

    sign_y = 1.0 if sweep_deg >= 0 else -1.0
    abs_sweep = abs(sweep_deg)
    other_outer = [
        float(sp["r_mm"])
        for ok, sp in angle_specs.items()
        if ok != angle_name
        and math.hypot(float(sp["vertex_mm"][0]) - vx, float(sp["vertex_mm"][1]) - vy) < 1e-3  # type: ignore[index]
        and float(sp["sweep_deg"]) * sweep_deg > 0  # type: ignore[arg-type]
        and float(sp["r_mm"]) > r_mm + 1e-6  # type: ignore[arg-type]
    ]
    band_max = min(other_outer) if other_outer else r_mm + 12.0

    # Stage (a): inside the wedge [0, sweep] in radial band (r_mm, band_max)
    stage_a_cands: list[tuple[float, float, float, float]] = []
    target_r_a = min(r_mm + bisector_off_mm, 0.5 * (r_mm + band_max))
    band_rs = sorted(
        (r_mm + 0.5 * step for step in range(3, max(4, int((band_max - r_mm) * 2)) + 1) if r_mm + 0.5 * step < band_max),
        key=lambda rr: abs(rr - target_r_a),
    )
    frac_options = (0.50, 0.44, 0.56, 0.36, 0.64, 0.28, 0.72, 0.18, 0.82, 0.10, 0.90)
    for rr in band_rs:
        for frac in frac_options:
            ang = math.radians(start_deg + frac * sweep_deg)
            pt_mm = (vx + rr * math.cos(ang), vy + rr * math.sin(ang))
            stage_a_cands.append((*pt_mm, abs(frac - 0.50), abs(rr - target_r_a)))

    # Stage (b): outer side of own arc (r > r_mm), still on the arc's side of the baseline (within side_tol_deg)
    stage_b_cands: list[tuple[float, float, float, float]] = []
    outer_rs = sorted(
        (r_mm + 0.5 * step for step in range(1, 22)),
        key=lambda rr: abs(rr - (r_mm + bisector_off_mm)),
    )
    deg_offsets: list[float] = []
    for d_off in range(3, 176, 3):
        deg_offsets.append(float(d_off))
    deg_offsets.sort(key=lambda d: (0 if d <= abs_sweep + side_tol_deg else 1, abs(d - 0.5 * abs_sweep)))
    for d_off in (0.0, -side_tol_deg):
        if -side_tol_deg - 1e-6 <= d_off <= 0.0:
            deg_offsets.append(d_off)
    for rr in outer_rs:
        for d_off in deg_offsets:
            ang = math.radians(start_deg + sign_y * d_off)
            pt_mm = (vx + rr * math.cos(ang), vy + rr * math.sin(ang))
            if check_label_side(angle_name, pt_mm, own_spec, side_tol_deg) is None:
                stage_b_cands.append((*pt_mm, abs(d_off - 0.5 * abs_sweep) / max(abs_sweep, 1.0), abs(rr - (r_mm + bisector_off_mm))))

    # Stage (c): inside the wedge (both outer band and inner zone) for given-only symbol fallback
    inner_rs = sorted(
        (r_mm - 0.5 * step for step in range(3, max(4, int((r_mm - 6.0) * 2)) + 1) if r_mm - 0.5 * step >= 6.0),
        key=lambda rr: abs((r_mm - rr) - bisector_off_mm),
    )
    stage_c_cands = list(stage_a_cands)
    for rr in inner_rs:
        for frac in frac_options:
            ang = math.radians(start_deg + frac * sweep_deg)
            pt_mm = (vx + rr * math.cos(ang), vy + rr * math.sin(ang))
            stage_c_cands.append((*pt_mm, abs(frac - 0.50), abs(r_mm - rr)))

    def try_place(txt: str, cands: list[tuple[float, float, float, float]]) -> Text | None:
        best_cand: Text | None = None
        best_key: tuple[float, float, float, float] | None = None
        for cx_mm, cy_mm, ang_pen, rad_pen in cands:
            cand = make_text(txt, font_size=fs, color=color).move_to(mm_pt(cx_mm, cy_mm))
            if not is_clear(cand, (cx_mm, cy_mm), other_segs):
                continue
            d_all = aabb_to_segments_mm(cand, future_stroke_segs, scale)
            if d_all < min_clr:
                continue
            d_own = aabb_to_segments_mm(cand, own_arc_segs, scale)
            d_oth = min((aabb_to_segments_mm(cand, segs, scale) for segs in other_arc_segs.values()), default=float("inf"))
            if d_own > max_arc_dist_mm or d_own >= d_oth:
                continue
            key = (round(ang_pen, 3), round(rad_pen, 3), round(d_own, 3), -round(d_all, 3))
            if best_key is None or key < best_key:
                best_key = key
                best_cand = cand
        return best_cand

    # Cascade: (a) -> (b) -> (c) (given only) -> (d) violation
    placed_a = try_place(label_text, stage_a_cands)
    if placed_a is not None:
        return placed_a, None

    placed_b = try_place(label_text, stage_b_cands)
    if placed_b is not None:
        return placed_b, None

    if given_flag:
        fb_txt = fallback_text or angle_name
        angle_label_fallbacks.append({"label": angle_name, "problem_id": str(problem_id)})
        placed_c = try_place(fb_txt, stage_c_cands)
        if placed_c is not None:
            return placed_c, None
        chosen_text = fb_txt
    else:
        chosen_text = label_text

    if placement_violations is not None:
        placement_violations.append({"label": angle_name, "problem_id": str(problem_id), "text": chosen_text, "reason": "cascade_exhausted"})

    fallback_pool = stage_c_cands or stage_b_cands or [(vx + r_mm, vy + sign_y * 2.0, 0.0, 0.0)]
    best_cand = make_text(chosen_text, font_size=fs, color=color).move_to(mm_pt(fallback_pool[0][0], fallback_pool[0][1]))
    best_score = -1e9
    for cx_mm, cy_mm, ang_pen, rad_pen in fallback_pool:
        cand = make_text(chosen_text, font_size=fs, color=color).move_to(mm_pt(cx_mm, cy_mm))
        if check_label_side(angle_name, (cx_mm, cy_mm), own_spec, side_tol_deg) is not None:
            continue
        if check_angle_semantic(angle_name, (cx_mm, cy_mm), angle_specs):
            continue
        d_seg = aabb_to_segments_mm(cand, future_stroke_segs, scale)
        d_lbl = min((bbox_clearance_units(cand, ol) / scale for _, ol in labels_tracked), default=99.0)
        d_own = aabb_to_segments_mm(cand, own_arc_segs, scale)
        score = min(d_seg, d_lbl) - 0.1 * d_own - 0.5 * ang_pen - 0.05 * rad_pen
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
