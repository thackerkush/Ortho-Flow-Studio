"""Parameterized Manim CE (Cairo) scene for 102ES Ex.5 projections-of-planes problems.

Data-driven like Ex4PointScene: draws verified.json `steps` and `actions` strictly in
list order, computing no geometry and performing no label search. Uses
`layout.origin_units`, `layout.scale_units_per_mm_max`, and every `label_at` verbatim.
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from manim import (
    Arc,
    Create,
    DashedLine,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    Rotate,
    Scene,
    Transform,
    Triangle,
    UP,
    UpdateFromAlphaFunc,
    VGroup,
    VMobject,
    Write,
    config,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orthoflow_engine import (  # noqa: E402
    ANGLE_KEY_TO_SYMBOL,
    MidAnimationQC,
    StepCardManager,
    bbox_clearance_units,
    beat_hold,
    build_compass_at,
    build_intro_cards,
    build_protractor,
    build_result_card,
    build_roller_scale,
    draw_active_stroke,
    export_and_qc,
    fitted_roller_length_mm,
    format_given_summary,
    load_tokens,
    make_dash_dot_line,
    make_point_dot,
    make_text,
    paginate_summary_records,
    place_roller_along,
    play_ending_slides,
    problem_tag,
    summary_page_stop_name,
    validate_route,
    write_beat_timestamps,
)
from manim import Rectangle  # noqa: E402
from orthoflow_engine.qc import is_maskable_faint_stroke  # noqa: E402
from orthoflow_engine.geometry import register_bundled_fonts  # noqa: E402

register_bundled_fonts()
config.renderer = "cairo"
config.background_color = load_tokens()["colors"]["sheet_bg"]

DEFAULT_PROBLEM_PATH = REPO_ROOT / "problems" / "ex5" / "q01" / "verified.json"


def _are_parallel(p1: tuple[float, float], p2: tuple[float, float], q1: tuple[float, float], q2: tuple[float, float]) -> bool:
    """Return True if two 2D segments are parallel (|cross(u, v)| < 1e-3)."""
    dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
    dx2, dy2 = q2[0] - q1[0], q2[1] - q1[1]
    l1 = math.hypot(dx1, dy1)
    l2 = math.hypot(dx2, dy2)
    if l1 < 1e-9 or l2 < 1e-9:
        return False
    return abs((dx1 * dy2 - dy1 * dx2) / (l1 * l2)) < 1e-3


class FittedRollerController:
    """Ex.5 fitted roller scale: cached per rounded length, card-avoiding slide, no size Transform."""

    def __init__(self, scene: Scene, scale: float, get_cards, mid_qc=None) -> None:
        tok = load_tokens()
        inst, lay = tok["instruments"], tok["layout"]
        self.scene = scene
        self.scale = float(scale)
        self.get_cards = get_cards
        self.mid_qc = mid_qc
        self.width = float(inst["roller_width"])
        self.edge_gap = float(lay["roller_edge_gap"])
        self.z_roller = int(lay["scene_z_order"]["roller"])
        self.canvas_bounds = (
            float(lay["canvas_x_min"]),
            float(lay["canvas_x_max"]),
            float(lay["canvas_y_min"]),
            float(lay["canvas_y_max"]),
        )
        self.proto_cache: dict[float, VGroup] = {}
        self.active: VGroup | None = None
        self.active_length_mm: float | None = None

    def _get_proto(self, length_mm: float) -> VGroup:
        if length_mm not in self.proto_cache:
            self.proto_cache[length_mm] = build_roller_scale(
                scale_units_per_mm=self.scale,
                length_mm=length_mm,
                width=self.width,
            )
        return self.proto_cache[length_mm]

    def _hits_any_card(self, mob) -> bool:
        for _, card in self.get_cards():
            if card is not None and bbox_clearance_units(mob, card) <= 0.0:
                return True
        return False

    def _in_canvas(self, mob) -> bool:
        xmin, xmax, ymin, ymax = self.canvas_bounds
        return (
            float(mob.get_left()[0]) >= xmin - 1e-3
            and float(mob.get_right()[0]) <= xmax + 1e-3
            and float(mob.get_bottom()[1]) >= ymin - 1e-3
            and float(mob.get_top()[1]) <= ymax + 1e-3
        )

    def _best_pose(
        self,
        proto: VGroup,
        length_mm: float,
        p_start: np.ndarray,
        p_end: np.ndarray,
        line_len_mm: float,
        default_flip: bool,
    ) -> VGroup | None:
        vec = p_end - p_start
        norm = float(np.linalg.norm(vec[:2]))
        u = vec / norm if norm > 1e-9 else np.array([1.0, 0.0, 0.0])
        max_slide_mm = max(0.0, (length_mm - line_len_mm) * 0.5 + 5.0)
        offsets_mm: list[float] = [0.0]
        step = 2.0
        cur = step
        while cur < max_slide_mm - 1e-6:
            offsets_mm.extend([cur, -cur])
            cur += step
        if max_slide_mm > 1e-6:
            offsets_mm.extend([max_slide_mm, -max_slide_mm])

        first_clear_oob: VGroup | None = None
        for flip in (default_flip, not default_flip):
            for s_mm in offsets_mm:
                shift = u * (s_mm * self.scale)
                cand = place_roller_along(
                    proto,
                    p_start + shift,
                    p_end + shift,
                    flip_side=flip,
                    zero_at_start=False,
                    edge_gap=self.edge_gap,
                )
                if not self._hits_any_card(cand):
                    if self._in_canvas(cand):
                        return cand
                    if first_clear_oob is None:
                        first_clear_oob = cand
        return first_clear_oob

    def move_along(
        self,
        p_start: np.ndarray,
        p_end: np.ndarray,
        line_len_mm: float,
        flip_side: bool,
        run_time: float = 0.50,
    ) -> None:
        req_len = fitted_roller_length_mm(line_len_mm)
        proto = self._get_proto(req_len)
        target = self._best_pose(proto, req_len, p_start, p_end, line_len_mm, flip_side)
        if target is None:
            self.fade_out(run_time=0.25)
            return
        target.set_z_index(self.z_roller)
        target._orthoflow_is_instrument = True  # type: ignore[attr-defined]
        target._orthoflow_inst_name = "roller"  # type: ignore[attr-defined]

        # Length change -> ALWAYS fade out and fade in (never Transform between sizes)
        if self.active is not None and self.active_length_mm != req_len:
            self.fade_out(run_time=0.25)

        t0 = float(getattr(self.scene, "time", 0.0))
        if self.active is not None:
            mid_probe = self.active.copy().move_to(0.5 * (self.active.get_center() + target.get_center()))
            if self._hits_any_card(mid_probe):
                self.fade_out(run_time=0.25)
            else:
                if self.mid_qc is not None:
                    self.mid_qc.check_instrument_vs_cards(mid_probe, "roller", stage="roller_mid_move")
                    self.mid_qc.check_instrument_vs_cards(target, "roller", stage="roller_target")
                self.scene.play(Transform(self.active, target), run_time=run_time)
                if self.mid_qc is not None:
                    self.mid_qc.note_instrument_draw(t0, t0 + run_time)
                return

        if self.mid_qc is not None:
            self.mid_qc.check_instrument_vs_cards(target, "roller", stage="roller_target")
        self.active = target
        self.active_length_mm = req_len
        self.scene.play(FadeIn(self.active), run_time=run_time)
        if self.mid_qc is not None:
            self.mid_qc.note_instrument_draw(t0, t0 + run_time)

    def fade_out(self, run_time: float = 0.35) -> None:
        if self.active is not None:
            old = self.active
            self.active = None
            self.active_length_mm = None
            self.scene.play(FadeOut(old), run_time=run_time)
            self.scene.remove(old)


def _build_dim_at(
    mm_pt,
    p1_mm: tuple[float, float],
    p2_mm: tuple[float, float],
    label_text: str,
    label_at_mm: tuple[float, float],
    col_2h: str,
    sw_2h: float,
    fs: int,
    text_col: str,
    dim_name: str,
) -> tuple[VGroup, object]:
    """Build an aligned BIS SP-46 dim line with arrowheads and label placed verbatim at `label_at_mm`."""
    a = mm_pt(*p1_mm)
    b = mm_pt(*p2_mm)
    vec = b - a
    length = float(np.linalg.norm(vec))
    unit = vec / length if length > 1e-9 else np.array([1.0, 0.0, 0.0])
    dim_line = Line(a, b, stroke_width=sw_2h, color=col_2h)

    tip_len = 0.10
    tip1 = Triangle(fill_color=col_2h, fill_opacity=1.0, stroke_width=0).scale(0.045)
    tip1.rotate(math.atan2(-unit[1], -unit[0]) - math.pi / 2).move_to(a + unit * (tip_len * 0.45))
    tip2 = Triangle(fill_color=col_2h, fill_opacity=1.0, stroke_width=0).scale(0.045)
    tip2.rotate(math.atan2(unit[1], unit[0]) - math.pi / 2).move_to(b - unit * (tip_len * 0.45))
    dim_g = VGroup(dim_line, tip1, tip2)

    angle = math.atan2(unit[1], unit[0])
    if angle > math.pi / 2:
        angle -= math.pi
    elif angle <= -math.pi / 2:
        angle += math.pi
    is_vert = abs(unit[1]) > 0.999
    is_horiz = abs(unit[0]) > 0.999

    lpos = mm_pt(*label_at_mm)
    lbl = make_text(label_text, font_size=fs, color=text_col)
    lbl.rotate(angle)
    lbl.move_to(lpos)

    # Nearest point on dim line segment to label centre for aligned-dim QC
    if length > 1e-9:
        t = max(0.0, min(1.0, float(np.dot(lpos - a, vec) / (length * length))))
        anchor = a + vec * t
    else:
        anchor = a
    lbl._orthoflow_dim_is_vert = is_vert  # type: ignore[attr-defined]
    lbl._orthoflow_dim_is_horiz = is_horiz  # type: ignore[attr-defined]
    lbl._orthoflow_dim_angle_deg = round(math.degrees(angle), 2)  # type: ignore[attr-defined]
    lbl._orthoflow_dim_expected_deg = round(math.degrees(angle), 2)  # type: ignore[attr-defined]
    lbl._orthoflow_dim_anchor = (float(anchor[0]), float(anchor[1]))  # type: ignore[attr-defined]
    lbl._orthoflow_dim_name = dim_name  # type: ignore[attr-defined]
    return dim_g, lbl


class Ex5PlaneScene(Scene):
    """Action-driven First-Angle projection-of-planes scene reading verified.json verbatim."""

    def __init__(self, problem_path: str | Path | None = None, **kwargs) -> None:
        super().__init__(**kwargs)
        p = Path(problem_path or os.environ.get("PROBLEM_PATH") or DEFAULT_PROBLEM_PATH)
        self.problem_path = p if p.is_absolute() else (REPO_ROOT / p)

    def construct(self) -> None:
        tok = load_tokens()
        col, sw, fs, lay, z_ord = (
            tok["colors"], tok["strokes"], tok["font"]["sizes"],
            tok["layout"], tok["layout"]["scene_z_order"],
        )
        verified = json.loads(self.problem_path.read_text(encoding="utf-8"))
        validate_route(verified["route"])

        step_file_rel = verified.get("step_file") or "tools/step_text/ex5_steps.json"
        steps_all = json.loads((REPO_ROOT / step_file_rel).read_text(encoding="utf-8"))
        q_key = problem_tag(verified)
        q_steps = steps_all[q_key]

        # Exact transform from verified.json (no compute_sheet_transform, no label search)
        scale = float(verified["layout"]["scale_units_per_mm_max"])
        ox, oy = (float(v) for v in verified["layout"]["origin_units"])

        def mm_pt(x_mm: float, y_mm: float) -> np.ndarray:
            return np.array([ox + x_mm * scale, oy + y_mm * scale, 0.0])

        def pt_to_mm(pt_scene: np.ndarray) -> tuple[float, float]:
            return (float((pt_scene[0] - ox) / scale), float((pt_scene[1] - oy) / scale))

        steps: list[dict] = list(verified["steps"])
        frame_path = [str(s["id"]) for s in steps]
        n_pages = len(paginate_summary_records([(i + 1, "") for i in range(len(steps))], exercise=verified.get("exercise")))
        slide_a_stops = [summary_page_stop_name(i) for i in range(n_pages)]
        valid_stops = frame_path + slide_a_stops + ["SLIDE_B", "SLIDE_C"]
        env_stop = os.environ.get("STOP_AT", "").strip()
        stop_at = env_stop or frame_path[-1]
        if stop_at not in valid_stops:
            raise ValueError(f"Invalid STOP_AT={env_stop!r}; expected one of {valid_stops}")
        stop_idx = frame_path.index(stop_at) if stop_at in frame_path else -1

        out_dir = Path(os.environ.get("OUT_DIR") or (REPO_ROOT / "scenes" / "phase_3_planes" / verified["id"]))
        out_dir.mkdir(parents=True, exist_ok=True)

        labels_tracked: list[tuple[str, object]] = []
        strokes_tracked: dict[str, tuple[object, str | None]] = {}
        stroke_classes: dict[str, str] = {
            str(a["name"]): str(a.get("class", "two_h"))
            for _s in steps
            for a in _s.get("actions", [])
            if a.get("op") == "line"
        }
        tight_cell_notes: list[dict[str, object]] = []
        exported_dots: dict[str, object] = {}
        angle_specs: dict[str, dict[str, object]] = {}
        two_h_items: list[str] = []
        hb_items: list[str] = []
        geometry_for_overlap: list[object] = []
        result_box_corner = "none"
        result_group_ref: list[object | None] = [None]
        beats: list[dict[str, object]] = []
        transfer_events: list[dict[str, object]] = []
        open_comp: dict[str, object] | None = None

        reg_label = lambda name, mob: (labels_tracked.append((name, mob)), mob)[1]
        unreg_label = lambda name: labels_tracked.__setitem__(slice(None), [(n, obj) for n, obj in labels_tracked if n != name])

        title_lbl, q_card, given_intro, given_txt = build_intro_cards(verified)

        def _ui_cards_now() -> list[tuple[str, object]]:
            cards: list[tuple[str, object]] = [("Given", given_intro), ("STEPS", step_mgr.box)]
            if step_mgr.content_mob is not None:
                cards.append(("STEPS_TEXT", step_mgr.content_mob))
            if result_group_ref[0] is not None:
                cards.append(("RESULT", result_group_ref[0]))
            return cards

        mid_qc = MidAnimationQC(self, _ui_cards_now)
        roller = FittedRollerController(self, scale, _ui_cards_now, mid_qc=mid_qc)
        step_mgr = StepCardManager(self, len(steps), reg_label, unreg_label, mid_qc=mid_qc)

        def _close_open_compass() -> None:
            nonlocal open_comp
            if open_comp is not None:
                mob = open_comp["mob"]
                open_comp = None
                self.play(FadeOut(mob), run_time=0.30)
                self.remove(mob)

        def _write_transfers() -> None:
            if transfer_events:
                (out_dir / "transfer_timestamps.json").write_text(
                    json.dumps({"problem_id": verified["id"], "events": transfer_events}, indent=2),
                    encoding="utf-8",
                )

        def record_beat(beat_id: str, anim_dur: float, hold_dur: float) -> None:
            end_t = float(self.time)
            start_t = max(0.0, end_t - anim_dur - hold_dur)
            entry: dict[str, object] = {
                "id": beat_id,
                "start": round(start_t, 3),
                "end": round(end_t, 3),
                "anim_dur": round(anim_dur, 3),
                "hold": round(hold_dur, 3),
            }
            if beat_id in mid_qc.step_mid_transition_t:
                entry["mid_transition_t"] = mid_qc.step_mid_transition_t[beat_id]
            if beat_id in mid_qc.step_mid_draw_t:
                entry["mid_draw_t"] = mid_qc.step_mid_draw_t[beat_id]
            beats.append(entry)

        t_q0 = float(self.time)
        q_hold = beat_hold("INTRO_QUESTION", text=verified["problem_text"])
        self.play(Write(title_lbl), FadeIn(q_card), run_time=1.0)
        self.wait(q_hold)
        record_beat("INTRO_QUESTION", max(0.0, float(self.time) - t_q0 - q_hold), q_hold)

        t_g0 = float(self.time)
        g_hold = beat_hold("INTRO_GIVEN", text=format_given_summary(verified))
        self.play(FadeIn(given_intro), run_time=0.8)
        self.wait(g_hold)
        record_beat("INTRO_GIVEN", max(0.0, float(self.time) - t_g0 - g_hold), g_hold)

        self.play(FadeOut(title_lbl, q_card), run_time=0.6)
        self.play(
            given_intro.animate.scale(float(tok["card_presets"]["given"]["scale"])).to_corner(
                UP + LEFT, buff=float(lay["card_corner_buff"])
            ),
            FadeIn(step_mgr.box),
            run_time=1.0,
        )
        reg_label("Given", given_txt)
        geometry_for_overlap.extend([given_intro, step_mgr.box])

        def _run_qc(tag: str) -> None:
            export_and_qc(
                verified, tag, out_dir, scale, pt_to_mm,
                exported_dots, labels_tracked, strokes_tracked,
                angle_specs, hb_items, two_h_items, [], [],
                result_box_corner, [], roller.active, _ui_cards_now(), 0.0,
                tight_cell_notes=tight_cell_notes,
            )

        for idx, step in enumerate(steps):
            step_num = idx + 1
            frame_id = str(step["id"])
            step_text = q_steps[frame_id]
            actions: list[dict] = list(step["actions"])

            t_step_start = float(self.time)
            roller.fade_out(run_time=0.35)
            mid_qc.check_hold_clean(roller.active, strokes_tracked, exported_dots, labels_tracked, step_id=frame_id, stage="pre_step_change")

            step_mgr.show_step(step_num, step_text, step_id=frame_id)
            t_draw_start = float(self.time)

            for a_idx, act in enumerate(actions):
                op = act["op"]
                if op != "arc":
                    _close_open_compass()
                if op == "line":
                    name = str(act["name"])
                    cls = str(act.get("class", "two_h"))
                    p1_mm = (float(act["from"][0]), float(act["from"][1]))
                    p2_mm = (float(act["to"][0]), float(act["to"][1]))
                    line_len_mm = math.hypot(p2_mm[0] - p1_mm[0], p2_mm[1] - p1_mm[1])
                    p_start, p_end = mm_pt(*p1_mm), mm_pt(*p2_mm)
                    if cls == "xy":
                        s_col, s_w = str(col["xy"]), float(sw["xy"])
                        line_mob = Line(p_start, p_end, stroke_width=s_w, color=s_col)
                    elif cls == "two_h":
                        s_col, s_w = str(col["two_h"]), float(sw["two_h"])
                        line_mob = Line(p_start, p_end, stroke_width=s_w, color=s_col)
                    elif cls == "hidden":
                        s_col, s_w = str(col["hidden"]), float(sw["hidden_dashed"])
                        line_mob = DashedLine(p_start, p_end, stroke_width=s_w, color=s_col, dash_length=0.14, dashed_ratio=0.6)
                    else:
                        raise ValueError(f"Unsupported line class {cls!r} in Ex5PlaneScene ({name})")
                    if act.get("tool") == "roller" and frame_id != "B7":
                        is_vert = abs(p_end[1] - p_start[1]) > abs(p_end[0] - p_start[0])
                        roller.move_along(p_start, p_end, line_len_mm, flip_side=not is_vert, run_time=0.50)
                    draw_active_stroke(self, line_mob, s_col, s_w, run_time=0.55, settle_time=0.25)
                    # Keep roller only if next action is a parallel roller line of the same fitted length
                    keep_roller = False
                    if act.get("tool") == "roller" and a_idx + 1 < len(actions):
                        nxt = actions[a_idx + 1]
                        if nxt.get("op") == "line" and nxt.get("tool") == "roller":
                            np1 = (float(nxt["from"][0]), float(nxt["from"][1]))
                            np2 = (float(nxt["to"][0]), float(nxt["to"][1]))
                            nxt_len_mm = math.hypot(np2[0] - np1[0], np2[1] - np1[1])
                            keep_roller = (
                                _are_parallel(p1_mm, p2_mm, np1, np2)
                                and fitted_roller_length_mm(nxt_len_mm) == fitted_roller_length_mm(line_len_mm)
                            )
                    if not keep_roller:
                        roller.fade_out(run_time=0.35)
                    strokes_tracked[name] = (line_mob, None)
                    stroke_classes[name] = cls
                    two_h_items.append(f"{name} ({s_w}, {s_col})")
                    geometry_for_overlap.append(line_mob)

                elif op == "dot":
                    name = str(act["name"])
                    lbl_str = str(act.get("label", name))
                    dot_col = str(act["color"])
                    dot_pos = mm_pt(float(act["at"][0]), float(act["at"][1]))
                    lbl_pos = mm_pt(float(act["label_at"][0]), float(act["label_at"][1]))
                    dot_mob = make_point_dot(dot_pos, dot_col)
                    lbl_mob = make_text(lbl_str, font_size=int(fs["point_label"])).move_to(lbl_pos)
                    mask_list = [str(sk) for sk in (act.get("mask_strokes") or [])]
                    if mask_list:
                        for sk in mask_list:
                            if stroke_classes.get(sk) != "two_h" or not is_maskable_faint_stroke(sk):
                                raise ValueError(
                                    f"Forbidden masked stroke {sk!r} for label {name!r} "
                                    f"(class={stroke_classes.get(sk)!r}): only thin 2H construction lines allowed"
                                )
                        pad_u = 1.0 * scale
                        mask_rect = Rectangle(
                            width=lbl_mob.width + 2.0 * pad_u,
                            height=lbl_mob.height + 2.0 * pad_u,
                            stroke_width=0.0,
                            fill_color=str(col["sheet_bg"]),
                            fill_opacity=1.0,
                        ).move_to(lbl_mob.get_center()).set_z_index(int(z_ord["dots"]) - 0.5)
                        lbl_mob.set_z_index(int(z_ord["dots"]) + 1)
                        self.add(mask_rect)
                        tight_cell_notes.append({
                            "label": name,
                            "tier": 3,
                            "has_mask": True,
                            "masked_strokes": mask_list,
                        })
                    exported_dots[name] = dot_mob
                    reg_label(name, lbl_mob)
                    geometry_for_overlap.append(dot_mob)
                    self.play(FadeIn(dot_mob), Write(lbl_mob), run_time=0.45)

                elif op == "dim":
                    name = str(act["name"])
                    dim_g, dim_lbl = _build_dim_at(
                        mm_pt,
                        (float(act["from"][0]), float(act["from"][1])),
                        (float(act["to"][0]), float(act["to"][1])),
                        str(act["text"]),
                        (float(act["label_at"][0]), float(act["label_at"][1])),
                        str(col["two_h"]),
                        float(sw["two_h"]),
                        int(fs["dim_label"]),
                        str(col["text"]),
                        dim_name=name,
                    )
                    strokes_tracked[name] = (dim_g, None)
                    reg_label(name, dim_lbl)
                    two_h_items.append(f"{name} (dim)")
                    geometry_for_overlap.append(dim_g)
                    self.play(Create(dim_g), FadeIn(dim_lbl), run_time=0.55)

                elif op == "protractor":
                    roller.fade_out(run_time=0.35)
                    piv = mm_pt(float(act["vertex"][0]), float(act["vertex"][1]))
                    start_deg = float(act["start_deg"])
                    end_deg = float(act["end_deg"])
                    sweep_deg = end_deg - start_deg
                    prot_r = float(tok["radii"]["protractor_default"])
                    def _prot_hits_card(mob_obj) -> bool:
                        return any(
                            cm is not None and bbox_clearance_units(mob_obj, cm) <= 0.0
                            for _, cm in _ui_cards_now()
                        )
                    prot = None
                    for r_mult in (1.0, 0.85, 0.72, 0.60, 0.50, 0.42):
                        cand_prot = build_protractor(radius=prot_r * r_mult, downward=(sweep_deg < 0))
                        cand_prot.rotate(math.radians(start_deg), about_point=np.zeros(3))
                        cand_prot.shift(piv).set_z_index(int(z_ord["protractor"]))
                        prot = cand_prot
                        if not _prot_hits_card(cand_prot):
                            prot_r = prot_r * r_mult
                            break
                    assert prot is not None
                    prot._orthoflow_is_instrument = True  # type: ignore[attr-defined]
                    prot._orthoflow_inst_name = "protractor"  # type: ignore[attr-defined]
                    mid_qc.check_instrument_vs_cards(prot, "protractor", stage=f"protractor_{act.get('name','')}")
                    e_rad = math.radians(end_deg)
                    t_dir = np.array([math.cos(e_rad), math.sin(e_rad), 0.0])
                    rim_pt = piv + t_dir * prot_r
                    rim_tick = Line(rim_pt - t_dir * 0.10, rim_pt + t_dir * 0.08, stroke_width=2.8, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                    rim_ray = Line(piv, rim_pt, stroke_width=2.2, color=str(col["accent"])).set_z_index(int(z_ord["rim_compass"]))
                    t_p0 = float(self.time)
                    self.play(FadeIn(prot), run_time=0.45)
                    self.play(Create(rim_ray), Create(rim_tick), run_time=0.50)
                    mid_qc.note_instrument_draw(t_p0 + 0.45, t_p0 + 0.95)
                    self.play(FadeOut(prot), FadeOut(VGroup(rim_ray, rim_tick)), run_time=0.40)
                    self.remove(prot, rim_ray, rim_tick)

                elif op == "arc":
                    roller.fade_out(run_time=0.35)
                    name = str(act["name"])
                    piv = mm_pt(float(act["centre"][0]), float(act["centre"][1]))
                    radius_mm = float(act["radius"])
                    r_u = radius_mm * scale
                    start_rad = math.radians(float(act["start_deg"]))
                    sweep_rad = math.radians(float(act["end_deg"]) - float(act["start_deg"]))
                    keep_open = bool(act.get("keep_open", False))
                    measure = act.get("measure")
                    s_col, s_w = str(col["two_h"]), float(sw["two_h"])
                    arc_mob = Arc(
                        radius=r_u, start_angle=start_rad, angle=sweep_rad,
                        arc_center=piv, stroke_width=s_w + float(sw["active_highlight_delta"]),
                        color=str(col["locus_highlight"]),
                    )
                    if measure is not None:
                        m_from_mm = (float(measure["from"][0]), float(measure["from"][1]))
                        m_to_mm = (float(measure["to"][0]), float(measure["to"][1]))
                        opening_mm = math.hypot(m_to_mm[0] - m_from_mm[0], m_to_mm[1] - m_from_mm[1])
                        assert abs(opening_mm - radius_mm) <= 0.05, (
                            f"Compass opening mismatch for {name}: measured {opening_mm:.4f} mm != radius {radius_mm:.4f} mm"
                        )

                    ev: dict[str, object] = {"step": frame_id, "arc": name, "radius_mm": radius_mm, "reused_open": False}
                    if open_comp is not None:
                        assert abs(float(open_comp["opening_mm"]) - radius_mm) <= 0.05, (
                            f"Kept-open compass mismatch for {name}: open={open_comp['opening_mm']} != radius={radius_mm}"
                        )
                        comp = open_comp["mob"]
                        src_piv = np.array(open_comp["needle"], dtype=float)
                        src_ang = float(open_comp["angle_rad"])
                        ev["reused_open"] = True
                        d_ang = (start_rad - src_ang + math.pi) % (2.0 * math.pi) - math.pi
                        delta = piv - src_piv
                        base_comp = comp.copy()
                        def _carry_kept(mob, alpha, _b=base_comp, _d=delta, _p=src_piv, _da=d_ang):
                            mob.become(_b)
                            mob.shift(_d * alpha)
                            mob.rotate(_da * alpha, about_point=_p + _d * alpha)
                        t_tr0 = float(self.time)
                        self.play(UpdateFromAlphaFunc(comp, _carry_kept), run_time=0.65)
                        ev["travel_t"] = round(t_tr0 + 0.325, 3)
                    elif measure is not None:
                        m_p1 = mm_pt(float(measure["from"][0]), float(measure["from"][1]))
                        m_p2 = mm_pt(float(measure["to"][0]), float(measure["to"][1]))
                        def _hits_card(mob_obj) -> bool:
                            return any(
                                cm is not None and bbox_clearance_units(mob_obj, cm) <= 0.0
                                for _, cm in _ui_cards_now()
                            )
                        comp = build_compass_at(m_p1, m_p2).set_z_index(int(z_ord["rim_compass"]))
                        if _hits_card(comp):
                            for _p1, _p2, _fl, _cap in (
                                (m_p2, m_p1, False, None),
                                (m_p1, m_p2, True, None),
                                (m_p2, m_p1, True, None),
                                (m_p1, m_p2, False, 0.55),
                                (m_p1, m_p2, True, 0.55),
                                (m_p2, m_p1, True, 0.55),
                            ):
                                comp_try = build_compass_at(_p1, _p2, flip=_fl, max_apex_h=_cap).set_z_index(int(z_ord["rim_compass"]))
                                if not _hits_card(comp_try):
                                    m_p1, m_p2 = _p1, _p2
                                    comp = comp_try
                                    break
                        m_ang = math.atan2(float(m_p2[1] - m_p1[1]), float(m_p2[0] - m_p1[0]))
                        comp._orthoflow_is_instrument = True  # type: ignore[attr-defined]
                        comp._orthoflow_inst_name = "compass"  # type: ignore[attr-defined]
                        hl = Line(
                            m_p1, m_p2,
                            stroke_width=s_w + float(sw["active_highlight_delta"]),
                            color=str(col["locus_highlight"]),
                        ).set_z_index(int(z_ord["dots"]) + 1)
                        mid_qc.check_instrument_vs_cards(comp, "compass", stage=f"compass_measure_{name}")
                        self.play(FadeIn(comp), FadeIn(hl), run_time=0.35)
                        ev["measure_t"] = round(float(self.time), 3)
                        self.wait(0.25)
                        self.play(FadeOut(hl), run_time=0.20)
                        self.remove(hl)
                        d_ang = (start_rad - m_ang + math.pi) % (2.0 * math.pi) - math.pi
                        delta = piv - m_p1
                        base_comp = comp.copy()
                        def _carry_meas(mob, alpha, _b=base_comp, _d=delta, _p=m_p1, _da=d_ang):
                            mob.become(_b)
                            mob.shift(_d * alpha)
                            mob.rotate(_da * alpha, about_point=_p + _d * alpha)
                        t_tr0 = float(self.time)
                        self.play(UpdateFromAlphaFunc(comp, _carry_meas), run_time=0.65)
                        ev["travel_t"] = round(t_tr0 + 0.325, 3)
                    else:
                        frm = piv + r_u * np.array([math.cos(start_rad), math.sin(start_rad), 0.0])
                        def _sweep_hits_card(mob_obj) -> bool:
                            for frac in (0.0, 0.5, 1.0):
                                probe = mob_obj.copy().rotate(sweep_rad * frac, about_point=piv)
                                if any(cm is not None and bbox_clearance_units(probe, cm) <= 0.0 for _, cm in _ui_cards_now()):
                                    return True
                            return False
                        comp = build_compass_at(piv, frm).set_z_index(int(z_ord["rim_compass"]))
                        if _sweep_hits_card(comp):
                            comp_flip = build_compass_at(piv, frm, flip=True).set_z_index(int(z_ord["rim_compass"]))
                            if not _sweep_hits_card(comp_flip):
                                comp = comp_flip
                        comp._orthoflow_is_instrument = True  # type: ignore[attr-defined]
                        comp._orthoflow_inst_name = "compass"  # type: ignore[attr-defined]
                        self.play(FadeIn(comp), run_time=0.35)

                    def _sweep_hits_any_card(mob_obj) -> bool:
                        for frac in (0.0, 0.5, 1.0):
                            probe = mob_obj.copy().rotate(sweep_rad * frac, about_point=piv)
                            if any(cm is not None and bbox_clearance_units(probe, cm) <= 0.0 for _, cm in _ui_cards_now()):
                                return True
                        return False
                    if _sweep_hits_any_card(comp):
                        frm_start = piv + r_u * np.array([math.cos(start_rad), math.sin(start_rad), 0.0])
                        for _flip, _cap in ((True, None), (False, 0.55), (True, 0.55), (False, 0.35), (True, 0.35)):
                            comp_alt = build_compass_at(piv, frm_start, flip=_flip, max_apex_h=_cap).set_z_index(int(z_ord["rim_compass"]))
                            if not _sweep_hits_any_card(comp_alt):
                                comp.become(comp_alt)
                                break
                    mid_qc.check_compass_sweep(comp, piv, sweep_rad)
                    t_c0 = float(self.time)
                    self.play(Rotate(comp, angle=sweep_rad, about_point=piv), Create(arc_mob), run_time=0.75)
                    ev["cut_t"] = round(t_c0 + 0.375, 3)
                    mid_qc.note_instrument_draw(t_c0, t_c0 + 0.75)
                    transfer_events.append(ev)

                    if keep_open:
                        self.play(arc_mob.animate.set_stroke(color=s_col, width=s_w), run_time=0.25)
                        open_comp = {
                            "mob": comp,
                            "needle": piv.copy(),
                            "angle_rad": start_rad + sweep_rad,
                            "opening_mm": radius_mm,
                        }
                    else:
                        self.play(arc_mob.animate.set_stroke(color=s_col, width=s_w), FadeOut(comp), run_time=0.30)
                        self.remove(comp)
                        open_comp = None
                    strokes_tracked[name] = (arc_mob, None)
                    two_h_items.append(f"{name} (arc 2H)")
                    geometry_for_overlap.append(arc_mob)

                elif op == "darken":
                    roller.fade_out(run_time=0.35)
                    name = str(act["name"])
                    pts = [mm_pt(float(p[0]), float(p[1])) for p in act["points"]]
                    closed = bool(act.get("closed", False))
                    segs_g = VGroup()
                    n_p = len(pts)
                    count = n_p if closed else max(0, n_p - 1)
                    for i in range(count):
                        p_a, p_b = pts[i], pts[(i + 1) % n_p]
                        segs_g.add(Line(p_a, p_b, stroke_width=float(sw["hb"]), color=str(col["hb"])))
                    segs_g.set_z_index(2)
                    draw_active_stroke(self, segs_g, str(col["hb"]), float(sw["hb"]), run_time=0.70, settle_time=0.25)
                    strokes_tracked[name] = (segs_g, None)
                    hb_items.append(f"{name} ({sw['hb']}, {col['hb']})")
                    geometry_for_overlap.append(segs_g)

                elif op == "angle":
                    name = str(act["name"])
                    v_mm = (float(act["vertex"][0]), float(act["vertex"][1]))
                    piv = mm_pt(*v_mm)
                    r_mm = float(act["radius"])
                    start_deg = float(act["start_deg"])
                    end_deg = float(act["end_deg"])
                    sweep_deg = end_deg - start_deg
                    ang_col = str(col["angle"])
                    arc_mob = Arc(
                        radius=r_mm * scale,
                        start_angle=math.radians(start_deg),
                        angle=math.radians(sweep_deg),
                        arc_center=piv,
                        stroke_width=float(sw["two_h"]),
                        color=ang_col,
                    )
                    sym = ANGLE_KEY_TO_SYMBOL.get(name, name)
                    lbl_mob = make_text(str(act["text"]), font_size=int(fs["angle_label"]), color=ang_col).move_to(
                        mm_pt(float(act["label_at"][0]), float(act["label_at"][1]))
                    )
                    angle_specs[sym] = {
                        "vertex_mm": v_mm,
                        "start_deg": start_deg,
                        "sweep_deg": sweep_deg,
                        "r_mm": r_mm,
                    }
                    strokes_tracked[f"arc_{name}"] = (arc_mob, None)
                    reg_label(sym, lbl_mob)
                    two_h_items.append(f"arc_{name} (1.5)")
                    geometry_for_overlap.append(arc_mob)
                    self.play(Create(arc_mob), Write(lbl_mob), run_time=0.50)

                elif op == "locus":
                    roller.fade_out(run_time=0.35)
                    name = str(act["name"])
                    p_start = mm_pt(float(act["from"][0]), float(act["from"][1]))
                    p_end = mm_pt(float(act["to"][0]), float(act["to"][1]))
                    l_col = str(tok["locus"]["color"])
                    l_w = float(tok["locus"]["stroke_width"])
                    l_mob = make_dash_dot_line(
                        p_start, p_end,
                        stroke_width=l_w,
                        color=l_col,
                        dash_len=float(tok["locus"]["dash_len"]),
                        dot_len=float(tok["locus"]["dot_len"]),
                        gap_len=float(tok["locus"]["gap_len"]),
                    )
                    draw_active_stroke(self, l_mob, l_col, l_w, hi_col=str(col["locus_highlight"]), run_time=0.55, settle_time=0.20)
                    strokes_tracked[name] = (l_mob, None)
                    two_h_items.append(f"{name} (locus)")
                    geometry_for_overlap.append(l_mob)
                    lbl_text = act.get("label")
                    if lbl_text and act.get("label_at"):
                        lbl_mob = make_text(
                            str(lbl_text),
                            font_size=int(tok["locus"]["label_font_size"]),
                            color=str(tok["locus"]["label_color"]),
                        ).move_to(mm_pt(float(act["label_at"][0]), float(act["label_at"][1])))
                        reg_label(str(lbl_text), lbl_mob)
                        self.play(Write(lbl_mob), run_time=0.35)

                elif op == "polyline":
                    roller.fade_out(run_time=0.35)
                    name = str(act["name"])
                    pts = [mm_pt(float(p[0]), float(p[1])) for p in act["points"]]
                    if act.get("closed", False) and len(pts) >= 2:
                        pts = [*pts, pts[0]]
                    cls = str(act.get("class", "two_h"))
                    if cls == "hb":
                        s_col, s_w = str(col["hb"]), float(sw["hb"])
                    elif cls == "hidden":
                        s_col, s_w = str(col["hidden"]), float(sw["hidden_dashed"])
                    else:
                        s_col, s_w = str(col["two_h"]), float(sw["two_h"])
                    curve_mob = VMobject().set_points_as_corners(pts).set_stroke(color=s_col, width=s_w)
                    if cls == "hb":
                        curve_mob.set_z_index(2)
                        hb_items.append(f"{name} ({s_w}, {s_col})")
                    else:
                        two_h_items.append(f"{name} (curve)")
                    draw_active_stroke(self, curve_mob, s_col, s_w, run_time=0.65, settle_time=0.20)
                    strokes_tracked[name] = (curve_mob, None)
                    geometry_for_overlap.append(curve_mob)

                elif op == "text":
                    name = str(act["name"])
                    txt_str = str(act["text"])
                    f_sz = int(fs["xy_label"]) if name in ("X", "Y") else int(fs["point_label"])
                    t_mob = make_text(txt_str, font_size=f_sz).move_to(mm_pt(float(act["at"][0]), float(act["at"][1])))
                    reg_label(name, t_mob)
                    self.play(Write(t_mob), run_time=0.35)

                else:
                    raise ValueError(f"Unsupported op {op!r} in Ex5PlaneScene ({verified['id']}/{frame_id})")

            if frame_id == "B7":
                roller.fade_out(run_time=0.35)
                avoid = [*geometry_for_overlap, *(lbl for _, lbl in labels_tracked)]
                result_group, result_txt, result_box_corner = build_result_card(verified, scale, avoid)
                result_group_ref[0] = result_group
                reg_label("RESULT", result_txt)
                self.play(FadeIn(result_group), run_time=0.65)

            _close_open_compass()
            roller.fade_out(run_time=0.35)
            mid_qc.check_hold_clean(roller.active, strokes_tracked, exported_dots, labels_tracked, step_id=frame_id, stage="hold")
            t_draw_end = float(self.time)
            mid_qc.finalize_step_mid_draw(frame_id, t_draw_start, t_draw_end)
            hold = beat_hold(frame_id, text=step_text)
            self.wait(hold)
            record_beat(frame_id, max(0.0, float(self.time) - t_step_start - hold), hold)

            if idx == stop_idx:
                _run_qc(stop_at)
                write_beat_timestamps(out_dir, verified["id"], beats)
                _write_transfers()
                mid_qc.write_pacing_report(out_dir, verified["id"], beats, fail_on_behind_card=True)
                if env_stop:
                    return

        play_ending_slides(
            self,
            verified,
            step_mgr,
            stop_at,
            record_beat,
            on_stop_qc=lambda tag: (
                _run_qc(tag),
                write_beat_timestamps(out_dir, verified["id"], beats),
                _write_transfers(),
                mid_qc.write_pacing_report(out_dir, verified["id"], beats, fail_on_behind_card=True),
            ),
        )
        write_beat_timestamps(out_dir, verified["id"], beats)
        _write_transfers()
        mid_qc.write_pacing_report(out_dir, verified["id"], beats, fail_on_behind_card=True)
