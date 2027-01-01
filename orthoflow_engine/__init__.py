"""Reusable OrthoFlow Manim CE drafting engine (lazy Manim imports)."""

from __future__ import annotations

import importlib
from typing import TYPE_CHECKING

from .tokens import (
    ANGLE_KEY_TO_SYMBOL,
    ANGLE_SYMBOL_TO_KEY,
    IMPLEMENTED_ROUTES,
    PLANE_ROUTES,
    POINT_ROUTES,
    REPO_ROOT,
    SUPPORTED_ROUTES,
    angle_label_text,
    beat_hold,
    count_words,
    fitted_roller_length_mm,
    is_angle_given,
    load_arc_radii,
    load_profiles,
    load_tokens,
    paginate_summary_records,
    problem_tag,
    summary_page_max_for_exercise,
    summary_page_stop_name,
    validate_route,
)

if TYPE_CHECKING:
    from .geometry import (
        aabb_to_segment_dist,
        aabb_to_segments_mm,
        bbox_clearance_units,
        build_compass_arc,
        compute_sheet_transform,
        draw_active_stroke,
        extract_segments_from_mobject,
        format_given_summary,
        format_result_lines,
        make_aligned_dim,
        make_dash_dot_line,
        make_point_dot,
        make_text,
        prepare_ex4_bundle,
    )
    from .instruments import (
        RollerController,
        build_compass_at,
        build_french_curve,
        build_protractor,
        build_roller_scale,
        check_instrument_overlaps,
        clamp_to_canvas,
        clip_to_drawing_zone,
        place_roller_along,
    )
    from .labels import check_angle_semantic, place_angle_label_smart, place_point_label_smart, place_segment_label_smart
    from .qc import MidAnimationQC, check_locus_regression, export_and_qc, write_beat_timestamps
    from .slides import StepCardManager, build_intro_cards, build_result_card, play_ending_slides

_LAZY_MAP: dict[str, tuple[str, str]] = {
    "build_roller_scale": (".instruments", "build_roller_scale"),
    "RollerController": (".instruments", "RollerController"),
    "place_roller_along": (".instruments", "place_roller_along"),
    "build_protractor": (".instruments", "build_protractor"),
    "build_compass_at": (".instruments", "build_compass_at"),
    "build_french_curve": (".instruments", "build_french_curve"),
    "clamp_to_canvas": (".instruments", "clamp_to_canvas"),
    "clip_to_drawing_zone": (".instruments", "clip_to_drawing_zone"),
    "check_instrument_overlaps": (".instruments", "check_instrument_overlaps"),
    "compute_sheet_transform": (".geometry", "compute_sheet_transform"),
    "draw_active_stroke": (".geometry", "draw_active_stroke"),
    "make_text": (".geometry", "make_text"),
    "prepare_ex4_bundle": (".geometry", "prepare_ex4_bundle"),
    "make_dash_dot_line": (".geometry", "make_dash_dot_line"),
    "make_point_dot": (".geometry", "make_point_dot"),
    "make_aligned_dim": (".geometry", "make_aligned_dim"),
    "build_compass_arc": (".geometry", "build_compass_arc"),
    "format_given_summary": (".geometry", "format_given_summary"),
    "format_result_lines": (".geometry", "format_result_lines"),
    "bbox_clearance_units": (".geometry", "bbox_clearance_units"),
    "aabb_to_segment_dist": (".geometry", "aabb_to_segment_dist"),
    "aabb_to_segments_mm": (".geometry", "aabb_to_segments_mm"),
    "extract_segments_from_mobject": (".geometry", "extract_segments_from_mobject"),
    "check_angle_semantic": (".labels", "check_angle_semantic"),
    "place_angle_label_smart": (".labels", "place_angle_label_smart"),
    "place_point_label_smart": (".labels", "place_point_label_smart"),
    "place_segment_label_smart": (".labels", "place_segment_label_smart"),
    "build_intro_cards": (".slides", "build_intro_cards"),
    "StepCardManager": (".slides", "StepCardManager"),
    "build_result_card": (".slides", "build_result_card"),
    "play_ending_slides": (".slides", "play_ending_slides"),
    "MidAnimationQC": (".qc", "MidAnimationQC"),
    "check_locus_regression": (".qc", "check_locus_regression"),
    "write_beat_timestamps": (".qc", "write_beat_timestamps"),
    "export_and_qc": (".qc", "export_and_qc"),
}

__all__ = [
    "REPO_ROOT",
    "SUPPORTED_ROUTES",
    "IMPLEMENTED_ROUTES",
    "PLANE_ROUTES",
    "POINT_ROUTES",
    "ANGLE_KEY_TO_SYMBOL",
    "ANGLE_SYMBOL_TO_KEY",
    "angle_label_text",
    "is_angle_given",
    "load_tokens",
    "load_profiles",
    "load_arc_radii",
    "validate_route",
    "beat_hold",
    "count_words",
    "fitted_roller_length_mm",
    "paginate_summary_records",
    "problem_tag",
    "summary_page_max_for_exercise",
    "summary_page_stop_name",
    *_LAZY_MAP.keys(),
]


def __getattr__(name: str):
    if name in _LAZY_MAP:
        mod_rel, attr = _LAZY_MAP[name]
        mod = importlib.import_module(mod_rel, __name__)
        val = getattr(mod, attr)
        globals()[name] = val
        return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
