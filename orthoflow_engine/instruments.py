"""SVG-backed drafting instruments and overlap/clamping guards for OrthoFlow."""

from __future__ import annotations

import numpy as np
from manim import DOWN, FadeIn, FadeOut, LEFT, Scene, Transform, VGroup

from scenes.assets.adtw_instruments import (
    build_compass_at,
    build_french_curve,
    build_protractor,
    build_roller_scale,
    place_roller_along,
)

from .geometry import bbox_clearance_units
from .tokens import load_tokens

__all__ = [
    "build_roller_scale",
    "place_roller_along",
    "build_protractor",
    "build_compass_at",
    "build_french_curve",
    "RollerController",
    "clamp_to_canvas",
    "clip_to_drawing_zone",
    "check_instrument_overlaps",
]


class RollerController:
    """Stateful roller-scale wrapper managing glide, parking, and z-order."""

    def __init__(self, scene: Scene, scale: float, vertical_span_mm: float, mid_qc=None) -> None:
        tok = load_tokens()
        inst, lay = tok["instruments"], tok["layout"]
        self.scene = scene
        self.mid_qc = mid_qc
        self.z_roller = int(lay["scene_z_order"]["roller"])
        self.edge_gap = float(lay["roller_edge_gap"])
        self.proto = build_roller_scale(
            scale_units_per_mm=scale,
            length_mm=max(float(inst["roller_length_mm"]), vertical_span_mm + float(inst["scale_margin_mm"])),
            width=float(inst["roller_width"]),
        )
        self.park_mob = (
            self.pose(np.array([-6.60, -3.34, 0.0]), np.array([-1.10, -3.34, 0.0]), flip_side=True, zero_at_start=True)
            .scale(float(inst["roller_park_scale"]))
            .to_corner(DOWN + LEFT, buff=float(inst["roller_park_buff"]))
            .set_z_index(self.z_roller)
        )
        self.active: VGroup | None = None

    def pose(self, p_start: np.ndarray, p_end: np.ndarray, flip_side: bool = False, zero_at_start: bool = True) -> VGroup:
        return place_roller_along(
            self.proto, p_start, p_end, flip_side=flip_side, zero_at_start=zero_at_start, edge_gap=self.edge_gap
        )

    def move(self, target: VGroup, run_time: float = 0.65) -> None:
        target.set_z_index(self.z_roller)
        target._orthoflow_is_instrument = True  # type: ignore[attr-defined]
        target._orthoflow_inst_name = "roller"  # type: ignore[attr-defined]
        t0 = float(getattr(self.scene, "time", 0.0))
        if self.mid_qc is not None:
            if self.active is not None:
                mid_probe = self.active.copy().move_to(0.5 * (self.active.get_center() + target.get_center()))
                self.mid_qc.check_instrument_vs_cards(mid_probe, "roller", stage="roller_mid_move")
            self.mid_qc.check_instrument_vs_cards(target, "roller", stage="roller_target")
        if self.active is None:
            self.active = target
            self.scene.play(FadeIn(self.active), run_time=run_time)
        else:
            self.scene.play(Transform(self.active, target), run_time=run_time)
        if self.mid_qc is not None:
            self.mid_qc.note_instrument_draw(t0, t0 + run_time)

    def fade_out(self, run_time: float = 0.35) -> None:
        if self.active is not None:
            old = self.active
            self.active = None
            self.scene.play(FadeOut(old), run_time=run_time)
            self.scene.remove(old)

    def park(self, run_time: float = 0.45) -> None:
        """Clear the roller off the drawing by fading it out so it touches nothing."""
        self.fade_out(run_time=min(float(run_time), 0.35))


def clamp_to_canvas(mob, margin: float = 0.05):
    """Clamp an instrument mobject inside the 16:9 canvas bounds from tokens."""
    layout = load_tokens()["layout"]
    xmin = float(layout["canvas_x_min"]) + margin
    xmax = float(layout["canvas_x_max"]) - margin
    ymin = float(layout["canvas_y_min"]) + margin
    ymax = float(layout["canvas_y_max"]) - margin
    dx = 0.0
    dy = 0.0
    left, right = float(mob.get_left()[0]), float(mob.get_right()[0])
    bottom, top = float(mob.get_bottom()[1]), float(mob.get_top()[1])
    if left < xmin:
        dx = xmin - left
    elif right > xmax:
        dx = xmax - right
    if bottom < ymin:
        dy = ymin - bottom
    elif top > ymax:
        dy = ymax - top
    if dx or dy:
        mob.shift(np.array([dx, dy, 0.0]))
    return mob


def clip_to_drawing_zone(mob) -> bool:
    """Return True if instrument stays within the canvas bounds (safe for parked/active use)."""
    layout = load_tokens()["layout"]
    return (
        float(mob.get_left()[0]) >= float(layout["canvas_x_min"]) - 1e-4
        and float(mob.get_right()[0]) <= float(layout["canvas_x_max"]) + 1e-4
        and float(mob.get_bottom()[1]) >= float(layout["canvas_y_min"]) - 1e-4
        and float(mob.get_top()[1]) <= float(layout["canvas_y_max"]) + 1e-4
    )


def check_instrument_overlaps(
    inst_mob,
    cards: list[tuple[str, object]],
    labels: list[tuple[str, object]],
    dots: dict[str, object],
) -> list[dict[str, object]]:
    """Return zero-tolerance bbox overlaps between an active/parked instrument and UI/labels/dots."""
    if inst_mob is None:
        return []
    overlaps: list[dict[str, object]] = []
    for name, card in cards:
        if card is not None and bbox_clearance_units(inst_mob, card) <= 0.0:
            overlaps.append({"instrument": "active_roller", "target_kind": "card", "target": name})
    for name, lbl in labels:
        if name in ("Given", "STEPS", "RESULT"):
            continue
        if bbox_clearance_units(inst_mob, lbl) <= 0.0:
            overlaps.append({"instrument": "active_roller", "target_kind": "label", "target": name})
    for name, dot in dots.items():
        if bbox_clearance_units(inst_mob, dot) <= 0.0:
            overlaps.append({"instrument": "active_roller", "target_kind": "dot", "target": name})
    return overlaps
