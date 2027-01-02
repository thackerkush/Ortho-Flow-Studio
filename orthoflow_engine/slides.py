"""Intro, step, result, and 3-slide ending builders for OrthoFlow scenes."""

from __future__ import annotations

import textwrap
from typing import Callable

import numpy as np
from manim import DOWN, FadeIn, FadeOut, LEFT, Line, RIGHT, Rectangle, RoundedRectangle, Scene, UP, VGroup, Write

from .geometry import bbox_clearance_units, format_given_summary, format_result_lines, make_text
from .tokens import beat_hold, format_question_label, load_tokens, paginate_summary_records, summary_page_stop_name


def build_intro_cards(verified: dict) -> tuple[object, VGroup, VGroup, object]:
    """Build title, wrapped question card, and GIVEN summary card."""
    tok = load_tokens()
    col = tok["colors"]
    fs = tok["font"]["sizes"]
    q_p = tok["card_presets"]["question"]
    g_p = tok["card_presets"]["given"]
    z_cards = int(tok["layout"]["scene_z_order"]["cards"])

    title_lbl = make_text(
        f"{verified['exercise']} {format_question_label(verified['question'])} — {verified.get('title_suffix', 'Projection of Straight Line')}",
        font_size=int(fs["title"]),
        color=str(col["accent"]),
    ).shift(UP * 2.35).set_z_index(z_cards + 1)
    wrapped_q = "\n".join(textwrap.wrap(verified["problem_text"], width=int(q_p["wrap_width"])))
    q_txt = make_text(wrapped_q, font_size=int(q_p["font_size"]), color=str(col["text"]), line_spacing=float(q_p["line_spacing"])).set_z_index(z_cards + 1)
    q_box = RoundedRectangle(
        corner_radius=float(q_p["corner_radius"]),
        width=q_txt.width + float(q_p["pad_x"]),
        height=q_txt.height + float(q_p["pad_y"]),
        stroke_width=float(q_p["stroke_w"]),
        stroke_color=str(q_p["stroke"]),
        fill_color=str(q_p["fill"]),
        fill_opacity=1.0,
    ).set_z_index(z_cards)
    q_card = VGroup(q_box, q_txt).next_to(title_lbl, DOWN, buff=0.30).set_z_index(z_cards)
    q_txt.set_z_index(z_cards + 1)

    given_txt = make_text(format_given_summary(verified), font_size=int(g_p["font_size"]), color=str(col["text"]), line_spacing=float(g_p["line_spacing"]))
    given_box = RoundedRectangle(
        corner_radius=float(g_p["corner_radius"]),
        width=given_txt.width + float(g_p["pad_x"]),
        height=given_txt.height + float(g_p["pad_y"]),
        stroke_width=float(g_p["stroke_w"]),
        stroke_color=str(g_p["stroke"]),
        fill_color=str(g_p["fill"]),
        fill_opacity=1.0,
    )
    given_intro = VGroup(given_box, given_txt).next_to(q_card, DOWN, buff=0.35).set_z_index(z_cards)
    given_txt.set_z_index(z_cards + 1)
    return title_lbl, q_card, given_intro, given_txt


class StepCardManager:
    """Manages the top-right STEP card and full step transcript for Slide A."""

    def __init__(self, scene: Scene, total_steps: int, reg_label: Callable, unreg_label: Callable, mid_qc=None) -> None:
        tok = load_tokens()
        sp = tok["card_presets"]["step"]
        self.z_cards = int(tok["layout"]["scene_z_order"]["cards"])
        self.timings = tok["timings"]
        self.scene = scene
        self.mid_qc = mid_qc
        self.total_steps = total_steps
        self.reg_label = reg_label
        self.unreg_label = unreg_label
        self.box = RoundedRectangle(
            corner_radius=float(sp["corner_radius"]),
            width=float(sp["width"]),
            height=float(sp["height"]),
            stroke_width=float(sp["stroke_w"]),
            stroke_color=str(sp["stroke"]),
            fill_color=str(sp["fill"]),
            fill_opacity=1.0,
        ).to_corner(UP + RIGHT, buff=float(sp["buff"])).set_z_index(self.z_cards)
        self.content_mob: VGroup | None = None
        self.all_content_mobs: list[VGroup] = []
        self.records: list[tuple[int, str]] = []
        self._sp = sp

    def show_step(self, step_num: int, detail_text: str, step_id: str | None = None) -> float:
        """Display one step inside the fixed-size STEP box; old text is fully removed before new text appears."""
        self.records.append((step_num, detail_text))
        hdr_mob = make_text(
            f"STEP {step_num} of {self.total_steps}",
            font_size=int(self._sp["header_fs"]),
            color=str(self._sp["header_color"]),
        )
        wrapped_detail = "\n".join(textwrap.wrap(detail_text, width=32))
        body_mob = make_text(
            wrapped_detail,
            font_size=int(self._sp["body_fs"]),
            color=str(self._sp["body_color"]),
            line_spacing=float(self._sp["line_spacing"]),
        )
        max_w = self.box.width - 0.34
        if body_mob.width > max_w:
            body_mob.scale_to_fit_width(max_w)
        max_body_h = self.box.height - 0.72
        if body_mob.height > max_body_h:
            body_mob.scale_to_fit_height(max_body_h)

        hdr_mob.move_to(self.box.get_top() + DOWN * 0.25).align_to(self.box, LEFT).shift(RIGHT * 0.17)
        body_mob.next_to(hdr_mob, DOWN, buff=0.16).align_to(hdr_mob, LEFT)
        new_content = VGroup(hdr_mob, body_mob).set_z_index(self.z_cards + 1)
        self.all_content_mobs.append(new_content)

        self.unreg_label("STEPS")
        self.reg_label("STEPS", new_content)
        if self.mid_qc is not None and step_id is not None:
            self.mid_qc.begin_step(step_id)
        if self.content_mob is None:
            rt = float(self.timings.get("step_first_fade_in", 0.35))
            if self.mid_qc is not None and step_id is not None:
                self.mid_qc.record_mid_transition(step_id, float(getattr(self.scene, "time", 0.0)) + 0.5 * rt)
            self.scene.play(FadeIn(new_content), run_time=rt)
            if self.mid_qc is not None:
                self.mid_qc.check_step_texts(self.all_content_mobs, stage=f"step_{step_num}_first_shown")
            elapsed_rt = rt
        else:
            rt_out = float(self.timings.get("step_fade_out", 0.25))
            rt_in = float(self.timings.get("step_fade_in", 0.25))
            old_mob = self.content_mob
            self.scene.play(FadeOut(old_mob), run_time=rt_out)
            self.scene.remove(old_mob)
            if self.mid_qc is not None:
                if step_id is not None:
                    self.mid_qc.record_mid_transition(step_id, float(getattr(self.scene, "time", 0.0)))
                self.mid_qc.check_step_texts(self.all_content_mobs, stage=f"step_{step_num}_mid_transition")
            self.scene.play(FadeIn(new_content), run_time=rt_in)
            if self.mid_qc is not None:
                self.mid_qc.check_step_texts(self.all_content_mobs, stage=f"step_{step_num}_after_fade_in")
            elapsed_rt = rt_out + rt_in
        self.content_mob = new_content
        return elapsed_rt


def build_result_card(
    verified: dict,
    scale: float,
    avoid_mobs: list,
) -> tuple[VGroup, object, str]:
    """Build RESULT card in bottom-right (or bottom-left on overlap) with consistent left padding."""
    tok = load_tokens()
    rp = tok["card_presets"]["result"]
    z_cards = int(tok["layout"]["scene_z_order"]["cards"])
    pad_x = float(rp["pad_x"])
    result_text_str = "RESULT\n" + "\n".join(format_result_lines(verified))
    result_txt = make_text(result_text_str, font_size=int(rp["font_size"]), color=str(rp["text"]), line_spacing=float(rp["line_spacing"])).set_z_index(z_cards + 1)
    result_box = RoundedRectangle(
        corner_radius=float(rp["corner_radius"]),
        width=max(float(rp["min_width"]), result_txt.width + pad_x),
        height=result_txt.height + float(rp["pad_y"]),
        stroke_width=float(rp["stroke_w"]),
        stroke_color=str(rp["stroke"]),
        fill_color=str(rp["fill"]),
        fill_opacity=1.0,
    ).set_z_index(z_cards)
    result_txt.align_to(result_box, LEFT).shift(RIGHT * (pad_x * 0.5))
    result_group = VGroup(result_box, result_txt).to_corner(DOWN + RIGHT, buff=float(rp["buff"])).set_z_index(z_cards)
    result_txt.set_z_index(z_cards + 1)
    margin_units = float(tok["layout"]["label_clearance_min_mm"]) * scale
    if any(bbox_clearance_units(result_group, m) < margin_units for m in avoid_mobs):
        result_group.to_corner(DOWN + LEFT, buff=float(rp["buff"]))
        corner = "bottom-left"
    else:
        corner = "bottom-right"
    return result_group, result_txt, corner


def play_ending_slides(
    scene: Scene,
    verified: dict,
    step_mgr: StepCardManager,
    stop_at: str,
    record_beat: Callable[[str, float, float], None],
    on_stop_qc: Callable[[str], None] | None = None,
    on_before_slide_c: Callable[[], None] | None = None,
) -> None:
    """Play End Slide A, Slide B, and Slide C with optional STOP_AT capture."""
    tok = load_tokens()
    col = tok["colors"]
    fs = tok["font"]["sizes"]
    sc_p = tok["card_presets"]["summary_card"]
    sb_p = tok["card_presets"]["slide_b"]
    z_order = tok["layout"]["scene_z_order"]

    white_backdrop = Rectangle(
        width=float(tok["layout"]["backdrop_width"]),
        height=float(tok["layout"]["backdrop_height"]),
        stroke_width=0.0,
        fill_color=str(col["sheet_bg"]),
        fill_opacity=1.0,
    ).set_z_index(int(z_order["backdrop"]))

    records = step_mgr.records
    total_steps = step_mgr.total_steps
    pages = paginate_summary_records(records, exercise=verified.get("exercise"))
    n_pages = len(pages)
    card_w = float(sc_p["card_w"])
    col_x = tuple(float(x) for x in sc_p["col_x"])

    for page_i, page_records in enumerate(pages):
        stop_name = summary_page_stop_name(page_i)
        title_str = f"{verified['exercise']} {format_question_label(verified['question'])} — CONSTRUCTION STEPS SUMMARY"
        if n_pages > 1:
            title_str = f"{title_str} ({page_i + 1}/{n_pages})"
        slide_a_title = make_text(
            title_str,
            font_size=int(fs["slide_a_title"]),
            color=str(col["accent"]),
        ).move_to(np.array([0.0, 3.40, 0.0]))
        slide_a_rule = Line(np.array([-5.8, 3.12, 0.0]), np.array([5.8, 3.12, 0.0]), stroke_width=1.6, color=str(col["accent"]))

        n_page = len(page_records)
        rows = (n_page + 1) // 2
        split_idx = rows
        if n_pages > 1 and n_page <= 8:
            card_fs = 16
            wrap_w = 52
            card_h = 1.56
            row_pitch = 1.72
            hdr_drop = 0.24
            body_pad_h = 0.56
            body_buff = 0.12
        else:
            card_fs = int(sc_p["font_size"])
            wrap_w = 52
            row_pitch = min(1.5, 6.88 / max(1, rows))
            card_h = row_pitch - 0.16
            hdr_drop = 0.22 if rows <= 4 else 0.18
            body_pad_h = 0.52 if rows <= 4 else 0.44
            body_buff = 0.11 if rows <= 4 else 0.08
        top_y = 2.92 - card_h * 0.5
        step_cards = VGroup()

        for rec_i, (s_num, s_full_text) in enumerate(page_records):
            col_i = 0 if rec_i < split_idx else 1
            row_i = rec_i if rec_i < split_idx else (rec_i - split_idx)
            c_bg = RoundedRectangle(
                corner_radius=float(sc_p["corner_radius"]),
                width=card_w,
                height=card_h,
                stroke_width=float(sc_p["stroke_w"]),
                stroke_color=str(sc_p["stroke"]),
                fill_color=str(sc_p["fill"]),
                fill_opacity=1.0,
            ).move_to(np.array([col_x[col_i], top_y - row_i * row_pitch, 0.0]))
            c_hdr = make_text(f"STEP {s_num} of {total_steps}", font_size=card_fs, color=str(col["angle"])).move_to(
                c_bg.get_top() + DOWN * hdr_drop
            ).align_to(c_bg, LEFT).shift(RIGHT * 0.20)
            c_body = make_text("\n".join(textwrap.wrap(s_full_text, width=wrap_w)), font_size=card_fs, color=str(col["text"]), line_spacing=float(sc_p["line_spacing"]))
            max_body_w = card_w - 0.42
            max_body_h = card_h - body_pad_h
            if n_pages > 1:
                if c_body.width > max_body_w or c_body.height > max_body_h:
                    raise ValueError(
                        f"Paged summary card STEP {s_num} overflowed without scaling: "
                        f"size=({c_body.width:.3f}x{c_body.height:.3f}) > max=({max_body_w:.3f}x{max_body_h:.3f})"
                    )
            else:
                if c_body.width > max_body_w:
                    c_body.scale_to_fit_width(max_body_w)
                if c_body.height > max_body_h:
                    c_body.scale_to_fit_height(max_body_h)
            c_body.next_to(c_hdr, DOWN, buff=body_buff).align_to(c_hdr, LEFT)
            step_cards.add(VGroup(c_bg, c_hdr, c_body))

        slide_a_group = VGroup(slide_a_title, slide_a_rule, step_cards).set_z_index(int(z_order["slides"]))
        total_step_text = " ".join(s_full_text for _, s_full_text in page_records)
        hold_a = beat_hold("SLIDE_A", text=total_step_text)
        if page_i == 0:
            fade_rt = 0.8
            scene.play(FadeIn(white_backdrop), FadeIn(slide_a_group), run_time=fade_rt)
        else:
            fade_rt = 0.6
            scene.play(FadeIn(slide_a_group), run_time=fade_rt)
        scene.wait(hold_a)
        record_beat(stop_name, fade_rt, hold_a)
        if stop_at == stop_name:
            if on_stop_qc:
                on_stop_qc(stop_name)
            return
        scene.play(FadeOut(slide_a_group), run_time=0.6)

    slide_b_title = make_text(f"{verified['exercise']} {format_question_label(verified['question'])} — GIVEN & RESULT", font_size=int(fs["slide_b_title"]), color=str(col["hb"])).move_to(np.array([0.0, 3.05, 0.0]))
    panel_w, panel_h = float(sb_p["width"]), float(sb_p["height"])
    panel_center = np.array([0.0, float(sb_p["center_y"]), 0.0])
    split_rect = RoundedRectangle(
        corner_radius=float(sb_p["corner_radius"]),
        width=panel_w,
        height=panel_h,
        stroke_width=float(sb_p["stroke_w"]),
        stroke_color=str(sb_p["stroke"]),
        fill_color=str(sb_p["fill"]),
        fill_opacity=1.0,
    ).move_to(panel_center)
    split_divider = Line(panel_center + UP * (panel_h * 0.44), panel_center + DOWN * (panel_h * 0.44), stroke_width=1.6, color=str(col["two_h"]))
    given_hdr_b = make_text("GIVEN", font_size=int(fs["slide_b_header"]), color=str(col["accent"])).move_to(np.array([-panel_w * 0.25, panel_center[1] + panel_h * 0.35, 0.0]))
    given_rule_b = Line(np.array([-panel_w * 0.43, given_hdr_b.get_bottom()[1] - 0.14, 0.0]), np.array([-panel_w * 0.07, given_hdr_b.get_bottom()[1] - 0.14, 0.0]), stroke_width=1.5, color=str(col["accent"]))
    given_body_b = make_text(format_given_summary(verified).split("\n", 1)[1], font_size=17, color=str(col["text"]), line_spacing=1.42)
    if given_body_b.width > panel_w * 0.42:
        given_body_b.scale_to_fit_width(panel_w * 0.42)
    given_body_b.next_to(given_rule_b, DOWN, buff=0.38)

    result_hdr_b = make_text("RESULT", font_size=int(fs["slide_b_header"]), color=str(col["points"]["a_ref"])).move_to(np.array([panel_w * 0.25, panel_center[1] + panel_h * 0.35, 0.0]))
    result_rule_b = Line(np.array([panel_w * 0.07, result_hdr_b.get_bottom()[1] - 0.14, 0.0]), np.array([panel_w * 0.43, result_hdr_b.get_bottom()[1] - 0.14, 0.0]), stroke_width=1.5, color=str(col["points"]["a_ref"]))
    result_body_b = make_text("\n".join(format_result_lines(verified)), font_size=17, color=str(col["text"]), line_spacing=1.35)
    if result_body_b.width > panel_w * 0.42:
        result_body_b.scale_to_fit_width(panel_w * 0.42)
    result_body_b.next_to(result_rule_b, DOWN, buff=0.32)

    slide_b_group = VGroup(
        slide_b_title, split_rect, split_divider,
        given_hdr_b, given_rule_b, given_body_b,
        result_hdr_b, result_rule_b, result_body_b,
    ).set_z_index(int(z_order["slides"]))

    hold_b = beat_hold("SLIDE_B")
    scene.play(FadeIn(slide_b_group), run_time=0.8)
    scene.wait(hold_b)
    record_beat("SLIDE_B", 1.4, hold_b)
    if stop_at == "SLIDE_B":
        if on_stop_qc:
            on_stop_qc("SLIDE_B")
        return
    scene.play(FadeOut(slide_b_group), run_time=0.6)
    if on_before_slide_c is not None:
        on_before_slide_c()

    scene.remove(step_mgr.box)
    if step_mgr.content_mob is not None:
        scene.remove(step_mgr.content_mob)
    hold_c = beat_hold("SLIDE_C")
    scene.play(FadeOut(white_backdrop), run_time=0.8)
    scene.wait(hold_c)
    record_beat("SLIDE_C", 1.4, hold_c)
    if stop_at == "SLIDE_C" and on_stop_qc:
        on_stop_qc("SLIDE_C")
