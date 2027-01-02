"""QC report, actual.json, locus regression, and beat_timestamps.json exporter."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from manim import LEFT, Text

from .geometry import aabb_to_segments_mm, bbox_clearance_units, extract_segments_from_mobject, polyline_min_dist_mm
from .instruments import check_instrument_overlaps
from .labels import check_angle_semantic, check_label_side
from .tokens import ANGLE_SYMBOL_TO_KEY, angle_label_text, is_angle_given, load_tokens


def _seg_pt_dist(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> float:
    vx, vy = x2 - x1, y2 - y1
    d2 = vx * vx + vy * vy
    if d2 < 1e-12:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * vx + (py - y1) * vy) / d2))
    return math.hypot(px - (x1 + t * vx), py - (y1 + t * vy))


def _segs_strict_cross(
    ax: float, ay: float, bx: float, by: float,
    cx: float, cy: float, dx: float, dy: float,
) -> bool:
    def ccw(p1x: float, p1y: float, p2x: float, p2y: float, p3x: float, p3y: float) -> float:
        return (p2x - p1x) * (p3y - p1y) - (p2y - p1y) * (p3x - p1x)

    d1 = ccw(cx, cy, dx, dy, ax, ay)
    d2 = ccw(cx, cy, dx, dy, bx, by)
    d3 = ccw(ax, ay, bx, by, cx, cy)
    d4 = ccw(ax, ay, bx, by, dx, dy)
    return ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0))


def _closest_point_on_seg(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> tuple[float, float, float]:
    vx, vy = x2 - x1, y2 - y1
    d2 = vx * vx + vy * vy
    if d2 < 1e-12:
        return x1, y1, math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * vx + (py - y1) * vy) / d2))
    cx, cy = x1 + t * vx, y1 + t * vy
    return cx, cy, math.hypot(px - cx, py - cy)


def _point_to_aabb_edge_dist(px: float, py: float, ax0: float, ay0: float, ax1: float, ay1: float) -> float:
    return math.hypot(max(0.0, ax0 - px, px - ax1), max(0.0, ay0 - py, py - ay1))


def check_point_label_association(
    exported_dots: dict[str, object],
    labels_tracked: list[tuple[str, Text]],
    stroke_segments: dict[str, tuple[list[tuple[float, float, float, float]], str | None]],
    scale: float,
    max_edge_dist_mm: float = 10.0,
    incident_tol_mm: float = 0.5,
) -> list[dict[str, object]]:
    """Ensure every point label bbox edge is <= max_edge_dist_mm from its dot with no crossing non-incident stroke."""
    from manim import DL, UR

    violations: list[dict[str, object]] = []
    inc_u = incident_tol_mm * scale
    for lbl_name, lbl_mob in labels_tracked:
        if lbl_name not in exported_dots:
            continue
        dot_mob = exported_dots[lbl_name]
        dc = dot_mob.get_center()  # type: ignore[attr-defined]
        lc = lbl_mob.get_center()
        dl = lbl_mob.get_corner(DL)
        ur = lbl_mob.get_corner(UR)
        dx_u, dy_u = float(dc[0]), float(dc[1])
        lx_u, ly_u = float(lc[0]), float(lc[1])
        edge_dist_mm = _point_to_aabb_edge_dist(dx_u, dy_u, float(dl[0]), float(dl[1]), float(ur[0]), float(ur[1])) / scale
        if edge_dist_mm > max_edge_dist_mm:
            violations.append(
                {
                    "label": lbl_name,
                    "reason": "too_far_from_dot",
                    "dist_mm": round(edge_dist_mm, 3),
                    "max_allowed_mm": max_edge_dist_mm,
                }
            )
        for stroke_key, (segs, owner) in stroke_segments.items():
            if owner is not None and owner == lbl_name:
                continue
            if not segs:
                continue
            # Skip strokes incident on (passing through) this dot itself
            if any(_seg_pt_dist(dx_u, dy_u, *s) <= inc_u for s in segs):
                continue
            if any(_segs_strict_cross(dx_u, dy_u, lx_u, ly_u, *s) for s in segs):
                violations.append(
                    {
                        "label": lbl_name,
                        "reason": "crossed_stroke",
                        "stroke": stroke_key,
                        "dist_mm": round(edge_dist_mm, 3),
                    }
                )
    return violations


def check_segment_tag_association(
    verified: dict,
    labels_tracked: list[tuple[str, Text]],
    stroke_segments: dict[str, tuple[list[tuple[float, float, float, float]], str | None]],
    pt_to_mm: Callable[[np.ndarray], tuple[float, float]],
    scale: float,
    max_dist_mm: float = 10.0,
    min_partner_margin_mm: float = 2.0,
) -> list[dict[str, object]]:
    """LINE OF SIGHT: exists a point on own segment within max_dist_mm of tag centre with no crossing other stroke."""
    _ = (verified, pt_to_mm)
    tag_defs: dict[str, tuple[str, ...]] = {
        "FV": ("fv_hb", "fv_faint"),
        "TL": ("tl_fv",),
        "TV": ("tv_hb", "tv_faint"),
        "TL_tv": ("tl_tv",),
    }
    violations: list[dict[str, object]] = []
    for lbl_name, lbl_mob in labels_tracked:
        if lbl_name not in tag_defs:
            continue
        own_keys = tag_defs[lbl_name]
        active_own = next((k for k in own_keys if k in stroke_segments), None)
        if active_own is None:
            continue
        own_segs = stroke_segments[active_own][0]
        if not own_segs:
            continue
        lc = lbl_mob.get_center()
        lx_u, ly_u = float(lc[0]), float(lc[1])
        other_list = [
            (skey, segs)
            for skey, (segs, owner) in stroke_segments.items()
            if skey not in own_keys and not (owner is not None and owner == lbl_name) and segs
        ]
        found_clear = False
        best_d_u = float("inf")
        best_blocker: str | None = None
        for sx1, sy1, sx2, sy2 in own_segs:
            # Always test exact closest point first, then 55 evenly-spaced samples along the segment (>= 50 pts)
            nx_u, ny_u, d_u = _closest_point_on_seg(lx_u, ly_u, sx1, sy1, sx2, sy2)
            pts_to_test = [(nx_u, ny_u, d_u)]
            n_samples = 55
            for k in range(n_samples):
                t = k / (n_samples - 1)
                px, py = sx1 + t * (sx2 - sx1), sy1 + t * (sy2 - sy1)
                pts_to_test.append((px, py, math.hypot(lx_u - px, ly_u - py)))
            for px, py, dist_u in pts_to_test:
                if dist_u < best_d_u:
                    best_d_u = dist_u
                    best_blocker = None
                if dist_u / scale > max_dist_mm:
                    continue
                blocker = None
                for skey, segs in other_list:
                    if any(_segs_strict_cross(lx_u, ly_u, px, py, *s) for s in segs):
                        blocker = skey
                        break
                if blocker is None:
                    found_clear = True
                    break
                elif best_blocker is None:
                    best_blocker = blocker
            if found_clear:
                break
        if not found_clear:
            dist_mm = best_d_u / scale
            if dist_mm > max_dist_mm:
                violations.append(
                    {
                        "label": lbl_name,
                        "reason": "too_far_from_own",
                        "own_segment": active_own,
                        "dist_mm": round(dist_mm, 3),
                        "max_allowed_mm": max_dist_mm,
                    }
                )
            else:
                violations.append(
                    {
                        "label": lbl_name,
                        "reason": "crossed_stroke",
                        "own_segment": active_own,
                        "stroke": best_blocker or "unknown",
                        "dist_mm": round(dist_mm, 3),
                    }
                )
        # Each FV/TV/TL/TL_tv tag must be >= min_partner_margin_mm nearer its own segment than any other of those segments
        own_min_mm = min(_seg_pt_dist(lx_u, ly_u, *s) for s in own_segs) / scale
        for other_lbl, other_keys in tag_defs.items():
            if other_lbl == lbl_name:
                continue
            active_other = next((k for k in other_keys if k in stroke_segments), None)
            if active_other is None or not stroke_segments[active_other][0]:
                continue
            other_min_mm = min(_seg_pt_dist(lx_u, ly_u, *s) for s in stroke_segments[active_other][0]) / scale
            margin_mm = other_min_mm - own_min_mm
            if margin_mm < min_partner_margin_mm:
                violations.append(
                    {
                        "label": lbl_name,
                        "reason": "too_close_to_other_tagged_segment",
                        "own_segment": active_own,
                        "own_dist_mm": round(own_min_mm, 3),
                        "other_segment": active_other,
                        "other_dist_mm": round(other_min_mm, 3),
                        "margin_mm": round(margin_mm, 3),
                        "min_margin_mm": min_partner_margin_mm,
                    }
                )
    return violations


def check_aligned_dim_labels(
    labels_tracked: list[tuple[str, Text]],
    stroke_segments: dict[str, tuple[list[tuple[float, float, float, float]], str | None]],
) -> list[dict[str, object]]:
    """Check rotation, side (LEFT for vertical, ABOVE for horizontal), and clear sightline for aligned dims."""
    violations: list[dict[str, object]] = []
    for name, mob in labels_tracked:
        if not hasattr(mob, "_orthoflow_dim_is_vert"):
            continue
        is_vert = bool(getattr(mob, "_orthoflow_dim_is_vert"))
        is_horiz = bool(getattr(mob, "_orthoflow_dim_is_horiz", not is_vert))
        if hasattr(mob, "_orthoflow_dim_expected_deg"):
            exp_deg = float(getattr(mob, "_orthoflow_dim_expected_deg"))
        else:
            exp_deg = 90.0 if is_vert else 0.0
        act_deg = float(getattr(mob, "_orthoflow_dim_angle_deg", 0.0))
        if abs(act_deg - exp_deg) > 1.0:
            violations.append({"label": name, "reason": "dim_rotation_mismatch", "expected_deg": exp_deg, "actual_deg": act_deg})
        lc = mob.get_center()
        lx, ly = float(lc[0]), float(lc[1])
        ax, ay = getattr(mob, "_orthoflow_dim_anchor")
        own_key = str(getattr(mob, "_orthoflow_dim_name", name))
        if is_vert and lx >= ax - 1e-6:
            violations.append({"label": name, "reason": "vertical_dim_not_left_of_line", "label_x": round(lx, 4), "line_x": round(ax, 4)})
        if is_horiz and ly <= ay + 1e-6:
            violations.append({"label": name, "reason": "horizontal_dim_not_above_line", "label_y": round(ly, 4), "line_y": round(ay, 4)})
        for skey, (segs, _) in stroke_segments.items():
            if skey == own_key:
                continue
            if any(_segs_strict_cross(lx, ly, ax, ay, *s) for s in segs):
                violations.append({"label": name, "reason": "stroke_between_dim_and_label", "crossing_stroke": skey})
                break
    return violations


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
    """Write `beat_timestamps.json` (`schema_version`, per-beat `id`, `start`, `end`, `hold`, plus mid timestamps)."""
    total_dur = round(float(beats[-1]["end"]), 3) if beats else 0.0
    payload = {
        "schema_version": "1.1",
        "problem_id": problem_id,
        "total_duration_s": total_dur,
        "beats": beats,
    }
    target = out_dir / "beat_timestamps.json"
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return target


def _mob_visible(mob) -> bool:
    """Return True if any submobject has fill or stroke opacity > 0.01."""
    for m in mob.get_family():
        fo = float(getattr(m, "get_fill_opacity", lambda: 0.0)())
        so = float(getattr(m, "get_stroke_opacity", lambda: 0.0)())
        if fo > 0.01 or so > 0.01:
            return True
    return False


class MidAnimationQC:
    """Records mid-draw instrument-vs-card z-order checks and mid-transition step-text checks."""

    def __init__(self, scene, get_cards: Callable[[], list[tuple[str, object]]]) -> None:
        self.scene = scene
        self.get_cards = get_cards
        self.step_overlap_violations: list[dict[str, object]] = []
        self.instrument_card_violations: list[dict[str, object]] = []
        self.hold_instrument_overlap_violations: list[dict[str, object]] = []
        self.instrument_behind_card_events: list[dict[str, object]] = []
        self.step_checks_count = 0
        self.instrument_checks_count = 0
        self.hold_checks_count = 0
        self.current_step_id: str | None = None
        self.step_mid_transition_t: dict[str, float] = {}
        self.step_mid_draw_t: dict[str, float] = {}
        self._instrument_mid_t: dict[str, float] = {}

    def begin_step(self, step_id: str) -> None:
        self.current_step_id = step_id

    def record_mid_transition(self, step_id: str, t_s: float) -> None:
        self.step_mid_transition_t[step_id] = round(float(t_s), 3)

    def note_instrument_draw(self, start_t: float, end_t: float) -> None:
        if self.current_step_id and self.current_step_id not in self._instrument_mid_t:
            self._instrument_mid_t[self.current_step_id] = round(0.5 * (start_t + end_t), 3)

    def finalize_step_mid_draw(self, step_id: str, draw_start_t: float, draw_end_t: float) -> float:
        t_val = self._instrument_mid_t.get(step_id)
        if t_val is None:
            t_val = round(0.5 * (draw_start_t + draw_end_t), 3)
        self.step_mid_draw_t[step_id] = t_val
        return t_val

    def check_step_texts(self, step_mobs: list[object], stage: str) -> int:
        """Fail if more than one step-text group is simultaneously present and visible."""
        self.step_checks_count += 1
        top = set(self.scene.mobjects)
        visible_steps = [m for m in step_mobs if m in top and _mob_visible(m)]
        if len(visible_steps) > 1:
            self.step_overlap_violations.append({
                "step": self.current_step_id,
                "stage": stage,
                "t": round(float(getattr(self.scene, "time", 0.0)), 3),
                "visible_step_count": len(visible_steps),
            })
        return len(visible_steps)

    def check_instrument_vs_cards(self, inst_mob, inst_name: str, stage: str = "active") -> None:
        """Verify cards always render strictly above any overlapping instrument (roller/protractor/compass)."""
        if inst_mob is None:
            return
        self.instrument_checks_count += 1
        inst_leaves = list(inst_mob.family_members_with_points()) if hasattr(inst_mob, "family_members_with_points") else list(inst_mob.get_family())
        inst_max_z = max((float(m.z_index) for m in inst_leaves), default=float(inst_mob.z_index))
        for card_name, card_mob in self.get_cards():
            if card_mob is None:
                continue
            if bbox_clearance_units(inst_mob, card_mob) <= 0.0:
                card_leaves = list(card_mob.family_members_with_points()) if hasattr(card_mob, "family_members_with_points") else list(card_mob.get_family())
                card_min_z = min((float(m.z_index) for m in card_leaves), default=float(card_mob.z_index))
                entry = {
                    "step": self.current_step_id,
                    "stage": stage,
                    "t": round(float(getattr(self.scene, "time", 0.0)), 3),
                    "instrument": inst_name,
                    "card": card_name,
                    "inst_max_z": inst_max_z,
                    "card_min_z": card_min_z,
                }
                if inst_max_z >= card_min_z:
                    self.instrument_card_violations.append(entry)
                else:
                    self.instrument_behind_card_events.append(entry)

    def check_compass_sweep(self, comp_mob, pivot: np.ndarray, sweep_rad: float) -> None:
        """Check compass at start, midpoint, and end of its sweep against all UI cards."""
        for frac, stg in ((0.0, "compass_start"), (0.5, "compass_mid"), (1.0, "compass_end")):
            probe = comp_mob.copy().rotate(sweep_rad * frac, about_point=pivot)
            self.check_instrument_vs_cards(probe, "compass", stage=stg)

    def check_hold_clean(
        self,
        roller_active,
        strokes_tracked: dict[str, tuple[object, str | None]],
        exported_dots: dict[str, object],
        labels_tracked: list[tuple[str, object]],
        step_id: str | None = None,
        stage: str = "hold",
    ) -> None:
        """During every reading hold / STEP transition, no instrument may overlap any line, dot, label, dim, or card."""
        self.hold_checks_count += 1
        sid = step_id or self.current_step_id
        active_insts: list[tuple[str, object]] = []
        if roller_active is not None:
            active_insts.append(("roller", roller_active))
        for m in self.scene.mobjects:
            if getattr(m, "_orthoflow_is_instrument", False) and m is not roller_active and _mob_visible(m):
                active_insts.append((str(getattr(m, "_orthoflow_inst_name", "instrument")), m))
        if not active_insts:
            return
        targets: list[tuple[str, str, object]] = []
        for sk, (sm, _) in strokes_tracked.items():
            if sm is not None:
                targets.append(("stroke", sk, sm))
        for dk, dm in exported_dots.items():
            if dm is not None:
                targets.append(("dot", dk, dm))
        for lk, lm in labels_tracked:
            if lk in ("Given", "STEPS", "RESULT") or lm is None:
                continue
            targets.append(("label", lk, lm))
        for ck, cm in self.get_cards():
            if cm is not None:
                targets.append(("card", ck, cm))
        t_now = round(float(getattr(self.scene, "time", 0.0)), 3)
        for inst_name, inst_mob in active_insts:
            for kind, tname, tmob in targets:
                if bbox_clearance_units(inst_mob, tmob) <= 0.0:
                    self.hold_instrument_overlap_violations.append({
                        "step": sid,
                        "stage": stage,
                        "t": t_now,
                        "instrument": inst_name,
                        "target_kind": kind,
                        "target": tname,
                    })

    def write_pacing_report(
        self,
        out_dir: Path,
        problem_id: str,
        beats: list[dict[str, object]],
        fail_on_behind_card: bool = False,
    ) -> Path:
        """Write `qc_report_pacing.json` and raise on any mid-animation violation."""
        all_viols = (
            self.step_overlap_violations
            + self.instrument_card_violations
            + self.hold_instrument_overlap_violations
            + (self.instrument_behind_card_events if fail_on_behind_card else [])
        )
        total_dur = round(float(beats[-1]["end"]), 3) if beats else 0.0
        report = {
            "problem_id": problem_id,
            "stop_at": "PACING",
            "total_duration_s": total_dur,
            "step_checks_count": self.step_checks_count,
            "instrument_checks_count": self.instrument_checks_count,
            "hold_checks_count": self.hold_checks_count,
            "violations": all_viols,
            "mid_animation_step_overlap_violations": self.step_overlap_violations,
            "mid_animation_instrument_card_violations": self.instrument_card_violations,
            "hold_instrument_overlap_violations": self.hold_instrument_overlap_violations,
            "instrument_behind_card_events": self.instrument_behind_card_events,
            "per_beat_holds_s": {str(b["id"]): b["hold"] for b in beats},
        }
        target = out_dir / "qc_report_pacing.json"
        target.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if all_viols:
            raise RuntimeError(f"Mid-animation pacing QC failed for {problem_id}: {all_viols}")
        return target


ALLOWED_MASK_PREFIXES = ("proj_", "ref_", "compass_arc_", "tl_cut_arc_", "p1_", "p2_", "p3_", "h12_", "h23_")
ALLOWED_TIER4_RAY_PREFIXES = ("fv_faint", "tv_faint", "tl_")


def is_maskable_faint_stroke(stroke_key: str) -> bool:
    """Pure check: only faint 2H construction projectors, baselines, and compass arcs may be masked (Tier 3)."""
    return stroke_key.startswith(ALLOWED_MASK_PREFIXES)


def is_tier4_maskable_ray(stroke_key: str) -> bool:
    """Pure check: Tier 4 may additionally mask faint construction rays (`fv_faint`, `tv_faint`, `tl_*`), never HB/loci/XY."""
    if stroke_key in ("fv_hb", "tv_hb", "xy_line", "locus_bp", "locus_b"):
        return False
    return is_maskable_faint_stroke(stroke_key) or stroke_key.startswith(ALLOWED_TIER4_RAY_PREFIXES)


def clipped_length_in_aabb(
    x1: float, y1: float, x2: float, y2: float,
    ax0: float, ay0: float, ax1: float, ay1: float,
) -> float:
    """Liang-Barsky clipped length of segment `(x1,y1)-(x2,y2)` inside AABB `[ax0,ax1]x[ay0,ay1]`."""
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - ax0), (dx, ax1 - x1), (-dy, y1 - ay0), (dy, ay1 - y1)):
        if abs(p) < 1e-12:
            if q < 0.0:
                return 0.0
        else:
            r = q / p
            if p < 0.0:
                if r > t1:
                    return 0.0
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return 0.0
                if r < t1:
                    t1 = r
    return (t1 - t0) * math.hypot(dx, dy) if t1 > t0 else 0.0


def validate_tight_cell_masks(tight_cell_notes: list[dict[str, object]]) -> list[dict[str, object]]:
    """Verify every Tier 3/4 masked label has a mask and only masks allowed faint construction strokes/rays."""
    violations: list[dict[str, object]] = []
    for note in tight_cell_notes:
        tier = note.get("tier")
        if tier not in (3, 4):
            continue
        lbl = str(note.get("label", ""))
        if not note.get("has_mask"):
            violations.append({"label": lbl, "reason": f"tier{tier}_missing_mask"})
        checker = is_maskable_faint_stroke if tier == 3 else is_tier4_maskable_ray
        for sk in note.get("masked_strokes") or []:
            if not checker(str(sk)):
                violations.append({"label": lbl, "reason": "masked_forbidden_stroke", "stroke": str(sk)})
    return violations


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
    stagger_info: dict | None = None,
    placement_violations: list[dict[str, object]] | None = None,
    tight_cell_notes: list[dict[str, object]] | None = None,
) -> dict[str, object]:
    """Export `actual.json` (when all dots exist) and `qc_report_<frame>.json`; fail on violations."""
    tok = load_tokens()
    min_clr = float(tok["layout"]["label_clearance_min_mm"])
    tight_clr = float(tok["layout"].get("point_label_tight_clearance_mm", 1.4))
    tight_labels = {str(n.get("label")) for n in (tight_cell_notes or [])}
    masked_pairs: dict[str, set[str]] = {}
    for _n in tight_cell_notes or []:
        _t = _n.get("tier")
        if _t in (3, 4) and _n.get("has_mask"):
            _chk = is_maskable_faint_stroke if _t == 3 else is_tier4_maskable_ray
            masked_pairs.setdefault(str(_n.get("label")), set()).update(
                str(sk) for sk in (_n.get("masked_strokes") or []) if _chk(str(sk))
            )
    thick_keys = {"fv_hb", "tv_hb", "xy_line", "locus_bp", "locus_b"}

    if len(exported_dots) == len(verified["coordinates_mm_xy_relative"]):
        actual = {
            "coordinates_mm_xy_relative": {
                k: [round(v, 3) for v in pt_to_mm(dot.get_center())]  # type: ignore[attr-defined]
                for k, dot in exported_dots.items()
            },
            "derived": verified.get("derived", {}),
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
    masked_pairs_list: list[list[str]] = []
    for lbl_name, lbl_mob in labels_tracked:
        for stroke_key, (segs, leader_owner) in stroke_segments.items():
            if leader_owner is not None and leader_owner == lbl_name:
                continue
            dist_mm = aabb_to_segments_mm(lbl_mob, segs, scale)
            if stroke_key in masked_pairs.get(lbl_name, set()):
                masked_pairs_list.append([lbl_name, stroke_key])
                continue
            if dist_mm < min_label_stroke_mm:
                min_label_stroke_mm = dist_mm
            req_clr = tight_clr if (lbl_name in tight_labels and stroke_key not in thick_keys) else min_clr
            if dist_mm < req_clr:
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
    angle_arc_keys = {"θ": "arc_theta", "φ": "arc_phi", "α": "arc_alpha", "β": "arc_beta"}
    max_arc_dist_mm = float(tok["angles"]["max_label_arc_dist_mm"])
    min_arc_gap_mm = float(tok["angles"]["arc_arc_min_gap_mm"])
    side_tol_deg = float(tok["angles"]["label_side_tolerance_deg"])

    arc_arc_gap_violations: list[dict[str, object]] = []
    active_arcs = [(sym, stroke_segments[k][0]) for sym, k in angle_arc_keys.items() if k in stroke_segments]
    for i in range(len(active_arcs)):
        sym_i, segs_i = active_arcs[i]
        for j in range(i + 1, len(active_arcs)):
            sym_j, segs_j = active_arcs[j]
            gap_mm = polyline_min_dist_mm(segs_i, segs_j, scale)
            if gap_mm < min_arc_gap_mm:
                arc_arc_gap_violations.append(
                    {"pair": [sym_i, sym_j], "gap_mm": round(gap_mm, 3), "min_allowed_mm": min_arc_gap_mm}
                )

    label_side_violations: list[dict[str, object]] = []
    label_text_violations: list[dict[str, object]] = []
    for lbl_name, lbl_mob in labels_tracked:
        if lbl_name in angle_specs:
            v = check_label_side(lbl_name, pt_to_mm(lbl_mob.get_center()), angle_specs[lbl_name], side_tol_deg)
            if v is not None:
                label_side_violations.append(v)
        if lbl_name in ANGLE_SYMBOL_TO_KEY:
            txt = str(getattr(lbl_mob, "_orthoflow_text", getattr(lbl_mob, "original_text", getattr(lbl_mob, "text", ""))))
            given_flag = is_angle_given(verified, lbl_name)
            exp_full = angle_label_text(verified, lbl_name)
            if not given_flag:
                if "=" in txt or txt != lbl_name:
                    label_text_violations.append({"label": lbl_name, "text": txt, "reason": "computed_angle_shows_value"})
            else:
                if txt == lbl_name:
                    if not any(fb.get("label") == lbl_name for fb in angle_label_fallbacks):
                        label_text_violations.append({"label": lbl_name, "text": txt, "reason": "given_symbol_only_without_fallback"})
                elif txt != exp_full:
                    label_text_violations.append({"label": lbl_name, "text": txt, "expected": exp_full, "reason": "unexpected_label_text"})

    label_arc_distance_violations: list[dict[str, object]] = []
    for lbl_name, lbl_mob in labels_tracked:
        own_key = angle_arc_keys.get(lbl_name)
        if not own_key or own_key not in stroke_segments:
            continue
        own_dist = aabb_to_segments_mm(lbl_mob, stroke_segments[own_key][0], scale)
        other_dists = {
            other_sym: aabb_to_segments_mm(lbl_mob, stroke_segments[other_key][0], scale)
            for other_sym, other_key in angle_arc_keys.items()
            if other_sym != lbl_name and other_key in stroke_segments
        }
        closest_other_sym = min(other_dists, key=other_dists.get) if other_dists else None
        closest_other_mm = other_dists[closest_other_sym] if closest_other_sym else float("inf")
        if own_dist > max_arc_dist_mm or own_dist >= closest_other_mm:
            label_arc_distance_violations.append(
                {
                    "label": lbl_name,
                    "own_arc_mm": round(own_dist, 3),
                    "max_allowed_mm": max_arc_dist_mm,
                    "closest_other_arc": closest_other_sym,
                    "closest_other_mm": round(closest_other_mm, 3) if closest_other_sym else None,
                }
            )

    instrument_overlaps = check_instrument_overlaps(active_instrument, ui_cards, labels_tracked, exported_dots)
    locus_violations = check_locus_regression(verified, labels_tracked, pt_to_mm, locus_max_x_mm)
    point_assoc_violations = check_point_label_association(exported_dots, labels_tracked, stroke_segments, scale)
    segment_tag_violations = check_segment_tag_association(verified, labels_tracked, stroke_segments, pt_to_mm, scale)
    dim_alignment_violations = check_aligned_dim_labels(labels_tracked, stroke_segments)
    mask_violations = validate_tight_cell_masks(list(tight_cell_notes or []))
    angle_placement_violations = list(placement_violations or [])
    arc_warnings = [
        w for w in ((stagger_info or {}).get("warnings") or [])
        if angle_arc_keys.get(str(w.get("arc"))) in stroke_segments
    ]

    all_violations = (
        label_label_violations
        + label_stroke_violations
        + semantic_violations
        + angle_leader_violations
        + arc_arc_gap_violations
        + label_side_violations
        + label_text_violations
        + angle_placement_violations
        + label_arc_distance_violations
        + instrument_overlaps
        + locus_violations
        + point_assoc_violations
        + segment_tag_violations
        + dim_alignment_violations
        + mask_violations
    )
    safe_tag = stop_at.replace("θ", "theta").replace("φ", "phi").replace("β", "beta").replace("α", "alpha")
    label_texts = {name: str(getattr(mob, "text", "")) for name, mob in labels_tracked if hasattr(mob, "text")}
    report = {
        "problem_id": verified["id"],
        "stop_at": stop_at,
        "label_count": len(labels_tracked),
        "label_texts": label_texts,
        "min_clearance_mm": round(min(min_label_label_mm, min_label_stroke_mm), 3),
        "min_label_label_mm": round(min_label_label_mm, 3),
        "min_label_stroke_mm": round(min_label_stroke_mm, 3),
        "violations": all_violations,
        "warnings": arc_warnings,
        "label_label_violations": label_label_violations,
        "label_stroke_violations": label_stroke_violations,
        "semantic_violations": semantic_violations,
        "angle_leader_violations": angle_leader_violations,
        "arc_arc_gap_violations": arc_arc_gap_violations,
        "label_side_violations": label_side_violations,
        "label_text_violations": label_text_violations,
        "angle_placement_violations": angle_placement_violations,
        "label_arc_distance_violations": label_arc_distance_violations,
        "point_label_association_violations": point_assoc_violations,
        "segment_tag_association_violations": segment_tag_violations,
        "dim_alignment_violations": dim_alignment_violations,
        "tight_cell_notes": list(tight_cell_notes or []),
        "masked_pairs": masked_pairs_list,
        "arc_stagger": stagger_info or {},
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
