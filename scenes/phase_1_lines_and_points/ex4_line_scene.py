"""Parameterized Manim CE (Cairo) scene for 102ES Ex.4 straight-line problems.

Reads ALL coordinates, derived values, loci, arcs, result lines, scale, and
frame_path strictly from problems/ex4/qNN/verified.json via orthoflow_engine.
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from manim import Arc, Create, FadeIn, FadeOut, LEFT, Line, RIGHT, Rotate, Scene, Transform, UP, VGroup, Write, config

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orthoflow_engine import (  # noqa: E402
    RollerController,
    StepCardManager,
    angle_label_text,
    beat_hold,
    build_compass_at,
    build_intro_cards,
    build_protractor,
    build_result_card,
    compute_sheet_transform,
    draw_active_stroke,
    export_and_qc,
    is_angle_given,
    load_tokens,
    make_aligned_dim,
    make_point_dot,
    make_text,
    place_angle_label_smart,
    place_segment_label_smart,
    play_ending_slides,
    prepare_ex4_bundle,
    validate_route,
    write_beat_timestamps,
)

config.renderer = "cairo"
config.background_color = load_tokens()["colors"]["sheet_bg"]

DEFAULT_PROBLEM_PATH = REPO_ROOT / "problems" / "ex4" / "q06" / "verified.json"
STOP_ALIASES = {"B3T": "B3-θ", "B3-theta": "B3-θ", "B3TV": "B3-TV", "B3T1": "B3-T1", "B3T2": "B3-T2", "B3P": "B3-φ", "B3-phi": "B3-φ", "B3B": "B3-β", "B3-beta": "B3-β"}


class Ex4LineScene(Scene):
    """Generic stepwise First-Angle scene reading problems/ex4/qNN/verified.json."""

    def __init__(self, problem_path: str | Path | None = None, **kwargs) -> None:
        super().__init__(**kwargs)
        p = Path(problem_path or os.environ.get("PROBLEM_PATH") or DEFAULT_PROBLEM_PATH)
        self.problem_path = p if p.is_absolute() else (REPO_ROOT / p)

    def construct(self) -> None:
        tok = load_tokens()
        col, sw, fs, lay, z_ord = tok["colors"], tok["strokes"], tok["font"]["sizes"], tok["layout"], tok["layout"]["scene_z_order"]
        verified = json.loads(self.problem_path.read_text(encoding="utf-8"))
        validate_route(verified["route"])
        scale, _, _, mm_pt, pt_to_mm = compute_sheet_transform(verified)

        frame_path: list[str] = list(verified["frame_path"])
        valid_stops = frame_path + ["SLIDE_A", "SLIDE_B", "SLIDE_C"]
        env_stop = os.environ.get("STOP_AT", "").strip()
        stop_at = STOP_ALIASES.get(env_stop or frame_path[-1], env_stop or frame_path[-1])
        if stop_at not in valid_stops:
            raise ValueError(f"Invalid STOP_AT={env_stop!r}; expected one of {valid_stops}")
        stop_idx = frame_path.index(stop_at) if stop_at in frame_path else -1

        out_dir = Path(os.environ.get("OUT_DIR") or (REPO_ROOT / "scenes" / "phase_1_lines_and_points" / verified["id"]))
        out_dir.mkdir(parents=True, exist_ok=True)

        b = prepare_ex4_bundle(verified, mm_pt, scale)
        k_ap, k_bp, k_a, k_b, k_b1p, k_b1, k_b2p, k_b2 = b["keys"]
        c, pt, spans, has_ref, m, loc, ang = b["c"], b["pt"], b["spans"], b["has_ref"], b["mobs"], b["loci"], b["angles"]
        coords, derived, arcs_spec, angle_specs, arc_segs, future_segs, stagger_info = b["coords"], b["derived"], b["arcs_spec"], b["angle_specs"], b["arc_segs"], b["future_stroke_segs"], b["stagger_info"]
        if stagger_info.get("adjusted"):
            print(f"[STAGGER] {verified['id']}: step={stagger_info['stagger_step_mm']} mm radii={stagger_info['radii_mm']} min_gap={stagger_info['min_arc_gap_mm']} mm")

        labels_tracked, strokes_tracked, exported_dots = [], {}, {}
        angle_label_fallbacks, angle_placement_violations, hb_items, two_h_items, dash_dot_items, dashed_hidden_items = [], [], [], [], [], []
        geometry_for_overlap, temp_dim_mobs, result_box_corner = [], [], "none"
        beats, t_cursor = [], 0.0

        def record_beat(beat_id: str, anim_dur: float, hold_dur: float) -> None:
            nonlocal t_cursor
            beats.append({"id": beat_id, "start": round(t_cursor, 3), "end": round(t_cursor + anim_dur + hold_dur, 3), "hold": round(hold_dur, 3)})
            t_cursor += anim_dur + hold_dur

        roller = RollerController(self, scale, spans["ymax"] - spans["ymin"])
        reg_label = lambda name, mob: (labels_tracked.append((name, mob)), mob)[1]
        unreg_label = lambda name: labels_tracked.__setitem__(slice(None), [(n, obj) for n, obj in labels_tracked if n != name])

        title_lbl, q_card, given_intro, given_txt = build_intro_cards(verified)
        step_mgr = StepCardManager(self, len(frame_path), reg_label, unreg_label)
        self.play(Write(title_lbl), FadeIn(q_card), run_time=1.0)
        self.wait(beat_hold("INTRO_QUESTION"))
        record_beat("INTRO_QUESTION", 1.0, beat_hold("INTRO_QUESTION"))
        self.play(FadeIn(given_intro), run_time=0.8)
        self.wait(beat_hold("INTRO_GIVEN"))
        record_beat("INTRO_GIVEN", 0.8, beat_hold("INTRO_GIVEN"))
        self.play(FadeOut(title_lbl, q_card), run_time=0.6)
        self.play(given_intro.animate.scale(float(tok["card_presets"]["given"]["scale"])).to_corner(UP + LEFT, buff=float(lay["card_corner_buff"])), FadeIn(step_mgr.box), run_time=1.0)
        reg_label("Given", given_txt)
        geometry_for_overlap.extend([given_intro, step_mgr.box])

        def run_b3(step_num: int, sym: str, ang_val: float, ang_deg: float, c_ref: tuple[float, float], pt_ref: np.ndarray, k_ref: str, pt_tl: np.ndarray, c_tl: tuple[float, float], k_tl: str, has_r: bool, ref_mob: Line, ref_key: str, tl_mob: Line, tl_key: str, arc_mob: Arc, arc_key: str, dim_key: str, dim_off: float, flip_s: bool, lbl_off: np.ndarray, show_dim: bool = True) -> None:
            step_desc = (
                f"Center protractor at {k_ref} to mark {sym} = {ang_val:g}°. Align roller scale along ray to {k_tl}."
                if not show_dim
                else f"Center protractor at {k_ref} to mark {sym} = {ang_val:g}°. Align roller scale (0 at {k_ref}) for TL = {float(derived['TL']):g} mm to {k_tl}."
            )
            step_mgr.show_step(step_num, step_desc)
            dot_tl = make_point_dot(pt_tl, str(col["points"]["tl_endpoints"]), radius=0.056)
            exported_dots[k_tl] = dot_tl
            lbl_tl = reg_label(k_tl, make_text(k_tl, font_size=int(fs["point_label"])).move_to(pt_tl + lbl_off))
            if show_dim:
                dim_g, dim_lbl = make_aligned_dim(mm_pt, scale, c_ref, c_tl, offset_mm=dim_off, label_text=f"{float(derived['TL']):g}")
                reg_label(dim_key, dim_lbl)
                strokes_tracked[dim_key] = (dim_g, None)
                temp_dim_mobs.append((dim_key, dim_g, dim_key, dim_lbl))
                two_h_items.append(f"dim_{tl_key} (1.5)")
            if has_r and ref_key not in strokes_tracked:
                strokes_tracked[ref_key] = (ref_mob, None)
                two_h_items.append(f"{ref_key} (1.5)")
                geometry_for_overlap.append(ref_mob)
                roller.move(roller.pose(pt_ref, mm_pt(spans["ref_max_x"], c_ref[1]), flip_side=flip_s, zero_at_start=True), run_time=0.6)
                draw_active_stroke(self, ref_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
            strokes_tracked[tl_key], strokes_tracked[arc_key] = (tl_mob, None), (arc_mob, None)
            two_h_items.extend([f"TL_{k_ref}{k_tl} (1.5)", f"{arc_key} (1.5)"])
            geometry_for_overlap.extend([tl_mob, dot_tl, arc_mob])
            ang_txt = angle_label_text(verified, sym)
            ang_given = is_angle_given(verified, sym)
            lbl_ang, _ = place_angle_label_smart(sym, ang_txt, str(col["angle"]), c_ref, float(angle_specs[sym]["r_mm"]), 0.0, ang_deg, arc_mob, mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=(sym if ang_given else None), arc_segs_by_name=arc_segs, is_given=ang_given, placement_violations=angle_placement_violations)
            reg_label(sym, lbl_ang)
            roller.park(run_time=0.5)
            prot_r = float(tok["radii"]["protractor_default"])
            prot = build_protractor(radius=prot_r, downward=(ang_deg < 0)).shift(pt_ref).set_z_index(int(z_ord["protractor"]))
            t_dir = np.array([math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg)), 0.0])
            rim_pt = pt_ref + t_dir * prot_r
            rim_tick = Line(rim_pt - t_dir * 0.10, rim_pt + t_dir * 0.08, stroke_width=2.8, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
            rim_ray = Line(pt_ref, rim_pt, stroke_width=2.2, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
            self.play(FadeIn(prot), Create(arc_mob), run_time=0.85)
            self.play(Create(rim_ray), Create(rim_tick), run_time=0.6)
            ruler_tl = roller.pose(pt_ref, pt_tl, flip_side=flip_s, zero_at_start=True).set_z_index(int(z_ord["roller"]))
            self.play(FadeOut(prot), Transform(roller.active, ruler_tl), run_time=0.8)
            draw_active_stroke(self, tl_mob, str(col["two_h"]), float(sw["two_h"]), extra_after=FadeOut(VGroup(rim_ray, rim_tick)))
            self.play(FadeIn(dot_tl), Write(lbl_ang), run_time=0.55)
            roller.park(run_time=0.5)
            if show_dim:
                self.play(Write(lbl_tl), Create(dim_g), run_time=0.65)
                self.play(FadeIn(dim_lbl), run_time=0.45)
            else:
                self.play(Write(lbl_tl), run_time=0.55)
            self.wait(beat_hold(f"B3-{sym}"))
            record_beat(f"B3-{sym}", 6.2, beat_hold(f"B3-{sym}"))

        def run_b3_tl_from_view(
            step_num: int,
            beat_id: str,
            sym: str,
            ang_deg: float,
            base_c: tuple[float, float],
            base_pt: np.ndarray,
            base_k: str,
            has_base_ref: bool,
            base_ref_mob: Line,
            base_ref_key: str,
            base_flip: bool,
            foot_c: tuple[float, float],
            foot_pt: np.ndarray,
            foot_k: str,
            foot_lbl_off: np.ndarray,
            tl_ref_c: tuple[float, float],
            tl_ref_pt: np.ndarray,
            tl_ref_k: str,
            has_tl_ref: bool,
            tl_ref_mob: Line,
            tl_ref_key: str,
            tl_flip: bool,
            tl_end_c: tuple[float, float],
            tl_end_pt: np.ndarray,
            tl_end_k: str,
            tl_end_lbl_off: np.ndarray,
            proj_mob: Line,
            proj_key: str,
            tl_mob: Line,
            tl_key: str,
            arc_mob: Arc,
            arc_key: str,
            view_name: str,
            view_dim_val: float,
            view_dim_key: str,
            view_dim_off: float,
            tl_dim_key: str,
            tl_dim_off: float,
            show_view_dim: bool = True,
            show_tl_dim: bool = True,
        ) -> None:
            tl_val = float(derived["TL"])
            tl_desc = f"TL = {tl_val:g} mm" if show_tl_dim else "TL"
            step_mgr.show_step(
                step_num,
                f"Mark {foot_k} on {view_name} baseline ({base_k}{foot_k} = {view_dim_val:g} mm); draw perpendicular. Compass from {tl_ref_k} (r = {tl_desc}) cuts at {tl_end_k}; protractor marks {sym}.",
            )
            dot_foot = make_point_dot(foot_pt, str(col["points"]["aux_feet"]), radius=0.056)
            dot_tl_end = make_point_dot(tl_end_pt, str(col["points"]["tl_endpoints"]), radius=0.056)
            exported_dots[foot_k], exported_dots[tl_end_k] = dot_foot, dot_tl_end
            lbl_foot = reg_label(foot_k, make_text(foot_k, font_size=int(fs["point_label"])).move_to(foot_pt + foot_lbl_off))
            lbl_tl_end = reg_label(tl_end_k, make_text(tl_end_k, font_size=int(fs["point_label"])).move_to(tl_end_pt + tl_end_lbl_off))
            if has_base_ref and base_ref_key not in strokes_tracked:
                strokes_tracked[base_ref_key] = (base_ref_mob, None)
                two_h_items.append(f"{base_ref_key} (1.5)")
                geometry_for_overlap.append(base_ref_mob)
                roller.move(roller.pose(base_pt, mm_pt(spans["ref_max_x"], base_c[1]), flip_side=base_flip, zero_at_start=True), run_time=0.6)
                draw_active_stroke(self, base_ref_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
            roller.move(roller.pose(base_pt, foot_pt, flip_side=base_flip, zero_at_start=True), run_time=0.55)
            self.play(FadeIn(dot_foot), Write(lbl_foot), run_time=0.55)
            if show_view_dim:
                dim_v_g, dim_v_lbl = make_aligned_dim(mm_pt, scale, base_c, foot_c, offset_mm=view_dim_off, label_text=f"{view_dim_val:g}", t_label=0.72)
                reg_label(view_dim_key, dim_v_lbl)
                strokes_tracked[view_dim_key] = (dim_v_g, None)
                temp_dim_mobs.append((view_dim_key, dim_v_g, view_dim_key, dim_v_lbl))
                two_h_items.append(f"dim_{view_name} (1.5)")
                geometry_for_overlap.append(dim_v_g)
                self.play(Create(dim_v_g), FadeIn(dim_v_lbl), run_time=0.65)
            strokes_tracked[proj_key] = (proj_mob, None)
            two_h_items.append(f"proj_{foot_k}->{tl_end_k} (1.5)")
            geometry_for_overlap.extend([proj_mob, dot_foot, dot_tl_end])
            roller.move(roller.pose(foot_pt, tl_end_pt, flip_side=True, zero_at_start=False), run_time=0.65)
            draw_active_stroke(self, proj_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.75)
            if has_tl_ref and tl_ref_key not in strokes_tracked:
                strokes_tracked[tl_ref_key] = (tl_ref_mob, None)
                two_h_items.append(f"{tl_ref_key} (1.5)")
                geometry_for_overlap.append(tl_ref_mob)
                roller.move(roller.pose(tl_ref_pt, mm_pt(spans["ref_max_x"], tl_ref_c[1]), flip_side=tl_flip, zero_at_start=True), run_time=0.6)
                draw_active_stroke(self, tl_ref_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
            roller.park(run_time=0.5)
            # Compass swing cutting perpendicular at tl_end_pt (short 2H continuous arc)
            cut_span_rad = math.radians(10.0)
            tl_r_units = tl_val * scale
            end_ang = math.atan2(tl_end_pt[1] - tl_ref_pt[1], tl_end_pt[0] - tl_ref_pt[0])
            cut_start = end_ang - cut_span_rad
            cut_arc = Arc(radius=tl_r_units, start_angle=cut_start, angle=2.0 * cut_span_rad, arc_center=tl_ref_pt, stroke_width=float(sw["two_h"]), color=str(col["locus_highlight"]))
            cut_from = tl_ref_pt + tl_r_units * np.array([math.cos(cut_start), math.sin(cut_start), 0.0])
            cut_key = f"tl_cut_arc_{tl_key}"
            strokes_tracked[cut_key] = (cut_arc, None)
            two_h_items.append(f"{cut_key} (1.5 continuous)")
            geometry_for_overlap.append(cut_arc)
            comp = build_compass_at(tl_ref_pt, cut_from).set_z_index(int(z_ord["rim_compass"]))
            self.play(FadeIn(comp), run_time=0.4)
            self.play(Rotate(comp, angle=2.0 * cut_span_rad, about_point=tl_ref_pt), Create(cut_arc), run_time=0.95)
            self.play(cut_arc.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)
            # Protractor marks rim tick + ray and places symbol-only (or given) angle label
            strokes_tracked[tl_key], strokes_tracked[arc_key] = (tl_mob, None), (arc_mob, None)
            two_h_items.extend([f"TL_{tl_ref_k}{tl_end_k} (1.5)", f"{arc_key} (1.5)"])
            geometry_for_overlap.extend([tl_mob, arc_mob])
            ang_txt = angle_label_text(verified, sym)
            ang_given = is_angle_given(verified, sym)
            lbl_ang, _ = place_angle_label_smart(sym, ang_txt, str(col["angle"]), tl_ref_c, float(angle_specs[sym]["r_mm"]), 0.0, ang_deg, arc_mob, mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=(sym if ang_given else None), arc_segs_by_name=arc_segs, is_given=ang_given, placement_violations=angle_placement_violations)
            reg_label(sym, lbl_ang)
            prot_r = float(tok["radii"]["protractor_default"])
            prot = build_protractor(radius=prot_r, downward=(ang_deg < 0)).shift(tl_ref_pt).set_z_index(int(z_ord["protractor"]))
            t_dir = np.array([math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg)), 0.0])
            rim_pt = tl_ref_pt + t_dir * prot_r
            rim_tick = Line(rim_pt - t_dir * 0.10, rim_pt + t_dir * 0.08, stroke_width=2.8, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
            rim_ray = Line(tl_ref_pt, rim_pt, stroke_width=2.2, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
            self.play(FadeIn(prot), Create(arc_mob), run_time=0.85)
            self.play(Create(rim_ray), Create(rim_tick), run_time=0.6)
            ruler_tl = roller.pose(tl_ref_pt, tl_end_pt, flip_side=tl_flip, zero_at_start=True).set_z_index(int(z_ord["roller"]))
            self.play(FadeOut(prot), Transform(roller.active, ruler_tl), run_time=0.8)
            draw_active_stroke(self, tl_mob, str(col["two_h"]), float(sw["two_h"]), extra_after=FadeOut(VGroup(rim_ray, rim_tick)))
            self.play(FadeIn(dot_tl_end), Write(lbl_ang), run_time=0.55)
            roller.park(run_time=0.5)
            if show_tl_dim:
                dim_tl_g, dim_tl_lbl = make_aligned_dim(mm_pt, scale, tl_ref_c, tl_end_c, offset_mm=tl_dim_off, label_text=f"{tl_val:g}")
                reg_label(tl_dim_key, dim_tl_lbl)
                strokes_tracked[tl_dim_key] = (dim_tl_g, None)
                temp_dim_mobs.append((tl_dim_key, dim_tl_g, tl_dim_key, dim_tl_lbl))
                two_h_items.append(f"dim_{tl_key} (1.5)")
                self.play(Write(lbl_tl_end), Create(dim_tl_g), run_time=0.65)
                self.play(FadeIn(dim_tl_lbl), run_time=0.45)
            else:
                self.play(Write(lbl_tl_end), run_time=0.55)
            self.wait(beat_hold(beat_id))
            record_beat(beat_id, 8.8, beat_hold(beat_id))

        for idx, frame_id in enumerate(frame_path):
            step_num = idx + 1
            if frame_id == "B1":
                step_mgr.show_step(step_num, "Align roller scale horizontally near sheet center. Draw reference line XY (2H) and label X, Y.")
                x_lbl, y_lbl = reg_label("X", make_text("X", font_size=int(fs["xy_label"])).next_to(m["xy_left"], LEFT, buff=0.14)), reg_label("Y", make_text("Y", font_size=int(fs["xy_label"])).next_to(m["xy_right"], RIGHT, buff=0.14))
                strokes_tracked["xy_line"] = (m["xy_line"], None)
                two_h_items.append("XY (2.0, #1E293B)")
                geometry_for_overlap.append(m["xy_line"])
                roller.move(roller.pose(m["xy_left"], m["xy_right"], flip_side=True, zero_at_start=False), run_time=0.6)
                draw_active_stroke(self, m["xy_line"], str(col["xy"]), float(sw["xy"]), extra_after=Write(x_lbl))
                self.play(Write(y_lbl), run_time=0.5)
                self.wait(beat_hold("B1"))
                record_beat("B1", 2.75, beat_hold("B1"))
            elif frame_id == "B2":
                on_xy = abs(c["ap"][1] - c["a"][1]) < 0.1
                step_mgr.show_step(step_num, f"Set roller scale vertically on End-A projector. Plot {k_ap} and {k_a} directly on XY (z=0, y=0)." if on_xy else f"Align roller scale vertically (0 at XY). Plot {k_ap} ({abs(c['ap'][1]):g} mm {'above' if c['ap'][1] > 0 else 'below'} XY) and {k_a} ({abs(c['a'][1]):g} mm {'below' if c['a'][1] < 0 else 'above'} XY).")
                dot_ap, dot_a = make_point_dot(pt["ap"], str(col["points"]["a_ref"])), make_point_dot(pt["a"], str(col["points"]["a_ref"]))
                exported_dots[k_ap], exported_dots[k_a] = dot_ap, dot_a
                strokes_tracked["proj_a"] = (m["proj_a"], None)
                two_h_items.append("proj_a (1.5)")
                geometry_for_overlap.extend([m["proj_a"], dot_ap, dot_a])
                roller.move(roller.pose(m["proj_a"].get_end(), m["proj_a"].get_start(), flip_side=True, zero_at_start=False), run_time=0.65)
                draw_active_stroke(self, m["proj_a"], str(col["two_h"]), float(sw["two_h"]), run_time=0.75)
                if abs(c["ap"][1]) > 0.1:
                    roller.move(roller.pose(mm_pt(c["ap"][0], 0.0), pt["ap"], flip_side=True, zero_at_start=True), run_time=0.55)
                self.play(FadeIn(dot_ap), run_time=0.45)
                if on_xy:
                    lbl_ap, lbl_a = reg_label(k_ap, make_text(k_ap, font_size=int(fs["point_label"])).move_to(mm_pt(-8.0, 5.2))), reg_label(k_a, make_text(k_a, font_size=int(fs["point_label"])).move_to(mm_pt(-8.0, -5.2)))
                    roller.park(run_time=0.5)
                    self.play(FadeIn(dot_a), Write(lbl_ap), run_time=0.65)
                    self.play(Write(lbl_a), run_time=0.55)
                else:
                    ap_lx = -9.5 if abs(c["ap"][1]) < 0.1 else -5.6
                    ap_ly = 4.5 if abs(c["ap"][1]) < 0.1 else (c["ap"][1] - 5.0)
                    a_lx = -8.0 if abs(c["a"][1]) < 0.1 else -5.6
                    a_ly = -5.2 if abs(c["a"][1]) < 0.1 else (c["a"][1] + 5.0)
                    lbl_ap, lbl_a = reg_label(k_ap, make_text(k_ap, font_size=int(fs["point_label"])).move_to(mm_pt(ap_lx, ap_ly))), reg_label(k_a, make_text(k_a, font_size=int(fs["point_label"])).move_to(mm_pt(a_lx, a_ly)))
                    if abs(c["a"][1]) > 0.1:
                        roller.move(roller.pose(mm_pt(c["a"][0], 0.0), pt["a"], flip_side=False, zero_at_start=True), run_time=0.55)
                    self.play(FadeIn(dot_a), Write(lbl_ap), run_time=0.6)
                    self.play(Write(lbl_a), run_time=0.5)
                    roller.park(run_time=0.5)
                    for key_p, p1_m, p2_m, v_mm in [(k_ap, (0.0, 0.0), c["ap"], c["ap"][1]), (k_a, c["a"], (0.0, 0.0), c["a"][1])]:
                        if abs(v_mm) > 0.1:
                            d_g, d_lbl = make_aligned_dim(mm_pt, scale, p1_m, p2_m, offset_mm=float(lay["dim_offset_a_mm"]), label_text=f"{abs(v_mm):g}")
                            reg_label(f"dim_{key_p}", d_lbl)
                            strokes_tracked[f"dim_{key_p}"] = (d_g, None)
                            two_h_items.append(f"dim_{abs(v_mm):g} (1.5)")
                            geometry_for_overlap.append(d_g)
                            self.play(Create(d_g), FadeIn(d_lbl), run_time=0.75)
                self.wait(beat_hold("B2"))
                record_beat("B2", 5.5, beat_hold("B2"))
            elif frame_id == "B3-TV":
                tv_val, th_val, th_deg = float(derived["TV"]), float(derived["theta"]), ang["theta"]
                step_mgr.show_step(step_num, f"Mark {k_b1} on TV baseline ({k_a}{k_b1} = {tv_val:g} mm); raise projector. Protractor at {k_ap} marks θ = {th_val:g}°; ray cuts projector at {k_b1p}.")
                dot_b1 = make_point_dot(pt["b1"], str(col["points"]["aux_feet"]), radius=0.056)
                dot_b1p = make_point_dot(pt["b1p"], str(col["points"]["aux_feet"]), radius=0.056)
                exported_dots[k_b1], exported_dots[k_b1p] = dot_b1, dot_b1p
                lbl_b1 = reg_label(k_b1, make_text(k_b1, font_size=int(fs["point_label"])).move_to(pt["b1"] + np.array([0.28, 0.26 if ang["phi"] >= 0 else -0.26, 0.0])))
                lbl_b1p = reg_label(k_b1p, make_text(k_b1p, font_size=int(fs["point_label"])).move_to(pt["b1p"] + np.array([0.28, 0.26 if th_deg >= 0 else -0.26, 0.0])))
                dim_tv_g, dim_tv_lbl = make_aligned_dim(mm_pt, scale, c["a"], c["b1"], offset_mm=float(lay["dim_offset_tl_mm"]), label_text=f"{tv_val:g}", t_label=0.82)
                reg_label("TV_dim", dim_tv_lbl)
                strokes_tracked["TV_dim"] = (dim_tv_g, None)
                temp_dim_mobs.append(("TV_dim", dim_tv_g, "TV_dim", dim_tv_lbl))
                if has_ref["a"]:
                    strokes_tracked["ref_a"] = (m["ref_a"], None)
                    two_h_items.append("ref_a (1.5)")
                    geometry_for_overlap.append(m["ref_a"])
                    roller.move(roller.pose(pt["a"], mm_pt(spans["ref_max_x"], c["a"][1]), flip_side=False, zero_at_start=True), run_time=0.6)
                    draw_active_stroke(self, m["ref_a"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                roller.move(roller.pose(pt["a"], pt["b1"], flip_side=False, zero_at_start=True), run_time=0.55)
                self.play(FadeIn(dot_b1), Write(lbl_b1), run_time=0.55)
                self.play(Create(dim_tv_g), FadeIn(dim_tv_lbl), run_time=0.65)
                strokes_tracked["proj_b1"] = (m["proj_b1"], None)
                two_h_items.extend([f"proj_{k_b1}->{k_b1p} (1.5)", "dim_TV (1.5)"])
                geometry_for_overlap.extend([m["proj_b1"], dot_b1, dot_b1p, dim_tv_g])
                roller.move(roller.pose(pt["b1"], pt["b1p"], flip_side=True, zero_at_start=False), run_time=0.65)
                draw_active_stroke(self, m["proj_b1"], str(col["two_h"]), float(sw["two_h"]), run_time=0.75)
                if has_ref["ap"]:
                    strokes_tracked["ref_ap"] = (m["ref_ap"], None)
                    two_h_items.append("ref_ap (1.5)")
                    geometry_for_overlap.append(m["ref_ap"])
                    roller.move(roller.pose(pt["ap"], mm_pt(spans["ref_max_x"], c["ap"][1]), flip_side=True, zero_at_start=True), run_time=0.6)
                    draw_active_stroke(self, m["ref_ap"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                strokes_tracked["tl_fv"], strokes_tracked["arc_theta"] = (m["tl_fv"], None), (m["arc_theta"], None)
                two_h_items.extend([f"TL_{k_ap}{k_b1p} (1.5)", "arc_theta (1.5)"])
                geometry_for_overlap.extend([m["tl_fv"], m["arc_theta"]])
                th_txt = angle_label_text(verified, "θ")
                th_given = is_angle_given(verified, "θ")
                lbl_theta, _ = place_angle_label_smart("θ", th_txt, str(col["angle"]), c["ap"], ang["r_theta"], 0.0, th_deg, m["arc_theta"], mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=("θ" if th_given else None), arc_segs_by_name=arc_segs, is_given=th_given, placement_violations=angle_placement_violations)
                reg_label("θ", lbl_theta)
                roller.park(run_time=0.5)
                prot_r = float(tok["radii"]["protractor_default"])
                prot = build_protractor(radius=prot_r, downward=(th_deg < 0)).shift(pt["ap"]).set_z_index(int(z_ord["protractor"]))
                t_dir = np.array([math.cos(math.radians(th_deg)), math.sin(math.radians(th_deg)), 0.0])
                rim_pt = pt["ap"] + t_dir * prot_r
                rim_tick = Line(rim_pt - t_dir * 0.10, rim_pt + t_dir * 0.08, stroke_width=2.8, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                rim_ray = Line(pt["ap"], rim_pt, stroke_width=2.2, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                self.play(FadeIn(prot), Create(m["arc_theta"]), run_time=0.85)
                self.play(Create(rim_ray), Create(rim_tick), run_time=0.6)
                ruler_ray = roller.pose(pt["ap"], pt["b1p"], flip_side=(th_deg >= 0), zero_at_start=True).set_z_index(int(z_ord["roller"]))
                self.play(FadeOut(prot), Transform(roller.active, ruler_ray), run_time=0.8)
                draw_active_stroke(self, m["tl_fv"], str(col["two_h"]), float(sw["two_h"]), extra_after=FadeOut(VGroup(rim_ray, rim_tick)))
                self.play(FadeIn(dot_b1p), Write(lbl_theta), run_time=0.55)
                roller.park(run_time=0.5)
                self.play(Write(lbl_b1p), run_time=0.45)
                self.wait(beat_hold("B3-TV"))
                record_beat("B3-TV", 8.0, beat_hold("B3-TV"))
            elif frame_id == "B3-T1":
                run_b3_tl_from_view(
                    step_num, "B3-T1", "θ", ang["theta"],
                    c["a"], pt["a"], k_a, has_ref["a"], m["ref_a"], "ref_a", False,
                    c["b1"], pt["b1"], k_b1, np.array([0.28, -0.26, 0.0]),
                    c["ap"], pt["ap"], k_ap, has_ref["ap"], m["ref_ap"], "ref_ap", True,
                    c["b1p"], pt["b1p"], k_b1p, np.array([0.30, 0.28 if ang["theta"] >= 0 else -0.28, 0.0]),
                    m["proj_b1"], "proj_b1", m["tl_fv"], "tl_fv", m["arc_theta"], "arc_theta",
                    "TV", float(derived["TV"]), "TV_dim", float(lay["dim_offset_tl_mm"]),
                    "TL_fv_dim", -float(lay["dim_offset_tl_mm"]),
                    show_view_dim=("TV" in verified.get("given", {})),
                    show_tl_dim=("TL" in verified.get("given", {}) and "TL_tv_dim" not in strokes_tracked),
                )
            elif frame_id == "B3-T2":
                run_b3_tl_from_view(
                    step_num, "B3-T2", "φ", ang["phi"],
                    c["ap"], pt["ap"], k_ap, has_ref["ap"], m["ref_ap"], "ref_ap", True,
                    c["b2p"], pt["b2p"], k_b2p, np.array([-0.28, 0.26, 0.0]) if abs(c["b2p"][1]) < 0.1 else np.array([0.28, -0.26, 0.0]),
                    c["a"], pt["a"], k_a, has_ref["a"], m["ref_a"], "ref_a", False,
                    c["b2"], pt["b2"], k_b2, np.array([0.30, -0.28 if ang["phi"] <= 0 else 0.28, 0.0]),
                    m["proj_b2"], "proj_b2", m["tl_tv"], "tl_tv", m["arc_phi"], "arc_phi",
                    "FV", float(derived["FV"]), "FV_dim", 9.8,
                    "TL_tv_dim", float(lay["dim_offset_tl_mm"]),
                    show_view_dim=("FV" in verified.get("given", {})),
                    show_tl_dim=("TL" in verified.get("given", {}) and "TL_fv_dim" not in strokes_tracked),
                )
            elif frame_id == "B3-θ":
                run_b3(step_num, "θ", float(derived["theta"]), ang["theta"], c["ap"], pt["ap"], k_ap, pt["b1p"], c["b1p"], k_b1p, has_ref["ap"], m["ref_ap"], "ref_ap", m["tl_fv"], "tl_fv", m["arc_theta"], "arc_theta", "TL_fv_dim", -float(lay["dim_offset_tl_mm"]), True, np.array([0.26, 0.26, 0.0]))
            elif frame_id == "B3-φ":
                b2_lbl_off = np.array([-0.24, 0.26, 0.0]) if ("B3-TV" in frame_path and ang["phi"] >= 0) else np.array([0.28, -0.26, 0.0])
                run_b3(step_num, "φ", float(derived["phi"]), ang["phi"], c["a"], pt["a"], k_a, pt["b2"], c["b2"], k_b2, has_ref["a"], m["ref_a"], "ref_a", m["tl_tv"], "tl_tv", m["arc_phi"], "arc_phi", "TL_tv_dim", float(lay["dim_offset_tl_mm"]), False, b2_lbl_off, show_dim=("B3-TV" not in frame_path))
            elif frame_id == "B4":
                step_mgr.show_step(step_num, f"Slide roller scale horizontally through {k_b1p} and {k_b2}. Draw thin dash-dot {loc['bp_name']} and {loc['b_name']}.")
                if temp_dim_mobs:
                    self.play(FadeOut(*[obj for _, g, _, l in temp_dim_mobs for obj in (g, l)]), run_time=0.55)
                    for lbl_k, _, strk_k, _ in temp_dim_mobs:
                        unreg_label(lbl_k)
                        strokes_tracked.pop(strk_k, None)
                    two_h_items = [x for x in two_h_items if not x.startswith("dim_TL_")]
                    temp_dim_mobs.clear()
                lbl_lbp = reg_label(loc["bp_name"], make_text(loc["bp_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["bp_y"]), RIGHT, buff=0.10))
                lbl_lb = reg_label(loc["b_name"], make_text(loc["b_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["b_y"]), RIGHT, buff=0.10))
                strokes_tracked["locus_bp"], strokes_tracked["locus_b"] = (m["locus_bp_line"], None), (m["locus_b_line"], None)
                dash_dot_items.extend([f"{loc['bp_name']} (1.5, #B91C1C)", f"{loc['b_name']} (1.5, #B91C1C)"])
                geometry_for_overlap.extend([m["locus_bp_line"], m["locus_b_line"]])
                for ly, l_mob, l_lbl in ((loc["bp_y"], m["locus_bp_line"], lbl_lbp), (loc["b_y"], m["locus_b_line"], lbl_lb)):
                    roller.move(roller.pose(mm_pt(-5.0, ly), mm_pt(spans["locus_max_x"], ly), flip_side=True, zero_at_start=False), run_time=0.7)
                    draw_active_stroke(self, l_mob, str(col["locus"]), float(sw["locus_dash_dot"]), hi_col=str(col["locus_highlight"]), run_time=0.8, extra_after=Write(l_lbl))
                self.wait(beat_hold("B4"))
                record_beat("B4", 4.7, beat_hold("B4"))
            elif frame_id == "B5":
                has_b1 = k_b1 in exported_dots and "proj_b1" in strokes_tracked
                has_b2p = k_b2p in exported_dots and "proj_b2" in strokes_tracked
                missing_projs = []
                if not has_b1:
                    missing_projs.append(f"{k_b1p}→{k_b1}")
                if not has_b2p:
                    missing_projs.append(f"{k_b2}→{k_b2p}")
                step_desc = (
                    f"Swing bow compass from {k_ap} and {k_a} to cut loci."
                    if not missing_projs
                    else f"Project {' & '.join(missing_projs)} with roller scale. Swing bow compass from {k_ap} and {k_a} to cut loci."
                )
                step_mgr.show_step(step_num, step_desc)
                proj_steps = []
                if not has_b1:
                    dot_b1 = make_point_dot(pt["b1"], str(col["points"]["aux_feet"]), radius=0.056)
                    exported_dots[k_b1] = dot_b1
                    lbl_b1 = reg_label(k_b1, make_text(k_b1, font_size=int(fs["point_label"])).move_to(pt["b1"] + (np.array([0.30, -0.26, 0.0]) if abs(c["b1"][1]) < 0.1 else np.array([0.28, -0.26, 0.0]))))
                    strokes_tracked["proj_b1"] = (m["proj_b1"], None)
                    two_h_items.append(f"proj_{k_b1p}->{k_b1} (1.5)")
                    geometry_for_overlap.extend([m["proj_b1"], dot_b1])
                    proj_steps.append((pt["b1"], pt["b1p"], m["proj_b1"], dot_b1, lbl_b1))
                if not has_b2p:
                    dot_b2p = make_point_dot(pt["b2p"], str(col["points"]["aux_feet"]), radius=0.056)
                    exported_dots[k_b2p] = dot_b2p
                    b2p_off = np.array([0.28, 0.26, 0.0]) if abs(c["b2p"][1]) < 0.1 else np.array([0.30, -0.26, 0.0])
                    lbl_b2p = reg_label(k_b2p, make_text(k_b2p, font_size=int(fs["point_label"])).move_to(pt["b2p"] + b2p_off))
                    strokes_tracked["proj_b2"] = (m["proj_b2"], None)
                    two_h_items.append(f"proj_{k_b2}->{k_b2p} (1.5)")
                    geometry_for_overlap.extend([m["proj_b2"], dot_b2p])
                    proj_steps.append((pt["b2"], pt["b2p"], m["proj_b2"], dot_b2p, lbl_b2p))
                for a_i, c_arc in enumerate(m["compass_arcs"]):
                    strokes_tracked[f"compass_arc_{a_i}"] = (c_arc, None)
                    two_h_items.append(f"unlabelled_compass_arc_{a_i} (1.5 continuous)")
                    geometry_for_overlap.append(c_arc)
                for p_s, p_e, p_mob, d_mob, l_mob in proj_steps:
                    roller.move(roller.pose(p_s, p_e, flip_side=True, zero_at_start=False), run_time=0.65)
                    draw_active_stroke(self, p_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.75, extra_after=FadeIn(d_mob))
                    self.play(Write(l_mob), run_time=0.45)
                roller.park(run_time=0.55)
                for spec, c_arc in zip(arcs_spec, m["compass_arcs"]):
                    piv, frm, to_p = mm_pt(*coords[spec["centre"]]), mm_pt(*coords[spec["from"]]), mm_pt(*coords[spec["to"]])
                    sweep = math.atan2(to_p[1] - piv[1], to_p[0] - piv[0]) - math.atan2(frm[1] - piv[1], frm[0] - piv[0])
                    comp = build_compass_at(piv, frm).set_z_index(int(z_ord["rim_compass"]))
                    c_arc.set_stroke(color=str(col["locus_highlight"]), width=float(sw["two_h"]) + float(sw["active_highlight_delta"]))
                    self.play(FadeIn(comp), run_time=0.4)
                    self.play(Rotate(comp, angle=sweep, about_point=piv), Create(c_arc), run_time=1.05)
                    self.play(c_arc.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)
                self.wait(beat_hold("B5"))
                record_beat("B5", 9.0, beat_hold("B5"))
            elif frame_id == "B6":
                step_mgr.show_step(step_num, f"Locate intersections {k_bp}, {k_b} on loci; check vertical alignment with roller scale and draw faint 2H views.")
                dot_bp, dot_b = make_point_dot(pt["bp"], str(col["points"]["b_solved"])), make_point_dot(pt["b"], str(col["points"]["b_solved"]))
                exported_dots[k_bp], exported_dots[k_b] = dot_bp, dot_b
                lbl_bp = reg_label(k_bp, make_text(k_bp, font_size=int(fs["point_label"])).move_to(pt["bp"] + np.array([-0.26, 0.26 if ang["theta"] >= 0 else -0.26, 0.0])))
                lbl_b = reg_label(k_b, make_text(k_b, font_size=int(fs["point_label"])).move_to(pt["b"] + np.array([-0.24, -0.26 if ang["phi"] <= 0 else 0.26, 0.0])))
                strokes_tracked.update({"fv_faint": (m["fv_faint"], None), "tv_faint": (m["tv_faint"], None), "proj_b_end": (m["proj_b_end"], None)})
                two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                geometry_for_overlap.extend([dot_bp, dot_b, m["fv_faint"], m["tv_faint"], m["proj_b_end"]])
                self.play(FadeIn(dot_bp), Write(lbl_bp), run_time=0.55)
                self.play(FadeIn(dot_b), Write(lbl_b), run_time=0.55)
                for p_s, p_e, mob, flip, zero_s, rt in ((pt["b"], pt["bp"], m["proj_b_end"], True, False, 0.75), (pt["ap"], pt["bp"], m["fv_faint"], True, True, 0.7), (pt["a"], pt["b"], m["tv_faint"], False, True, 0.7)):
                    roller.move(roller.pose(p_s, p_e, flip_side=flip, zero_at_start=zero_s), run_time=0.6)
                    draw_active_stroke(self, mob, str(col["two_h"]), float(sw["two_h"]), run_time=rt)
                self.wait(beat_hold("B6"))
                record_beat("B6", 6.2, beat_hold("B6"))
            elif frame_id == "B7":
                step_mgr.show_step(step_num, f"Align roller scale to darken final FV {k_ap}{k_bp} and TV {k_a}{k_b} (HB 4.0). Mark α, β and view labels FV, TV, TL.")
                fv_hb, tv_hb = Line(pt["ap"], pt["bp"], stroke_width=float(sw["hb"]), color=str(col["hb"])), Line(pt["a"], pt["b"], stroke_width=float(sw["hb"]), color=str(col["hb"]))
                hb_dots = VGroup(make_point_dot(pt["ap"], str(col["points"]["a_final"]), radius=0.062, stroke_width=2.4), make_point_dot(pt["bp"], str(col["points"]["b_solved"]), radius=0.062, stroke_width=2.8), make_point_dot(pt["a"], str(col["points"]["a_final"]), radius=0.062, stroke_width=2.4), make_point_dot(pt["b"], str(col["points"]["b_solved"]), radius=0.062, stroke_width=2.8)).set_z_index(int(z_ord["dots"]))
                strokes_tracked.pop("fv_faint", None)
                strokes_tracked.pop("tv_faint", None)
                strokes_tracked.update({"fv_hb": (fv_hb, None), "tv_hb": (tv_hb, None), "arc_alpha": (m["arc_alpha"], None), "arc_beta": (m["arc_beta"], None)})
                hb_items.extend([f"{k_ap}{k_bp} FV (4.0, #0F172A)", f"{k_a}{k_b} TV (4.0, #0F172A)", "endpoints (HB)"])
                two_h_items.extend(["arc_alpha (1.5)", "arc_beta (1.5)"])
                geometry_for_overlap.extend([fv_hb, tv_hb, hb_dots])
                al_txt, al_given = angle_label_text(verified, "α"), is_angle_given(verified, "α")
                lbl_alpha, _ = place_angle_label_smart("α", al_txt, str(col["accent"]), c["ap"], ang["r_alpha"], 0.0, ang["alpha"], m["arc_alpha"], mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=("α" if al_given else None), arc_segs_by_name=arc_segs, is_given=al_given, placement_violations=angle_placement_violations)
                reg_label("α", lbl_alpha)
                be_txt, be_given = angle_label_text(verified, "β"), is_angle_given(verified, "β")
                lbl_beta, _ = place_angle_label_smart("β", be_txt, str(col["accent"]), c["a"], ang["r_beta"], 0.0, ang["beta"], m["arc_beta"], mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=("β" if be_given else None), arc_segs_by_name=arc_segs, is_given=be_given, placement_violations=angle_placement_violations)
                reg_label("β", lbl_beta)
                seg_lbls = []
                for sk, stxt, scol, p1_m, p2_m, s_fs, ps in (("FV", "FV", str(col["hb"]), c["ap"], c["bp"], 14, 1.0), ("TV", "TV", str(col["hb"]), c["a"], c["b"], 14, -1.0), ("TL", "TL", str(col["view_tl"]), c["ap"], c["b1p"], 13, -1.0), ("TL_tv", "TL", str(col["view_tl"]), c["a"], c["b2"], 13, 1.0)):
                    sl, s_ldr = place_segment_label_smart(stxt, scol, p1_m, p2_m, mm_pt, scale, future_segs, strokes_tracked, angle_specs, labels_tracked, exported_dots, (given_intro, step_mgr.box), font_size=s_fs, prefer_sign=ps)
                    reg_label(sk, sl)
                    if s_ldr is not None:
                        strokes_tracked[f"leader_{sk}"] = (s_ldr, sk)
                        geometry_for_overlap.append(s_ldr)
                    seg_lbls.append((sl, s_ldr, 0.5 if s_fs == 14 else 0.45))
                result_group, result_txt, result_box_corner = build_result_card(verified, scale, [*geometry_for_overlap, *(lbl for _, lbl in labels_tracked)])
                reg_label("RESULT", result_txt)
                roller.move(roller.pose(pt["ap"], pt["bp"], flip_side=True, zero_at_start=True), run_time=0.6)
                draw_active_stroke(self, fv_hb, str(col["hb"]), float(sw["hb"]), run_time=0.85)
                roller.move(roller.pose(pt["a"], pt["b"], flip_side=False, zero_at_start=True), run_time=0.65)
                draw_active_stroke(self, tv_hb, str(col["hb"]), float(sw["hb"]), run_time=0.85)
                if roller.active is not None:
                    self.play(FadeOut(roller.active), FadeIn(hb_dots), run_time=0.55)
                    roller.active = None
                else:
                    self.play(FadeIn(hb_dots), run_time=0.45)
                self.play(Create(m["arc_alpha"]), Create(m["arc_beta"]), run_time=0.8)
                self.play(Write(lbl_alpha), run_time=0.5)
                self.play(Write(lbl_beta), run_time=0.5)
                for sl, s_ldr, rt in seg_lbls:
                    self.play(*(([Create(s_ldr)] if s_ldr is not None else []) + [Write(sl)]), run_time=rt)
                self.play(FadeIn(result_group), run_time=0.8)
                self.wait(beat_hold("B7"))
                record_beat("B7", 8.6, beat_hold("B7"))

            if idx == stop_idx:
                export_and_qc(verified, stop_at, out_dir, scale, pt_to_mm, exported_dots, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner, angle_label_fallbacks, roller.active, [("Given", given_intro), ("STEPS", step_mgr.box)], spans["locus_max_x"], stagger_info=stagger_info, placement_violations=angle_placement_violations)
                write_beat_timestamps(out_dir, verified["id"], beats)
                if env_stop:
                    return

        def on_slide_stop(slide_tag: str) -> None:
            export_and_qc(verified, slide_tag, out_dir, scale, pt_to_mm, exported_dots, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner, angle_label_fallbacks, roller.active, [("Given", given_intro), ("STEPS", step_mgr.box)], spans["locus_max_x"], stagger_info=stagger_info, placement_violations=angle_placement_violations)
            write_beat_timestamps(out_dir, verified["id"], beats)

        play_ending_slides(self, verified, step_mgr, stop_at, record_beat, on_stop_qc=on_slide_stop)
        write_beat_timestamps(out_dir, verified["id"], beats)
