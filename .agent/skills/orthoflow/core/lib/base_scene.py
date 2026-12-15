"""OrthoFlowBaseScene: shared Manim CE (Cairo) scene lifecycle for all OrthoFlow families."""

from __future__ import annotations

import json
import textwrap
from pathlib import Path
from typing import Callable

import numpy as np
from manim import (
    Create,
    DOWN,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    RIGHT,
    Rectangle,
    RoundedRectangle,
    Scene,
    Text,
    Transform,
    UP,
    VGroup,
    Write,
    config,
)

from .drawing import make_text
from .instruments import clamp_to_canvas

CORE_DIR = Path(__file__).resolve().parents[1]


def load_style_tokens() -> dict:
    """Load ``core/style_tokens.json``."""
    return json.loads((CORE_DIR / "style_tokens.json").read_text(encoding="utf-8"))


def load_render_profiles() -> dict:
    """Load ``core/render_profiles.json``."""
    return json.loads((CORE_DIR / "render_profiles.json").read_text(encoding="utf-8"))


class OrthoFlowBaseScene(Scene):
    """Base scene enforcing OrthoFlow v1.1 tokens, intro/step/result UI, and 3-slide ending."""

    def __init__(self, **kwargs) -> None:
        self.tokens: dict = load_style_tokens()
        self.render_profiles: dict = load_render_profiles()
        config.renderer = self.render_profiles.get("renderer", "cairo")
        config.background_color = self.tokens["colors"]["sheet_bg"]
        super().__init__(**kwargs)

        self.labels_tracked: list[tuple[str, object]] = []
        self.strokes_tracked: dict[str, tuple[object, str | None]] = {}
        self.ui_mobs: list[object] = []
        self.full_step_records: list[tuple[int, str]] = []
        self.steps_box: RoundedRectangle | None = None
        self.steps_content_mob: VGroup | None = None
        self.given_card: VGroup | None = None
        self.result_card: VGroup | None = None
        self.active_roller: VGroup | None = None
        self.roller_park: VGroup | None = None

    def reg_label(self, name: str, mob: object) -> object:
        self.labels_tracked.append((name, mob))
        return mob

    def unreg_label(self, name: str) -> None:
        self.labels_tracked = [(n, m) for n, m in self.labels_tracked if n != name]

    def reg_stroke(self, key: str, mob: object, leader_for: str | None = None) -> None:
        self.strokes_tracked[key] = (mob, leader_for)

    def unreg_stroke(self, key: str) -> None:
        self.strokes_tracked.pop(key, None)

    def compute_drawing_transform(
        self,
        extent_mm: dict[str, float],
        max_scale: float | None = None,
    ) -> tuple[float, float, float, Callable[[float, float], np.ndarray], Callable[[np.ndarray], tuple[float, float]]]:
        """Auto-scale drawing to fill the central drawing zone without hitting UI cards."""
        xmin = float(extent_mm.get("xmin", 0.0))
        xmax = float(extent_mm.get("xmax", 80.0))
        ymin = float(extent_mm.get("ymin", -60.0))
        ymax = float(extent_mm.get("ymax", 60.0))
        span_x = max(20.0, xmax - xmin)
        span_y = max(20.0, ymax - ymin)

        avail_w = 6.20
        avail_h = 5.60
        auto_scale = min(avail_w / span_x, avail_h / span_y)
        scale = min(auto_scale, float(max_scale)) if max_scale is not None else auto_scale

        xy_y = round(-0.5 * (ymin + ymax) * scale, 4)
        x0 = round(-0.5 * (xmin + xmax) * scale - 0.15, 4)

        def mm_pt(x_mm: float, y_mm: float) -> np.ndarray:
            return np.array([x0 + x_mm * scale, xy_y + y_mm * scale, 0.0])

        def pt_to_mm(pt_scene: np.ndarray) -> tuple[float, float]:
            return (float((pt_scene[0] - x0) / scale), float((pt_scene[1] - xy_y) / scale))

        return scale, x0, xy_y, mm_pt, pt_to_mm

    def init_steps_box(self) -> RoundedRectangle:
        """Create the top-right active step card from ``card_presets['step']``."""
        preset = self.tokens["card_presets"]["step"]
        self.steps_box = RoundedRectangle(
            corner_radius=float(preset["corner_radius"]),
            width=float(preset["width"]),
            height=float(preset["height"]),
            stroke_width=float(preset["stroke_w"]),
            stroke_color=preset["stroke"],
            fill_color=preset["fill"],
            fill_opacity=1.0,
        ).to_corner(UP + RIGHT, buff=float(preset["buff"]))
        self.steps_box.set_z_index(int(self.tokens["layout"]["z_order"]["cards"]))
        return self.steps_box

    def play_intro(
        self,
        title_text: str,
        problem_text: str,
        given_summary: str,
    ) -> tuple[VGroup, RoundedRectangle]:
        """Display centered Intro problem card -> Given (no Required) -> dock top-left."""
        colors = self.tokens["colors"]
        radii = self.tokens["radii"]
        sizes = self.tokens["font"]["sizes"]
        timings = self.tokens["timings"]
        given_p = self.tokens["card_presets"]["given"]
        z_cards = int(self.tokens["layout"]["z_order"]["cards"])

        title_lbl = make_text(title_text, font_size=int(sizes["title"]), color=colors["accent"])
        wrapped_q = "\n".join(textwrap.wrap(problem_text, width=62))
        q_txt = make_text(wrapped_q, font_size=int(sizes["question_card"]), color=colors["text"], line_spacing=1.25)
        q_box = RoundedRectangle(
            corner_radius=float(radii["card_question"]),
            width=q_txt.width + 0.55,
            height=q_txt.height + 0.42,
            stroke_width=1.4,
            stroke_color=colors["accent"],
            fill_color=colors["box_bg"],
            fill_opacity=1.0,
        )
        q_card = VGroup(q_box, q_txt).next_to(title_lbl, DOWN, buff=0.30)

        given_txt = make_text(
            given_summary,
            font_size=int(given_p["font_size"]),
            color=given_p["text"],
            line_spacing=float(given_p["line_spacing"]),
        )
        given_box = RoundedRectangle(
            corner_radius=float(given_p["corner_radius"]),
            width=given_txt.width + float(given_p["pad_x"]),
            height=given_txt.height + float(given_p["pad_y"]),
            stroke_width=float(given_p["stroke_w"]),
            stroke_color=given_p["stroke"],
            fill_color=given_p["fill"],
            fill_opacity=1.0,
        )
        given_intro = VGroup(given_box, given_txt).next_to(q_card, DOWN, buff=0.32)

        VGroup(title_lbl, q_card, given_intro).move_to(np.array([0.0, 0.0, 0.0]))
        self.play(Write(title_lbl), FadeIn(q_card), run_time=float(timings["intro_title_fade"]))
        self.wait(1.2)
        self.play(FadeIn(given_intro), run_time=float(timings["intro_given_fade"]))
        self.wait(1.2)

        steps_box = self.init_steps_box()
        self.play(FadeOut(title_lbl, q_card), run_time=0.6)
        self.play(
            given_intro.animate.scale(float(given_p["scale"])).to_corner(UP + LEFT, buff=float(given_p["buff"])),
            FadeIn(steps_box),
            run_time=float(timings["intro_dock"]),
        )
        given_intro.set_z_index(z_cards)
        self.given_card = given_intro
        self.reg_label("Given", given_txt)
        self.ui_mobs.extend([given_intro, steps_box])
        return given_intro, steps_box

    def show_step(self, step_num: int, total_steps: int, detail_text: str) -> None:
        """Update the single active step box in the top-right corner."""
        if self.steps_box is None:
            self.init_steps_box()
        assert self.steps_box is not None
        colors = self.tokens["colors"]
        sizes = self.tokens["font"]["sizes"]
        rt = float(self.tokens["timings"]["step_transition"])

        self.full_step_records.append((step_num, detail_text))
        hdr_mob = make_text(
            f"STEP {step_num} of {total_steps}",
            font_size=int(sizes["step_header"]),
            color=colors["angle"],
        )
        wrapped_detail = "\n".join(textwrap.wrap(detail_text, width=32))
        body_mob = make_text(
            wrapped_detail,
            font_size=int(sizes["step_body"]),
            color=colors["text"],
            line_spacing=1.24,
        )

        hdr_mob.move_to(self.steps_box.get_top() + DOWN * 0.25).align_to(self.steps_box, LEFT).shift(RIGHT * 0.17)
        body_mob.next_to(hdr_mob, DOWN, buff=0.16).align_to(hdr_mob, LEFT)
        new_content = VGroup(hdr_mob, body_mob).set_z_index(int(self.tokens["layout"]["z_order"]["cards"]))

        self.unreg_label("STEPS")
        self.reg_label("STEPS", new_content)
        if self.steps_content_mob is None:
            self.play(FadeIn(new_content), run_time=rt)
        else:
            self.play(FadeOut(self.steps_content_mob), FadeIn(new_content), run_time=rt)
        self.steps_content_mob = new_content

    def draw_active_stroke(
        self,
        mob,
        canonical_color: str,
        canonical_width: float,
        hi_color: str | None = None,
        run_time: float | None = None,
        settle_time: float | None = None,
        extra_after=None,
    ) -> None:
        """Highlight an active stroke while drawing, then settle to canonical weight and color."""
        colors = self.tokens["colors"]
        timings = self.tokens["timings"]
        hi = hi_color or colors["accent"]
        rt = float(timings["active_stroke_draw"] if run_time is None else run_time)
        st = float(timings["active_stroke_settle"] if settle_time is None else settle_time)
        delta = float(self.tokens["strokes"]["active_highlight_delta"])

        mob.set_stroke(color=hi, width=canonical_width + delta)
        self.play(Create(mob), run_time=rt)
        if extra_after is not None:
            self.play(
                mob.animate.set_stroke(color=canonical_color, width=canonical_width),
                extra_after,
                run_time=st,
            )
        else:
            self.play(
                mob.animate.set_stroke(color=canonical_color, width=canonical_width),
                run_time=st,
            )

    def build_paper_folder_masks(
        self,
        drawing_zone: tuple[float, float, float, float] | None = None,
    ) -> VGroup:
        """Create 4 opaque #FFFFFF paper-folder margin masks (z=18) framing the central drawing window."""
        dz = drawing_zone or tuple(float(v) for v in self.tokens["layout"]["drawing_zone"])
        zx0, zy0, zx1, zy1 = dz
        z_mask = int(self.tokens["layout"]["z_order"]["paper_folder"])
        bg = self.tokens["colors"]["sheet_bg"]
        cx_min, cx_max, cy_min, cy_max = -7.5, 7.5, -4.5, 4.5

        top_m = Rectangle(width=cx_max - cx_min, height=max(0.01, cy_max - zy1), stroke_width=0.0, fill_color=bg, fill_opacity=1.0)
        top_m.move_to(np.array([0.0, 0.5 * (zy1 + cy_max), 0.0]))
        bot_m = Rectangle(width=cx_max - cx_min, height=max(0.01, zy0 - cy_min), stroke_width=0.0, fill_color=bg, fill_opacity=1.0)
        bot_m.move_to(np.array([0.0, 0.5 * (cy_min + zy0), 0.0]))
        left_m = Rectangle(width=max(0.01, zx0 - cx_min), height=zy1 - zy0, stroke_width=0.0, fill_color=bg, fill_opacity=1.0)
        left_m.move_to(np.array([0.5 * (cx_min + zx0), 0.5 * (zy0 + zy1), 0.0]))
        right_m = Rectangle(width=max(0.01, cx_max - zx1), height=zy1 - zy0, stroke_width=0.0, fill_color=bg, fill_opacity=1.0)
        right_m.move_to(np.array([0.5 * (zx1 + cx_max), 0.5 * (zy0 + zy1), 0.0]))

        masks = VGroup(top_m, bot_m, left_m, right_m).set_z_index(z_mask)
        return masks

    def move_roller(self, target: VGroup, run_time: float | None = None) -> None:
        """Set z=8 and 95% opacity, then animate the active roller scale to ``target``."""
        rt = float(self.tokens["timings"]["move_roller"] if run_time is None else run_time)
        target.set_opacity(float(self.tokens["instruments"]["opacity"]))
        target.set_z_index(int(self.tokens["layout"]["z_order"]["instruments"]))
        if self.active_roller is None:
            self.active_roller = target
            self.play(FadeIn(self.active_roller), run_time=rt)
        else:
            self.play(Transform(self.active_roller, target), run_time=rt)

    def park_roller(self, run_time: float | None = None) -> None:
        """Park the roller scale cleanly in the bottom-left dock."""
        if self.active_roller is not None and self.roller_park is not None:
            rt = float(self.tokens["timings"]["park_roller"] if run_time is None else run_time)
            self.move_roller(self.roller_park.copy(), run_time=rt)

    def fade_out_roller(self, run_time: float = 0.45) -> None:
        """Fade out and clear the roller scale (e.g. before protractor/compass or final frame)."""
        if self.active_roller is not None:
            self.play(FadeOut(self.active_roller), run_time=run_time)
            self.active_roller = None

    def show_result_card(self, result_lines: list[str], corner=DOWN + RIGHT) -> VGroup:
        """Create and animate the RESULT card from ``card_presets['result']``."""
        res_p = self.tokens["card_presets"]["result"]
        z_cards = int(self.tokens["layout"]["z_order"]["cards"])

        res_txt = make_text(
            "RESULT\n" + "\n".join(result_lines),
            font_size=int(res_p["font_size"]),
            color=res_p["text"],
            line_spacing=float(res_p["line_spacing"]),
        )
        res_box = RoundedRectangle(
            corner_radius=float(res_p["corner_radius"]),
            width=max(float(res_p["min_width"]), res_txt.width + float(res_p["pad_x"])),
            height=res_txt.height + float(res_p["pad_y"]),
            stroke_width=float(res_p["stroke_w"]),
            stroke_color=res_p["stroke"],
            fill_color=res_p["fill"],
            fill_opacity=1.0,
        )
        card = VGroup(res_box, res_txt).to_corner(corner, buff=float(res_p["buff"]))
        card.set_z_index(z_cards)
        clamp_to_canvas(card)
        self.play(FadeIn(card), run_time=0.7)
        self.result_card = card
        self.reg_label("RESULT", res_txt)
        self.ui_mobs.append(card)
        return card

    def play_end_slides(
        self,
        title_prefix: str,
        given_lines_only: str,
        result_lines: list[str],
        total_steps: int,
    ) -> None:
        """Play the 3-slide white-backdrop ending: Slide A (Steps) -> Slide B (Given|Result) -> Slide C (Clean)."""
        colors = self.tokens["colors"]
        radii = self.tokens["radii"]
        sizes = self.tokens["font"]["sizes"]
        timings = self.tokens["timings"]

        white_backdrop = Rectangle(
            width=15.0,
            height=9.0,
            stroke_width=0.0,
            fill_color=colors["sheet_bg"],
            fill_opacity=1.0,
        ).set_z_index(int(self.tokens["layout"]["z_order"]["backdrop"]))

        slide_a_title = make_text(
            f"{title_prefix} — CONSTRUCTION STEPS SUMMARY",
            font_size=int(sizes["slide_a_title"]),
            color=colors["accent"],
        ).move_to(np.array([0.0, 3.40, 0.0]))
        slide_a_rule = Line(
            np.array([-5.8, 3.12, 0.0]),
            np.array([5.8, 3.12, 0.0]),
            stroke_width=1.6,
            color=colors["accent"],
        )

        sum_p = self.tokens["card_presets"]["summary_card"]
        split_idx = (len(self.full_step_records) + 1) // 2
        card_w = float(sum_p["card_w"])
        card_h = float(sum_p["card_h"])
        col_x = tuple(float(v) for v in sum_p["col_x"])
        top_y = float(sum_p["top_y"])
        row_pitch = float(sum_p["row_pitch"])
        step_cards = VGroup()

        for rec_i, (s_num, s_full_text) in enumerate(self.full_step_records):
            col = 0 if rec_i < split_idx else 1
            row = rec_i if rec_i < split_idx else (rec_i - split_idx)
            cx = col_x[col]
            cy = top_y - row * row_pitch

            c_bg = RoundedRectangle(
                corner_radius=float(sum_p["corner_radius"]),
                width=card_w,
                height=card_h,
                stroke_width=float(sum_p["stroke_w"]),
                stroke_color=sum_p["stroke"],
                fill_color=sum_p["fill"],
                fill_opacity=1.0,
            ).move_to(np.array([cx, cy, 0.0]))
            c_hdr = make_text(
                f"STEP {s_num} of {total_steps}",
                font_size=int(sum_p["font_size"]),
                color=sum_p["stroke"],
            ).move_to(c_bg.get_top() + DOWN * 0.22).align_to(c_bg, LEFT).shift(RIGHT * 0.20)
            c_body = make_text(
                "\n".join(textwrap.wrap(s_full_text, width=52)),
                font_size=int(sum_p["font_size"]),
                color=colors["text"],
                line_spacing=float(sum_p["line_spacing"]),
            )
            if c_body.width > card_w - 0.42:
                c_body.scale_to_fit_width(card_w - 0.42)
            if c_body.height > card_h - 0.52:
                c_body.scale_to_fit_height(card_h - 0.52)
            c_body.next_to(c_hdr, DOWN, buff=0.11).align_to(c_hdr, LEFT)
            step_cards.add(VGroup(c_bg, c_hdr, c_body))

        slide_a_group = VGroup(slide_a_title, slide_a_rule, step_cards).set_z_index(
            int(self.tokens["layout"]["z_order"]["slides"])
        )
        fade_rt = float(timings["end_slide_fade"])
        self.play(FadeIn(white_backdrop), FadeIn(slide_a_group), run_time=fade_rt)
        self.wait(float(timings["end_slide_a_wait"]))
        self.play(FadeOut(slide_a_group), run_time=0.6)

        # Slide B: Expanded full-screen comparison (Given | Result)
        slide_b_title = make_text(
            f"{title_prefix} — GIVEN & RESULT",
            font_size=int(sizes["slide_b_title"]),
            color=colors["hb"],
        ).move_to(np.array([0.0, 3.25, 0.0]))

        panel_w = 11.40
        panel_h = 5.60
        panel_center = np.array([0.0, -0.30, 0.0])
        split_rect = RoundedRectangle(
            corner_radius=float(radii["card_slide_b"]),
            width=panel_w,
            height=panel_h,
            stroke_width=2.0,
            stroke_color=colors["hb"],
            fill_color=colors["box_bg"],
            fill_opacity=1.0,
        ).move_to(panel_center)
        split_divider = Line(
            panel_center + UP * (panel_h * 0.44),
            panel_center + DOWN * (panel_h * 0.44),
            stroke_width=1.6,
            color=colors["two_h"],
        )

        given_hdr_b = make_text("GIVEN", font_size=int(sizes["slide_b_header"]), color=colors["accent"]).move_to(
            np.array([-panel_w * 0.25, panel_center[1] + panel_h * 0.37, 0.0])
        )
        given_rule_b = Line(
            np.array([-panel_w * 0.43, given_hdr_b.get_bottom()[1] - 0.14, 0.0]),
            np.array([-panel_w * 0.07, given_hdr_b.get_bottom()[1] - 0.14, 0.0]),
            stroke_width=1.5,
            color=colors["accent"],
        )
        given_body_b = make_text(
            given_lines_only,
            font_size=18,
            color=colors["text"],
            line_spacing=1.48,
        )
        if given_body_b.width > panel_w * 0.42:
            given_body_b.scale_to_fit_width(panel_w * 0.42)
        given_body_b.next_to(given_rule_b, DOWN, buff=0.42)

        result_hdr_b = make_text(
            "RESULT", font_size=int(sizes["slide_b_header"]), color=colors["points"]["a_ref"]
        ).move_to(np.array([panel_w * 0.25, panel_center[1] + panel_h * 0.37, 0.0]))
        result_rule_b = Line(
            np.array([panel_w * 0.07, result_hdr_b.get_bottom()[1] - 0.14, 0.0]),
            np.array([panel_w * 0.43, result_hdr_b.get_bottom()[1] - 0.14, 0.0]),
            stroke_width=1.5,
            color=colors["points"]["a_ref"],
        )
        result_body_b = make_text(
            "\n".join(result_lines),
            font_size=18,
            color=colors["text"],
            line_spacing=1.42,
        )
        if result_body_b.width > panel_w * 0.42:
            result_body_b.scale_to_fit_width(panel_w * 0.42)
        result_body_b.next_to(result_rule_b, DOWN, buff=0.38)

        slide_b_group = VGroup(
            slide_b_title,
            split_rect,
            split_divider,
            given_hdr_b,
            given_rule_b,
            given_body_b,
            result_hdr_b,
            result_rule_b,
            result_body_b,
        ).set_z_index(int(self.tokens["layout"]["z_order"]["slides"]))

        self.play(FadeIn(slide_b_group), run_time=fade_rt)
        self.wait(float(timings["end_slide_b_wait"]))
        self.play(FadeOut(slide_b_group), run_time=0.6)

        # Slide C: Clean final figure without STEP box or roller scale
        if self.steps_box is not None:
            self.remove(self.steps_box)
        if self.steps_content_mob is not None:
            self.remove(self.steps_content_mob)
        if self.active_roller is not None:
            self.remove(self.active_roller)
            self.active_roller = None
        self.play(FadeOut(white_backdrop), run_time=fade_rt)
        self.wait(float(timings["end_slide_c_wait"]))
