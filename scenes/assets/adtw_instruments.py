"""ADTW Study SVG-backed virtual drafting instruments (Cairo-safe Manim CE).

All geometry bodies are loaded from calibrated SVGs in ``scenes/assets/`` via
``SVGMobject``, while all typography uses upright sans-serif Arial ``Text``
(no LaTeX/MathTex).
"""

from __future__ import annotations

import math
import shutil
import tempfile
from pathlib import Path

import numpy as np
from manim import (
    Circle,
    Dot,
    Line,
    PI,
    Rectangle,
    RoundedRectangle,
    SVGMobject,
    Text,
    VGroup,
)

ASSETS_DIR = Path(__file__).resolve().parent


def _font_family() -> str:
    from orthoflow_engine.tokens import load_tokens

    return str(load_tokens()["font"]["family"])

# ADTW Palette
PROTRACTOR_FILL = "#E2E8F0"
COMPASS_SILVER = "#CBD5E1"
COMPASS_OUTLINE = "#1E293B"
COMPASS_BLUE = "#2563EB"
COMPASS_BLUE_LIGHT = "#60A5FA"
COMPASS_BLUE_DARK = "#1E3A8A"

INK_DARK = "#0F172A"
INK_MID = "#334155"
INK_LIGHT = "#475569"


def _load_svg(name: str) -> SVGMobject:
    """Load an SVG asset from a per-process temp copy so parallel renders never race on `<name>_.svg`."""
    src = ASSETS_DIR / name
    with tempfile.TemporaryDirectory(prefix="orthoflow_svg_") as td:
        tmp_svg = Path(td) / name
        shutil.copy2(src, tmp_svg)
        return SVGMobject(str(tmp_svg))


def _make_label(text: str, font_size: float, color: str = INK_DARK) -> Text:
    """Create an upright bundled-font Text label (Cairo-safe, no italics/LaTeX)."""
    return Text(text, font=_font_family(), font_size=font_size, color=color)


def build_roller_scale(
    scale_units_per_mm: float = 0.05,
    length_mm: float = 140.0,
    width: float = 0.76,
) -> VGroup:
    """Build an ADTW calibrated curved-trapezoid roller scale from ``adtw_roller_scale.svg``.

    Local coordinate ``(0, 0, 0)`` is the exact ``0 mm`` tick on the bottom
    drawing edge (``y = 0``), and graduations run at ``mm * scale_units_per_mm``.
    """
    left_pad_mm = 5.0
    right_pad_mm = 11.0
    total_mm = float(length_mm) + left_pad_mm + right_pad_mm
    grad_len = float(length_mm) * float(scale_units_per_mm)
    total_w = total_mm * float(scale_units_per_mm)

    blade_svg = _load_svg("adtw_roller_scale.svg")
    blade_svg.stretch_to_fit_width(total_w)
    blade_svg.stretch_to_fit_height(float(width))

    # Align bottom drawing edge to y=0 and 0mm position to x=0
    blade_left = float(blade_svg[0].get_left()[0])
    blade_bottom = float(blade_svg[0].get_bottom()[1])
    zero_x = blade_left + (left_pad_mm / total_mm) * float(blade_svg[0].width)
    blade_svg.shift(np.array([-zero_x, -blade_bottom, 0.0]))

    # Python-calibrated mm ticks along y=0 (2mm minor, 5mm medium, 10mm major)
    max_mm = max(10, int(round(length_mm)))
    h_major = min(0.130, 0.19 * width)
    h_med = min(0.092, 0.14 * width)
    h_minor = min(0.058, 0.09 * width)

    ticks_list: list[Line] = []
    for mm in range(0, max_mm + 1):
        if mm % 10 == 0:
            th, sw, col = h_major, 1.15, INK_DARK
        elif mm % 5 == 0:
            th, sw, col = h_med, 0.90, INK_MID
        elif mm % 2 == 0:
            th, sw, col = h_minor, 0.70, INK_LIGHT
        else:
            continue
        tx = mm * scale_units_per_mm
        ticks_list.append(
            Line(
                np.array([tx, 0.0, 0.0]),
                np.array([tx, th, 0.0]),
                stroke_width=sw,
                color=col,
            )
        )
    ticks_group = VGroup(*ticks_list)

    # Crisp upright numeric labels (0, 10, ..., 140 + mm tag)
    y_lbl = h_major + min(0.072, 0.11 * width)
    num_font_size = max(8.5, min(11.5, 11.0 * (width / 0.76)))
    max_labeled_mm = (max_mm // 10) * 10

    labels_list: list[Text] = []
    for mm in range(0, max_labeled_mm + 1, 10):
        lbl = _make_label(str(mm), font_size=num_font_size, color=INK_DARK)
        lbl.move_to(np.array([mm * scale_units_per_mm, y_lbl, 0.0]))
        labels_list.append(lbl)

    mm_tag_x = min(
        grad_len + 0.65 * (right_pad_mm * scale_units_per_mm),
        (max_labeled_mm + 7.2) * scale_units_per_mm,
    )
    mm_tag = _make_label("mm", font_size=num_font_size * 0.88, color=INK_LIGHT)
    mm_tag.move_to(np.array([mm_tag_x, y_lbl, 0.0]))
    labels_list.append(mm_tag)
    labels_group = VGroup(*labels_list)

    return VGroup(blade_svg, ticks_group, labels_group)


def place_roller_along(
    scale_mob: VGroup,
    p_start: np.ndarray,
    p_end: np.ndarray,
    flip_side: bool = False,
    zero_at_start: bool = True,
    edge_gap: float = 0.045,
) -> VGroup:
    """Return a positioned copy of ``scale_mob`` aligned along ``p_start -> p_end``.

    When ``zero_at_start=True``, the ``0 mm`` tick sits squarely at ``p_start``
    (projected onto the line) and graduations increase toward ``p_end``.
    ``edge_gap`` offsets the scale into its body side perpendicular to
    ``p_start -> p_end`` so drawn lines remain completely visible.
    """
    p0 = np.array(p_start, dtype=float)
    p1 = np.array(p_end, dtype=float)
    vec = p1 - p0
    seg_len = float(np.linalg.norm(vec[:2]))
    angle = 0.0 if seg_len < 1e-6 else math.atan2(float(vec[1]), float(vec[0]))

    placed = scale_mob.copy()
    svg_grp, ticks_grp, labels_grp = placed[0], placed[1], placed[2]

    zero_tick_pt = np.array(ticks_grp[0].get_start(), dtype=float)
    end_tick_pt = np.array(ticks_grp[-1].get_start(), dtype=float)

    if flip_side:
        for grp in (svg_grp, ticks_grp):
            grp.stretch(-1.0, dim=1, about_point=zero_tick_pt)
        for lbl in labels_grp:
            c = np.array(lbl.get_center(), dtype=float)
            lbl.move_to(np.array([c[0], 2.0 * zero_tick_pt[1] - c[1], c[2]]))

    if zero_at_start:
        anchor_local = zero_tick_pt
        target_world = p0
    else:
        anchor_local = 0.5 * (zero_tick_pt + end_tick_pt)
        target_world = 0.5 * (p0 + p1)

    placed.rotate(angle, about_point=anchor_local)
    placed.shift(target_world - anchor_local)

    if edge_gap:
        side_sign = -1.0 if flip_side else 1.0
        normal = np.array([-math.sin(angle), math.cos(angle), 0.0])
        placed.shift(normal * (side_sign * float(edge_gap)))

    a_norm = (angle + PI) % (2.0 * PI) - PI
    if a_norm > 0.5 * PI + 1e-4 or a_norm <= -0.5 * PI + 1e-4:
        for lbl in labels_grp:
            lbl.rotate(PI, about_point=lbl.get_center())

    return placed


def build_protractor(radius: float = 1.60, downward: bool = False) -> VGroup:
    """Build an ADTW translucent D-protractor from ``adtw_protractor.svg``."""
    prot_svg = _load_svg("adtw_protractor.svg")
    prot_svg.scale((2.0 * float(radius)) / float(prot_svg.width))

    # Align center of 0°-180° baseline (prot_svg[1]) exactly to (0, 0, 0)
    origin_shift = -np.array(prot_svg[1].get_center(), dtype=float)
    prot_svg.shift(origin_shift)

    if downward:
        prot_svg.stretch(-1.0, dim=1, about_point=np.array([0.0, 0.0, 0.0]))

    sign = -1.0 if downward else 1.0
    labels = VGroup()
    r_outer_num = 0.795 * radius
    r_inner_num = 0.605 * radius
    outer_fs = max(8.5, 11.0 * (radius / 1.60))
    inner_fs = max(7.5, 9.2 * (radius / 1.60))

    for deg in range(0, 181, 30):
        pos_deg = 7.0 if deg == 0 else (173.0 if deg == 180 else float(deg))
        rad = math.radians(sign * pos_deg)
        c, s = math.cos(rad), math.sin(rad)

        outer_lbl = _make_label(str(deg), font_size=outer_fs, color=INK_DARK)
        outer_lbl.move_to(np.array([r_outer_num * c, r_outer_num * s, 0.0]))
        labels.add(outer_lbl)

        if deg != 90:
            inner_pos_deg = 10.0 if deg == 0 else (170.0 if deg == 180 else float(deg))
            irad = math.radians(sign * inner_pos_deg)
            ic, isin = math.cos(irad), math.sin(irad)
            inner_lbl = _make_label(str(180 - deg), font_size=inner_fs, color=INK_LIGHT)
            inner_lbl.move_to(np.array([r_inner_num * ic, r_inner_num * isin, 0.0]))
            inner_halo = Rectangle(
                width=inner_lbl.width + 0.045,
                height=inner_lbl.height + 0.030,
                stroke_width=0.0,
                fill_color=PROTRACTOR_FILL,
                fill_opacity=0.86,
            ).move_to(inner_lbl.get_center())
            labels.add(inner_halo, inner_lbl)

    return VGroup(prot_svg, labels)


def build_compass_at(
    pivot: np.ndarray,
    tip: np.ndarray,
    flip: bool = False,
    max_apex_h: float | None = None,
) -> VGroup:
    """Build an ADTW 2-arm bow compass hinged rigidly at the cobalt-blue center hub.

    Steel needle tip lands exactly at ``pivot`` and graphite tip lands at ``tip``.
    Rotating the returned VGroup about ``pivot`` sweeps the graphite tip on ``tip``.
    """
    p_piv = np.array(pivot, dtype=float)
    p_tip = np.array(tip, dtype=float)
    vec = p_tip - p_piv
    r = float(np.linalg.norm(vec[:2]))
    angle = 0.0 if r < 1e-6 else math.atan2(float(vec[1]), float(vec[0]))

    eff_r = max(r, 0.25)
    apex_h = max(0.75, min(1.55, eff_r * 0.55))
    if max_apex_h is not None:
        apex_h = min(apex_h, float(max_apex_h))
    half_span = 0.5 * r
    arm_len = math.hypot(half_span, apex_h)
    tilt = math.atan2(half_span, apex_h)

    piv_local = np.array([0.0, 0.0, 0.0])
    tip_local = np.array([r, 0.0, 0.0])
    apex = np.array([half_span, apex_h, 0.0])

    # In SVG, hinge center is at y=0, tip is at y=100, knuckle top is at y=-5.2 (total height 105.2)
    svg_height_ratio = 105.2 / 100.0

    needle_svg = _load_svg("adtw_compass_needle_arm.svg")
    needle_svg.scale_to_fit_height(arm_len * svg_height_ratio)
    needle_tip_pt = np.array([needle_svg.get_center()[0], needle_svg.get_bottom()[1], 0.0])
    needle_svg.shift(piv_local - needle_tip_pt)
    needle_svg.rotate(-tilt, about_point=piv_local)

    pencil_svg = _load_svg("adtw_compass_pencil_arm.svg")
    pencil_svg.scale_to_fit_height(arm_len * svg_height_ratio)
    pencil_tip_pt = np.array([pencil_svg.get_center()[0], pencil_svg.get_bottom()[1], 0.0])
    pencil_svg.shift(tip_local - pencil_tip_pt)
    pencil_svg.rotate(tilt, about_point=tip_local)

    # Top handle stem + cobalt-blue central hinge hub (no crossbar)
    handle_stem = RoundedRectangle(
        corner_radius=0.02,
        width=0.075,
        height=0.22,
        stroke_width=1.2,
        stroke_color=COMPASS_OUTLINE,
        fill_color=COMPASS_SILVER,
        fill_opacity=1.0,
    ).move_to(apex + np.array([0.0, 0.14, 0.0]))
    hinge_outer = Circle(
        radius=0.115,
        stroke_width=1.3,
        stroke_color=COMPASS_OUTLINE,
        fill_color=COMPASS_BLUE,
        fill_opacity=1.0,
    ).move_to(apex)
    hinge_stud = Circle(
        radius=0.055,
        stroke_width=1.0,
        stroke_color=COMPASS_BLUE_DARK,
        fill_color=COMPASS_BLUE_LIGHT,
        fill_opacity=1.0,
    ).move_to(apex)
    hinge_pin = Dot(apex, radius=0.018, color=INK_DARK)

    comp = VGroup(
        needle_svg,
        pencil_svg,
        handle_stem,
        hinge_outer,
        hinge_stud,
        hinge_pin,
    )
    if flip:
        comp.flip(axis=np.array([1.0, 0.0, 0.0]), about_point=piv_local)
    comp.rotate(angle, about_point=piv_local)
    comp.shift(p_piv)
    return comp


def build_french_curve(length: float = 2.4) -> VGroup:
    """Build an ADTW translucent frosted French curve from ``adtw_french_curve.svg``."""
    fc_svg = _load_svg("adtw_french_curve.svg")
    fc_svg.scale_to_fit_width(float(length))
    fc_svg.move_to(np.array([0.0, 0.0, 0.0]))
    return VGroup(fc_svg)
