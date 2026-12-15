"""OrthoFlow mm-unit label placement engine, 0.6 mm halos, auto-fit, and curved leaders."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Literal

import numpy as np
from manim import LEFT, Line, Text, Triangle, VGroup, VMobject

from .qc import (
    aabb_to_segments_mm,
    bbox_clearance_units,
    check_angle_semantic,
    extract_segments_from_mobject,
)

CORE_DIR = Path(__file__).resolve().parents[1]
STYLE_TOKENS = json.loads((CORE_DIR / "style_tokens.json").read_text(encoding="utf-8"))

LabelKind = Literal["point", "angle", "line", "locus", "dim"]

PRIORITY_ORDER: dict[str, int] = {
    "locus": 0,
    "point": 1,
    "angle": 2,
    "line": 3,
    "dim": 4,
}


@dataclass
class LabelSpec:
    """Declarative specification for a drafting label."""

    text: str
    anchor: tuple[float, float]
    kind: LabelKind
    visible_from_step: str = "B1"
    fade_at_step: str | None = None
    locked: bool = False
    color: str = STYLE_TOKENS["colors"]["text"]
    font_size: int = 14
    incident_dirs_mm: tuple[tuple[float, float], ...] = ()
    arc_r_mm: float = 9.0
    start_deg: float = 0.0
    sweep_deg: float = 30.0
    p2_mm: tuple[float, float] | None = None
    own_arc: object | None = None


def apply_halo(mob: Text, scale: float, halo_mm: float | None = None) -> Text:
    """Apply a 0.6 mm white background stroke halo to a non-locked label."""
    h_mm = float(STYLE_TOKENS.get("halo_mm", 0.6) if halo_mm is None else halo_mm)
    stroke_w = max(1.5, h_mm * float(scale) * 100.0)
    mob.set_stroke("#FFFFFF", width=stroke_w, background=True)
    return mob


def compute_autofit_transform(
    extent_mm: dict[str, float],
    locked_locus_specs: list[LabelSpec] | None = None,
    drawing_zone: tuple[float, float, float, float] = (-3.85, -3.50, 3.65, 3.50),
    margin_frac: float = 0.10,
    max_scale: float | None = None,
) -> tuple[float, float, float, Callable[[float, float], np.ndarray], Callable[[np.ndarray], tuple[float, float]]]:
    """Auto-scale drawing to fill ``drawing_zone`` with 10% margin including locked locus labels."""
    xmin = float(extent_mm.get("xmin", 0.0))
    xmax = float(extent_mm.get("xmax", 80.0))
    ymin = float(extent_mm.get("ymin", -60.0))
    ymax = float(extent_mm.get("ymax", 60.0))

    if locked_locus_specs:
        for spec in locked_locus_specs:
            lx, ly = spec.anchor
            est_w_mm = max(18.0, len(spec.text) * 2.15)
            xmin = min(xmin, lx)
            xmax = max(xmax, lx + est_w_mm)
            ymin = min(ymin, ly - 3.0)
            ymax = max(ymax, ly + 3.0)

    span_x = max(20.0, xmax - xmin)
    span_y = max(20.0, ymax - ymin)

    zx0, zy0, zx1, zy1 = drawing_zone
    avail_w = (zx1 - zx0) * (1.0 - 2.0 * margin_frac)
    avail_h = (zy1 - zy0) * (1.0 - 2.0 * margin_frac)
    auto_scale = min(avail_w / span_x, avail_h / span_y)
    scale = min(auto_scale, float(max_scale)) if max_scale is not None else auto_scale

    z_cx = 0.5 * (zx0 + zx1)
    z_cy = 0.5 * (zy0 + zy1)
    x0 = round(z_cx - 0.5 * (xmin + xmax) * scale, 4)
    xy_y = round(z_cy - 0.5 * (ymin + ymax) * scale, 4)

    def mm_pt(x_mm: float, y_mm: float) -> np.ndarray:
        return np.array([x0 + x_mm * scale, xy_y + y_mm * scale, 0.0])

    def pt_to_mm(pt_scene: np.ndarray) -> tuple[float, float]:
        return (float((pt_scene[0] - x0) / scale), float((pt_scene[1] - xy_y) / scale))

    return scale, x0, xy_y, mm_pt, pt_to_mm


def _make_label_mob(text: str, font_size: int, color: str) -> Text:
    return Text(text, font=STYLE_TOKENS["font"]["family"], font_size=font_size, color=color)


def _score_candidate(
    cand: Text,
    anchor_mm: tuple[float, float],
    spec: LabelSpec,
    scale: float,
    check_segs: list[tuple[float, float, float, float]],
    placed_mobs: list[tuple[str, object]],
    dots_mobs: list[object],
    ui_mobs: list[object],
    angle_specs: dict[str, dict[str, object]],
) -> float:
    """Score a label candidate in mm-units (0.0 means completely clear)."""
    score = 0.0
    pos = cand.get_center()
    hw, hh = cand.width * 0.5, cand.height * 0.5
    if abs(pos[0]) + hw > 6.68 or abs(pos[1]) + hh > 3.76:
        score += 1000.0

    for ui_mob in ui_mobs:
        if ui_mob is not None and bbox_clearance_units(cand, ui_mob) / scale < 1.5:
            score += 500.0

    if spec.kind == "angle":
        if check_angle_semantic(spec.text, anchor_mm, angle_specs):
            score += 400.0
    else:
        if check_angle_semantic("__non_angle__", anchor_mm, angle_specs):
            score += 200.0

    seg_dist = aabb_to_segments_mm(cand, check_segs, scale)
    if seg_dist < 1.5:
        score += 100.0 + (1.5 - seg_dist) * 20.0

    for _, other_mob in placed_mobs:
        d_mm = bbox_clearance_units(cand, other_mob) / scale
        if d_mm < 1.5:
            score += 150.0 + (1.5 - d_mm) * 20.0

    for dot_mob in dots_mobs:
        if dot_mob is not None:
            d_mm = bbox_clearance_units(cand, dot_mob) / scale
            if d_mm < 1.5:
                score += 120.0 + (1.5 - d_mm) * 20.0

    return score


def _point_candidates(spec: LabelSpec) -> list[tuple[float, float]]:
    ax, ay = spec.anchor
    angles: list[float] = []
    if spec.incident_dirs_mm:
        sx = sum(dx for dx, _ in spec.incident_dirs_mm)
        sy = sum(dy for _, dy in spec.incident_dirs_mm)
        if math.hypot(sx, sy) > 1e-6:
            angles.append(math.degrees(math.atan2(-sy, -sx)))
    for k in range(8):
        ang = k * 45.0
        if not angles or min(abs(((ang - angles[0] + 180) % 360) - 180), 360) > 15.0:
            angles.append(ang)
    cands: list[tuple[float, float]] = []
    for dist_mm in (4.0, 7.0):
        for deg in angles:
            rad = math.radians(deg)
            cands.append((ax + dist_mm * math.cos(rad), ay + dist_mm * math.sin(rad)))
    return cands


def _angle_candidates(spec: LabelSpec) -> list[tuple[float, float]]:
    vx, vy = spec.anchor
    mid_deg = spec.start_deg + 0.5 * spec.sweep_deg
    mid_rad = math.radians(mid_deg)
    cands = [
        (vx + (spec.arc_r_mm + 5.0) * math.cos(mid_rad), vy + (spec.arc_r_mm + 5.0) * math.sin(mid_rad)),
        (vx + (spec.arc_r_mm + 10.0) * math.cos(mid_rad), vy + (spec.arc_r_mm + 10.0) * math.sin(mid_rad)),
    ]
    for k in range(8):
        rad = math.radians(k * 45.0)
        for dist_mm in (4.0, 7.0, 10.0):
            cands.append((vx + (spec.arc_r_mm + dist_mm) * math.cos(rad), vy + (spec.arc_r_mm + dist_mm) * math.sin(rad)))
    return cands


def _line_candidates(spec: LabelSpec) -> list[tuple[float, float]]:
    x1, y1 = spec.anchor
    x2, y2 = spec.p2_mm if spec.p2_mm is not None else (x1 + 20.0, y1)
    dx, dy = x2 - x1, y2 - y1
    seg_len = math.hypot(dx, dy)
    ux, uy = (1.0, 0.0) if seg_len < 1e-6 else (dx / seg_len, dy / seg_len)
    nx, ny = -uy, ux
    cands: list[tuple[float, float]] = []
    for t in (0.50, 0.38, 0.62, 0.72):
        for off_mm in (3.0, 5.0, 7.5):
            for side in (1.0, -1.0):
                cands.append((x1 + t * dx + side * off_mm * nx, y1 + t * dy + side * off_mm * ny))
    mx, my = 0.5 * (x1 + x2), 0.5 * (y1 + y2)
    for dist_mm in (4.0, 7.0):
        for k in range(8):
            rad = math.radians(k * 45.0)
            cands.append((mx + dist_mm * math.cos(rad), my + dist_mm * math.sin(rad)))
    return cands


def _build_curved_leader(
    spec: LabelSpec,
    cand_center: np.ndarray,
    mm_pt: Callable[[float, float], np.ndarray],
    scale: float,
    all_segs: list[tuple[float, float, float, float]],
    placed_mobs: list[tuple[str, object]],
    ui_mobs: list[object],
) -> VGroup:
    """Build a quadratic Bezier curved leader with ~2 mm solid arrowhead touching the angle arc."""
    vx, vy = spec.anchor
    mid_rad = math.radians(spec.start_deg + 0.5 * spec.sweep_deg)
    p0 = mm_pt(vx + spec.arc_r_mm * math.cos(mid_rad), vy + spec.arc_r_mm * math.sin(mid_rad))
    vec = cand_center - p0
    dist = float(np.linalg.norm(vec[:2]))
    unit = np.array([1.0, 0.0, 0.0]) if dist < 1e-6 else vec / dist
    p2 = cand_center - unit * (0.14)
    normal = np.array([-unit[1], unit[0], 0.0])
    curv = float(STYLE_TOKENS["leader"]["curvature"])
    arrow_mm = float(STYLE_TOKENS["leader"]["arrowhead_mm"])

    best_curve: VMobject | None = None
    best_overlap = float("inf")
    for bulge_sign in (1.0, -1.0):
        p1 = 0.5 * (p0 + p2) + normal * (bulge_sign * curv * dist)
        pts = [
            ((1 - t) ** 2) * p0 + 2 * (1 - t) * t * p1 + (t ** 2) * p2
            for t in np.linspace(0.0, 1.0, 20)
        ]
        curve = VMobject(stroke_width=1.5, color=spec.color)
        curve.set_points_as_corners(pts)
        curve_segs = [(float(pts[i][0]), float(pts[i][1]), float(pts[i + 1][0]), float(pts[i + 1][1])) for i in range(19)]
        overlap_count = 0.0
        for _, m in placed_mobs:
            if aabb_to_segments_mm(m, curve_segs, scale) < 1.0:
                overlap_count += 1.0
        for u in ui_mobs:
            if u is not None and aabb_to_segments_mm(u, curve_segs, scale) < 1.0:
                overlap_count += 2.0
        if overlap_count < best_overlap:
            best_overlap = overlap_count
            best_curve = curve
        if overlap_count == 0.0:
            break

    assert best_curve is not None
    tangent = p1 - p0
    t_norm = float(np.linalg.norm(tangent[:2]))
    t_dir = unit if t_norm < 1e-6 else tangent / t_norm
    arrow_h = arrow_mm * scale
    tip = Triangle(fill_color=spec.color, fill_opacity=1.0, stroke_width=0.0)
    tip.scale_to_fit_height(max(0.06, arrow_h))
    tip.rotate(math.atan2(-t_dir[1], -t_dir[0]) - math.pi / 2.0)
    tip.move_to(p0 + t_dir * (0.5 * max(0.06, arrow_h)))
    return VGroup(best_curve, tip)


def place_labels(
    specs: list[LabelSpec],
    mm_pt: Callable[[float, float], np.ndarray],
    scale: float,
    all_segments: list[tuple[float, float, float, float]],
    dots_mobs: list[object] | None = None,
    ui_mobs: list[object] | None = None,
    angle_specs: dict[str, dict[str, object]] | None = None,
) -> tuple[dict[str, Text], dict[str, VGroup], dict[str, int]]:
    """Place all labels by priority, apply 0.6 mm white halos, and return (labels, leaders, stats)."""
    z_order = STYLE_TOKENS["layout"]["z_order"]
    ordered = sorted(specs, key=lambda s: (0 if s.locked else 1, PRIORITY_ORDER.get(s.kind, 9)))

    placed_dict: dict[str, Text] = {}
    placed_list: list[tuple[str, object]] = []
    leaders: dict[str, VGroup] = {}
    dots = dots_mobs or []
    uis = ui_mobs or []
    a_specs = angle_specs or {}
    angle_leaders_count = 0

    for spec in ordered:
        mob = _make_label_mob(spec.text, spec.font_size, spec.color)
        if spec.locked or spec.kind == "locus":
            mob.move_to(mm_pt(*spec.anchor), aligned_edge=LEFT)
            mob.set_z_index(int(z_order["locus_labels"]))
            placed_dict[spec.text] = mob
            placed_list.append((spec.text, mob))
            continue

        if spec.kind == "point":
            cands = _point_candidates(spec)
        elif spec.kind == "angle":
            cands = _angle_candidates(spec)
        elif spec.kind == "line":
            cands = _line_candidates(spec)
        else:
            cands = [spec.anchor]

        check_segs = all_segments
        if spec.kind == "angle" and spec.own_arc is not None:
            own_set = set(extract_segments_from_mobject(spec.own_arc))
            check_segs = [s for s in all_segments if s not in own_set]

        best_mob = mob.copy().move_to(mm_pt(*cands[0]))
        best_score = float("inf")
        for cx, cy in cands:
            cand = mob.copy().move_to(mm_pt(cx, cy))
            sc = _score_candidate(cand, (cx, cy), spec, scale, check_segs, placed_list, dots, uis, a_specs)
            if sc < best_score:
                best_score = sc
                best_mob = cand
            if sc == 0.0:
                break

        if best_score > 0.0 and spec.kind == "angle":
            leader = _build_curved_leader(spec, best_mob.get_center(), mm_pt, scale, all_segments, placed_list, uis)
            leaders[spec.text] = leader
            angle_leaders_count += 1

        apply_halo(best_mob, scale)
        best_mob.set_z_index(int(z_order["halo_labels"]))
        placed_dict[spec.text] = best_mob
        placed_list.append((spec.text, best_mob))

    return placed_dict, leaders, {"angle_leaders_count": angle_leaders_count}
