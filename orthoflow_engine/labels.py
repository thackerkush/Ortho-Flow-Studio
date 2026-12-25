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
    tol_deg: float = 2.0,
) -> dict[str, object] | None:
    """SECTOR CONTAINMENT: return violation if anchor_mm lies outside [0, sweep] extended by ±tol_deg."""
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
    if not (-tol_deg - 1e-6 <= signed_ang <= abs_sweep + tol_deg + 1e-6):
        return {
            "label": label_name,
            "signed_angle_deg": round(signed_ang, 2),
            "sweep_deg": round(sweep_deg, 2),
            "label_side_tolerance_deg": tol_deg,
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

    # Stage (a): full text inside the sector in radial band (r_mm, band_max)
    stage_a_cands: list[tuple[float, float, float, float]] = []
    target_r_a = min(r_mm + bisector_off_mm, 0.5 * (r_mm + band_max))
    band_rs = sorted(
        (r_mm + 0.5 * step for step in range(3, max(4, int((band_max - r_mm) * 2)) + 1) if r_mm + 0.5 * step < band_max),
        key=lambda rr: abs(rr - target_r_a),
    )
    frac_options = (0.50, 0.42, 0.58, 0.34, 0.66, 0.25, 0.75, 0.16, 0.84)
    for rr in band_rs:
        for frac in frac_options:
            ang = math.radians(start_deg + frac * sweep_deg)
            pt_mm = (vx + rr * math.cos(ang), vy + rr * math.sin(ang))
            stage_a_cands.append((*pt_mm, abs(frac - 0.50), abs(rr - target_r_a)))

    # Stage (b): full text inside the sector INSIDE the arc radius (6.0 <= rr < r_mm)
    inner_rs = sorted(
        (r_mm - 0.5 * step for step in range(3, max(4, int((r_mm - 6.0) * 2)) + 1) if r_mm - 0.5 * step >= 6.0),
        key=lambda rr: abs((r_mm - rr) - bisector_off_mm),
    )
    stage_b_cands: list[tuple[float, float, float, float]] = []
    for rr in inner_rs:
        for frac in frac_options:
            ang = math.radians(start_deg + frac * sweep_deg)
            pt_mm = (vx + rr * math.cos(ang), vy + rr * math.sin(ang))
            stage_b_cands.append((*pt_mm, abs(frac - 0.50), abs((r_mm - rr) - bisector_off_mm)))

    # Stage (c): symbol-only inside the sector (given angles only; band outward then inside arc)
    stage_c_cands = list(stage_a_cands) + list(stage_b_cands)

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
    enforce_assoc: bool = False,
    own_keys: tuple[str, ...] = (),
    partner_end_mm: tuple[float, float] | None = None,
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

    def is_seg_lbl_clear(cand: Text, anchor_mm: tuple[float, float], allow_in_arc: bool = False) -> bool:
        c_pos = cand.get_center()
        if abs(c_pos[0]) + cand.width * 0.5 > 6.6 or abs(c_pos[1]) + cand.height * 0.5 > 3.7:
            return False
        if not allow_in_arc and check_angle_semantic("__view_label__", anchor_mm, angle_specs):
            return False
        if aabb_to_segments_mm(cand, all_segs, scale) < (2.0 if enforce_assoc else 2.2):
            return False
        for _, other_lbl in labels_tracked:
            if bbox_clearance_units(cand, other_lbl) / scale < (2.0 if enforce_assoc else 2.2):
                return False
        for dot_mob in exported_dots.values():
            if bbox_clearance_units(cand, dot_mob) / scale < 2.0:
                return False
        for ui_mob in ui_mobs:
            if bbox_clearance_units(cand, ui_mob) / scale < 2.0:
                return False
        return True

    if enforce_assoc:
        from .geometry import _segments_intersect

        active_own = next((k for k in own_keys if k in strokes_tracked), None)
        own_segs = extract_segments_from_mobject(strokes_tracked[active_own][0]) if active_own else []
        other_segs: list[tuple[float, float, float, float]] = []
        tagged_keys = ("fv_hb", "fv_faint", "tv_hb", "tv_faint", "tl_fv", "tl_tv")
        other_tagged_segs: list[tuple[float, float, float, float]] = []
        for skey, (smob, _) in strokes_tracked.items():
            if skey in own_keys:
                continue
            segs_k = extract_segments_from_mobject(smob)
            other_segs.extend(segs_k)
            if skey in tagged_keys:
                other_tagged_segs.extend(segs_k)
        partner_side = 0.0
        if partner_end_mm is not None:
            partner_side = dx * (partner_end_mm[1] - y1) - dy * (partner_end_mm[0] - x1)

        def _closest_u(px: float, py: float, seg_list: list[tuple[float, float, float, float]] = own_segs) -> tuple[float, float, float]:
            bx, by, bd = 0.0, 0.0, float("inf")
            for sx1, sy1, sx2, sy2 in seg_list:
                vx, vy = sx2 - sx1, sy2 - sy1
                d2 = vx * vx + vy * vy
                tt = 0.0 if d2 < 1e-12 else max(0.0, min(1.0, ((px - sx1) * vx + (py - sy1) * vy) / d2))
                cx_, cy_ = sx1 + tt * vx, sy1 + tt * vy
                d_ = math.hypot(px - cx_, py - cy_)
                if d_ < bd:
                    bx, by, bd = cx_, cy_, d_
            return bx, by, bd

        t_assoc = (0.58, 0.60, 0.65, 0.50, 0.70, 0.62, 0.68, 0.72, 0.75, 0.42, 0.78, 0.80, 0.85, 0.34, 0.25, 0.90)
        off_assoc = (3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.5, 9.0)
        min_partner_margin_mm = 2.0
        probe = make_text(label_text, font_size=font_size, color=color)
        tiers: list[list[tuple[tuple[float, float, float], tuple[float, float]]]] = [[], [], []]
        tiers_relaxed: list[list[tuple[tuple[float, float, float], tuple[float, float]]]] = [[], [], []]
        for allow_in_arc in (False, True):
            if allow_in_arc and (tiers[0] or tiers[1]):
                break
            for side in (prefer_sign, -prefer_sign):
                for off_mm in off_assoc:
                    for t in t_assoc:
                        cx_mm = x1 + t * dx + side * off_mm * nx
                        cy_mm = y1 + t * dy + side * off_mm * ny
                        probe.move_to(mm_pt(cx_mm, cy_mm))
                        if not is_seg_lbl_clear(probe, (cx_mm, cy_mm), allow_in_arc=allow_in_arc):
                            continue
                        lc = probe.get_center()
                        lx_u, ly_u = float(lc[0]), float(lc[1])
                        if own_segs:
                            nx_u, ny_u, d_u = _closest_u(lx_u, ly_u)
                            d_own = d_u / scale
                            if d_own > 10.0:
                                continue
                            if any(_segments_intersect(lx_u, ly_u, nx_u, ny_u, *os) for os in other_segs):
                                continue
                        else:
                            d_own = off_mm
                        margin_ok = True
                        if other_tagged_segs:
                            _, _, d_other_u = _closest_u(lx_u, ly_u, other_tagged_segs)
                            margin_ok = (d_other_u / scale - d_own) >= min_partner_margin_mm - 1e-6
                        lbl_side = dx * (cy_mm - y1) - dy * (cx_mm - x1)
                        away_ok = (abs(partner_side) <= 1e-6) or (lbl_side * partner_side <= 0)
                        score = (round(d_own, 3), round(abs(t - 0.58), 3), round(off_mm, 3))
                        target = tiers if margin_ok else tiers_relaxed
                        if allow_in_arc:
                            target[2].append((score, (cx_mm, cy_mm)))
                        elif away_ok:
                            target[0].append((score, (cx_mm, cy_mm)))
                        else:
                            target[1].append((score, (cx_mm, cy_mm)))
        for tier in (*tiers, *tiers_relaxed):
            if tier:
                tier.sort(key=lambda x: x[0])
                bx, by = tier[0][1]
                return probe.move_to(mm_pt(bx, by)), None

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

    cand = make_text(label_text, font_size=fs_eff if (fs_eff := font_size) else 14, color=color).move_to(
        mm_pt(x1 + 0.55 * dx + prefer_sign * 18.0 * nx, y1 + 0.55 * dy + prefer_sign * 18.0 * ny)
    )
    return cand, Line(mid_anchor, cand.get_center(), stroke_width=sw_2h, color=color)


def place_point_label_smart(
    label_name: str,
    dot_mm: tuple[float, float],
    mm_pt: Callable[[float, float], np.ndarray],
    scale: float,
    faint_segs: list[tuple[float, float, float, float]],
    thick_segs: list[tuple[float, float, float, float]],
    labels_tracked: list[tuple[str, Text]],
    dot_mob: object,
    preferred_offset_mm: tuple[float, float] = (5.0, 5.0),
    font_size: int | None = None,
    tight_cell_notes: list[dict[str, object]] | None = None,
    cell_x_bounds_mm: tuple[float, float] | None = None,
    problem_id: str = "",
    maskable_strokes: dict[str, list[tuple[float, float, float, float]]] | None = None,
    non_maskable_faint_segs: list[tuple[float, float, float, float]] | None = None,
) -> tuple[Text, object | None]:
    """Place a point label via tight-cell tiers (POINT labels only):

    Tier 0: >= 2.0 mm from ALL strokes, labels, and dot.
    Tier 1: >= point_label_tight_clearance_mm (1.4 mm) from FAINT strokes only (still >= 2.0 mm from thick/labels/dot).
    Tier 2: shrink label down to point_label_min_scale (0.85) with Tier 1 clearance.
    Tier 3: masked label — allow overlapping ONLY faint 2H construction strokes (projectors/baselines/compass arcs),
            with a background-coloured mask rectangle (1.0 mm padding), preferring least masked stroke length.
    Returns `(label_mob, mask_rect_or_None)`.
    """
    from manim import DL, Rectangle, UR
    from .geometry import _segments_intersect
    from .qc import clipped_length_in_aabb, is_maskable_faint_stroke

    tok = load_tokens()
    fs = int(tok["font"]["sizes"]["point_label"] if font_size is None else font_size)
    std_clr = float(tok["layout"]["label_clearance_min_mm"])
    tight_clr = float(tok["layout"].get("point_label_tight_clearance_mm", 1.4))
    min_scale = float(tok["layout"].get("point_label_min_scale", 0.85))
    col_txt = str(tok["colors"]["text"])
    bg_col = str(tok["colors"]["sheet_bg"])

    vx, vy = dot_mm
    cands_mm: list[tuple[float, float]] = [(vx + preferred_offset_mm[0], vy + preferred_offset_mm[1])]
    for dy in (4.0, 5.0, 6.0, 3.5, 6.5, -4.0, -5.0, -6.0, -3.5, -6.5):
        for dx in (-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, -5.0, 6.0, -6.0):
            pt = (vx + dx, vy + dy)
            if math.hypot(dx, dy) <= 9.5:
                cands_mm.append(pt)

    # Filter out any non-incident crossing strokes from line of sight check
    all_check_segs = faint_segs + thick_segs + list(non_maskable_faint_segs or [])
    dot_pt_u = mm_pt(vx, vy)
    non_inc_segs = [
        s for s in all_check_segs
        if min(math.hypot(dot_pt_u[0] - s[0], dot_pt_u[1] - s[1]), math.hypot(dot_pt_u[0] - s[2], dot_pt_u[1] - s[3])) > 0.5 * scale
    ]

    def _valid(cand: Text, cx_mm: float, cy_mm: float, faint_req: float) -> tuple[bool, float]:
        if cell_x_bounds_mm is not None:
            if not (cell_x_bounds_mm[0] <= cx_mm <= cell_x_bounds_mm[1]):
                return False, 0.0
        # Bounding-box edge to dot <= 10.0 mm
        d_dot = bbox_clearance_units(cand, dot_mob) / scale
        if d_dot > 10.0 or d_dot < 0.8:
            return False, 0.0
        lc = cand.get_center()
        lx_u, ly_u = float(lc[0]), float(lc[1])
        dx_u, dy_u = float(dot_pt_u[0]), float(dot_pt_u[1])
        if any(_segments_intersect(dx_u, dy_u, lx_u, ly_u, *s) for s in non_inc_segs):
            return False, 0.0
        if thick_segs and aabb_to_segments_mm(cand, thick_segs, scale) < std_clr:
            return False, 0.0
        d_faint = aabb_to_segments_mm(cand, faint_segs, scale) if faint_segs else 99.0
        if d_faint < faint_req:
            return False, 0.0
        for _, ol in labels_tracked:
            if bbox_clearance_units(cand, ol) / scale < std_clr:
                return False, 0.0
        return True, d_faint

    def _search(lbl_scale: float, faint_req: float) -> tuple[Text, float] | None:
        best: tuple[tuple[float, float], Text, float] | None = None
        for cx_mm, cy_mm in cands_mm:
            cand = make_text(label_name, font_size=fs, color=col_txt)
            if lbl_scale < 1.0 - 1e-6:
                cand.scale(lbl_scale)
            cand.move_to(mm_pt(cx_mm, cy_mm))
            ok, d_faint = _valid(cand, cx_mm, cy_mm, faint_req)
            if not ok:
                continue
            pref_d = math.hypot(cx_mm - (vx + preferred_offset_mm[0]), cy_mm - (vy + preferred_offset_mm[1]))
            key = (-round(d_faint, 3), round(pref_d, 3))
            if best is None or key < best[0]:
                best = (key, cand, d_faint)
        return (best[1], best[2]) if best is not None else None

    # Tier 0: standard 2.0 mm clearance, scale 1.0
    hit = _search(1.0, std_clr)
    if hit is not None:
        return hit[0], None

    # Tier 1: tight 1.4 mm from faint strokes only, scale 1.0
    hit = _search(1.0, tight_clr)
    if hit is not None:
        if tight_cell_notes is not None:
            tight_cell_notes.append(
                {
                    "problem_id": problem_id,
                    "label": label_name,
                    "tier": 1,
                    "label_scale": 1.0,
                    "faint_clearance_mm": round(hit[1], 3),
                    "reason": "tight_cell_faint_clearance",
                }
            )
        return hit[0], None

    # Tier 2: shrink label down to min_scale (0.85), tight 1.4 mm from faint strokes only
    for sc in (0.95, 0.90, min_scale):
        if sc < min_scale - 1e-6:
            continue
        hit = _search(sc, tight_clr)
        if hit is not None:
            if tight_cell_notes is not None:
                tight_cell_notes.append(
                    {
                        "problem_id": problem_id,
                        "label": label_name,
                        "tier": 2,
                        "label_scale": round(sc, 2),
                        "faint_clearance_mm": round(hit[1], 3),
                        "reason": "tight_cell_scaled_and_faint_clearance",
                    }
                )
            return hit[0], None

    # Tier 3: masked label (overlap ONLY faint 2H construction strokes, background rect with 1.0 mm padding)
    pad_u = 1.0 * scale
    maskable_dict = {
        k: segs for k, segs in (maskable_strokes or {}).items()
        if is_maskable_faint_stroke(k) and segs
    }
    best_t3: tuple[tuple[float, float], Text, float, list[str]] | None = None
    for lbl_sc in (1.0, 0.95, 0.90, min_scale):
        if lbl_sc < min_scale - 1e-6:
            continue
        for cx_mm, cy_mm in cands_mm:
            if cell_x_bounds_mm is not None and not (cell_x_bounds_mm[0] <= cx_mm <= cell_x_bounds_mm[1]):
                continue
            cand = make_text(label_name, font_size=fs, color=col_txt)
            if lbl_sc < 1.0 - 1e-6:
                cand.scale(lbl_sc)
            cand.move_to(mm_pt(cx_mm, cy_mm))
            d_dot = bbox_clearance_units(cand, dot_mob) / scale
            if d_dot > 10.0 or d_dot < 0.8:
                continue
            if thick_segs and aabb_to_segments_mm(cand, thick_segs, scale) < std_clr:
                continue
            if non_maskable_faint_segs and aabb_to_segments_mm(cand, non_maskable_faint_segs, scale) < tight_clr:
                continue
            if any(bbox_clearance_units(cand, ol) / scale < std_clr for _, ol in labels_tracked):
                continue
            dl = cand.get_corner(DL)
            ur = cand.get_corner(UR)
            ax0, ay0 = float(dl[0]) - pad_u, float(dl[1]) - pad_u
            ax1, ay1 = float(ur[0]) + pad_u, float(ur[1]) + pad_u
            total_len_mm = 0.0
            masked_keys: list[str] = []
            for sk, segs in maskable_dict.items():
                sk_len = sum(clipped_length_in_aabb(*s, ax0, ay0, ax1, ay1) for s in segs) / scale
                if sk_len > 1e-3 or aabb_to_segments_mm(cand, segs, scale) < std_clr:
                    masked_keys.append(sk)
                    total_len_mm += sk_len
            pref_d = math.hypot(cx_mm - (vx + preferred_offset_mm[0]), cy_mm - (vy + preferred_offset_mm[1]))
            key = (round(total_len_mm, 3), round(pref_d, 3))
            if best_t3 is None or key < best_t3[0]:
                best_t3 = (key, cand, total_len_mm, masked_keys)
        if best_t3 is not None and lbl_sc == 1.0:
            break

    if best_t3 is not None:
        _, chosen, masked_len_mm, masked_keys = best_t3
        z_mask = int(tok["layout"]["z_order"]["halo_labels"]) - 1
        z_lbl = int(tok["layout"]["z_order"]["halo_labels"])
        mask_rect = Rectangle(
            width=chosen.width + 2.0 * pad_u,
            height=chosen.height + 2.0 * pad_u,
            fill_color=bg_col,
            fill_opacity=1.0,
            stroke_width=0.0,
        ).move_to(chosen.get_center()).set_z_index(z_mask)
        chosen.set_z_index(z_lbl)
        if tight_cell_notes is not None:
            tight_cell_notes.append(
                {
                    "problem_id": problem_id,
                    "label": label_name,
                    "tier": 3,
                    "label_scale": 1.0,
                    "masked_strokes": sorted(masked_keys),
                    "masked_length_mm": round(masked_len_mm, 3),
                    "has_mask": True,
                    "reason": "masked_label",
                }
            )
        return chosen, mask_rect

    # Fallback (should not happen)
    fallback = make_text(label_name, font_size=fs, color=col_txt).scale(min_scale).move_to(
        mm_pt(vx + preferred_offset_mm[0], vy + preferred_offset_mm[1])
    )
    if tight_cell_notes is not None:
        tight_cell_notes.append(
            {
                "problem_id": problem_id,
                "label": label_name,
                "tier": -1,
                "label_scale": round(min_scale, 2),
                "has_mask": False,
                "reason": "tight_cell_exhausted",
            }
        )
    return fallback, None
