#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parameterized Manim CE (Cairo) scene template for `line_TL_theta_phi` (OrthoFlow v1.1 A-G)."""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from manim import Arc, Create, DOWN, FadeIn, FadeOut, LEFT, Line, RIGHT, UP, VGroup

FAMILY_DIR = Path(__file__).resolve().parent
ORTHOFLOW_DIR = FAMILY_DIR.parents[1]

for p in (str(FAMILY_DIR), str(ORTHOFLOW_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.lib import (  # noqa: E402
    INSTRUMENT_OPACITY,
    LabelSpec,
    OrthoFlowBaseScene,
    REPO_ROOT,
    build_compass_at,
    build_protractor,
    build_roller_scale,
    clamp_to_canvas,
    compute_autofit_transform,
    extract_segments_from_mobject,
    find_best_roller_placement,
    make_aligned_dim,
    make_dash_dot_line,
    make_dot_marker,
    make_sheet_frame,
    make_text,
    place_labels,
    run_qc_checks,
)
from solver import solve  # noqa: E402


def _fmt_num(val: float) -> str:
    r = round(float(val), 2)
    if abs(r - round(r)) < 1e-6:
        return str(int(round(r)))
    return f"{r:.2f}"


class LineTLThetaPhiScene(OrthoFlowBaseScene):
    """Data-driven OrthoFlow scene for `line_TL_theta_phi` problems."""

    def __init__(self, problem_path: str | Path | None = None, **kwargs) -> None:
        super().__init__(**kwargs)
        env_path = os.environ.get("PROBLEM_JSON", "").strip()
        if problem_path is not None:
            self.problem_path = Path(problem_path)
        elif env_path:
            p = Path(env_path)
            cand = ORTHOFLOW_DIR / "problems" / env_path
            self.problem_path = p if p.is_absolute() else (cand if cand.exists() else REPO_ROOT / p)
        else:
            self.problem_path = ORTHOFLOW_DIR / "problems" / "ex4_q06.json"

        self.problem_data: dict = json.loads(self.problem_path.read_text(encoding="utf-8"))
        self.solved: dict = solve(self.problem_data)
        self.stop_at: str = os.environ.get("STOP_AT", "").strip()
        self.qc_dir: Path = Path(
            os.environ.get("QC_OUT_DIR", str(REPO_ROOT / "renders" / "drafts_ql" / "qc" / self.problem_data["id"]))
        )

    def _run_qc(
        self,
        tag: str,
        scale: float,
        pt_to_mm,
        angle_specs: dict,
        leaders: dict | None = None,
        locus_specs: list[dict[str, object]] | None = None,
    ) -> None:
        ui_named = []
        if self.given_card is not None:
            ui_named.append(("GivenCard", self.given_card))
        if self.steps_box is not None:
            ui_named.append(("StepsBox", self.steps_box))
        if self.result_card is not None:
            ui_named.append(("ResultCard", self.result_card))
        active_insts = []
        if self.active_roller is not None:
            active_insts.append(("roller", self.active_roller, INSTRUMENT_OPACITY))
        run_qc_checks(
            problem_id=self.problem_data["id"],
            stop_at=tag,
            out_dir=self.qc_dir,
            scale=scale,
            pt_to_mm=pt_to_mm,
            labels_tracked=self.labels_tracked,
            strokes_tracked=self.strokes_tracked,
            angle_specs=angle_specs,
            active_instruments=active_insts,
            ui_mobs=ui_named,
            leaders=leaders,
            locus_specs=locus_specs,
            result_box_corner="DR",
        )

    def construct(self) -> None:
        data = self.problem_data
        p = self.solved["params"]
        coords = self.solved["coords_mm"]
        waits = data.get("voiceover_waits", {})
        notation = data.get("notation", {})
        fade_step = data.get("construction_fade_step", "B7")

        fv_ends = notation.get("fv_ends", ["a'", "b'"])
        tv_ends = notation.get("tv_ends", ["a", "b"])
        aux_fv = notation.get("aux_fv", ["b1'", "b2'"])
        aux_tv = notation.get("aux_tv", ["b1", "b2"])
        loci_names = notation.get("loci", ["Locus of b'", "Locus of b"])
        ang_sym = notation.get("angles", {"theta": "θ", "phi": "φ", "alpha": "α", "beta": "β"})

        a_fv, b_fv = fv_ends[0], fv_ends[1]
        a_tv, b_tv = tv_ends[0], tv_ends[1]
        b1_fv, b2_fv = aux_fv[0], aux_fv[1]
        b1_tv, b2_tv = aux_tv[0], aux_tv[1]
        locus_fv_lbl, locus_tv_lbl = loci_names[0], loci_names[1]

        tl, th, ph = p["TL_mm"], p["theta_deg"], p["phi_deg"]
        fv_len, tv_len, x_span = p["FV_length"], p["TV_length"], p["x_span"]
        al, be = p["alpha_deg"], p["beta_deg"]
        z_a, y_a, z_b, y_b = p["z_A"], p["y_A"], p["z_B"], p["y_B"]

        colors = self.tokens["colors"]
        strokes = self.tokens["strokes"]
        sizes = self.tokens["font"]["sizes"]
        pt_colors = colors["points"]
        locus_tok = self.tokens["locus"]
        ang_tok = self.tokens["angles"]
        inst_tok = self.tokens["instruments"]
        z_order = self.tokens["layout"]["z_order"]

        w_hb = float(strokes["hb"])
        w_2h = float(strokes["two_h"])
        w_xy = float(strokes["xy"])
        w_locus = float(locus_tok["stroke_width"])
        r1_mm = float(ang_tok["r1_mm"])
        r2_mm = float(ang_tok["r2_mm"])

        # Original Given card (no Required: rendered)
        given_lines_only = (
            f"TL = {_fmt_num(tl)} mm\n"
            f"{ang_sym.get('theta', 'θ')} = {_fmt_num(th)}°\n"
            f"{ang_sym.get('phi', 'φ')} = {_fmt_num(ph)}°\n"
            f"A: {_fmt_num(z_a)} mm above HP,\n"
            f"   {_fmt_num(y_a)} mm in front of VP"
        )
        title_prefix = data["id"].upper().replace("_", " ")
        given_summary = f"GIVEN ({title_prefix})\n{given_lines_only}"

        self.play_intro(
            title_text=f"{title_prefix} — PROJECTION OF STRAIGHT LINE",
            problem_text=data["problem_text"],
            given_summary=given_summary,
        )
        self.add(self.build_paper_folder_masks())

        # Locus extents from style_tokens.json['locus']
        loc_left_mm = float(locus_tok["left_extent_mm"])
        loc_right_mm = max(float(locus_tok["right_extent_min_mm"]), tv_len + float(locus_tok["right_extra_mm"]))
        loc_gap_mm = float(locus_tok["label_gap_mm"])

        locked_locus_specs = [
            LabelSpec(
                text=locus_fv_lbl,
                anchor=(loc_right_mm + loc_gap_mm, z_b),
                kind="locus",
                visible_from_step="B4",
                locked=True,
                color=locus_tok["label_color"],
                font_size=int(locus_tok["label_font_size"]),
            ),
            LabelSpec(
                text=locus_tv_lbl,
                anchor=(loc_right_mm + loc_gap_mm, -y_b),
                kind="locus",
                visible_from_step="B4",
                locked=True,
                color=locus_tok["label_color"],
                font_size=int(locus_tok["label_font_size"]),
            ),
        ]

        x_min_mm = -22.0
        x_max_mm = loc_right_mm + 12.0
        extent_mm = {
            "xmin": x_min_mm,
            "xmax": x_max_mm,
            "ymin": -y_b - 12.0,
            "ymax": z_b + 12.0,
        }
        scale, x0, xy_y, mm_pt, pt_to_mm = compute_autofit_transform(
            extent_mm,
            locked_locus_specs=locked_locus_specs,
            margin_frac=0.10,
        )

        if data.get("sheet_frame", False):
            sheet = make_sheet_frame(scale, title_text=title_prefix)
            self.play(FadeIn(sheet), run_time=0.4)

        p_a_fv = (coords["a'"][0], coords["a'"][1])
        p_a_tv = (coords["a"][0], coords["a"][1])
        p_b1_fv = (coords["b1'"][0], coords["b1'"][1])
        p_b1_tv = (coords["b1"][0], coords["b1"][1])
        p_b2_fv = (coords["b2'"][0], coords["b2'"][1])
        p_b2_tv = (coords["b2"][0], coords["b2"][1])
        p_b_fv = (coords["b'"][0], coords["b'"][1])
        p_b_tv = (coords["b"][0], coords["b"][1])

        xy_left_mm = (x_min_mm, 0.0)
        xy_right_mm = (x_max_mm, 0.0)

        # Prebuild angle arcs (staggered r1=20 mm for α/β, r2=34 mm for θ/φ)
        arc_th = Arc(radius=r2_mm * scale, start_angle=0.0, angle=math.radians(th), arc_center=mm_pt(*p_a_fv), stroke_width=w_2h, color=colors["angle"])
        arc_ph = Arc(radius=r2_mm * scale, start_angle=0.0, angle=-math.radians(ph), arc_center=mm_pt(*p_a_tv), stroke_width=w_2h, color=colors["angle"])
        arc_al = Arc(radius=r1_mm * scale, start_angle=0.0, angle=math.radians(al), arc_center=mm_pt(*p_a_fv), stroke_width=w_2h, color=colors["accent"])
        arc_be = Arc(radius=r1_mm * scale, start_angle=0.0, angle=-math.radians(be), arc_center=mm_pt(*p_a_tv), stroke_width=w_2h, color=colors["accent"])

        arc_fv = Arc(radius=fv_len * scale, start_angle=0.0, angle=math.radians(al), arc_center=mm_pt(*p_a_fv), stroke_width=w_2h, color=colors["two_h"])
        arc_tv = Arc(radius=tv_len * scale, start_angle=0.0, angle=-math.radians(be), arc_center=mm_pt(*p_a_tv), stroke_width=w_2h, color=colors["two_h"])

        all_segs: list[tuple[float, float, float, float]] = [
            (*mm_pt(*xy_left_mm)[:2], *mm_pt(*xy_right_mm)[:2]),
            (*mm_pt(0.0, -y_a - 6.0)[:2], *mm_pt(0.0, z_a + 6.0)[:2]),
            (*mm_pt(*p_a_fv)[:2], *mm_pt(p_a_fv[0] + tv_len + 8.0, p_a_fv[1])[:2]),
            (*mm_pt(*p_a_tv)[:2], *mm_pt(p_a_tv[0] + tv_len + 8.0, p_a_tv[1])[:2]),
            (*mm_pt(*p_a_fv)[:2], *mm_pt(*p_b1_fv)[:2]),
            (*mm_pt(*p_a_tv)[:2], *mm_pt(*p_b2_tv)[:2]),
            (*mm_pt(loc_left_mm, z_b)[:2], *mm_pt(loc_right_mm, z_b)[:2]),
            (*mm_pt(loc_left_mm, -y_b)[:2], *mm_pt(loc_right_mm, -y_b)[:2]),
            (*mm_pt(*p_a_fv)[:2], *mm_pt(*p_b_fv)[:2]),
            (*mm_pt(*p_a_tv)[:2], *mm_pt(*p_b_tv)[:2]),
            (*mm_pt(*p_b_tv)[:2], *mm_pt(*p_b_fv)[:2]),
            (*mm_pt(*p_b1_fv)[:2], *mm_pt(*p_b1_tv)[:2]),
            (*mm_pt(*p_b2_tv)[:2], *mm_pt(*p_b2_fv)[:2]),
            (*mm_pt(-10.0, 0.0)[:2], *mm_pt(-10.0, z_a)[:2]),
            (*mm_pt(-2.0, z_a)[:2], *mm_pt(-12.5, z_a)[:2]),
            (*mm_pt(-10.0, -y_a)[:2], *mm_pt(-10.0, 0.0)[:2]),
            (*mm_pt(-2.0, -y_a)[:2], *mm_pt(-12.5, -y_a)[:2]),
        ]
        for a_mob in (arc_th, arc_ph, arc_al, arc_be, arc_fv, arc_tv):
            all_segs.extend(extract_segments_from_mobject(a_mob))

        angle_specs = {
            f"{ang_sym.get('theta', 'θ')}={_fmt_num(th)}°": {"vertex_mm": p_a_fv, "r_mm": r2_mm, "start_deg": 0.0, "sweep_deg": th},
            f"{ang_sym.get('phi', 'φ')}={_fmt_num(ph)}°": {"vertex_mm": p_a_tv, "r_mm": r2_mm, "start_deg": 0.0, "sweep_deg": -ph},
            f"{ang_sym.get('alpha', 'α')}={_fmt_num(al)}°": {"vertex_mm": p_a_fv, "r_mm": r1_mm, "start_deg": 0.0, "sweep_deg": al},
            f"{ang_sym.get('beta', 'β')}={_fmt_num(be)}°": {"vertex_mm": p_a_tv, "r_mm": r1_mm, "start_deg": 0.0, "sweep_deg": -be},
        }

        z_dots = int(z_order["dots"])
        dots_map = {
            a_fv: make_dot_marker(mm_pt(*p_a_fv), pt_colors["a_ref"]).set_z_index(z_dots),
            a_tv: make_dot_marker(mm_pt(*p_a_tv), pt_colors["a_final"]).set_z_index(z_dots),
            b1_fv: make_dot_marker(mm_pt(*p_b1_fv), pt_colors["tl_endpoints"]).set_z_index(z_dots),
            b2_tv: make_dot_marker(mm_pt(*p_b2_tv), pt_colors["tl_endpoints"]).set_z_index(z_dots),
            b1_tv: make_dot_marker(mm_pt(*p_b1_tv), pt_colors["aux_feet"]).set_z_index(z_dots),
            b2_fv: make_dot_marker(mm_pt(*p_b2_fv), pt_colors["aux_feet"]).set_z_index(z_dots),
            b_fv: make_dot_marker(mm_pt(*p_b_fv), pt_colors["b_solved"]).set_z_index(z_dots),
            b_tv: make_dot_marker(mm_pt(*p_b_tv), pt_colors["b_solved"]).set_z_index(z_dots),
        }

        label_specs = locked_locus_specs + [
            LabelSpec(a_fv, p_a_fv, "point", "B2", color=pt_colors["a_ref"], font_size=int(sizes["point_label"]),
                      incident_dirs_mm=((0.0, -1.0), (1.0, 0.0), (math.cos(math.radians(th)), math.sin(math.radians(th))))),
            LabelSpec(a_tv, p_a_tv, "point", "B2", color=pt_colors["a_final"], font_size=int(sizes["point_label"]),
                      incident_dirs_mm=((0.0, 1.0), (1.0, 0.0), (math.cos(math.radians(ph)), -math.sin(math.radians(ph))))),
            LabelSpec(b1_fv, p_b1_fv, "point", "B3-theta", fade_at_step=fade_step, color=pt_colors["tl_endpoints"], font_size=int(sizes["given_card"]),
                      incident_dirs_mm=((-1.0, 0.0), (0.0, -1.0))),
            LabelSpec(b2_tv, p_b2_tv, "point", "B3-phi", fade_at_step=fade_step, color=pt_colors["tl_endpoints"], font_size=int(sizes["given_card"]),
                      incident_dirs_mm=((-1.0, 0.0), (0.0, 1.0))),
            LabelSpec(b1_tv, p_b1_tv, "point", "B5", fade_at_step=fade_step, color=pt_colors["aux_feet"], font_size=int(sizes["given_card"]),
                      incident_dirs_mm=((-1.0, 0.0), (0.0, 1.0))),
            LabelSpec(b2_fv, p_b2_fv, "point", "B5", fade_at_step=fade_step, color=pt_colors["aux_feet"], font_size=int(sizes["given_card"]),
                      incident_dirs_mm=((-1.0, 0.0), (0.0, 1.0))),
            LabelSpec(b_fv, p_b_fv, "point", "B5", color=pt_colors["b_solved"], font_size=int(sizes["point_label"]),
                      incident_dirs_mm=((0.0, -1.0), (-1.0, -1.0))),
            LabelSpec(b_tv, p_b_tv, "point", "B5", color=pt_colors["b_solved"], font_size=int(sizes["point_label"]),
                      incident_dirs_mm=((0.0, 1.0), (-1.0, 1.0))),
            LabelSpec(f"{ang_sym.get('theta', 'θ')}={_fmt_num(th)}°", p_a_fv, "angle", "B3-theta", fade_at_step=fade_step,
                      color=colors["angle"], font_size=int(sizes["angle_label"]), arc_r_mm=r2_mm, start_deg=0.0, sweep_deg=th, own_arc=arc_th),
            LabelSpec(f"{ang_sym.get('phi', 'φ')}={_fmt_num(ph)}°", p_a_tv, "angle", "B3-phi", fade_at_step=fade_step,
                      color=colors["angle"], font_size=int(sizes["angle_label"]), arc_r_mm=r2_mm, start_deg=0.0, sweep_deg=-ph, own_arc=arc_ph),
            LabelSpec(f"{ang_sym.get('alpha', 'α')}={_fmt_num(al)}°", p_a_fv, "angle", "B6",
                      color=colors["accent"], font_size=int(sizes["angle_label"]), arc_r_mm=r1_mm, start_deg=0.0, sweep_deg=al, own_arc=arc_al),
            LabelSpec(f"{ang_sym.get('beta', 'β')}={_fmt_num(be)}°", p_a_tv, "angle", "B6",
                      color=colors["accent"], font_size=int(sizes["angle_label"]), arc_r_mm=r1_mm, start_deg=0.0, sweep_deg=-be, own_arc=arc_be),
            LabelSpec("TL", p_a_fv, "line", "B3-theta", color=colors["view_tl"], font_size=int(sizes["view_label"]), p2_mm=p_b1_fv),
            LabelSpec("FV", p_a_fv, "line", "B6", color=colors["hb"], font_size=int(sizes["view_label"]), p2_mm=p_b_fv),
            LabelSpec("TV", p_a_tv, "line", "B6", color=colors["hb"], font_size=int(sizes["view_label"]), p2_mm=p_b_tv),
        ]

        placed_labels, leaders, label_stats = place_labels(
            label_specs,
            mm_pt=mm_pt,
            scale=scale,
            all_segments=all_segs,
            dots_mobs=list(dots_map.values()),
            ui_mobs=self.ui_mobs,
            angle_specs=angle_specs,
        )

        inst_fallback_count = 0
        inst_total_count = 0
        visible_dots: list[object] = []

        roller_base = build_roller_scale(scale_units_per_mm=scale, length_mm=140.0)
        edge_gap = float(inst_tok.get("edge_gap", 0.055))
        z_inst = int(z_order["instruments"])

        def _place_working_roller(p1_mm, p2_mm, measured_mm):
            nonlocal inst_fallback_count, inst_total_count
            p1, p2 = mm_pt(*p1_mm), mm_pt(*p2_mm)
            best, used_fb = find_best_roller_placement(
                roller_base,
                p1,
                p2,
                labels_mobs=[m for _, m in self.labels_tracked],
                dots_mobs=visible_dots,
                ui_mobs=self.ui_mobs,
                scale=scale,
                edge_gap=edge_gap,
            )
            best.set_opacity(INSTRUMENT_OPACITY)
            best.set_z_index(z_inst)
            inst_fallback_count += int(used_fb)
            inst_total_count += 1
            self.move_roller(best)

        total_steps = 8
        locus_qc_specs: list[dict[str, object]] = []
        active_leaders: dict[str, object] = {}

        # ---------------- Step 1 (B1): XY reference line ----------------
        self.show_step(1, total_steps, "Draw reference line XY horizontally across the drawing sheet.")
        xy_start, xy_end = mm_pt(*xy_left_mm), mm_pt(*xy_right_mm)
        _place_working_roller(xy_left_mm, xy_right_mm, x_max_mm - x_min_mm)
        xy_line = Line(xy_start, xy_end, stroke_width=w_xy, color=colors["xy"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(xy_line, colors["xy"], w_xy)
        self.reg_stroke("XY", xy_line)

        x_lbl = make_text("X", font_size=int(sizes["xy_label"]), color=colors["xy"]).next_to(xy_start, LEFT, buff=0.10)
        y_lbl = make_text("Y", font_size=int(sizes["xy_label"]), color=colors["xy"]).next_to(xy_end, RIGHT, buff=0.10)
        self.play(FadeIn(x_lbl, y_lbl), run_time=0.35)
        self.reg_label("X", x_lbl)
        self.reg_label("Y", y_lbl)
        self.fade_out_roller()
        self.wait(float(waits.get("B1", 1.5)))
        self._run_qc("B1", scale, pt_to_mm, angle_specs, active_leaders, locus_qc_specs)
        if self.stop_at == "B1":
            return

        # ---------------- Step 2 (B2): Plot a' and a ----------------
        self.show_step(2, total_steps, f"Draw vertical projector at A; plot {a_fv} ({_fmt_num(z_a)} mm above XY) and {a_tv} ({_fmt_num(y_a)} mm below XY).")
        _place_working_roller((0.0, -y_a - 6.0), (0.0, z_a + 6.0), z_a + y_a + 12.0)
        proj_a = Line(mm_pt(0.0, -y_a - 6.0), mm_pt(0.0, z_a + 6.0), stroke_width=w_2h, color=colors["two_h"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(proj_a, colors["two_h"], w_2h)
        self.reg_stroke("proj_a", proj_a)

        dot_a_fv, dot_a_tv = dots_map[a_fv], dots_map[a_tv]
        visible_dots.extend([dot_a_fv, dot_a_tv])
        lbl_a_fv, lbl_a_tv = placed_labels[a_fv], placed_labels[a_tv]
        self.fade_out_roller()
        self.play(FadeIn(dot_a_fv, dot_a_tv, lbl_a_fv, lbl_a_tv), run_time=0.45)
        self.reg_label(a_fv, lbl_a_fv)
        self.reg_label(a_tv, lbl_a_tv)

        dim_za, lbl_za = make_aligned_dim((0.0, 0.0), p_a_fv, -10.0, _fmt_num(z_a), mm_pt, scale)
        dim_ya, lbl_ya = make_aligned_dim(p_a_tv, (0.0, 0.0), -10.0, _fmt_num(y_a), mm_pt, scale)
        self.play(Create(dim_za), Create(dim_ya), FadeIn(lbl_za, lbl_ya), run_time=0.5)
        self.reg_stroke("dim_za", dim_za, leader_for="dim_za_lbl")
        self.reg_stroke("dim_ya", dim_ya, leader_for="dim_ya_lbl")
        self.reg_label("dim_za_lbl", lbl_za)
        self.reg_label("dim_ya_lbl", lbl_ya)
        self.wait(float(waits.get("B2", 1.5)))
        self._run_qc("B2", scale, pt_to_mm, angle_specs, active_leaders, locus_qc_specs)
        if self.stop_at == "B2":
            return

        # ---------------- Step 3 (B3-theta): Protractor at a', mark b1' ----------------
        th_key = f"{ang_sym.get('theta', 'θ')}={_fmt_num(th)}°"
        self.show_step(3, total_steps, f"Set {ang_sym.get('theta', 'θ')} = {_fmt_num(th)}° at {a_fv} with protractor; mark TL = {_fmt_num(tl)} mm to {b1_fv}.")
        fv_base = Line(mm_pt(*p_a_fv), mm_pt(p_a_fv[0] + tv_len + 8.0, p_a_fv[1]), stroke_width=w_2h, color=colors["two_h"]).set_z_index(int(z_order["lines_arcs"]))
        self.play(Create(fv_base), run_time=0.4)
        self.reg_stroke("fv_base", fv_base)

        prot_fv = build_protractor(radius=1.55)
        prot_fv.move_to(mm_pt(*p_a_fv) + UP * 0.55)
        prot_fv.set_opacity(INSTRUMENT_OPACITY).set_z_index(z_inst)
        self.play(FadeIn(prot_fv), run_time=0.45)
        self.wait(0.8)
        self.play(Create(arc_th.set_z_index(int(z_order["lines_arcs"]))), run_time=0.4)
        self.reg_stroke("arc_th", arc_th)
        self.play(FadeOut(prot_fv), run_time=0.35)

        _place_working_roller(p_a_fv, p_b1_fv, tl)
        tl_fv_line = Line(mm_pt(*p_a_fv), mm_pt(*p_b1_fv), stroke_width=w_2h, color=colors["view_tl"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(tl_fv_line, colors["view_tl"], w_2h)
        self.reg_stroke("tl_fv", tl_fv_line)
        self.fade_out_roller()

        dot_b1_fv = dots_map[b1_fv]
        visible_dots.append(dot_b1_fv)
        lbl_b1_fv, lbl_th, lbl_tl = placed_labels[b1_fv], placed_labels[th_key], placed_labels["TL"]
        anims_s3 = [FadeIn(dot_b1_fv, lbl_b1_fv, lbl_th, lbl_tl)]
        if th_key in leaders:
            anims_s3.append(Create(leaders[th_key]))
            self.reg_stroke("ldr_th", leaders[th_key], leader_for=th_key)
            active_leaders[th_key] = leaders[th_key]
        self.play(*anims_s3, run_time=0.45)
        self.reg_label(b1_fv, lbl_b1_fv)
        self.reg_label(th_key, lbl_th)
        self.reg_label("TL", lbl_tl)
        self._run_qc("B3-theta", scale, pt_to_mm, angle_specs, active_leaders, locus_qc_specs)
        if self.stop_at == "B3-theta":
            return

        # ---------------- Step 4 (B3-phi): Protractor at a, mark b2 ----------------
        ph_key = f"{ang_sym.get('phi', 'φ')}={_fmt_num(ph)}°"
        self.show_step(4, total_steps, f"Set {ang_sym.get('phi', 'φ')} = {_fmt_num(ph)}° at {a_tv} with protractor; mark TL = {_fmt_num(tl)} mm to {b2_tv}.")
        tv_base = Line(mm_pt(*p_a_tv), mm_pt(p_a_tv[0] + tv_len + 8.0, p_a_tv[1]), stroke_width=w_2h, color=colors["two_h"]).set_z_index(int(z_order["lines_arcs"]))
        self.play(Create(tv_base), run_time=0.4)
        self.reg_stroke("tv_base", tv_base)

        prot_tv = build_protractor(radius=1.55, downward=True)
        prot_tv.move_to(mm_pt(*p_a_tv) + DOWN * 0.55)
        prot_tv.set_opacity(INSTRUMENT_OPACITY).set_z_index(z_inst)
        self.play(FadeIn(prot_tv), run_time=0.45)
        self.wait(0.8)
        self.play(Create(arc_ph.set_z_index(int(z_order["lines_arcs"]))), run_time=0.4)
        self.reg_stroke("arc_ph", arc_ph)
        self.play(FadeOut(prot_tv), run_time=0.35)

        _place_working_roller(p_a_tv, p_b2_tv, tl)
        tl_tv_line = Line(mm_pt(*p_a_tv), mm_pt(*p_b2_tv), stroke_width=w_2h, color=colors["view_tl"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(tl_tv_line, colors["view_tl"], w_2h)
        self.reg_stroke("tl_tv", tl_tv_line)
        self.fade_out_roller()

        dot_b2_tv = dots_map[b2_tv]
        visible_dots.append(dot_b2_tv)
        lbl_b2_tv, lbl_ph = placed_labels[b2_tv], placed_labels[ph_key]
        anims_s4 = [FadeIn(dot_b2_tv, lbl_b2_tv, lbl_ph)]
        if ph_key in leaders:
            anims_s4.append(Create(leaders[ph_key]))
            self.reg_stroke("ldr_ph", leaders[ph_key], leader_for=ph_key)
            active_leaders[ph_key] = leaders[ph_key]
        self.play(*anims_s4, run_time=0.45)
        self.reg_label(b2_tv, lbl_b2_tv)
        self.reg_label(ph_key, lbl_ph)
        self._run_qc("B3-phi", scale, pt_to_mm, angle_specs, active_leaders, locus_qc_specs)
        if self.stop_at == "B3-phi":
            return

        # ---------------- Step 5 (B4): Loci of b' and b ----------------
        self.show_step(5, total_steps, f"Draw horizontal dash-dot {locus_fv_lbl} through {b1_fv} and {locus_tv_lbl} through {b2_tv}.")
        loc_fv_start, loc_fv_end = mm_pt(loc_left_mm, z_b), mm_pt(loc_right_mm, z_b)
        loc_tv_start, loc_tv_end = mm_pt(loc_left_mm, -y_b), mm_pt(loc_right_mm, -y_b)

        _place_working_roller((loc_left_mm, z_b), (loc_right_mm, z_b), loc_right_mm - loc_left_mm)
        locus_fv = make_dash_dot_line(loc_fv_start, loc_fv_end, stroke_width=w_locus, color=locus_tok["color"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(locus_fv, locus_tok["color"], w_locus, run_time=float(locus_tok["draw_run_time"]))
        self.reg_stroke("locus_fv", locus_fv)

        _place_working_roller((loc_left_mm, -y_b), (loc_right_mm, -y_b), loc_right_mm - loc_left_mm)
        locus_tv = make_dash_dot_line(loc_tv_start, loc_tv_end, stroke_width=w_locus, color=locus_tok["color"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(locus_tv, locus_tok["color"], w_locus, run_time=float(locus_tok["draw_run_time"]))
        self.reg_stroke("locus_tv", locus_tv)
        self.fade_out_roller()

        lbl_loc_fv, lbl_loc_tv = placed_labels[locus_fv_lbl], placed_labels[locus_tv_lbl]
        self.play(FadeIn(lbl_loc_fv, lbl_loc_tv), run_time=0.4)
        self.reg_label(locus_fv_lbl, lbl_loc_fv)
        self.reg_label(locus_tv_lbl, lbl_loc_tv)
        locus_qc_specs = [
            {"name": locus_fv_lbl, "left_mm": loc_left_mm, "label_gap_mm": loc_gap_mm},
            {"name": locus_tv_lbl, "left_mm": loc_left_mm, "label_gap_mm": loc_gap_mm},
        ]
        self.wait(float(waits.get("B4", 1.2)))
        self._run_qc("B4", scale, pt_to_mm, angle_specs, active_leaders, locus_qc_specs)
        if self.stop_at == "B4":
            return

        # ---------------- Step 6 (B5): Project b1'->b1, b2->b2', compass arcs -> b', b ----------------
        self.show_step(6, total_steps, f"Project {b1_fv}->{b1_tv} & {b2_tv}->{b2_fv}; swing compass arcs to locate {b_fv} and {b_tv}.")
        _place_working_roller(p_b1_fv, p_b1_tv, z_b + y_a)
        proj_b1 = Line(mm_pt(*p_b1_fv), mm_pt(*p_b1_tv), stroke_width=w_2h, color=colors["two_h"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(proj_b1, colors["two_h"], w_2h)
        self.reg_stroke("proj_b1", proj_b1)

        _place_working_roller(p_b2_tv, p_b2_fv, y_b + z_a)
        proj_b2 = Line(mm_pt(*p_b2_tv), mm_pt(*p_b2_fv), stroke_width=w_2h, color=colors["two_h"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(proj_b2, colors["two_h"], w_2h)
        self.reg_stroke("proj_b2", proj_b2)
        self.fade_out_roller()

        dot_b1_tv, dot_b2_fv = dots_map[b1_tv], dots_map[b2_fv]
        visible_dots.extend([dot_b1_tv, dot_b2_fv])
        lbl_b1_tv, lbl_b2_fv = placed_labels[b1_tv], placed_labels[b2_fv]
        self.play(FadeIn(dot_b1_tv, dot_b2_fv, lbl_b1_tv, lbl_b2_fv), run_time=0.4)
        self.reg_label(b1_tv, lbl_b1_tv)
        self.reg_label(b2_fv, lbl_b2_fv)

        comp_fv = build_compass_at(mm_pt(*p_a_fv), mm_pt(*p_b2_fv))
        comp_fv.set_opacity(INSTRUMENT_OPACITY).set_z_index(z_inst)
        self.play(FadeIn(comp_fv), run_time=0.35)
        self.play(Create(arc_fv.set_z_index(int(z_order["lines_arcs"]))), run_time=0.55)
        self.reg_stroke("arc_fv", arc_fv)
        self.play(FadeOut(comp_fv), run_time=0.3)

        comp_tv = build_compass_at(mm_pt(*p_a_tv), mm_pt(*p_b1_tv))
        comp_tv.set_opacity(INSTRUMENT_OPACITY).set_z_index(z_inst)
        self.play(FadeIn(comp_tv), run_time=0.35)
        self.play(Create(arc_tv.set_z_index(int(z_order["lines_arcs"]))), run_time=0.55)
        self.reg_stroke("arc_tv", arc_tv)
        self.play(FadeOut(comp_tv), run_time=0.3)

        dot_b_fv, dot_b_tv = dots_map[b_fv], dots_map[b_tv]
        visible_dots.extend([dot_b_fv, dot_b_tv])
        lbl_b_fv, lbl_b_tv = placed_labels[b_fv], placed_labels[b_tv]
        self.play(FadeIn(dot_b_fv, dot_b_tv, lbl_b_fv, lbl_b_tv), run_time=0.4)
        self.reg_label(b_fv, lbl_b_fv)
        self.reg_label(b_tv, lbl_b_tv)
        self.wait(float(waits.get("B5", 1.5)))
        self._run_qc("B5", scale, pt_to_mm, angle_specs, active_leaders, locus_qc_specs)
        if self.stop_at == "B5":
            return

        # ---------------- Step 7 (B6): End projector b'-b, HB final FV & TV, alpha & beta ----------------
        al_key = f"{ang_sym.get('alpha', 'α')}={_fmt_num(al)}°"
        be_key = f"{ang_sym.get('beta', 'β')}={_fmt_num(be)}°"
        self.show_step(7, total_steps, f"Verify vertical projector {b_fv}-{b_tv}; draw dark HB {a_fv}{b_fv} (FV) & {a_tv}{b_tv} (TV); mark {ang_sym.get('alpha', 'α')} & {ang_sym.get('beta', 'β')}.")

        _place_working_roller(p_b_tv, p_b_fv, z_b + y_b)
        proj_b = Line(mm_pt(*p_b_tv), mm_pt(*p_b_fv), stroke_width=w_2h, color=colors["two_h"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(proj_b, colors["two_h"], w_2h)
        self.reg_stroke("proj_b", proj_b)

        _place_working_roller(p_a_fv, p_b_fv, fv_len)
        fv_line = Line(mm_pt(*p_a_fv), mm_pt(*p_b_fv), stroke_width=w_hb, color=colors["hb"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(fv_line, colors["hb"], w_hb)
        self.reg_stroke("FV", fv_line)

        _place_working_roller(p_a_tv, p_b_tv, tv_len)
        tv_line = Line(mm_pt(*p_a_tv), mm_pt(*p_b_tv), stroke_width=w_hb, color=colors["hb"]).set_z_index(int(z_order["lines_arcs"]))
        self.draw_active_stroke(tv_line, colors["hb"], w_hb)
        self.reg_stroke("TV", tv_line)
        self.fade_out_roller()

        self.play(
            Create(arc_al.set_z_index(int(z_order["lines_arcs"]))),
            Create(arc_be.set_z_index(int(z_order["lines_arcs"]))),
            run_time=0.45,
        )
        self.reg_stroke("arc_al", arc_al)
        self.reg_stroke("arc_be", arc_be)

        lbl_al, lbl_be = placed_labels[al_key], placed_labels[be_key]
        lbl_fv, lbl_tv = placed_labels["FV"], placed_labels["TV"]
        anims_s7 = [FadeIn(lbl_al, lbl_be, lbl_fv, lbl_tv)]
        for k_ang, s_key in ((al_key, "ldr_al"), (be_key, "ldr_be")):
            if k_ang in leaders:
                anims_s7.append(Create(leaders[k_ang]))
                self.reg_stroke(s_key, leaders[k_ang], leader_for=k_ang)
                active_leaders[k_ang] = leaders[k_ang]
        self.play(*anims_s7, run_time=0.5)
        self.reg_label(al_key, lbl_al)
        self.reg_label(be_key, lbl_be)
        self.reg_label("FV", lbl_fv)
        self.reg_label("TV", lbl_tv)
        self.wait(float(waits.get("B6", 1.2)))
        self._run_qc("B6", scale, pt_to_mm, angle_specs, active_leaders, locus_qc_specs)
        if self.stop_at == "B6":
            return

        # ---------------- Step 8 (B7): Declutter construction + Result card + 3-slide ending ----------------
        self.show_step(8, total_steps, "Record final Front View, Top View, apparent angles, and B position.")

        if fade_step == "B7":
            fade_strokes = [proj_a, fv_base, tv_base, tl_fv_line, tl_tv_line, arc_th, arc_ph, proj_b1, proj_b2, arc_fv, arc_tv, proj_b]
            fade_dots = [dot_b1_fv, dot_b2_tv, dot_b1_tv, dot_b2_fv]
            hide_lbl_keys = [th_key, ph_key, b1_fv, b2_tv, b1_tv, b2_fv]
            hide_mobs = [placed_labels[k] for k in hide_lbl_keys]
            for k in hide_lbl_keys:
                self.unreg_label(k)
                if k in active_leaders:
                    hide_mobs.append(active_leaders.pop(k))
            for sk in ("ldr_th", "ldr_ph"):
                self.unreg_stroke(sk)

            self.play(
                *[
                    (m.animate.set_stroke(opacity=0.25) if isinstance(m, Arc) else m.animate.set_opacity(0.25))
                    for m in fade_strokes + fade_dots
                ],
                *[FadeOut(m) for m in hide_mobs],
                run_time=0.55,
            )

        result_lines = [
            f"FV ({a_fv}{b_fv}) = {_fmt_num(fv_len)} mm",
            f"TV ({a_tv}{b_tv}) = {_fmt_num(tv_len)} mm",
            f"{ang_sym.get('alpha', 'α')} = {_fmt_num(al)}°   |   {ang_sym.get('beta', 'β')} = {_fmt_num(be)}°",
            self.solved["b_position_text"],
        ]
        self.show_result_card(result_lines)
        self.wait(float(waits.get("B7", 2.0)))

        print(
            f"[METRICS] angle_leaders_count={label_stats['angle_leaders_count']} "
            f"instrument_fallbacks={inst_fallback_count}/{inst_total_count}"
        )
        self._run_qc("B7", scale, pt_to_mm, angle_specs, active_leaders, locus_qc_specs)
        if self.stop_at == "B7":
            return

        self.play_end_slides(
            title_prefix=title_prefix,
            given_lines_only=given_lines_only,
            result_lines=result_lines,
            total_steps=total_steps,
        )
