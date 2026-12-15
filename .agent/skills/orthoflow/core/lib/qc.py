"""OrthoFlow machine-checkable QC geometry, clearance, leader, card, instrument, and locus verification."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable

from manim import Arc, DL, Line, Triangle, UR, VGroup, VMobject

CORE_DIR = Path(__file__).resolve().parents[1]


def _load_locus_tokens() -> dict:
    return json.loads((CORE_DIR / "style_tokens.json").read_text(encoding="utf-8"))["locus"]


def bbox_clearance_units(mob_a, mob_b) -> float:
    """Compute Euclidean separation between two mobjects' 2D bounding boxes."""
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


def _segments_intersect(
    ax: float, ay: float, bx: float, by: float, cx: float, cy: float, dx: float, dy: float
) -> bool:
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
    """Extract 2D line segments from a Line, Arc, Triangle, VMobject, or VGroup."""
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
    elif isinstance(mob, VMobject) and mob.has_points():
        n = 20
        pts = [mob.point_from_proportion(k / n)[:2] for k in range(n + 1)]
        for k in range(n):
            segs.append((float(pts[k][0]), float(pts[k][1]), float(pts[k + 1][0]), float(pts[k + 1][1])))
    return segs


def aabb_to_segments_mm(mob, segments: list[tuple[float, float, float, float]], scale: float) -> float:
    """Minimum distance in mm from a mobject's bounding box to a list of stroke segments."""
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
    """Return semantic violations if ``anchor_mm`` lies inside another angle arc's sector AND radius."""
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


def check_canvas_bounds(
    mobs: Iterable[tuple[str, object]],
    x_min: float = -7.11,
    x_max: float = 7.11,
    y_min: float = -4.0,
    y_max: float = 4.0,
) -> list[dict[str, object]]:
    """Verify every named mobject fits inside the canvas bounds."""
    violations: list[dict[str, object]] = []
    for name, mob in mobs:
        if mob is None:
            continue
        x0, y0 = mob.get_corner(DL)[:2]  # type: ignore[attr-defined]
        x1, y1 = mob.get_corner(UR)[:2]  # type: ignore[attr-defined]
        if x0 < x_min - 1e-3 or x1 > x_max + 1e-3 or y0 < y_min - 1e-3 or y1 > y_max + 1e-3:
            violations.append(
                {
                    "mobject": name,
                    "bounds": [round(float(x0), 3), round(float(y0), 3), round(float(x1), 3), round(float(y1), 3)],
                    "canvas": [x_min, y_min, x_max, y_max],
                }
            )
    return violations


def check_instrument_clearance(
    active_instruments: Iterable[tuple[str, object, float]],
    ui_and_labels: Iterable[tuple[str, object]],
    scale: float,
) -> list[dict[str, object]]:
    """Check that active instruments do not overlap UI cards or visible labels."""
    violations: list[dict[str, object]] = []
    ui_list = list(ui_and_labels)
    for inst_name, inst_mob, _ in active_instruments:
        if inst_mob is None:
            continue
        for target_name, target_mob in ui_list:
            if target_mob is None:
                continue
            dist_mm = bbox_clearance_units(inst_mob, target_mob) / scale
            if dist_mm < 0.05:
                violations.append(
                    {
                        "instrument": inst_name,
                        "occludes": target_name,
                        "clearance_mm": round(dist_mm, 3),
                    }
                )
    return violations


def check_leader_crossings(
    leaders: dict[str, object],
    stroke_segments: dict[str, tuple[list[tuple[float, float, float, float]], str | None]],
) -> list[dict[str, object]]:
    """Check that no leader polyline crosses another leader or non-owner segment."""
    violations: list[dict[str, object]] = []
    leader_segs = {k: extract_segments_from_mobject(v) for k, v in leaders.items()}
    keys = list(leader_segs.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            for ax, ay, bx, by in leader_segs[keys[i]]:
                if any(_segments_intersect(ax, ay, bx, by, cx, cy, dx, dy) for cx, cy, dx, dy in leader_segs[keys[j]]):
                    violations.append({"leader_pair": [keys[i], keys[j]]})
                    break
        for skey, (segs, owner) in stroke_segments.items():
            if owner == keys[i]:
                continue
            for ax, ay, bx, by in leader_segs[keys[i]]:
                if any(_segments_intersect(ax, ay, bx, by, cx, cy, dx, dy) for cx, cy, dx, dy in segs):
                    violations.append({"leader": keys[i], "crosses_segment": skey})
                    break
    return violations


def check_locus_regression(
    locus_specs: list[dict[str, object]] | None,
    scale: float,
) -> list[dict[str, object]]:
    """Verify locus line extents and label gap match ``style_tokens.json['locus']`` within 0.5 mm."""
    if not locus_specs:
        return []
    tok = _load_locus_tokens()
    violations: list[dict[str, object]] = []
    for item in locus_specs:
        left_mm = float(item.get("left_mm", tok["left_extent_mm"]))
        if abs(left_mm - float(tok["left_extent_mm"])) > 0.5:
            violations.append({"locus": item.get("name"), "left_mm": left_mm, "expected": tok["left_extent_mm"]})
        gap_mm = float(item.get("label_gap_mm", tok["label_gap_mm"]))
        if abs(gap_mm - float(tok["label_gap_mm"])) > 0.5:
            violations.append({"locus": item.get("name"), "label_gap_mm": gap_mm, "expected": tok["label_gap_mm"]})
    return violations


def check_card_drawing_zone_overlap(
    ui_mobs: Iterable[tuple[str, object]],
    drawing_zone: tuple[float, float, float, float] = (-3.85, -3.50, 3.65, 3.50),
) -> list[dict[str, object]]:
    """Verify UI cards (z=20) sit outside the central drawing window with 0 overlap."""
    zx0, zy0, zx1, zy1 = drawing_zone
    violations: list[dict[str, object]] = []
    for card_name, card_mob in ui_mobs:
        if card_mob is None:
            continue
        cx0, cy0 = card_mob.get_corner(DL)[:2]  # type: ignore[attr-defined]
        cx1, cy1 = card_mob.get_corner(UR)[:2]  # type: ignore[attr-defined]
        if not (cx1 <= zx0 + 1e-3 or cx0 >= zx1 - 1e-3 or cy1 <= zy0 + 1e-3 or cy0 >= zy1 - 1e-3):
            violations.append(
                {
                    "card": card_name,
                    "card_bounds": [round(float(cx0), 3), round(float(cy0), 3), round(float(cx1), 3), round(float(cy1), 3)],
                    "drawing_zone": list(drawing_zone),
                }
            )
    return violations


def run_qc_checks(
    problem_id: str,
    stop_at: str,
    out_dir: Path,
    scale: float,
    pt_to_mm,
    labels_tracked: list[tuple[str, object]],
    strokes_tracked: dict[str, tuple[object, str | None]],
    angle_specs: dict[str, dict[str, object]],
    active_instruments: list[tuple[str, object, float]] | None = None,
    ui_mobs: list[tuple[str, object]] | None = None,
    leaders: dict[str, object] | None = None,
    locus_specs: list[dict[str, object]] | None = None,
    line_class_check: dict[str, list[str]] | None = None,
    result_box_corner: str = "DR",
) -> dict[str, object]:
    """Run all QC checks and write ``qc_report_<frame>.json``; raise RuntimeError on any violation."""
    min_label_label_mm = float("inf")
    label_label_violations: list[dict[str, object]] = []
    for i in range(len(labels_tracked)):
        name_i, mob_i = labels_tracked[i]
        for j in range(i + 1, len(labels_tracked)):
            name_j, mob_j = labels_tracked[j]
            dist_mm = bbox_clearance_units(mob_i, mob_j) / scale
            if dist_mm < min_label_label_mm:
                min_label_label_mm = dist_mm
            if dist_mm < 1.5:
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
            if dist_mm < 1.5:
                label_stroke_violations.append({"pair": [lbl_name, stroke_key], "clearance_mm": round(dist_mm, 3)})
    if min_label_stroke_mm == float("inf"):
        min_label_stroke_mm = 0.0

    ui_list = list(ui_mobs or [])
    label_card_violations: list[dict[str, object]] = []
    for lbl_name, lbl_mob in labels_tracked:
        if lbl_name in ("Given", "STEPS", "RESULT"):
            continue
        for card_name, card_mob in ui_list:
            if card_mob is None:
                continue
            dist_mm = bbox_clearance_units(lbl_mob, card_mob) / scale
            if dist_mm < 1.5:
                label_card_violations.append({"label": lbl_name, "card": card_name, "clearance_mm": round(dist_mm, 3)})

    card_padding_violations: list[dict[str, object]] = []
    for i in range(len(ui_list)):
        for j in range(i + 1, len(ui_list)):
            n_i, m_i = ui_list[i]
            n_j, m_j = ui_list[j]
            if m_i is None or m_j is None:
                continue
            dist_mm = bbox_clearance_units(m_i, m_j) / scale
            if dist_mm < 3.0:
                card_padding_violations.append({"cards": [n_i, n_j], "clearance_mm": round(dist_mm, 3)})

    semantic_violations: list[dict[str, object]] = []
    for lbl_name, lbl_mob in labels_tracked:
        if lbl_name in angle_specs:
            semantic_violations.extend(check_angle_semantic(lbl_name, pt_to_mm(lbl_mob.get_center()), angle_specs))  # type: ignore[attr-defined]

    inst_list = active_instruments or []
    visible_drawing_labels = [(n, m) for n, m in labels_tracked if n not in ("Given", "STEPS", "RESULT")]
    instrument_violations = check_instrument_clearance(inst_list, visible_drawing_labels, scale)
    card_zone_violations = check_card_drawing_zone_overlap(ui_list)
    bounds_targets: list[tuple[str, object]] = list(labels_tracked)
    canvas_edge_violations = check_canvas_bounds(bounds_targets)
    leader_violations = check_leader_crossings(leaders or {}, stroke_segments)
    locus_violations = check_locus_regression(locus_specs, scale)

    all_violations = (
        label_label_violations
        + label_stroke_violations
        + label_card_violations
        + card_padding_violations
        + card_zone_violations
        + semantic_violations
        + instrument_violations
        + canvas_edge_violations
        + leader_violations
        + locus_violations
    )
    safe_tag = stop_at.replace("θ", "theta").replace("φ", "phi").replace("β", "beta").replace("α", "alpha")
    report: dict[str, object] = {
        "problem_id": problem_id,
        "stop_at": stop_at,
        "label_count": len(labels_tracked),
        "min_clearance_mm": round(min(min_label_label_mm, min_label_stroke_mm), 3),
        "min_label_label_mm": round(min_label_label_mm, 3),
        "min_label_stroke_mm": round(min_label_stroke_mm, 3),
        "violations": all_violations,
        "label_label_violations": label_label_violations,
        "label_stroke_violations": label_stroke_violations,
        "label_card_violations": label_card_violations,
        "card_padding_violations": card_padding_violations,
        "card_zone_violations": card_zone_violations,
        "semantic_violations": semantic_violations,
        "instrument_violations": instrument_violations,
        "canvas_edge_violations": canvas_edge_violations,
        "leader_violations": leader_violations,
        "locus_violations": locus_violations,
        "line_class_check": line_class_check or {},
        "result_box_corner": result_box_corner,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"qc_report_{safe_tag}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    if all_violations:
        raise RuntimeError(f"QC check failed at {stop_at}: {all_violations}")
    return report
