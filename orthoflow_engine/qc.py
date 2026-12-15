"""QC report, actual.json, locus regression, and beat_timestamps.json exporter."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from manim import LEFT, Text

from .geometry import aabb_to_segments_mm, bbox_clearance_units, extract_segments_from_mobject
from .instruments import check_instrument_overlaps
from .labels import check_angle_semantic
from .tokens import load_tokens


def check_locus_regression(
    verified: dict,
    labels_tracked: list[tuple[str, Text]],
    pt_to_mm: Callable[[np.ndarray], tuple[float, float]],
    locus_max_x_mm: float,
) -> list[dict[str, object]]:
    """Verify locked locus labels sit right of the locus end and centered on locus y (<= 0.5 mm)."""
    tok = load_tokens()
    expected_gap = float(tok["locus"]["label_gap_mm"])
    violations: list[dict[str, object]] = []
    loci = verified.get("loci", {})
    lbl_map = dict(labels_tracked)
    for locus_name, spec in loci.items():
        if locus_name not in lbl_map:
            continue
        mob = lbl_map[locus_name]
        left_x_mm, _ = pt_to_mm(mob.get_left())
        _, center_y_mm = pt_to_mm(mob.get_center())
        gap_mm = left_x_mm - locus_max_x_mm
        y_err = abs(center_y_mm - float(spec["y"]))
        gap_err = abs(gap_mm - expected_gap)
        if y_err > 0.5 or gap_err > 0.5:
            violations.append(
                {
                    "locus": locus_name,
                    "expected_y_mm": float(spec["y"]),
                    "actual_y_mm": round(center_y_mm, 3),
                    "expected_gap_mm": expected_gap,
                    "actual_gap_mm": round(gap_mm, 3),
                }
            )
    return violations


def write_beat_timestamps(out_dir: Path, problem_id: str, beats: list[dict[str, object]]) -> Path:
    """Write `beat_timestamps.json` (`schema_version`, per-beat `id`, `start`, `end`, `hold`)."""
    payload = {
        "schema_version": "1.0",
        "problem_id": problem_id,
        "beats": beats,
    }
    target = out_dir / "beat_timestamps.json"
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return target


def export_and_qc(
    verified: dict,
    stop_at: str,
    out_dir: Path,
    scale: float,
    pt_to_mm: Callable[[np.ndarray], tuple[float, float]],
    exported_dots: dict[str, object],
    labels_tracked: list[tuple[str, Text]],
    strokes_tracked: dict[str, tuple[object, str | None]],
    angle_specs: dict[str, dict[str, object]],
    hb_items: list[str],
    two_h_items: list[str],
    dash_dot_items: list[str],
    dashed_hidden_items: list[str],
    result_box_corner: str,
    angle_label_fallbacks: list[dict[str, str]],
    active_instrument: object | None,
    ui_cards: list[tuple[str, object]],
    locus_max_x_mm: float,
) -> dict[str, object]:
    """Export `actual.json` (when all dots exist) and `qc_report_<frame>.json`; fail on violations."""
    tok = load_tokens()
    min_clr = float(tok["layout"]["label_clearance_min_mm"])

    if len(exported_dots) == len(verified["coordinates_mm_xy_relative"]):
        actual = {
            "coordinates_mm_xy_relative": {
                k: [round(v, 3) for v in pt_to_mm(dot.get_center())]  # type: ignore[attr-defined]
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
            if dist_mm < min_clr:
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
            if dist_mm < min_clr:
                label_stroke_violations.append({"pair": [lbl_name, stroke_key], "clearance_mm": round(dist_mm, 3)})
    if min_label_stroke_mm == float("inf"):
        min_label_stroke_mm = 0.0

    semantic_violations: list[dict[str, object]] = []
    for lbl_name, lbl_mob in labels_tracked:
        if lbl_name in angle_specs:
            semantic_violations.extend(check_angle_semantic(lbl_name, pt_to_mm(lbl_mob.get_center()), angle_specs))

    angle_leader_violations = [
        {"stroke_key": k, "owner": owner}
        for k, (_, owner) in strokes_tracked.items()
        if owner in angle_specs
    ]
    instrument_overlaps = check_instrument_overlaps(active_instrument, ui_cards, labels_tracked, exported_dots)
    locus_violations = check_locus_regression(verified, labels_tracked, pt_to_mm, locus_max_x_mm)

    all_violations = (
        label_label_violations
        + label_stroke_violations
        + semantic_violations
        + angle_leader_violations
        + instrument_overlaps
        + locus_violations
    )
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
        "angle_leader_violations": angle_leader_violations,
        "instrument_overlaps": instrument_overlaps,
        "locus_regression_violations": locus_violations,
        "angle_label_fallbacks": list(angle_label_fallbacks),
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
    return report
