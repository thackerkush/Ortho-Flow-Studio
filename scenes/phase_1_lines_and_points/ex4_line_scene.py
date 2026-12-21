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
    place_point_label_smart,
    place_segment_label_smart,
    play_ending_slides,
    prepare_ex4_bundle,
    validate_route,
    write_beat_timestamps,
)

config.renderer = "cairo"
config.background_color = load_tokens()["colors"]["sheet_bg"]

DEFAULT_PROBLEM_PATH = REPO_ROOT / "problems" / "ex4" / "q06" / "verified.json"
STOP_ALIASES = {
    "B3T": "B3-θ", "B3-theta": "B3-θ", "B3T-D": "B3-θ", "B3-theta-derived": "B3-θ",
    "B3TV": "B3-TV", "B3T1": "B3-T1", "B3T2": "B3-T2",
    "B3P": "B3-φ", "B3-phi": "B3-φ", "B3P-D": "B3-φ", "B3-phi-derived": "B3-φ",
    "B3B": "B3-β", "B3-beta": "B3-β",
    "B3A": "B3-α", "B3-alpha": "B3-α",
}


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
        if c["ap"][1] * c["a"][1] > 0.1:
            m["xy_left"] = m["xy_left"] + LEFT * (14.0 * scale)
            m["xy_line"] = Line(m["xy_left"], m["xy_right"], stroke_width=float(sw["xy"]), color=str(col["xy"]))
        coords, derived, arcs_spec, angle_specs, arc_segs, future_segs, stagger_info = b["coords"], b["derived"], b["arcs_spec"], b["angle_specs"], b["arc_segs"], b["future_stroke_segs"], b["stagger_info"]
        if stagger_info.get("adjusted"):
            print(f"[STAGGER] {verified['id']}: step={stagger_info['stagger_step_mm']} mm radii={stagger_info['radii_mm']} min_gap={stagger_info['min_arc_gap_mm']} mm")

        labels_tracked, strokes_tracked, exported_dots = [], {}, {}
        angle_label_fallbacks, angle_placement_violations, hb_items, two_h_items, dash_dot_items, dashed_hidden_items = [], [], [], [], [], []
        tight_cell_notes: list[dict[str, object]] = []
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

        def run_b3_derived(step_num: int, sym: str) -> None:
            """Generic post-B6 derived-angle block (reused by Q8, Q10, and later Q9/Q11/Q13/Q16/Q17)."""
            is_theta = sym == "θ"
            beat_id = "B3-θ" if is_theta else "B3-φ"
            ang_deg = ang["theta"] if is_theta else ang["phi"]
            if is_theta:
                # Swing b (TV) -> b1 on TV baseline, project to Locus of b' -> b1', draw a'b1' = TL, mark θ symbol-only
                piv_c, piv_pt, piv_k = c["a"], pt["a"], k_a
                src_k, foot_k, foot_pt = k_b, k_b1, pt["b1"]
                end_k, end_pt = k_b1p, pt["b1p"]
                proj_mob, proj_key = m["proj_b1"], "proj_b1"
                tl_ref_c, tl_ref_pt, tl_ref_k = c["ap"], pt["ap"], k_ap
                tl_mob, tl_key, arc_mob, arc_key = m["tl_fv"], "tl_fv", m["arc_theta"], "arc_theta"
                locus_name = loc["bp_name"]
                arc_idx = 1
                foot_off = np.array([0.28, -0.26 if ang["phi"] <= 0 else 0.26, 0.0])
                end_off = np.array([0.28, 0.26 if ang_deg >= 0 else -0.26, 0.0])
                step_desc = f"Compass centre {piv_k}, r = {piv_k}{src_k} (TV): swing {src_k} to TV baseline = {foot_k}; project to {locus_name} = {end_k}; {tl_ref_k}{end_k} = TL; protractor marks {sym}."
                has_tl_ref, tl_ref_mob, tl_ref_key, tl_flip = has_ref["ap"], m["ref_ap"], "ref_ap", True
            else:
                # Swing b' (FV) -> b2' on FV baseline, project to Locus of b -> b2, draw ab2 = TL, mark φ symbol-only
                piv_c, piv_pt, piv_k = c["ap"], pt["ap"], k_ap
                src_k, foot_k, foot_pt = k_bp, k_b2p, pt["b2p"]
                end_k, end_pt = k_b2, pt["b2"]
                proj_mob, proj_key = m["proj_b2"], "proj_b2"
                tl_ref_c, tl_ref_pt, tl_ref_k = c["a"], pt["a"], k_a
                tl_mob, tl_key, arc_mob, arc_key = m["tl_tv"], "tl_tv", m["arc_phi"], "arc_phi"
                locus_name = loc["b_name"]
                arc_idx = 0
                foot_off = np.array([0.28, 0.26 if ang["theta"] >= 0 else -0.26, 0.0])
                end_off = np.array([0.28, -0.26 if ang_deg <= 0 else 0.26, 0.0])
                step_desc = f"Compass centre {piv_k}, r = {piv_k}{src_k} (FV): swing {src_k} to FV baseline = {foot_k}; project to {locus_name} = {end_k}; {tl_ref_k}{end_k} = TL; protractor marks {sym}."
                has_tl_ref, tl_ref_mob, tl_ref_key, tl_flip = has_ref["a"], m["ref_a"], "ref_a", False

            step_mgr.show_step(step_num, step_desc)
            # Ensure target locus exists (e.g., Q10 Locus of b is drawn once b is placed)
            if not is_theta and "locus_b" not in strokes_tracked:
                lbl_lb = reg_label(loc["b_name"], make_text(loc["b_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["b_y"]), RIGHT, buff=0.10))
                strokes_tracked["locus_b"] = (m["locus_b_line"], None)
                dash_dot_items.append(f"{loc['b_name']} (1.5, #B91C1C)")
                geometry_for_overlap.append(m["locus_b_line"])
                roller.move(roller.pose(mm_pt(-5.0, loc["b_y"]), mm_pt(spans["locus_max_x"], loc["b_y"]), flip_side=True, zero_at_start=False), run_time=0.65)
                draw_active_stroke(self, m["locus_b_line"], str(col["locus"]), float(sw["locus_dash_dot"]), hi_col=str(col["locus_highlight"]), run_time=0.75, extra_after=Write(lbl_lb))
            if has_tl_ref and tl_ref_key not in strokes_tracked:
                strokes_tracked[tl_ref_key] = (tl_ref_mob, None)
                two_h_items.append(f"{tl_ref_key} (1.5)")
                geometry_for_overlap.append(tl_ref_mob)
                roller.move(roller.pose(tl_ref_pt, mm_pt(spans["ref_max_x"], tl_ref_c[1]), flip_side=tl_flip, zero_at_start=True), run_time=0.55)
                draw_active_stroke(self, tl_ref_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.65)
            roller.park(run_time=0.45)

            # Swing compass from solved view endpoint to baseline foot if not yet swung
            if f"compass_arc_{arc_idx}" not in strokes_tracked:
                spec = arcs_spec[arc_idx]
                c_arc = m["compass_arcs"][arc_idx]
                frm_pt = mm_pt(*coords[src_k])
                to_pt = foot_pt
                sw_rad = math.atan2(to_pt[1] - piv_pt[1], to_pt[0] - piv_pt[0]) - math.atan2(frm_pt[1] - piv_pt[1], frm_pt[0] - piv_pt[0])
                comp = build_compass_at(piv_pt, frm_pt).set_z_index(int(z_ord["rim_compass"]))
                # Re-build oriented swing arc starting at src_k -> foot_k (matches geometry)
                sw_arc = Arc(radius=float(spec["radius"]) * scale, start_angle=math.atan2(frm_pt[1] - piv_pt[1], frm_pt[0] - piv_pt[0]), angle=sw_rad, arc_center=piv_pt, stroke_width=float(sw["two_h"]) + float(sw["active_highlight_delta"]), color=str(col["locus_highlight"]))
                strokes_tracked[f"compass_arc_{arc_idx}"] = (sw_arc, None)
                two_h_items.append(f"unlabelled_compass_arc_{arc_idx} (1.5 continuous)")
                geometry_for_overlap.append(sw_arc)
                self.play(FadeIn(comp), run_time=0.4)
                self.play(Rotate(comp, angle=sw_rad, about_point=piv_pt), Create(sw_arc), run_time=1.0)
                self.play(sw_arc.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)

            if foot_k not in exported_dots:
                dot_foot = make_point_dot(foot_pt, str(col["points"]["aux_feet"]), radius=0.056)
                exported_dots[foot_k] = dot_foot
                lbl_foot = reg_label(foot_k, make_text(foot_k, font_size=int(fs["point_label"])).move_to(foot_pt + foot_off))
                geometry_for_overlap.append(dot_foot)
                self.play(FadeIn(dot_foot), Write(lbl_foot), run_time=0.5)

            if proj_key not in strokes_tracked:
                strokes_tracked[proj_key] = (proj_mob, None)
                two_h_items.append(f"proj_{foot_k}->{end_k} (1.5)")
                geometry_for_overlap.append(proj_mob)
                roller.move(roller.pose(foot_pt, end_pt, flip_side=True, zero_at_start=False), run_time=0.6)
                draw_active_stroke(self, proj_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.7)

            if end_k not in exported_dots:
                dot_end = make_point_dot(end_pt, str(col["points"]["tl_endpoints"]), radius=0.056)
                exported_dots[end_k] = dot_end
                lbl_end = reg_label(end_k, make_text(end_k, font_size=int(fs["point_label"])).move_to(end_pt + end_off))
                geometry_for_overlap.append(dot_end)
                need_end_lbl = True
            else:
                dot_end = exported_dots[end_k]
                lbl_end = None
                need_end_lbl = False
            tl_already = tl_key in strokes_tracked
            strokes_tracked[tl_key], strokes_tracked[arc_key] = (tl_mob, None), (arc_mob, None)
            if not tl_already:
                two_h_items.append(f"TL_{tl_ref_k}{end_k} (1.5)")
                geometry_for_overlap.append(tl_mob)
            two_h_items.append(f"{arc_key} (1.5)")
            geometry_for_overlap.append(arc_mob)
            # Derived angle readout: ALWAYS symbol-only (never numeric value before RESULT)
            lbl_ang, _ = place_angle_label_smart(sym, sym, str(col["angle"]), tl_ref_c, float(angle_specs[sym]["r_mm"]), 0.0, ang_deg, arc_mob, mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=None, arc_segs_by_name=arc_segs, is_given=False, placement_violations=angle_placement_violations)
            reg_label(sym, lbl_ang)
            roller.park(run_time=0.45)
            prot_r = float(tok["radii"]["protractor_default"])
            prot = build_protractor(radius=prot_r, downward=(ang_deg < 0)).shift(tl_ref_pt).set_z_index(int(z_ord["protractor"]))
            t_dir = np.array([math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg)), 0.0])
            rim_pt = tl_ref_pt + t_dir * prot_r
            rim_tick = Line(rim_pt - t_dir * 0.10, rim_pt + t_dir * 0.08, stroke_width=2.8, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
            rim_ray = Line(tl_ref_pt, rim_pt, stroke_width=2.2, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
            self.play(FadeIn(prot), Create(arc_mob), run_time=0.8)
            self.play(Create(rim_ray), Create(rim_tick), run_time=0.55)
            if not tl_already:
                ruler_tl = roller.pose(tl_ref_pt, end_pt, flip_side=tl_flip, zero_at_start=True).set_z_index(int(z_ord["roller"]))
                self.play(FadeOut(prot), Transform(roller.active, ruler_tl), run_time=0.75)
                draw_active_stroke(self, tl_mob, str(col["two_h"]), float(sw["two_h"]), extra_after=FadeOut(VGroup(rim_ray, rim_tick)))
            else:
                self.play(FadeOut(prot), FadeOut(VGroup(rim_ray, rim_tick)), run_time=0.55)
            if need_end_lbl and lbl_end is not None:
                self.play(FadeIn(dot_end), Write(lbl_ang), run_time=0.5)
                roller.park(run_time=0.45)
                self.play(Write(lbl_end), run_time=0.45)
            else:
                self.play(Write(lbl_ang), run_time=0.45)
                roller.park(run_time=0.45)
            self.wait(beat_hold(beat_id))
            record_beat(beat_id, 8.2, beat_hold(beat_id))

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
                    ap_ly = 4.5 if abs(c["ap"][1]) < 0.1 else (c["ap"][1] + 5.0 if (c["ap"][1] < 0 or c["ap"][1] < 8.0) else c["ap"][1] - 5.0)
                    a_lx = (-6.0 if c["ap"][1] < 0 else -8.0) if abs(c["a"][1]) < 0.1 else -5.6
                    a_ly = (-4.5 if c["ap"][1] < 0 else -5.2) if abs(c["a"][1]) < 0.1 else (c["a"][1] - 5.0 if -8.0 < c["a"][1] < 0 else c["a"][1] + 5.0)
                    lbl_ap, lbl_a = reg_label(k_ap, make_text(k_ap, font_size=int(fs["point_label"])).move_to(mm_pt(ap_lx, ap_ly))), reg_label(k_a, make_text(k_a, font_size=int(fs["point_label"])).move_to(mm_pt(a_lx, a_ly)))
                    if abs(c["a"][1]) > 0.1:
                        roller.move(roller.pose(mm_pt(c["a"][0], 0.0), pt["a"], flip_side=False, zero_at_start=True), run_time=0.55)
                    self.play(FadeIn(dot_a), Write(lbl_ap), run_time=0.6)
                    self.play(Write(lbl_a), run_time=0.5)
                    roller.park(run_time=0.5)
                    same_side_a = c["ap"][1] * c["a"][1] > 0.1
                    for key_p, p1_m, p2_m, v_mm in [(k_ap, (0.0, 0.0) if c["ap"][1] > 0 else c["ap"], c["ap"] if c["ap"][1] > 0 else (0.0, 0.0), c["ap"][1]), (k_a, c["a"] if c["a"][1] < 0 else (0.0, 0.0), (0.0, 0.0) if c["a"][1] < 0 else c["a"], c["a"][1])]:
                        if abs(v_mm) > 0.1:
                            off_a = float(lay["dim_offset_a_mm"])
                            if same_side_a and abs(v_mm) > min(abs(c["ap"][1]), abs(c["a"][1])) + 0.1:
                                off_a -= 10.5
                            t_dim = 0.5
                            if abs(v_mm) < 8.0:
                                t_dim = 1.6 if v_mm > 0 else -0.6
                            d_g, d_lbl = make_aligned_dim(mm_pt, scale, p1_m, p2_m, offset_mm=off_a, label_text=f"{abs(v_mm):g}", t_label=t_dim)
                            reg_label(f"dim_{key_p}", d_lbl)
                            strokes_tracked[f"dim_{key_p}"] = (d_g, None)
                            two_h_items.append(f"dim_{abs(v_mm):g} (1.5)")
                            geometry_for_overlap.append(d_g)
                            self.play(Create(d_g), FadeIn(d_lbl), run_time=0.75)
                if verified["route"] == "ENDPROJ_PHI":
                    # Q11: draw end projector dx right of end A, plot b (TV only, behind VP -> above XY), draw faint ab
                    dx_val = float(verified["given"]["dx"])
                    dot_b = make_point_dot(pt["b"], str(col["points"]["b_solved"]))
                    exported_dots[k_b] = dot_b
                    lbl_b = reg_label(k_b, make_text(k_b, font_size=int(fs["point_label"])).move_to(pt["b"] + np.array([0.26, 0.26, 0.0])))
                    strokes_tracked["proj_b_end"] = (m["proj_b_end"], None)
                    two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                    geometry_for_overlap.extend([m["proj_b_end"], dot_b])
                    roller.move(roller.pose(pt["b"], pt["bp"], flip_side=True, zero_at_start=False), run_time=0.6)
                    draw_active_stroke(self, m["proj_b_end"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7, extra_after=FadeIn(dot_b))
                    self.play(Write(lbl_b), run_time=0.45)
                    dx_g, dx_lbl = make_aligned_dim(mm_pt, scale, (0.0, 0.0), (dx_val, 0.0), offset_mm=-float(lay["dim_offset_tl_mm"]), label_text=f"{dx_val:g}", t_label=0.75)
                    reg_label("dx_dim", dx_lbl)
                    strokes_tracked["dx_dim"] = (dx_g, None)
                    temp_dim_mobs.append(("dx_dim", dx_g, "dx_dim", dx_lbl))
                    two_h_items.append("dim_dx (1.5)")
                    geometry_for_overlap.append(dx_g)
                    self.play(Create(dx_g), FadeIn(dx_lbl), run_time=0.65)
                    strokes_tracked["tv_faint"] = (m["tv_faint"], None)
                    two_h_items.append(f"tv_faint_{k_a}{k_b} (1.5)")
                    geometry_for_overlap.append(m["tv_faint"])
                    roller.move(roller.pose(pt["a"], pt["b"], flip_side=True, zero_at_start=True), run_time=0.6)
                    draw_active_stroke(self, m["tv_faint"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                    roller.park(run_time=0.45)
                if verified["route"] == "ENDPROJ_POS":
                    # Q9: draw end projector dx right of P, plot q' and q (behind VP -> above XY), draw faint p'q' and pq
                    dx_val = float(verified["given"]["dx"])
                    dot_bp = make_point_dot(pt["bp"], str(col["points"]["b_solved"]))
                    dot_b = make_point_dot(pt["b"], str(col["points"]["b_solved"]))
                    exported_dots[k_bp], exported_dots[k_b] = dot_bp, dot_b
                    lbl_bp_txt = make_text(k_bp, font_size=int(fs["point_label"])).scale(float(lay.get("point_label_figure_min_scale", 0.80))).move_to(pt["bp"] + np.array([0.075, 0.24, 0.0]))
                    from manim import Rectangle
                    from orthoflow_engine.geometry import extract_segments_from_mobject as _ext_bp
                    from orthoflow_engine.qc import clipped_length_in_aabb as _clip_bp
                    _pad_u = float(lay.get("point_label_mask_pad_mm", 1.0)) * scale
                    _fig_sc = float(lay.get("point_label_figure_min_scale", 0.80))
                    _mask_rect = Rectangle(width=lbl_bp_txt.width + 2.0 * _pad_u, height=lbl_bp_txt.height + 2.0 * _pad_u, fill_color=str(col["sheet_bg"]), fill_opacity=1.0, stroke_width=0).move_to(lbl_bp_txt.get_center()).set_z_index(int(lbl_bp_txt.z_index) - 1)
                    _ax0, _ay0 = lbl_bp_txt.get_left()[0] - _pad_u, lbl_bp_txt.get_bottom()[1] - _pad_u
                    _ax1, _ay1 = lbl_bp_txt.get_right()[0] + _pad_u, lbl_bp_txt.get_top()[1] + _pad_u
                    _ml = sum(_clip_bp(x1, y1, x2, y2, _ax0, _ay0, _ax1, _ay1) / scale for _m in (m["proj_b_end"], m["tl_tv"], m["compass_arcs"][1]) for x1, y1, x2, y2 in _ext_bp(_m))
                    tight_cell_notes.append({"problem_id": verified["id"], "label": k_bp, "tier": 4, "figure_point_label_scale": _fig_sc, "scale": _fig_sc, "has_mask": True, "masked_strokes": ["proj_b_end", "tl_tv", "compass_arc_1"], "masked_length_mm": round(_ml, 3), "reason": "figure_scale_and_tier4_ray_mask"})
                    print(f"[SCALE] {verified['id']}: cap={verified['layout']['scale_units_per_mm_max']} final={scale} figure_pt_label_scale={_fig_sc}")
                    self.add(_mask_rect)
                    lbl_bp = reg_label(k_bp, lbl_bp_txt)
                    lbl_b = reg_label(k_b, make_text(k_b, font_size=int(fs["point_label"])).scale(_fig_sc).move_to(pt["b"] + np.array([0.26, 0.26, 0.0])))
                    strokes_tracked["proj_b_end"] = (m["proj_b_end"], None)
                    two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                    geometry_for_overlap.extend([m["proj_b_end"], dot_bp, dot_b])
                    roller.move(roller.pose(pt["b"], mm_pt(dx_val, 0.0), flip_side=True, zero_at_start=False), run_time=0.6)
                    draw_active_stroke(self, m["proj_b_end"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7, extra_after=FadeIn(dot_bp))
                    self.play(FadeIn(dot_b), Write(lbl_bp), run_time=0.5)
                    self.play(Write(lbl_b), run_time=0.4)
                    dx_g, dx_lbl = make_aligned_dim(mm_pt, scale, (0.0, 0.0), (dx_val, 0.0), offset_mm=float(lay["dim_offset_tl_mm"]), label_text=f"{dx_val:g}", t_label=0.75)
                    reg_label("dx_dim", dx_lbl)
                    strokes_tracked["dx_dim"] = (dx_g, None)
                    temp_dim_mobs.append(("dx_dim", dx_g, "dx_dim", dx_lbl))
                    two_h_items.append("dim_dx (1.5)")
                    geometry_for_overlap.append(dx_g)
                    self.play(Create(dx_g), FadeIn(dx_lbl), run_time=0.65)
                    strokes_tracked["fv_faint"] = (m["fv_faint"], None)
                    strokes_tracked["tv_faint"] = (m["tv_faint"], None)
                    two_h_items.extend([f"fv_faint_{k_ap}{k_bp} (1.5)", f"tv_faint_{k_a}{k_b} (1.5)"])
                    geometry_for_overlap.extend([m["fv_faint"], m["tv_faint"]])
                    roller.move(roller.pose(pt["ap"], pt["bp"], flip_side=True, zero_at_start=True), run_time=0.6)
                    draw_active_stroke(self, m["fv_faint"], str(col["two_h"]), float(sw["two_h"]), run_time=0.65)
                    roller.move(roller.pose(pt["a"], pt["b"], flip_side=False, zero_at_start=True), run_time=0.6)
                    draw_active_stroke(self, m["tv_faint"], str(col["two_h"]), float(sw["two_h"]), run_time=0.65)
                    roller.park(run_time=0.45)
                if verified["route"] == "ENDPROJ_FV_THETA":
                    # Q15: draw end projector dx right of A; compass centre a', r = FV cuts it at b'; draw faint a'b'
                    dx_val = float(verified["given"]["dx"])
                    fv_val = float(verified["given"]["FV"])
                    strokes_tracked["proj_b_end"] = (m["proj_b_end"], None)
                    two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                    geometry_for_overlap.append(m["proj_b_end"])
                    roller.move(roller.pose(pt["b"], pt["bp"], flip_side=True, zero_at_start=False), run_time=0.6)
                    draw_active_stroke(self, m["proj_b_end"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                    dx_g, dx_lbl = make_aligned_dim(mm_pt, scale, (0.0, 0.0), (dx_val, 0.0), offset_mm=-float(lay["dim_offset_tl_mm"]), label_text=f"{dx_val:g}", t_label=0.75)
                    reg_label("dx_dim", dx_lbl)
                    strokes_tracked["dx_dim"] = (dx_g, None)
                    temp_dim_mobs.append(("dx_dim", dx_g, "dx_dim", dx_lbl))
                    two_h_items.append("dim_dx (1.5)")
                    geometry_for_overlap.append(dx_g)
                    self.play(Create(dx_g), FadeIn(dx_lbl), run_time=0.65)
                    roller.park(run_time=0.45)
                    # Short compass cut arc from a' with radius FV cutting end projector at b'
                    cut_span_rad = math.radians(10.0)
                    fv_r_u = fv_val * scale
                    end_ang = math.atan2(pt["bp"][1] - pt["ap"][1], pt["bp"][0] - pt["ap"][0])
                    cut_start = end_ang - cut_span_rad
                    cut_arc = Arc(radius=fv_r_u, start_angle=cut_start, angle=2.0 * cut_span_rad, arc_center=pt["ap"], stroke_width=float(sw["two_h"]), color=str(col["locus_highlight"]))
                    cut_from = pt["ap"] + fv_r_u * np.array([math.cos(cut_start), math.sin(cut_start), 0.0])
                    strokes_tracked["tl_cut_arc_fv"] = (cut_arc, None)
                    two_h_items.append("tl_cut_arc_fv (1.5 continuous)")
                    geometry_for_overlap.append(cut_arc)
                    comp = build_compass_at(pt["ap"], cut_from).set_z_index(int(z_ord["rim_compass"]))
                    self.play(FadeIn(comp), run_time=0.4)
                    self.play(Rotate(comp, angle=2.0 * cut_span_rad, about_point=pt["ap"]), Create(cut_arc), run_time=0.95)
                    self.play(cut_arc.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)
                    dot_bp = make_point_dot(pt["bp"], str(col["points"]["b_solved"]))
                    exported_dots[k_bp] = dot_bp
                    lbl_bp = reg_label(k_bp, make_text(k_bp, font_size=int(fs["point_label"])).move_to(pt["bp"] + np.array([0.30, -0.26, 0.0])))
                    strokes_tracked["fv_faint"] = (m["fv_faint"], None)
                    two_h_items.append(f"fv_faint_{k_ap}{k_bp} (1.5)")
                    geometry_for_overlap.extend([dot_bp, m["fv_faint"]])
                    roller.move(roller.pose(pt["ap"], pt["bp"], flip_side=True, zero_at_start=True), run_time=0.6)
                    draw_active_stroke(self, m["fv_faint"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7, extra_after=FadeIn(dot_bp))
                    self.play(Write(lbl_bp), run_time=0.45)
                    roller.park(run_time=0.45)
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
                    c["b2p"], pt["b2p"], k_b2p, (np.array([0.28, -0.26, 0.0]) if abs(c["b2p"][1]) >= 0.1 and ang["phi"] > 0 else (np.array([-0.28, 0.26, 0.0]) if abs(c["b2p"][1]) < 0.1 else np.array([0.28, -0.26, 0.0]))),
                    c["a"], pt["a"], k_a, has_ref["a"], m["ref_a"], "ref_a", False,
                    c["b2"], pt["b2"], k_b2, np.array([0.26, 0.26, 0.0]) if ang["phi"] > 0 else np.array([0.30, -0.28, 0.0]),
                    m["proj_b2"], "proj_b2", m["tl_tv"], "tl_tv", m["arc_phi"], "arc_phi",
                    "FV", float(derived["FV"]), "FV_dim", 9.8 if abs(c["b2p"][1]) < 0.1 else -float(lay["dim_offset_tl_mm"]),
                    "TL_tv_dim", -float(lay["dim_offset_tl_mm"]) if ang["phi"] > 0 else float(lay["dim_offset_tl_mm"]),
                    show_view_dim=("FV" in verified.get("given", {}) and "FV_dim" not in strokes_tracked),
                    show_tl_dim=("TL" in verified.get("given", {}) and "TL_fv_dim" not in strokes_tracked),
                )
            elif frame_id == "B3-α":
                al_deg = ang["alpha"]
                al_val = float(derived["alpha"])
                fv_val = float(derived["FV"])
                step_mgr.show_step(step_num, f"Set protractor at {k_ap} for α = {al_val:g}° to FV baseline. Align roller scale (0 at {k_ap}) to mark FV = {fv_val:g} mm to {k_bp}.")
                if has_ref["ap"] and "ref_ap" not in strokes_tracked:
                    strokes_tracked["ref_ap"] = (m["ref_ap"], None)
                    two_h_items.append("ref_ap (1.5)")
                    geometry_for_overlap.append(m["ref_ap"])
                    roller.move(roller.pose(pt["ap"], mm_pt(spans["ref_max_x"], c["ap"][1]), flip_side=True, zero_at_start=True), run_time=0.6)
                    draw_active_stroke(self, m["ref_ap"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                al_txt, al_given = angle_label_text(verified, "α"), is_angle_given(verified, "α")
                lbl_alpha, _ = place_angle_label_smart("α", al_txt, str(col["accent"]), c["ap"], ang["r_alpha"], 0.0, al_deg, m["arc_alpha"], mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=("α" if al_given else None), arc_segs_by_name=arc_segs, is_given=al_given, placement_violations=angle_placement_violations)
                reg_label("α", lbl_alpha)
                strokes_tracked["arc_alpha"] = (m["arc_alpha"], None)
                two_h_items.append("arc_alpha (1.5)")
                geometry_for_overlap.append(m["arc_alpha"])
                roller.park(run_time=0.45)
                prot_r = float(tok["radii"]["protractor_default"])
                prot = build_protractor(radius=prot_r, downward=(al_deg < 0)).shift(pt["ap"]).set_z_index(int(z_ord["protractor"]))
                t_dir = np.array([math.cos(math.radians(al_deg)), math.sin(math.radians(al_deg)), 0.0])
                rim_pt = pt["ap"] + t_dir * prot_r
                rim_tick = Line(rim_pt - t_dir * 0.10, rim_pt + t_dir * 0.08, stroke_width=2.8, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                rim_ray = Line(pt["ap"], rim_pt, stroke_width=2.2, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                self.play(FadeIn(prot), Create(m["arc_alpha"]), run_time=0.8)
                self.play(Create(rim_ray), Create(rim_tick), run_time=0.55)
                dot_bp = make_point_dot(pt["bp"], str(col["points"]["b_solved"]))
                exported_dots[k_bp] = dot_bp
                lbl_bp = reg_label(k_bp, make_text(k_bp, font_size=int(fs["point_label"])).move_to(pt["bp"] + np.array([0.28, 0.26 if al_deg >= 0 else -0.26, 0.0])))
                strokes_tracked["fv_faint"] = (m["fv_faint"], None)
                two_h_items.append(f"fv_faint_{k_ap}{k_bp} (1.5)")
                geometry_for_overlap.extend([dot_bp, m["fv_faint"]])
                ruler_fv = roller.pose(pt["ap"], pt["bp"], flip_side=(al_deg >= 0), zero_at_start=True).set_z_index(int(z_ord["roller"]))
                self.play(FadeOut(prot), Transform(roller.active, ruler_fv), run_time=0.75)
                draw_active_stroke(self, m["fv_faint"], str(col["two_h"]), float(sw["two_h"]), extra_after=FadeOut(VGroup(rim_ray, rim_tick)))
                self.play(FadeIn(dot_bp), Write(lbl_alpha), run_time=0.55)
                roller.park(run_time=0.45)
                if "FV" in verified.get("given", {}):
                    fv_dim_off = float(lay["dim_offset_tl_mm"]) if al_deg < 0 else -float(lay["dim_offset_tl_mm"])
                    dim_fv_g, dim_fv_lbl = make_aligned_dim(mm_pt, scale, c["ap"], c["bp"], offset_mm=fv_dim_off, label_text=f"{fv_val:g}")
                    reg_label("FV_dim", dim_fv_lbl)
                    strokes_tracked["FV_dim"] = (dim_fv_g, None)
                    temp_dim_mobs.append(("FV_dim", dim_fv_g, "FV_dim", dim_fv_lbl))
                    two_h_items.append("dim_FV (1.5)")
                    geometry_for_overlap.append(dim_fv_g)
                    self.play(Write(lbl_bp), Create(dim_fv_g), run_time=0.6)
                    self.play(FadeIn(dim_fv_lbl), run_time=0.45)
                else:
                    self.play(Write(lbl_bp), run_time=0.45)
                self.wait(beat_hold("B3-α"))
                record_beat("B3-α", 7.8, beat_hold("B3-α"))
            elif frame_id == "B3-β":
                beta_deg = ang["beta"]
                beta_val = float(derived["beta"])
                from_fv_proj = verified["route"] == "ALPHA_BETA_FV"
                if from_fv_proj:
                    step_mgr.show_step(step_num, f"Drop vertical projector from {k_bp}; set protractor at {k_a} for β = {beta_val:g}° to TV baseline; ray meets projector at {k_b}.")
                else:
                    step_mgr.show_step(step_num, f"Set protractor at {k_a} for β = {beta_val:g}° to XY toward front. Compass centre {k_a}, r = {k_a}{k_b1} cuts ray at {k_b}.")
                if has_ref["a"] and "ref_a" not in strokes_tracked:
                    strokes_tracked["ref_a"] = (m["ref_a"], None)
                    two_h_items.append("ref_a (1.5)")
                    geometry_for_overlap.append(m["ref_a"])
                    roller.move(roller.pose(pt["a"], mm_pt(spans["ref_max_x"], c["a"][1]), flip_side=False, zero_at_start=True), run_time=0.6)
                    draw_active_stroke(self, m["ref_a"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                if from_fv_proj and "proj_b_end" not in strokes_tracked:
                    strokes_tracked["proj_b_end"] = (m["proj_b_end"], None)
                    two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                    geometry_for_overlap.append(m["proj_b_end"])
                    roller.move(roller.pose(pt["bp"], pt["b"], flip_side=True, zero_at_start=False), run_time=0.6)
                    draw_active_stroke(self, m["proj_b_end"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                be_txt, be_given = angle_label_text(verified, "β"), is_angle_given(verified, "β")
                lbl_beta, _ = place_angle_label_smart("β", be_txt, str(col["accent"]), c["a"], ang["r_beta"], 0.0, beta_deg, m["arc_beta"], mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=("β" if be_given else None), arc_segs_by_name=arc_segs, is_given=be_given, placement_violations=angle_placement_violations)
                reg_label("β", lbl_beta)
                strokes_tracked["arc_beta"] = (m["arc_beta"], None)
                two_h_items.append("arc_beta (1.5)")
                geometry_for_overlap.append(m["arc_beta"])
                roller.park(run_time=0.45)
                prot_r = float(tok["radii"]["protractor_default"])
                prot = build_protractor(radius=prot_r, downward=(beta_deg < 0)).shift(pt["a"]).set_z_index(int(z_ord["protractor"]))
                t_dir = np.array([math.cos(math.radians(beta_deg)), math.sin(math.radians(beta_deg)), 0.0])
                rim_pt = pt["a"] + t_dir * prot_r
                rim_tick = Line(rim_pt - t_dir * 0.10, rim_pt + t_dir * 0.08, stroke_width=2.8, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                rim_ray = Line(pt["a"], rim_pt, stroke_width=2.2, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                self.play(FadeIn(prot), Create(m["arc_beta"]), run_time=0.8)
                self.play(Create(rim_ray), Create(rim_tick), run_time=0.55)
                if not from_fv_proj:
                    # Q10 route: compass swings ab1 (TV) to locate b on the β ray
                    spec_b = arcs_spec[1]
                    c_arc_b = m["compass_arcs"][1]
                    piv, frm, to_p = mm_pt(*coords[spec_b["centre"]]), mm_pt(*coords[spec_b["from"]]), mm_pt(*coords[spec_b["to"]])
                    sw_rad = math.atan2(to_p[1] - piv[1], to_p[0] - piv[0]) - math.atan2(frm[1] - piv[1], frm[0] - piv[0])
                    comp = build_compass_at(piv, frm).set_z_index(int(z_ord["rim_compass"]))
                    c_arc_b.set_stroke(color=str(col["locus_highlight"]), width=float(sw["two_h"]) + float(sw["active_highlight_delta"]))
                    strokes_tracked["compass_arc_1"] = (c_arc_b, None)
                    two_h_items.append("unlabelled_compass_arc_1 (1.5 continuous)")
                    geometry_for_overlap.append(c_arc_b)
                    self.play(FadeOut(prot), FadeIn(comp), run_time=0.55)
                    self.play(Rotate(comp, angle=sw_rad, about_point=piv), Create(c_arc_b), run_time=1.0)
                    self.play(c_arc_b.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)
                dot_b = make_point_dot(pt["b"], str(col["points"]["b_solved"]))
                exported_dots[k_b] = dot_b
                lbl_b = reg_label(k_b, make_text(k_b, font_size=int(fs["point_label"])).move_to(pt["b"] + np.array([-0.24, -0.26 if beta_deg <= 0 else 0.26, 0.0])))
                strokes_tracked["tv_faint"] = (m["tv_faint"], None)
                geometry_for_overlap.extend([dot_b, m["tv_faint"]])
                ruler_tv = roller.pose(pt["a"], pt["b"], flip_side=False, zero_at_start=True).set_z_index(int(z_ord["roller"]))
                if from_fv_proj:
                    self.play(FadeOut(prot), Transform(roller.active, ruler_tv), run_time=0.7)
                else:
                    self.play(Transform(roller.active, ruler_tv), run_time=0.6)
                draw_active_stroke(self, m["tv_faint"], str(col["two_h"]), float(sw["two_h"]), extra_after=FadeOut(VGroup(rim_ray, rim_tick)))
                self.play(FadeIn(dot_b), Write(lbl_beta), run_time=0.55)
                roller.park(run_time=0.45)
                self.play(Write(lbl_b), run_time=0.45)
                self.wait(beat_hold("B3-β"))
                record_beat("B3-β", 8.0, beat_hold("B3-β"))
            elif frame_id == "B3-θ":
                if "B6" in frame_path[:idx]:
                    run_b3_derived(step_num, "θ")
                elif verified["route"] == "ENDPROJ_FV_THETA":
                    th_val, th_deg = float(derived["theta"]), ang["theta"]
                    step_mgr.show_step(step_num, f"Draw {loc['bp_name']} through {k_bp}. Protractor at {k_ap} sets θ = {th_val:g}° downward; scale meets {loc['bp_name']} at {k_b1p}.")
                    if temp_dim_mobs:
                        self.play(FadeOut(*[obj for _, g, _, l in temp_dim_mobs for obj in (g, l)]), run_time=0.55)
                        for lbl_k, _, strk_k, _ in temp_dim_mobs:
                            unreg_label(lbl_k)
                            strokes_tracked.pop(strk_k, None)
                        temp_dim_mobs.clear()
                    lbl_lbp = reg_label(loc["bp_name"], make_text(loc["bp_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["bp_y"]), RIGHT, buff=0.10))
                    strokes_tracked["locus_bp"] = (m["locus_bp_line"], None)
                    dash_dot_items.append(f"{loc['bp_name']} (1.5, #B91C1C)")
                    geometry_for_overlap.append(m["locus_bp_line"])
                    roller.move(roller.pose(mm_pt(-5.0, loc["bp_y"]), mm_pt(spans["locus_max_x"], loc["bp_y"]), flip_side=True, zero_at_start=False), run_time=0.65)
                    draw_active_stroke(self, m["locus_bp_line"], str(col["locus"]), float(sw["locus_dash_dot"]), hi_col=str(col["locus_highlight"]), run_time=0.75, extra_after=Write(lbl_lbp))
                    if has_ref["ap"] and "ref_ap" not in strokes_tracked:
                        strokes_tracked["ref_ap"] = (m["ref_ap"], None)
                        two_h_items.append("ref_ap (1.5)")
                        geometry_for_overlap.append(m["ref_ap"])
                        roller.move(roller.pose(pt["ap"], mm_pt(spans["ref_max_x"], c["ap"][1]), flip_side=True, zero_at_start=True), run_time=0.6)
                        draw_active_stroke(self, m["ref_ap"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                    th_txt, th_given = angle_label_text(verified, "θ"), is_angle_given(verified, "θ")
                    lbl_th, _ = place_angle_label_smart("θ", th_txt, str(col["angle"]), c["ap"], float(angle_specs["θ"]["r_mm"]), 0.0, th_deg, m["arc_theta"], mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=("θ" if th_given else None), arc_segs_by_name=arc_segs, is_given=th_given, placement_violations=angle_placement_violations)
                    reg_label("θ", lbl_th)
                    strokes_tracked["arc_theta"] = (m["arc_theta"], None)
                    strokes_tracked["tl_fv"] = (m["tl_fv"], None)
                    two_h_items.extend(["arc_theta (1.5)", f"TL_{k_ap}{k_b1p} (1.5)"])
                    geometry_for_overlap.extend([m["arc_theta"], m["tl_fv"]])
                    roller.park(run_time=0.45)
                    prot_r = float(tok["radii"]["protractor_default"])
                    prot = build_protractor(radius=prot_r, downward=(th_deg < 0)).shift(pt["ap"]).set_z_index(int(z_ord["protractor"]))
                    t_dir = np.array([math.cos(math.radians(th_deg)), math.sin(math.radians(th_deg)), 0.0])
                    rim_pt = pt["ap"] + t_dir * prot_r
                    rim_tick = Line(rim_pt - t_dir * 0.10, rim_pt + t_dir * 0.08, stroke_width=2.8, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                    rim_ray = Line(pt["ap"], rim_pt, stroke_width=2.2, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                    self.play(FadeIn(prot), Create(m["arc_theta"]), run_time=0.8)
                    self.play(Create(rim_ray), Create(rim_tick), run_time=0.55)
                    ruler_tl = roller.pose(pt["ap"], pt["b1p"], flip_side=True, zero_at_start=True).set_z_index(int(z_ord["roller"]))
                    self.play(FadeOut(prot), Transform(roller.active, ruler_tl), run_time=0.75)
                    draw_active_stroke(self, m["tl_fv"], str(col["two_h"]), float(sw["two_h"]), extra_after=FadeOut(VGroup(rim_ray, rim_tick)))
                    dot_b1p = make_point_dot(pt["b1p"], str(col["points"]["tl_endpoints"]), radius=0.056)
                    exported_dots[k_b1p] = dot_b1p
                    lbl_b1p = reg_label(k_b1p, make_text(k_b1p, font_size=int(fs["point_label"])).move_to(pt["b1p"] + np.array([0.28, -0.26, 0.0])))
                    geometry_for_overlap.append(dot_b1p)
                    self.play(FadeIn(dot_b1p), Write(lbl_th), run_time=0.5)
                    roller.park(run_time=0.45)
                    self.play(Write(lbl_b1p), run_time=0.45)
                    self.wait(beat_hold("B3-θ"))
                    record_beat("B3-θ", 8.0, beat_hold("B3-θ"))
                else:
                    run_b3(step_num, "θ", float(derived["theta"]), ang["theta"], c["ap"], pt["ap"], k_ap, pt["b1p"], c["b1p"], k_b1p, has_ref["ap"], m["ref_ap"], "ref_ap", m["tl_fv"], "tl_fv", m["arc_theta"], "arc_theta", "TL_fv_dim", -float(lay["dim_offset_tl_mm"]), True, np.array([0.26, 0.26, 0.0]))
            elif frame_id == "B3-φ":
                if "B6" in frame_path[:idx] or verified["route"] == "ENDPROJ_FV_THETA":
                    run_b3_derived(step_num, "φ")
                else:
                    show_tl = "TL" in verified.get("given", {})
                    if "B3-TV" in frame_path and ang["phi"] >= 0:
                        b2_lbl_off = np.array([-0.24, 0.26, 0.0])
                    elif ang["phi"] >= 0:
                        b2_lbl_off = np.array([0.28, 0.26, 0.0])
                    else:
                        b2_lbl_off = np.array([0.28, -0.26, 0.0])
                    run_b3(step_num, "φ", float(derived["phi"]), ang["phi"], c["a"], pt["a"], k_a, pt["b2"], c["b2"], k_b2, has_ref["a"], m["ref_a"], "ref_a", m["tl_tv"], "tl_tv", m["arc_phi"], "arc_phi", "TL_tv_dim", float(lay["dim_offset_tl_mm"]), False, b2_lbl_off, show_dim=show_tl)
            elif frame_id == "B4":
                phi_later = "B3-φ" in frame_path[idx + 1:]
                theta_later = "B3-θ" in frame_path[idx + 1:]
                if verified["route"] == "ENDPROJ_FV_THETA":
                    tv_val = float(derived["TV"])
                    step_mgr.show_step(step_num, f"Project {k_b1p}→{k_b1} on TV baseline. Compass centre {k_a}, r = TV = {tv_val:g} mm cuts end projector at {k_b}. Draw {loc['b_name']}.")
                    if has_ref["a"] and "ref_a" not in strokes_tracked:
                        strokes_tracked["ref_a"] = (m["ref_a"], None)
                        two_h_items.append("ref_a (1.5)")
                        geometry_for_overlap.append(m["ref_a"])
                        roller.move(roller.pose(pt["a"], mm_pt(spans["ref_max_x"], c["a"][1]), flip_side=False, zero_at_start=True), run_time=0.6)
                        draw_active_stroke(self, m["ref_a"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                    dot_b1 = make_point_dot(pt["b1"], str(col["points"]["aux_feet"]), radius=0.056)
                    exported_dots[k_b1] = dot_b1
                    lbl_b1 = reg_label(k_b1, make_text(k_b1, font_size=int(fs["point_label"])).move_to(pt["b1"] + np.array([0.28, -0.26, 0.0])))
                    strokes_tracked["proj_b1"] = (m["proj_b1"], None)
                    two_h_items.append(f"proj_{k_b1p}->{k_b1} (1.5)")
                    geometry_for_overlap.extend([m["proj_b1"], dot_b1])
                    roller.move(roller.pose(pt["b1p"], pt["b1"], flip_side=True, zero_at_start=False), run_time=0.6)
                    draw_active_stroke(self, m["proj_b1"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7, extra_after=FadeIn(dot_b1))
                    self.play(Write(lbl_b1), run_time=0.45)
                    roller.park(run_time=0.45)
                    spec_b = arcs_spec[1]
                    c_arc_b = m["compass_arcs"][1]
                    piv, frm, to_p = mm_pt(*coords[spec_b["centre"]]), mm_pt(*coords[spec_b["from"]]), mm_pt(*coords[spec_b["to"]])
                    sw_rad = math.atan2(to_p[1] - piv[1], to_p[0] - piv[0]) - math.atan2(frm[1] - piv[1], frm[0] - piv[0])
                    comp = build_compass_at(piv, frm).set_z_index(int(z_ord["rim_compass"]))
                    c_arc_b.set_stroke(color=str(col["locus_highlight"]), width=float(sw["two_h"]) + float(sw["active_highlight_delta"]))
                    strokes_tracked["compass_arc_1"] = (c_arc_b, None)
                    two_h_items.append("unlabelled_compass_arc_1 (1.5 continuous)")
                    geometry_for_overlap.append(c_arc_b)
                    self.play(FadeIn(comp), run_time=0.4)
                    self.play(Rotate(comp, angle=sw_rad, about_point=piv), Create(c_arc_b), run_time=1.0)
                    self.play(c_arc_b.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)
                    dot_b = make_point_dot(pt["b"], str(col["points"]["b_solved"]))
                    exported_dots[k_b] = dot_b
                    lbl_b = reg_label(k_b, make_text(k_b, font_size=int(fs["point_label"])).move_to(pt["b"] + np.array([-0.26, -0.26, 0.0])))
                    geometry_for_overlap.append(dot_b)
                    self.play(FadeIn(dot_b), Write(lbl_b), run_time=0.5)
                    lbl_lb = reg_label(loc["b_name"], make_text(loc["b_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["b_y"]), RIGHT, buff=0.10))
                    strokes_tracked["locus_b"] = (m["locus_b_line"], None)
                    dash_dot_items.append(f"{loc['b_name']} (1.5, #B91C1C)")
                    geometry_for_overlap.append(m["locus_b_line"])
                    roller.move(roller.pose(mm_pt(-5.0, loc["b_y"]), mm_pt(spans["locus_max_x"], loc["b_y"]), flip_side=True, zero_at_start=False), run_time=0.65)
                    draw_active_stroke(self, m["locus_b_line"], str(col["locus"]), float(sw["locus_dash_dot"]), hi_col=str(col["locus_highlight"]), run_time=0.75, extra_after=Write(lbl_lb))
                    roller.park(run_time=0.45)
                    self.wait(beat_hold("B4"))
                    record_beat("B4", 6.5, beat_hold("B4"))
                    if idx == stop_idx:
                        export_and_qc(verified, stop_at, out_dir, scale, pt_to_mm, exported_dots, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner, angle_label_fallbacks, roller.active, [("Given", given_intro), ("STEPS", step_mgr.box)], spans["locus_max_x"], stagger_info=stagger_info, placement_violations=angle_placement_violations, tight_cell_notes=tight_cell_notes)
                        write_beat_timestamps(out_dir, verified["id"], beats)
                        if env_stop:
                            return
                    continue
                if verified["route"] in ("PHI_TV_BY", "ENDPROJ_PHI"):
                    if verified["route"] == "PHI_TV_BY":
                        tv_val = float(derived["TV"])
                        step_mgr.show_step(step_num, f"Draw thin dash-dot {loc['b_name']} through {k_b2}. Compass centre {k_a}, r = TV = {tv_val:g} mm cuts it at {k_b}.")
                    else:
                        step_mgr.show_step(step_num, f"Draw thin dash-dot {loc['b_name']} through {k_b} ({abs(loc['b_y']):g} mm {'above' if loc['b_y'] > 0 else 'below'} XY).")
                    if temp_dim_mobs:
                        self.play(FadeOut(*[obj for _, g, _, l in temp_dim_mobs for obj in (g, l)]), run_time=0.55)
                        for lbl_k, _, strk_k, _ in temp_dim_mobs:
                            unreg_label(lbl_k)
                            strokes_tracked.pop(strk_k, None)
                        two_h_items = [x for x in two_h_items if not x.startswith("dim_TL_")]
                        temp_dim_mobs.clear()
                    lbl_lb = reg_label(loc["b_name"], make_text(loc["b_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["b_y"]), RIGHT, buff=0.10))
                    strokes_tracked["locus_b"] = (m["locus_b_line"], None)
                    dash_dot_items.append(f"{loc['b_name']} (1.5, #B91C1C)")
                    geometry_for_overlap.append(m["locus_b_line"])
                    roller.move(roller.pose(mm_pt(-5.0, loc["b_y"]), mm_pt(spans["locus_max_x"], loc["b_y"]), flip_side=True, zero_at_start=False), run_time=0.7)
                    draw_active_stroke(self, m["locus_b_line"], str(col["locus"]), float(sw["locus_dash_dot"]), hi_col=str(col["locus_highlight"]), run_time=0.8, extra_after=Write(lbl_lb))
                    if verified["route"] == "PHI_TV_BY":
                        spec_b = arcs_spec[1]
                        c_arc_b = m["compass_arcs"][1]
                        piv, frm, to_p = mm_pt(*coords[spec_b["centre"]]), mm_pt(*coords[spec_b["from"]]), mm_pt(*coords[spec_b["to"]])
                        sw_rad = math.atan2(to_p[1] - piv[1], to_p[0] - piv[0]) - math.atan2(frm[1] - piv[1], frm[0] - piv[0])
                        comp = build_compass_at(piv, frm).set_z_index(int(z_ord["rim_compass"]))
                        c_arc_b.set_stroke(color=str(col["locus_highlight"]), width=float(sw["two_h"]) + float(sw["active_highlight_delta"]))
                        strokes_tracked["compass_arc_1"] = (c_arc_b, None)
                        two_h_items.append("unlabelled_compass_arc_1 (1.5 continuous)")
                        geometry_for_overlap.append(c_arc_b)
                        roller.park(run_time=0.45)
                        self.play(FadeIn(comp), run_time=0.4)
                        self.play(Rotate(comp, angle=sw_rad, about_point=piv), Create(c_arc_b), run_time=1.0)
                        self.play(c_arc_b.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)
                        dot_b = make_point_dot(pt["b"], str(col["points"]["b_solved"]))
                        exported_dots[k_b] = dot_b
                        lbl_b = reg_label(k_b, make_text(k_b, font_size=int(fs["point_label"])).move_to(pt["b"] + np.array([-0.24, 0.26, 0.0])))
                        strokes_tracked["tv_faint"] = (m["tv_faint"], None)
                        geometry_for_overlap.extend([dot_b, m["tv_faint"]])
                        roller.move(roller.pose(pt["a"], pt["b"], flip_side=True, zero_at_start=True), run_time=0.6)
                        draw_active_stroke(self, m["tv_faint"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                        self.play(FadeIn(dot_b), Write(lbl_b), run_time=0.5)
                        roller.park(run_time=0.45)
                    self.wait(beat_hold("B4"))
                    record_beat("B4", 5.2, beat_hold("B4"))
                    if idx == stop_idx:
                        export_and_qc(verified, stop_at, out_dir, scale, pt_to_mm, exported_dots, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner, angle_label_fallbacks, roller.active, [("Given", given_intro), ("STEPS", step_mgr.box)], spans["locus_max_x"], stagger_info=stagger_info, placement_violations=angle_placement_violations, tight_cell_notes=tight_cell_notes)
                        write_beat_timestamps(out_dir, verified["id"], beats)
                        if env_stop:
                            return
                    continue
                if phi_later:
                    step_mgr.show_step(step_num, f"Draw thin dash-dot {loc['bp_name']} through {k_b1p}; project {k_b1p}→{k_b1} onto TV baseline.")
                elif theta_later:
                    step_mgr.show_step(step_num, f"Draw thin dash-dot {loc['bp_name']} (given height) and {loc['b_name']} through {k_b2}.")
                else:
                    step_mgr.show_step(step_num, f"Slide roller scale horizontally through {k_b1p} and {k_b2}. Draw thin dash-dot {loc['bp_name']} and {loc['b_name']}.")
                if temp_dim_mobs:
                    self.play(FadeOut(*[obj for _, g, _, l in temp_dim_mobs for obj in (g, l)]), run_time=0.55)
                    for lbl_k, _, strk_k, _ in temp_dim_mobs:
                        unreg_label(lbl_k)
                        strokes_tracked.pop(strk_k, None)
                    two_h_items = [x for x in two_h_items if not x.startswith("dim_TL_")]
                    temp_dim_mobs.clear()
                lbl_lbp = reg_label(loc["bp_name"], make_text(loc["bp_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["bp_y"]), RIGHT, buff=0.10))
                strokes_tracked["locus_bp"] = (m["locus_bp_line"], None)
                dash_dot_items.append(f"{loc['bp_name']} (1.5, #B91C1C)")
                geometry_for_overlap.append(m["locus_bp_line"])
                loci_to_draw = [(loc["bp_y"], m["locus_bp_line"], lbl_lbp)]
                if not phi_later or k_b in exported_dots:
                    lbl_lb = reg_label(loc["b_name"], make_text(loc["b_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["b_y"]), RIGHT, buff=0.10))
                    strokes_tracked["locus_b"] = (m["locus_b_line"], None)
                    dash_dot_items.append(f"{loc['b_name']} (1.5, #B91C1C)")
                    geometry_for_overlap.append(m["locus_b_line"])
                    loci_to_draw.append((loc["b_y"], m["locus_b_line"], lbl_lb))
                for ly, l_mob, l_lbl in loci_to_draw:
                    roller.move(roller.pose(mm_pt(-5.0, ly), mm_pt(spans["locus_max_x"], ly), flip_side=True, zero_at_start=False), run_time=0.7)
                    draw_active_stroke(self, l_mob, str(col["locus"]), float(sw["locus_dash_dot"]), hi_col=str(col["locus_highlight"]), run_time=0.8, extra_after=Write(l_lbl))
                if phi_later and k_b1p in exported_dots and k_b1 not in exported_dots and "proj_b1" not in strokes_tracked:
                    dot_b1 = make_point_dot(pt["b1"], str(col["points"]["aux_feet"]), radius=0.056)
                    exported_dots[k_b1] = dot_b1
                    lbl_b1 = reg_label(k_b1, make_text(k_b1, font_size=int(fs["point_label"])).move_to(pt["b1"] + np.array([0.28, 0.26 if abs(c["b1"][1]) < 0.1 else -0.26, 0.0])))
                    strokes_tracked["proj_b1"] = (m["proj_b1"], None)
                    two_h_items.append(f"proj_{k_b1p}->{k_b1} (1.5)")
                    geometry_for_overlap.extend([m["proj_b1"], dot_b1])
                    roller.move(roller.pose(pt["b1"], pt["b1p"], flip_side=True, zero_at_start=False), run_time=0.65)
                    draw_active_stroke(self, m["proj_b1"], str(col["two_h"]), float(sw["two_h"]), run_time=0.75, extra_after=FadeIn(dot_b1))
                    self.play(Write(lbl_b1), run_time=0.45)
                if verified["route"] == "ENDPROJ_POS":
                    roller.park(run_time=0.45)
                self.wait(beat_hold("B4"))
                record_beat("B4", 4.7, beat_hold("B4"))
            elif frame_id == "B5":
                theta_later = "B3-θ" in frame_path[idx + 1:]
                phi_later = "B3-φ" in frame_path[idx + 1:]
                both_ends_known = (k_bp in exported_dots and k_b in exported_dots)
                only_bp_known = (k_bp in exported_dots and k_b not in exported_dots)
                has_b1 = k_b1 in exported_dots and "proj_b1" in strokes_tracked
                has_b2p = k_b2p in exported_dots and "proj_b2" in strokes_tracked
                if both_ends_known and verified["route"] == "ENDPROJ_FV_THETA":
                    step_mgr.show_step(step_num, f"Draw thin {k_a}{k_b} and check end projector alignment ({verified['given']['dx']} mm).")
                    if "tv_faint" not in strokes_tracked:
                        strokes_tracked["tv_faint"] = (m["tv_faint"], None)
                        two_h_items.append(f"tv_faint_{k_a}{k_b} (1.5)")
                        geometry_for_overlap.append(m["tv_faint"])
                        roller.move(roller.pose(pt["a"], pt["b"], flip_side=False, zero_at_start=True), run_time=0.6)
                        draw_active_stroke(self, m["tv_faint"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                    roller.park(run_time=0.45)
                    self.wait(beat_hold("B5"))
                    record_beat("B5", 4.0, beat_hold("B5"))
                elif both_ends_known:
                    step_mgr.show_step(step_num, f"Swing compass from {k_a} (r = {k_a}{k_b}) to {k_b1} on TV baseline and from {k_ap} (r = {k_ap}{k_bp}) to {k_b2p} on FV baseline.")
                    if has_ref["a"] and "ref_a" not in strokes_tracked:
                        strokes_tracked["ref_a"] = (m["ref_a"], None)
                        two_h_items.append("ref_a (1.5)")
                        geometry_for_overlap.append(m["ref_a"])
                        roller.move(roller.pose(pt["a"], mm_pt(spans["ref_max_x"], c["a"][1]), flip_side=False, zero_at_start=True), run_time=0.6)
                        draw_active_stroke(self, m["ref_a"], str(col["two_h"]), float(sw["two_h"]), run_time=0.65)
                    if has_ref["ap"] and "ref_ap" not in strokes_tracked:
                        strokes_tracked["ref_ap"] = (m["ref_ap"], None)
                        two_h_items.append("ref_ap (1.5)")
                        geometry_for_overlap.append(m["ref_ap"])
                        roller.move(roller.pose(pt["ap"], mm_pt(spans["ref_max_x"], c["ap"][1]), flip_side=True, zero_at_start=True), run_time=0.6)
                        draw_active_stroke(self, m["ref_ap"], str(col["two_h"]), float(sw["two_h"]), run_time=0.65)
                    roller.park(run_time=0.45)
                    for a_i, src_k, foot_k, foot_off in (
                        (1, k_b, k_b1, np.array([0.28, -0.26 if ang["phi"] <= 0 else 0.26, 0.0])),
                        (0, k_bp, k_b2p, np.array([0.34, 0.28, 0.0]) if verified["route"] == "ENDPROJ_POS" else np.array([-0.075, 0.20 if ang["theta"] >= 0 else -0.20, 0.0])),
                    ):
                        spec = arcs_spec[a_i]
                        piv = mm_pt(*coords[spec["centre"]])
                        frm = mm_pt(*coords[src_k])
                        to_p = mm_pt(*coords[foot_k])
                        sw_rad = math.atan2(to_p[1] - piv[1], to_p[0] - piv[0]) - math.atan2(frm[1] - piv[1], frm[0] - piv[0])
                        sw_arc = Arc(radius=float(spec["radius"]) * scale, start_angle=math.atan2(frm[1] - piv[1], frm[0] - piv[0]), angle=sw_rad, arc_center=piv, stroke_width=float(sw["two_h"]) + float(sw["active_highlight_delta"]), color=str(col["locus_highlight"]))
                        comp = build_compass_at(piv, frm).set_z_index(int(z_ord["rim_compass"]))
                        strokes_tracked[f"compass_arc_{a_i}"] = (sw_arc, None)
                        two_h_items.append(f"unlabelled_compass_arc_{a_i} (1.5 continuous)")
                        geometry_for_overlap.append(sw_arc)
                        self.play(FadeIn(comp), run_time=0.4)
                        self.play(Rotate(comp, angle=sw_rad, about_point=piv), Create(sw_arc), run_time=1.0)
                        self.play(sw_arc.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)
                        dot_f = make_point_dot(to_p, str(col["points"]["aux_feet"]), radius=0.056)
                        exported_dots[foot_k] = dot_f
                        lbl_mask = None
                        if verified["route"] == "ALPHA_BETA_FV" and foot_k == k_b2p:
                            from orthoflow_engine.geometry import extract_segments_from_mobject as _ext_segs
                            from orthoflow_engine.qc import is_maskable_faint_stroke as _is_maskable
                            _thick = [s for tk in ("xy_line", "fv_hb", "tv_hb", "locus_bp", "locus_b") if tk in strokes_tracked for s in _ext_segs(strokes_tracked[tk][0])]
                            _maskable = {fk: _ext_segs(fm) for fk, (fm, _) in strokes_tracked.items() if _is_maskable(fk)}
                            _maskable.setdefault("proj_b1", _ext_segs(m["proj_b1"]))
                            _maskable.setdefault("proj_b2", _ext_segs(m["proj_b2"]))
                            _non_mask_faint = [s for fk, (fm, _) in strokes_tracked.items() if fk not in ("xy_line", "fv_hb", "tv_hb", "locus_bp", "locus_b") and not _is_maskable(fk) for s in _ext_segs(fm)]
                            _non_mask_faint.extend(_ext_segs(m["tl_fv"]))
                            _faint = [s for segs in _maskable.values() for s in segs] + _non_mask_faint
                            _cell_x = (min(c["bp"][0], c["b1p"][0]), max(c["bp"][0], c["b1p"][0]))
                            _lbl_mob, lbl_mask = place_point_label_smart(foot_k, c["b2p"], mm_pt, scale, _faint, _thick, labels_tracked, dot_f, preferred_offset_mm=(-1.5, 4.5), tight_cell_notes=tight_cell_notes, cell_x_bounds_mm=_cell_x, problem_id=verified["id"], maskable_strokes=_maskable, non_maskable_faint_segs=_non_mask_faint)
                            lbl_f = reg_label(foot_k, _lbl_mob)
                        else:
                            lbl_f = reg_label(foot_k, make_text(foot_k, font_size=int(fs["point_label"])).move_to(to_p + foot_off))
                        geometry_for_overlap.append(dot_f)
                        if lbl_mask is not None:
                            self.play(FadeIn(dot_f), FadeIn(lbl_mask), run_time=0.45)
                            self.play(Write(lbl_f), run_time=0.45)
                        else:
                            self.play(FadeIn(dot_f), Write(lbl_f), run_time=0.5)
                    self.wait(beat_hold("B5"))
                    record_beat("B5", 7.8, beat_hold("B5"))
                elif only_bp_known and has_b2p and theta_later:
                    # Q16 route: project b' vertically to Locus of b at b
                    step_mgr.show_step(step_num, f"Draw vertical projector from {k_bp} to cut {loc['b_name']} at {k_b}.")
                    dot_b = make_point_dot(pt["b"], str(col["points"]["b_solved"]))
                    exported_dots[k_b] = dot_b
                    lbl_b = reg_label(k_b, make_text(k_b, font_size=int(fs["point_label"])).move_to(pt["b"] + np.array([-0.26, 0.26 if ang["phi"] > 0 else -0.26, 0.0])))
                    strokes_tracked["proj_b_end"] = (m["proj_b_end"], None)
                    two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                    geometry_for_overlap.extend([m["proj_b_end"], dot_b])
                    roller.move(roller.pose(pt["bp"], pt["b"], flip_side=True, zero_at_start=False), run_time=0.65)
                    draw_active_stroke(self, m["proj_b_end"], str(col["two_h"]), float(sw["two_h"]), run_time=0.75, extra_after=FadeIn(dot_b))
                    roller.park(run_time=0.45)
                    self.play(Write(lbl_b), run_time=0.45)
                    self.wait(beat_hold("B5"))
                    record_beat("B5", 4.5, beat_hold("B5"))
                elif verified["route"] in ("PHI_TV_BY", "ENDPROJ_PHI"):
                    # Q17 / Q11: project b2 -> b2' on FV baseline, swing compass a' (r = FV) to cut projector through b at b'
                    fv_val = float(derived["FV"])
                    step_mgr.show_step(step_num, f"Project {k_b2}→{k_b2p} on FV baseline. Compass centre {k_ap}, r = FV = {fv_val:g} mm cuts projector through {k_b} at {k_bp}.")
                    if has_ref["ap"] and "ref_ap" not in strokes_tracked:
                        strokes_tracked["ref_ap"] = (m["ref_ap"], None)
                        two_h_items.append("ref_ap (1.5)")
                        geometry_for_overlap.append(m["ref_ap"])
                        roller.move(roller.pose(pt["ap"], mm_pt(spans["ref_max_x"], c["ap"][1]), flip_side=True, zero_at_start=True), run_time=0.6)
                        draw_active_stroke(self, m["ref_ap"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                    dot_b2p = make_point_dot(pt["b2p"], str(col["points"]["aux_feet"]), radius=0.056)
                    exported_dots[k_b2p] = dot_b2p
                    lbl_b2p = reg_label(k_b2p, make_text(k_b2p, font_size=int(fs["point_label"])).move_to(pt["b2p"] + np.array([0.28, 0.26 if ang["theta"] >= 0 else -0.26, 0.0])))
                    strokes_tracked["proj_b2"] = (m["proj_b2"], None)
                    two_h_items.append(f"proj_{k_b2}->{k_b2p} (1.5)")
                    geometry_for_overlap.extend([m["proj_b2"], dot_b2p])
                    roller.move(roller.pose(pt["b2"], pt["b2p"], flip_side=True, zero_at_start=False), run_time=0.6)
                    draw_active_stroke(self, m["proj_b2"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7, extra_after=FadeIn(dot_b2p))
                    self.play(Write(lbl_b2p), run_time=0.45)
                    if "proj_b_end" not in strokes_tracked:
                        strokes_tracked["proj_b_end"] = (m["proj_b_end"], None)
                        two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                        geometry_for_overlap.append(m["proj_b_end"])
                        roller.move(roller.pose(pt["b"], pt["bp"], flip_side=True, zero_at_start=False), run_time=0.6)
                        draw_active_stroke(self, m["proj_b_end"], str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                    roller.park(run_time=0.45)
                    spec_a = arcs_spec[0]
                    c_arc_a = m["compass_arcs"][0]
                    piv, frm, to_p = mm_pt(*coords[spec_a["centre"]]), mm_pt(*coords[spec_a["from"]]), mm_pt(*coords[spec_a["to"]])
                    sw_rad = math.atan2(to_p[1] - piv[1], to_p[0] - piv[0]) - math.atan2(frm[1] - piv[1], frm[0] - piv[0])
                    comp = build_compass_at(piv, frm).set_z_index(int(z_ord["rim_compass"]))
                    c_arc_a.set_stroke(color=str(col["locus_highlight"]), width=float(sw["two_h"]) + float(sw["active_highlight_delta"]))
                    strokes_tracked["compass_arc_0"] = (c_arc_a, None)
                    two_h_items.append("unlabelled_compass_arc_0 (1.5 continuous)")
                    geometry_for_overlap.append(c_arc_a)
                    self.play(FadeIn(comp), run_time=0.4)
                    self.play(Rotate(comp, angle=sw_rad, about_point=piv), Create(c_arc_a), run_time=1.0)
                    self.play(c_arc_a.animate.set_stroke(color=str(col["two_h"]), width=float(sw["two_h"])), FadeOut(comp), run_time=0.4)
                    dot_bp = make_point_dot(pt["bp"], str(col["points"]["b_solved"]))
                    exported_dots[k_bp] = dot_bp
                    lbl_bp = reg_label(k_bp, make_text(k_bp, font_size=int(fs["point_label"])).move_to(pt["bp"] + np.array([0.28 if verified["route"] == "ENDPROJ_PHI" else -0.26, 0.26 if ang["theta"] >= 0 else -0.26, 0.0])))
                    geometry_for_overlap.append(dot_bp)
                    self.play(FadeIn(dot_bp), Write(lbl_bp), run_time=0.5)
                    self.wait(beat_hold("B5"))
                    record_beat("B5", 7.8, beat_hold("B5"))
                else:
                    missing_projs = []
                    if not has_b1 and not theta_later:
                        missing_projs.append(f"{k_b1p}→{k_b1}")
                    if not has_b2p and not phi_later:
                        missing_projs.append(f"{k_b2}→{k_b2p}")
                    step_desc = (
                        f"Swing bow compass from {k_ap} and {k_a} to cut loci."
                        if not missing_projs and not (theta_later or phi_later)
                        else (
                            f"Swing bow compass from {k_ap} (r = FV) to cut {loc['bp_name']} at {k_bp}."
                            if theta_later and not phi_later
                            else f"Project {' & '.join(missing_projs)} with roller scale. Swing bow compass from {k_ap} and {k_a} to cut loci."
                        )
                    )
                    step_mgr.show_step(step_num, step_desc)
                    proj_steps = []
                    if not has_b1 and not theta_later:
                        dot_b1 = make_point_dot(pt["b1"], str(col["points"]["aux_feet"]), radius=0.056)
                        exported_dots[k_b1] = dot_b1
                        lbl_b1 = reg_label(k_b1, make_text(k_b1, font_size=int(fs["point_label"])).move_to(pt["b1"] + (np.array([0.30, -0.26, 0.0]) if abs(c["b1"][1]) < 0.1 else np.array([0.28, -0.26, 0.0]))))
                        strokes_tracked["proj_b1"] = (m["proj_b1"], None)
                        two_h_items.append(f"proj_{k_b1p}->{k_b1} (1.5)")
                        geometry_for_overlap.extend([m["proj_b1"], dot_b1])
                        proj_steps.append((pt["b1"], pt["b1p"], m["proj_b1"], dot_b1, lbl_b1))
                    if not has_b2p and not phi_later:
                        dot_b2p = make_point_dot(pt["b2p"], str(col["points"]["aux_feet"]), radius=0.056)
                        exported_dots[k_b2p] = dot_b2p
                        b2p_off = np.array([0.28, 0.26, 0.0]) if abs(c["b2p"][1]) < 0.1 else np.array([0.30, -0.26, 0.0])
                        lbl_b2p = reg_label(k_b2p, make_text(k_b2p, font_size=int(fs["point_label"])).move_to(pt["b2p"] + b2p_off))
                        strokes_tracked["proj_b2"] = (m["proj_b2"], None)
                        two_h_items.append(f"proj_{k_b2}->{k_b2p} (1.5)")
                        geometry_for_overlap.extend([m["proj_b2"], dot_b2p])
                        proj_steps.append((pt["b2"], pt["b2p"], m["proj_b2"], dot_b2p, lbl_b2p))
                    for p_s, p_e, p_mob, d_mob, l_mob in proj_steps:
                        roller.move(roller.pose(p_s, p_e, flip_side=True, zero_at_start=False), run_time=0.65)
                        draw_active_stroke(self, p_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.75, extra_after=FadeIn(d_mob))
                        self.play(Write(l_mob), run_time=0.45)
                    roller.park(run_time=0.55)
                    for a_i, (spec, c_arc) in enumerate(zip(arcs_spec, m["compass_arcs"])):
                        if a_i == 0 and phi_later:
                            continue
                        if a_i == 1 and theta_later:
                            continue
                        strokes_tracked[f"compass_arc_{a_i}"] = (c_arc, None)
                        two_h_items.append(f"unlabelled_compass_arc_{a_i} (1.5 continuous)")
                        geometry_for_overlap.append(c_arc)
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
                if verified["route"] in ("ALPHA_BETA_FV", "ENDPROJ_POS"):
                    join_tl_here = verified["route"] == "ALPHA_BETA_FV"
                    step_mgr.show_step(step_num, f"Project {k_b1}→{k_b1p} and {k_b2p}→{k_b2} to loci; join {k_ap}{k_b1p} and {k_a}{k_b2} (both = TL)." if join_tl_here else f"Project {k_b1}→{k_b1p} to {loc['bp_name']} and {k_b2p}→{k_b2} to {loc['b_name']}.")
                    for foot_pt, end_pt, end_k, end_off, proj_mob, proj_k, tl_ref_pt, tl_mob, tl_k, flip_t in (
                        (pt["b1"], pt["b1p"], k_b1p, np.array([0.28, 0.26 if ang["theta"] >= 0 else -0.26, 0.0]), m["proj_b1"], "proj_b1", pt["ap"], m["tl_fv"], "tl_fv", True),
                        (pt["b2p"], pt["b2"], k_b2, np.array([0.28, -0.26 if ang["phi"] <= 0 else 0.26, 0.0]), m["proj_b2"], "proj_b2", pt["a"], m["tl_tv"], "tl_tv", False),
                    ):
                        dot_e = make_point_dot(end_pt, str(col["points"]["tl_endpoints"]), radius=0.056)
                        exported_dots[end_k] = dot_e
                        lbl_e = reg_label(end_k, make_text(end_k, font_size=int(fs["point_label"])).move_to(end_pt + end_off))
                        strokes_tracked[proj_k] = (proj_mob, None)
                        two_h_items.append(f"{proj_k} (1.5)")
                        geometry_for_overlap.extend([proj_mob, dot_e])
                        roller.move(roller.pose(foot_pt, end_pt, flip_side=True, zero_at_start=False), run_time=0.6)
                        draw_active_stroke(self, proj_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.7, extra_after=FadeIn(dot_e))
                        self.play(Write(lbl_e), run_time=0.4)
                        if join_tl_here:
                            strokes_tracked[tl_k] = (tl_mob, None)
                            two_h_items.append(f"TL_{end_k} (1.5)")
                            geometry_for_overlap.append(tl_mob)
                            roller.move(roller.pose(tl_ref_pt, end_pt, flip_side=flip_t, zero_at_start=True), run_time=0.6)
                            draw_active_stroke(self, tl_mob, str(col["two_h"]), float(sw["two_h"]), run_time=0.7)
                    roller.park(run_time=0.45)
                    self.wait(beat_hold("B6"))
                    record_beat("B6", 7.2, beat_hold("B6"))
                else:
                    step_mgr.show_step(step_num, f"Locate intersections {k_bp}, {k_b} on loci; check vertical alignment with roller scale and draw faint 2H views.")
                    to_play_pts = []
                    if k_bp not in exported_dots:
                        dot_bp = make_point_dot(pt["bp"], str(col["points"]["b_solved"]))
                        exported_dots[k_bp] = dot_bp
                        lbl_bp = reg_label(k_bp, make_text(k_bp, font_size=int(fs["point_label"])).move_to(pt["bp"] + np.array([-0.26, 0.26 if ang["theta"] >= 0 else -0.26, 0.0])))
                        geometry_for_overlap.append(dot_bp)
                        to_play_pts.append((dot_bp, lbl_bp))
                    if k_b not in exported_dots:
                        dot_b = make_point_dot(pt["b"], str(col["points"]["b_solved"]))
                        exported_dots[k_b] = dot_b
                        b_off = np.array([-0.30, -0.26 if ang["phi"] <= 0 else 0.26, 0.0]) if ("B3-T2" in frame_path and "B3-θ" in frame_path[idx + 1:]) else np.array([-0.24, -0.26 if ang["phi"] <= 0 else 0.26, 0.0])
                        lbl_b = reg_label(k_b, make_text(k_b, font_size=int(fs["point_label"])).move_to(pt["b"] + b_off))
                        geometry_for_overlap.append(dot_b)
                        to_play_pts.append((dot_b, lbl_b))
                    for d_mob, l_mob in to_play_pts:
                        self.play(FadeIn(d_mob), Write(l_mob), run_time=0.55)
                    strokes_to_draw = []
                    if "proj_b_end" not in strokes_tracked:
                        strokes_to_draw.append((pt["b"], pt["bp"], m["proj_b_end"], "proj_b_end", True, False, 0.75))
                        two_h_items.append(f"proj_{k_bp}-{k_b} (1.5)")
                    if "fv_faint" not in strokes_tracked:
                        strokes_to_draw.append((pt["ap"], pt["bp"], m["fv_faint"], "fv_faint", True, True, 0.7))
                    if "tv_faint" not in strokes_tracked:
                        strokes_to_draw.append((pt["a"], pt["b"], m["tv_faint"], "tv_faint", False, True, 0.7))
                    for p_s, p_e, mob, skey, flip, zero_s, rt in strokes_to_draw:
                        strokes_tracked[skey] = (mob, None)
                        geometry_for_overlap.append(mob)
                        roller.move(roller.pose(p_s, p_e, flip_side=flip, zero_at_start=zero_s), run_time=0.6)
                        draw_active_stroke(self, mob, str(col["two_h"]), float(sw["two_h"]), run_time=rt)
                    if "locus_bp" not in strokes_tracked:
                        lbl_lbp = reg_label(loc["bp_name"], make_text(loc["bp_name"], font_size=int(fs["locus_label"]), color=str(col["locus"])).next_to(mm_pt(spans["locus_max_x"] + 2.0, loc["bp_y"]), RIGHT, buff=0.10))
                        strokes_tracked["locus_bp"] = (m["locus_bp_line"], None)
                        dash_dot_items.append(f"{loc['bp_name']} (1.5, #B91C1C)")
                        geometry_for_overlap.append(m["locus_bp_line"])
                        roller.move(roller.pose(mm_pt(-5.0, loc["bp_y"]), mm_pt(spans["locus_max_x"], loc["bp_y"]), flip_side=True, zero_at_start=False), run_time=0.65)
                        draw_active_stroke(self, m["locus_bp_line"], str(col["locus"]), float(sw["locus_dash_dot"]), hi_col=str(col["locus_highlight"]), run_time=0.75, extra_after=Write(lbl_lbp))
                    roller.park(run_time=0.45)
                    self.wait(beat_hold("B6"))
                    record_beat("B6", 6.2, beat_hold("B6"))
            elif frame_id == "B7":
                step_mgr.show_step(step_num, f"Align roller scale to darken final FV {k_ap}{k_bp} and TV {k_a}{k_b} (HB 4.0). Mark α, β and view labels FV, TV, TL.")
                fv_hb, tv_hb = Line(pt["ap"], pt["bp"], stroke_width=float(sw["hb"]), color=str(col["hb"])), Line(pt["a"], pt["b"], stroke_width=float(sw["hb"]), color=str(col["hb"]))
                hb_dots = VGroup(make_point_dot(pt["ap"], str(col["points"]["a_final"]), radius=0.062, stroke_width=2.4), make_point_dot(pt["bp"], str(col["points"]["b_solved"]), radius=0.062, stroke_width=2.8), make_point_dot(pt["a"], str(col["points"]["a_final"]), radius=0.062, stroke_width=2.4), make_point_dot(pt["b"], str(col["points"]["b_solved"]), radius=0.062, stroke_width=2.8)).set_z_index(int(z_ord["dots"]))
                strokes_tracked.pop("fv_faint", None)
                strokes_tracked.pop("tv_faint", None)
                strokes_tracked.update({"fv_hb": (fv_hb, None), "tv_hb": (tv_hb, None)})
                hb_items.extend([f"{k_ap}{k_bp} FV (4.0, #0F172A)", f"{k_a}{k_b} TV (4.0, #0F172A)", "endpoints (HB)"])
                geometry_for_overlap.extend([fv_hb, tv_hb, hb_dots])
                new_arcs, new_ang_lbls = [], []
                if "arc_alpha" not in strokes_tracked:
                    strokes_tracked["arc_alpha"] = (m["arc_alpha"], None)
                    two_h_items.append("arc_alpha (1.5)")
                    al_txt, al_given = angle_label_text(verified, "α"), is_angle_given(verified, "α")
                    lbl_alpha, _ = place_angle_label_smart("α", al_txt, str(col["accent"]), c["ap"], ang["r_alpha"], 0.0, ang["alpha"], m["arc_alpha"], mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=("α" if al_given else None), arc_segs_by_name=arc_segs, is_given=al_given, placement_violations=angle_placement_violations)
                    reg_label("α", lbl_alpha)
                    new_arcs.append(m["arc_alpha"])
                    new_ang_lbls.append(lbl_alpha)
                if "arc_beta" not in strokes_tracked:
                    strokes_tracked["arc_beta"] = (m["arc_beta"], None)
                    two_h_items.append("arc_beta (1.5)")
                    be_txt, be_given = angle_label_text(verified, "β"), is_angle_given(verified, "β")
                    lbl_beta, _ = place_angle_label_smart("β", be_txt, str(col["accent"]), c["a"], ang["r_beta"], 0.0, ang["beta"], m["arc_beta"], mm_pt, scale, future_segs, angle_specs, labels_tracked, verified["id"], angle_label_fallbacks, fallback_text=("β" if be_given else None), arc_segs_by_name=arc_segs, is_given=be_given, placement_violations=angle_placement_violations)
                    reg_label("β", lbl_beta)
                    new_arcs.append(m["arc_beta"])
                    new_ang_lbls.append(lbl_beta)
                fv_ps, tl_fv_ps = (-1.0, 1.0) if ang["alpha"] < ang["theta"] else (1.0, -1.0)
                tv_ps, tl_tv_ps = (1.0, -1.0) if ang["beta"] > ang["phi"] else (-1.0, 1.0)
                use_assoc = verified["id"] in ("ex4_q09", "ex4_q11", "ex4_q13", "ex4_q14", "ex4_q15", "ex4_q16", "ex4_q17")
                seg_lbls = []
                for sk, stxt, scol, p1_m, p2_m, s_fs, ps, o_keys, partner_m in (
                    ("FV", "FV", str(col["hb"]), c["ap"], c["bp"], 14, fv_ps, ("fv_hb", "fv_faint"), c["b1p"]),
                    ("TV", "TV", str(col["hb"]), c["a"], c["b"], 14, tv_ps, ("tv_hb", "tv_faint"), c["b2"]),
                    ("TL", "TL", str(col["view_tl"]), c["ap"], c["b1p"], 13, tl_fv_ps, ("tl_fv",), c["bp"]),
                    ("TL_tv", "TL", str(col["view_tl"]), c["a"], c["b2"], 13, tl_tv_ps, ("tl_tv",), c["b"]),
                ):
                    sl, s_ldr = place_segment_label_smart(stxt, scol, p1_m, p2_m, mm_pt, scale, future_segs, strokes_tracked, angle_specs, labels_tracked, exported_dots, (given_intro, step_mgr.box), font_size=s_fs, prefer_sign=ps, enforce_assoc=use_assoc, own_keys=o_keys, partner_end_mm=partner_m)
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
                if new_arcs:
                    self.play(*[Create(a) for a in new_arcs], run_time=0.8)
                for nl in new_ang_lbls:
                    self.play(Write(nl), run_time=0.5)
                for sl, s_ldr, rt in seg_lbls:
                    self.play(*(([Create(s_ldr)] if s_ldr is not None else []) + [Write(sl)]), run_time=rt)
                self.play(FadeIn(result_group), run_time=0.8)
                self.wait(beat_hold("B7"))
                record_beat("B7", 8.6, beat_hold("B7"))

            if idx == stop_idx:
                export_and_qc(verified, stop_at, out_dir, scale, pt_to_mm, exported_dots, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner, angle_label_fallbacks, roller.active, [("Given", given_intro), ("STEPS", step_mgr.box)], spans["locus_max_x"], stagger_info=stagger_info, placement_violations=angle_placement_violations, tight_cell_notes=tight_cell_notes)
                write_beat_timestamps(out_dir, verified["id"], beats)
                if env_stop:
                    return

        def on_slide_stop(slide_tag: str) -> None:
            export_and_qc(verified, slide_tag, out_dir, scale, pt_to_mm, exported_dots, labels_tracked, strokes_tracked, angle_specs, hb_items, two_h_items, dash_dot_items, dashed_hidden_items, result_box_corner, angle_label_fallbacks, roller.active, [("Given", given_intro), ("STEPS", step_mgr.box)], spans["locus_max_x"], stagger_info=stagger_info, placement_violations=angle_placement_violations, tight_cell_notes=tight_cell_notes)
            write_beat_timestamps(out_dir, verified["id"], beats)

        play_ending_slides(self, verified, step_mgr, stop_at, record_beat, on_stop_qc=on_slide_stop)
        write_beat_timestamps(out_dir, verified["id"], beats)
