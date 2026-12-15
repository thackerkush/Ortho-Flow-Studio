"""OrthoFlow wrapper around ``scenes/assets/adtw_instruments.py`` with working-length roller, clipping & placement search."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Iterable

import numpy as np
from manim import DL, Line, UR, VGroup, VMobject

from .qc import bbox_clearance_units


def _find_repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "scenes" / "assets" / "adtw_instruments.py").is_file():
            return parent
    return here.parents[5]


REPO_ROOT = _find_repo_root()
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scenes.assets.adtw_instruments import (  # noqa: E402
    INK_DARK,
    INK_LIGHT,
    build_compass_at,
    build_french_curve,
    build_protractor,
    build_roller_scale,
    place_roller_along,
)

INSTRUMENT_OPACITY = 0.95
Z_INSTRUMENTS = 8

__all__ = [
    "REPO_ROOT",
    "INSTRUMENT_OPACITY",
    "Z_INSTRUMENTS",
    "build_roller_scale",
    "build_working_roller_scale",
    "place_roller_along",
    "find_best_roller_placement",
    "build_protractor",
    "build_compass_at",
    "build_french_curve",
    "bboxes_overlap",
    "clamp_to_canvas",
    "clip_to_drawing_zone",
    "dim_or_park_for_ui",
]


def bboxes_overlap(mob_a, mob_b, pad: float = 0.0) -> bool:
    """Return True if two mobjects' 2D axis-aligned bounding boxes overlap (within ``pad``)."""
    ax0, ay0 = mob_a.get_corner(DL)[:2]
    ax1, ay1 = mob_a.get_corner(UR)[:2]
    bx0, by0 = mob_b.get_corner(DL)[:2]
    bx1, by1 = mob_b.get_corner(UR)[:2]
    return not (
        ax1 + pad < bx0
        or bx1 + pad < ax0
        or ay1 + pad < by0
        or by1 + pad < ay0
    )


def clamp_to_canvas(
    mob: VGroup,
    x_min: float = -7.11,
    x_max: float = 7.11,
    y_min: float = -4.0,
    y_max: float = 4.0,
    pad: float = 0.05,
) -> VGroup:
    """Clamp ``mob`` fully inside the 16:9 canvas bounds ``[x_min, x_max] x [y_min, y_max]``."""
    avail_w = (x_max - x_min) - 2.0 * pad
    avail_h = (y_max - y_min) - 2.0 * pad
    if mob.width > avail_w and mob.width > 1e-6:
        mob.scale(avail_w / mob.width)
    if mob.height > avail_h and mob.height > 1e-6:
        mob.scale(avail_h / mob.height)

    x0, y0 = mob.get_corner(DL)[:2]
    x1, y1 = mob.get_corner(UR)[:2]
    dx = 0.0
    dy = 0.0
    if x0 < x_min + pad:
        dx = (x_min + pad) - x0
    elif x1 > x_max - pad:
        dx = (x_max - pad) - x1
    if y0 < y_min + pad:
        dy = (y_min + pad) - y0
    elif y1 > y_max - pad:
        dy = (y_max - pad) - y1

    if dx != 0.0 or dy != 0.0:
        mob.shift(np.array([dx, dy, 0.0]))
    return mob


def clip_to_drawing_zone(
    mob: VGroup,
    zone_rect: tuple[float, float, float, float] = (-3.85, -3.50, 3.65, 3.50),
    ui_mobs: Iterable[object] = (),
) -> VGroup:
    """Constrain an instrument to ``zone_rect`` and avoid overlapping UI cards/margins."""
    zx0, zy0, zx1, zy1 = zone_rect
    mob.set_opacity(INSTRUMENT_OPACITY)
    mob.set_z_index(Z_INSTRUMENTS)
    x0, y0 = mob.get_corner(DL)[:2]
    x1, y1 = mob.get_corner(UR)[:2]
    dx = 0.0
    dy = 0.0
    if x0 < zx0:
        dx = zx0 - x0
    elif x1 > zx1:
        dx = zx1 - x1
    if y0 < zy0:
        dy = zy0 - y0
    elif y1 > zy1:
        dy = zy1 - y1
    if dx != 0.0 or dy != 0.0:
        mob.shift(np.array([dx, dy, 0.0]))
    for ui in ui_mobs:
        if ui is not None and bboxes_overlap(mob, ui, pad=0.02):
            clamp_to_canvas(mob)
            break
    return mob


def build_working_roller_scale(
    measured_len_mm: float = 140.0,
    scale_units_per_mm: float = 0.05,
    width: float = 0.76,
    margin_mm: float = 15.0,
    break_edge: bool = False,
) -> VGroup:
    """Build the clean full 140 mm ADTW curved-trapezoid roller scale (no zigzag chop by default)."""
    work_mm = 140.0 if not break_edge else max(20.0, float(measured_len_mm) + float(margin_mm))
    full = build_roller_scale(scale_units_per_mm=scale_units_per_mm, length_mm=work_mm, width=width)
    full.set_opacity(INSTRUMENT_OPACITY)
    full.set_z_index(Z_INSTRUMENTS)
    return full


def find_best_roller_placement(
    scale_mob: VGroup,
    p_start: np.ndarray,
    p_end: np.ndarray,
    labels_mobs: Iterable[object] = (),
    dots_mobs: Iterable[object] = (),
    ui_mobs: Iterable[object] = (),
    scale: float = 0.05,
    edge_gap: float = 0.055,
) -> tuple[VGroup, bool]:
    """Search both sides and 3 offsets to minimize overlap with labels, dots, and UI cards."""
    labels = [m for m in labels_mobs if m is not None]
    dots = [m for m in dots_mobs if m is not None]
    uis = [m for m in ui_mobs if m is not None]

    best_mob: VGroup | None = None
    best_score = float("inf")
    used_fallback = False

    candidates = [
        (flip, edge_gap + off_mm * scale, ang_deg)
        for ang_deg in (0.0, 15.0, -15.0)
        for off_mm in (0.0, 2.0, 4.0)
        for flip in (False, True)
    ]

    for idx, (flip, gap, ang_deg) in enumerate(candidates):
        cand = place_roller_along(
            scale_mob,
            p_start,
            p_end,
            flip_side=flip,
            zero_at_start=True,
            edge_gap=gap,
        )
        if ang_deg != 0.0:
            cand.rotate(math.radians(ang_deg), about_point=p_start)
        cand.set_opacity(INSTRUMENT_OPACITY)
        cand.set_z_index(Z_INSTRUMENTS)

        sc = 0.0
        for u in uis:
            if bboxes_overlap(cand, u, pad=0.02):
                sc += 500.0
        for lbl in labels:
            if bbox_clearance_units(cand, lbl) / scale < 1.0:
                sc += 100.0
        for dot in dots:
            if bbox_clearance_units(cand, dot) / scale < 0.5:
                sc += 50.0

        if sc < best_score:
            best_score = sc
            best_mob = cand
            used_fallback = idx > 1
        if sc == 0.0:
            used_fallback = idx > 1
            break

    assert best_mob is not None
    clamp_to_canvas(best_mob)
    return best_mob, used_fallback


def dim_or_park_for_ui(
    mob: VGroup,
    ui_mobs: Iterable[object],
    park_pos: np.ndarray | None = None,
    clearance: float = 0.02,
) -> tuple[bool, float]:
    """Park ``mob`` to ``park_pos`` if it overlaps any UI card/label (keeps 95% opacity)."""
    overlaps = any(m is not None and bboxes_overlap(mob, m, pad=clearance) for m in ui_mobs)
    if overlaps and park_pos is not None:
        mob.move_to(park_pos)
        clamp_to_canvas(mob)
        return True, INSTRUMENT_OPACITY
    return overlaps, INSTRUMENT_OPACITY
