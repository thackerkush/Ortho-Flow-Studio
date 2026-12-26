"""Parameterized Manim CE (Cairo) scene for 102ES Ex.4 projection-of-points problems (Q1–Q5).

Draws strictly from verified.json `steps` and `actions` in list order, computing
no geometry. Uses `layout.origin_units + mm * layout.scale_units_per_mm_max`.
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
    DOWN,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    RIGHT,
    Rectangle,
    Rotate,
    RoundedRectangle,
    Scene,
    Triangle,
    UP,
    VGroup,
    Write,
    config,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orthoflow_engine import (  # noqa: E402
    MidAnimationQC,
    RollerController,
    StepCardManager,
    aabb_to_segments_mm,
    bbox_clearance_units,
    beat_hold,
    build_compass_at,
    build_intro_cards,
    build_result_card,
    draw_active_stroke,
    export_and_qc,
    extract_segments_from_mobject,
    format_given_summary,
    load_tokens,
    make_point_dot,
    make_text,
    play_ending_slides,
    validate_route,
    write_beat_timestamps,
)
from orthoflow_engine.geometry import register_bundled_fonts  # noqa: E402

register_bundled_fonts()
config.renderer = "cairo"
config.background_color = load_tokens()["colors"]["sheet_bg"]

DEFAULT_PROBLEM_PATH = REPO_ROOT / "problems" / "ex4" / "q01" / "verified.json"


def _line_intersection_2d(
    p1: tuple[float, float], p2: tuple[float, float],
    p3: tuple[float, float], p4: tuple[float, float],
) -> tuple[float, float] | None:
    """Return 2D intersection of infinite lines (p1,p2) and (p3,p4), or None if parallel."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-9:
        return None
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


def _build_dim_no_ext(
    mm_pt,
    scale: float,
    p1_mm: tuple[float, float],
    p2_mm: tuple[float, float],
    label_text: str,
    existing_segs: list[tuple[float, float, float, float]],
    existing_labels: list[tuple[str, object]],
    existing_dots: dict[str, object],
    ui_cards: list[object],
    dim_name: str = "",
) -> tuple[VGroup, object]:
    """Build an aligned BIS SP-46 dim line (no extension lines) with rotated label.

    Vertical dim: text rotated +90 deg, just LEFT of its own line.
    Horizontal dim: text at 0 deg, just ABOVE its own line.
    Slides ONLY along the dim line (t) to avoid collisions; never moves further out.
    """
    from orthoflow_engine.qc import _segs_strict_cross

    tok = load_tokens()
    col_2h = str(tok["colors"]["two_h"])
    sw_2h = float(tok["strokes"]["two_h"])
    fs = int(tok["font"]["sizes"]["dim_label"])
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

    # Same rotation rule as geometry.make_aligned_dim
    angle = math.atan2(unit[1], unit[0])
    if angle > math.pi / 2:
        angle -= math.pi
    elif angle <= -math.pi / 2:
        angle += math.pi
    is_vert = abs(unit[1]) >= abs(unit[0])
    side_dir = np.array([-1.0, 0.0, 0.0]) if is_vert else np.array([0.0, 1.0, 0.0])

    lbl = make_text(label_text, font_size=fs, color=str(tok["colors"]["text"]))
    lbl.rotate(angle)
    half_perp = (lbl.width * 0.5) if is_vert else (lbl.height * 0.5)
    # Tight fixed offset just outside 2.0 mm clearance — never push further out
    fixed_off_u = half_perp + 2.15 * scale

    own_segs = extract_segments_from_mobject(dim_g)
    all_segs = list(existing_segs) + own_segs
    t_vals = (0.50, 0.56, 0.44, 0.64, 0.36, 0.72, 0.28, 0.80, 0.20, 0.88, 0.12)
    best_anchor = 0.5 * (a + b)
    best_pos = best_anchor + side_dir * fixed_off_u
    best_ok = False
    for t_val in t_vals:
        anchor = a + vec * t_val
        cand_pos = anchor + side_dir * fixed_off_u
        lbl.move_to(cand_pos)
        cp = lbl.get_center()
        if abs(cp[0]) + lbl.width * 0.5 > 6.7 or abs(cp[1]) + lbl.height * 0.5 > 3.7:
            continue
        if any(_segs_strict_cross(float(cp[0]), float(cp[1]), float(anchor[0]), float(anchor[1]), *s) for s in existing_segs):
            continue
        if aabb_to_segments_mm(lbl, all_segs, scale) < 2.0:
            continue
        if any(bbox_clearance_units(lbl, om) / scale < 2.0 for _, om in existing_labels):
            continue
        if any(bbox_clearance_units(lbl, dm) / scale < 2.0 for dm in existing_dots.values()):
            continue
        if any(cm is not None and bbox_clearance_units(lbl, cm) / scale < 2.0 for cm in ui_cards):
            continue
        best_anchor = anchor
        best_pos = cand_pos
        best_ok = True
        break
    lbl.move_to(best_pos)
    lbl._orthoflow_dim_is_vert = is_vert  # type: ignore[attr-defined]
    lbl._orthoflow_dim_angle_deg = round(math.degrees(angle), 2)  # type: ignore[attr-defined]
    lbl._orthoflow_dim_anchor = (float(best_anchor[0]), float(best_anchor[1]))  # type: ignore[attr-defined]
    lbl._orthoflow_dim_name = dim_name  # type: ignore[attr-defined]
    return dim_g, lbl


def _build_quadrant_inset(dot_dir: list[float], highlight: list[str], tok: dict) -> VGroup:
    """Build small HP/VP end-view inset positioned at bottom-left.

    VP vertical, HP horizontal, 'FRONT' on the right.
    Quadrants: I top-right, II top-left, III bottom-left, IV bottom-right.
    """
    col = tok["colors"]
    # Keep inset strictly above instruments (10..12) and below cards (16..17) / backdrop (20)
    z_inset_bg = int(tok["layout"]["scene_z_order"].get("inset", 13))
    q_size = 0.72
    pad_x = 0.30
    pad_y = 0.24
    half_w = q_size + pad_x + 0.34
    half_h = q_size + pad_y

    card = RoundedRectangle(
        corner_radius=0.08,
        width=2.0 * half_w,
        height=2.0 * half_h,
        stroke_width=1.2,
        stroke_color=str(col["two_h"]),
        fill_color=str(col["sheet_bg"]),
        fill_opacity=1.0,
    )
    origin = np.array([-0.18, 0.0, 0.0])
    quad_centers = {
        "I": origin + np.array([q_size * 0.5, q_size * 0.5, 0.0]),
        "II": origin + np.array([-q_size * 0.5, q_size * 0.5, 0.0]),
        "III": origin + np.array([-q_size * 0.5, -q_size * 0.5, 0.0]),
        "IV": origin + np.array([q_size * 0.5, -q_size * 0.5, 0.0]),
    }

    highlights = VGroup()
    for q_name in highlight:
        if q_name in quad_centers:
            highlights.add(
                Rectangle(
                    width=q_size,
                    height=q_size,
                    stroke_width=0.0,
                    fill_color=str(col["accent"]),
                    fill_opacity=0.20,
                ).move_to(quad_centers[q_name])
            )

    hp_line = Line(origin + LEFT * q_size, origin + RIGHT * q_size, stroke_width=2.0, color=str(col["xy"]))
    vp_line = Line(origin + DOWN * q_size, origin + UP * q_size, stroke_width=2.0, color=str(col["xy"]))

    q_labels = VGroup()
    corner_offsets = {
        "I": np.array([q_size * 0.78, q_size * 0.78, 0.0]),
        "II": np.array([-q_size * 0.78, q_size * 0.78, 0.0]),
        "III": np.array([-q_size * 0.78, -q_size * 0.78, 0.0]),
        "IV": np.array([q_size * 0.78, -q_size * 0.78, 0.0]),
    }
    for q_name, qc_off in corner_offsets.items():
        q_labels.add(make_text(q_name, font_size=10, color=str(col["view_tl"])).move_to(origin + qc_off))

    vp_lbl = make_text("VP", font_size=10, color=str(col["hb"])).next_to(vp_line.get_top(), UP, buff=0.04)
    hp_lbl = make_text("HP", font_size=10, color=str(col["hb"])).next_to(hp_line.get_left(), LEFT, buff=0.05)
    front_lbl = make_text("FRONT", font_size=10, color=str(col["accent"])).next_to(hp_line.get_right(), RIGHT, buff=0.06)

    dx, dy = float(dot_dir[0]), float(dot_dir[1])
    pt_pos = origin + np.array([dx * q_size * 0.42, dy * q_size * 0.42, 0.0])
    dot_mob = make_point_dot(pt_pos, str(col["points"]["tl_endpoints"]), radius=0.052, stroke_width=2.0)

    card.set_z_index(z_inset_bg)
    highlights.set_z_index(z_inset_bg + 1)
    for fg in (hp_line, vp_line, q_labels, vp_lbl, hp_lbl, front_lbl, dot_mob):
        fg.set_z_index(z_inset_bg + 2)
    inset = VGroup(card, highlights, hp_line, vp_line, q_labels, vp_lbl, hp_lbl, front_lbl, dot_mob)
    inset.z_index = z_inset_bg
    inset.to_corner(DOWN + LEFT, buff=float(tok["layout"]["card_corner_buff"]))
    return inset


def _place_dot_label_beside(
    label_str: str,
    dot_pos: np.ndarray,
    mm_pt,
    scale: float,
    all_segs: list[tuple[float, float, float, float]],
    labels_tracked: list[tuple[str, object]],
    exported_dots: dict[str, object],
    ui_cards: list[object],
    fs_pt: int,
) -> object:
    """Place a point label neatly beside its dot with >= 2 mm clearance and <= 10 mm edge distance."""
    # Try compact right/left/above-right/below-right candidates first
    candidates_mm = (
        (6.0, 0.0), (5.5, 4.0), (5.5, -4.0), (-6.0, 0.0), (-5.5, 4.0), (-5.5, -4.0),
        (0.0, 6.0), (0.0, -6.0), (7.5, 3.0), (7.5, -3.0), (-7.5, 3.0), (-7.5, -3.0),
        (4.5, 6.5), (4.5, -6.5), (-4.5, 6.5), (-4.5, -6.5), (9.0, 0.0), (-9.0, 0.0),
        (9.0, 4.5), (9.0, -4.5), (-9.0, 4.5), (-9.0, -4.5),
    )
    lbl = make_text(label_str, font_size=fs_pt)
    chosen = dot_pos + np.array([6.0 * scale, 0.0, 0.0])
    for ox_mm, oy_mm in candidates_mm:
        pos = dot_pos + np.array([ox_mm * scale, oy_mm * scale, 0.0])
        lbl.move_to(pos)
        cp = lbl.get_center()
        if abs(cp[0]) + lbl.width * 0.5 > 6.7 or abs(cp[1]) + lbl.height * 0.5 > 3.7:
            continue
        if aabb_to_segments_mm(lbl, all_segs, scale) < 2.0:
            continue
        if any(bbox_clearance_units(lbl, om) / scale < 2.0 for _, om in labels_tracked):
            continue
        if any(bbox_clearance_units(lbl, dm) / scale < 2.0 for dm in exported_dots.values()):
            continue
        if any(cm is not None and bbox_clearance_units(lbl, cm) / scale < 2.0 for cm in ui_cards):
            continue
        chosen = pos
        break
    return lbl.move_to(chosen)


class Ex4PointScene(Scene):
    """Action-driven First-Angle projection-of-points scene reading verified.json."""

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

        steps_all = json.loads((REPO_ROOT / "tools" / "step_text" / "ex4_steps.json").read_text(encoding="utf-8"))
        q_key = verified["id"].removeprefix("ex4_")
        q_steps = steps_all[q_key]

        # Exact transform specified by the points pack (never compute_sheet_transform)
        scale = float(verified["layout"]["scale_units_per_mm_max"])
        ox, oy = (float(v) for v in verified["layout"]["origin_units"])

        def mm_pt(x_mm: float, y_mm: float) -> np.ndarray:
            return np.array([ox + x_mm * scale, oy + y_mm * scale, 0.0])

        def pt_to_mm(pt_scene: np.ndarray) -> tuple[float, float]:
            return (float((pt_scene[0] - ox) / scale), float((pt_scene[1] - oy) / scale))

        steps: list[dict] = list(verified["steps"])
        frame_path = [str(s["id"]) for s in steps]
        valid_stops = frame_path + ["SLIDE_A", "SLIDE_B", "SLIDE_C"]
        env_stop = os.environ.get("STOP_AT", "").strip()
        stop_at = env_stop or frame_path[-1]
        if stop_at not in valid_stops:
            raise ValueError(f"Invalid STOP_AT={env_stop!r}; expected one of {valid_stops}")
        stop_idx = frame_path.index(stop_at) if stop_at in frame_path else -1

        out_dir = Path(os.environ.get("OUT_DIR") or (REPO_ROOT / "scenes" / "phase_1_lines_and_points" / verified["id"]))
        out_dir.mkdir(parents=True, exist_ok=True)

        extent = verified["layout"]["extent_mm"]
        vspan = float(extent["ymax"]) - float(extent["ymin"])

        labels_tracked: list[tuple[str, object]] = []
        strokes_tracked: dict[str, tuple[object, str | None]] = {}
        exported_dots: dict[str, object] = {}
        drawn_lines_scene: dict[str, tuple[tuple[float, float], tuple[float, float]]] = {}
        two_h_items: list[str] = []
        hb_items: list[str] = []
        geometry_for_overlap: list[object] = []
        result_box_corner = "none"
        result_group_ref: list[object | None] = [None]
        active_inset: VGroup | None = None
        beats: list[dict[str, object]] = []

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

        reg_label = lambda name, mob: (labels_tracked.append((name, mob)), mob)[1]
        unreg_label = lambda name: labels_tracked.__setitem__(slice(None), [(n, obj) for n, obj in labels_tracked if n != name])

        title_lbl, q_card, given_intro, given_txt = build_intro_cards(verified)

        def _ui_cards_now() -> list[tuple[str, object]]:
            cards: list[tuple[str, object]] = [("Given", given_intro), ("STEPS", step_mgr.box)]
            if step_mgr.content_mob is not None:
                cards.append(("STEPS_TEXT", step_mgr.content_mob))
            if result_group_ref[0] is not None:
                cards.append(("RESULT", result_group_ref[0]))
            if active_inset is not None:
                cards.append(("INSET", active_inset))
            return cards

        mid_qc = MidAnimationQC(self, _ui_cards_now)
        roller = RollerController(self, scale, vspan, mid_qc=mid_qc)
        step_mgr = StepCardManager(self, len(steps), reg_label, unreg_label, mid_qc=mid_qc)
        t_q0 = float(self.time)
        q_hold = beat_hold("INTRO_QUESTION", text=verified["problem_text"])
        self.play(Write(title_lbl), FadeIn(q_card), run_time=1.0)
        self.wait(q_hold)
        record_beat("INTRO_QUESTION", float(self.time) - t_q0 - q_hold, q_hold)
        t_g0 = float(self.time)
        g_hold = beat_hold("INTRO_GIVEN", text=format_given_summary(verified))
        self.play(FadeIn(given_intro), run_time=0.8)
        self.wait(g_hold)
        record_beat("INTRO_GIVEN", float(self.time) - t_g0 - g_hold, g_hold)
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

        def _build_actual_dots() -> dict[str, object]:
            """Include drawn XY/X1Y1 intersection point 'O' if listed in coordinates_mm_xy_relative."""
            out = dict(exported_dots)
            coords = verified["coordinates_mm_xy_relative"]
            if "O" in coords and "O" not in out and "XY" in drawn_lines_scene and "X1Y1" in drawn_lines_scene:
                inter = _line_intersection_2d(*drawn_lines_scene["XY"], *drawn_lines_scene["X1Y1"])
                if inter is not None:
                    out["O"] = make_point_dot(np.array([inter[0], inter[1], 0.0]), str(col["points"]["aux_feet"]))
            return out

        def _run_qc(tag: str) -> None:
            actual_dots = _build_actual_dots()
            export_and_qc(
                verified, tag, out_dir, scale, pt_to_mm,
                actual_dots, labels_tracked, strokes_tracked,
                {}, hb_items, two_h_items, [], [],
                result_box_corner, [], roller.active, _ui_cards_now(), 0.0,
            )

        # Precompute ALL line/dim/arc segments across all steps so labels never block future strokes
        future_segs: list[tuple[float, float, float, float]] = []
        for _st in steps:
            for _a in _st["actions"]:
                _op = _a["op"]
                if _op in ("line", "dim"):
                    _p1 = mm_pt(*_a["from"])
                    _p2 = mm_pt(*_a["to"])
                    future_segs.append((float(_p1[0]), float(_p1[1]), float(_p2[0]), float(_p2[1])))
                elif _op == "arc":
                    _cp = mm_pt(*_a["centre"])
                    _ru = float(_a["radius"]) * scale
                    _sr = math.radians(float(_a["start_deg"]))
                    _sw = math.radians(float(_a["end_deg"]) - float(_a["start_deg"]))
                    _n = 36
                    _pts = [(_cp[0] + _ru * math.cos(_sr + _sw * i / _n), _cp[1] + _ru * math.sin(_sr + _sw * i / _n)) for i in range(_n + 1)]
                    for i in range(_n):
                        future_segs.append((float(_pts[i][0]), float(_pts[i][1]), float(_pts[i + 1][0]), float(_pts[i + 1][1])))

        for idx, step in enumerate(steps):
            step_num = idx + 1
            frame_id = str(step["id"])
            step_text = q_steps[frame_id]  # strict lookup, no fallback

            t_step_start = float(self.time)
            roller.fade_out(run_time=0.35)
            mid_qc.check_hold_clean(roller.active, strokes_tracked, exported_dots, labels_tracked, step_id=frame_id, stage="pre_step_change")

            step_mgr.show_step(step_num, step_text, step_id=frame_id)
            t_draw_start = float(self.time)
            step_anim_t = 0.0

            for act in step["actions"]:
                op = act["op"]
                if op == "line":
                    name = str(act["name"])
                    cls = str(act.get("class", "two_h"))
                    if cls == "xy":
                        s_col, s_w = str(col["xy"]), float(sw["xy"])
                    elif cls == "two_h":
                        s_col, s_w = str(col["two_h"]), float(sw["two_h"])
                    else:
                        raise ValueError(f"Unsupported line class {cls!r} in Ex4PointScene ({name})")
                    p_start = mm_pt(*act["from"])
                    p_end = mm_pt(*act["to"])
                    line_mob = Line(p_start, p_end, stroke_width=s_w, color=s_col)
                    if act.get("tool") == "roller" and frame_id != "B7":
                        is_vert = abs(p_end[1] - p_start[1]) > abs(p_end[0] - p_start[0])
                        roller.move(roller.pose(p_start, p_end, flip_side=not is_vert, zero_at_start=False), run_time=0.55)
                        step_anim_t += 0.55
                    draw_active_stroke(self, line_mob, s_col, s_w, run_time=0.65, settle_time=0.30)
                    step_anim_t += 0.95
                    if roller.active is not None:
                        self.play(FadeOut(roller.active), run_time=0.35)
                        roller.active = None
                        step_anim_t += 0.35
                    strokes_tracked[name] = (line_mob, None)
                    drawn_lines_scene[name] = ((float(p_start[0]), float(p_start[1])), (float(p_end[0]), float(p_end[1])))
                    two_h_items.append(f"{name} ({s_w}, {s_col})")
                    geometry_for_overlap.append(line_mob)

                elif op == "dot":
                    name = str(act["name"])
                    lbl_str = str(act.get("label", name))
                    c_key = str(act.get("color", "b_solved"))
                    dot_col = str(col["points"][c_key])
                    dot_pos = mm_pt(*act["at"])
                    dot_mob = make_point_dot(dot_pos, dot_col)
                    exported_dots[name] = dot_mob
                    all_segs = list(future_segs) + [s for sm, _ in strokes_tracked.values() for s in extract_segments_from_mobject(sm)]
                    lbl_mob = _place_dot_label_beside(
                        lbl_str, dot_pos, mm_pt, scale, all_segs,
                        labels_tracked, exported_dots, [c for _, c in _ui_cards_now()],
                        int(fs["point_label"]),
                    )
                    reg_label(name, lbl_mob)
                    geometry_for_overlap.append(dot_mob)
                    self.play(FadeIn(dot_mob), Write(lbl_mob), run_time=0.5)
                    step_anim_t += 0.5

                elif op == "dim":
                    name = str(act["name"])
                    all_segs = list(future_segs) + [s for sm, _ in strokes_tracked.values() for s in extract_segments_from_mobject(sm)]
                    dim_g, dim_lbl = _build_dim_no_ext(
                        mm_pt, scale, tuple(act["from"]), tuple(act["to"]), str(act["text"]),
                        all_segs, labels_tracked, exported_dots, [c for _, c in _ui_cards_now()],
                        dim_name=name,
                    )
                    strokes_tracked[name] = (dim_g, None)
                    reg_label(name, dim_lbl)
                    two_h_items.append(f"{name} (dim)")
                    geometry_for_overlap.append(dim_g)
                    self.play(Create(dim_g), FadeIn(dim_lbl), run_time=0.6)
                    step_anim_t += 0.6

                elif op == "arc":
                    name = str(act["name"])
                    piv = mm_pt(*act["centre"])
                    r_u = float(act["radius"]) * scale
                    start_rad = math.radians(float(act["start_deg"]))
                    sweep_rad = math.radians(float(act["end_deg"]) - float(act["start_deg"]))
                    s_col, s_w = str(col["two_h"]), float(sw["two_h"])
                    arc_mob = Arc(
                        radius=r_u, start_angle=start_rad, angle=sweep_rad,
                        arc_center=piv, stroke_width=s_w + float(sw["active_highlight_delta"]),
                        color=str(col["locus_highlight"]),
                    )
                    frm = piv + r_u * np.array([math.cos(start_rad), math.sin(start_rad), 0.0])
                    if roller.active is not None:
                        roller.park(run_time=0.45)
                        step_anim_t += 0.45
                    comp = build_compass_at(piv, frm).set_z_index(int(z_ord["rim_compass"]))
                    mid_qc.check_compass_sweep(comp, piv, sweep_rad)
                    t_c0 = float(self.time)
                    self.play(FadeIn(comp), run_time=0.4)
                    self.play(Rotate(comp, angle=sweep_rad, about_point=piv), Create(arc_mob), run_time=0.95)
                    mid_qc.note_instrument_draw(t_c0 + 0.4, t_c0 + 1.35)
                    self.play(arc_mob.animate.set_stroke(color=s_col, width=s_w), FadeOut(comp), run_time=0.35)
                    step_anim_t += 1.7
                    strokes_tracked[name] = (arc_mob, None)
                    two_h_items.append(f"{name} (arc 2H)")
                    geometry_for_overlap.append(arc_mob)

                elif op == "text":
                    name = str(act["name"])
                    txt_str = str(act["text"])
                    f_sz = int(fs["xy_label"]) if name in ("X", "Y", "X1", "Y1") else int(fs["point_label"])
                    t_pos = mm_pt(*act["at"])
                    t_mob = make_text(txt_str, font_size=f_sz).move_to(t_pos)
                    if name == "X" and "XY" in strokes_tracked:
                        t_mob.next_to(strokes_tracked["XY"][0].get_start(), LEFT, buff=max(0.14, 2.2 * scale))
                    elif name == "Y" and "XY" in strokes_tracked:
                        t_mob.next_to(strokes_tracked["XY"][0].get_end(), RIGHT, buff=max(0.14, 2.2 * scale))
                    elif name == "X1" and "X1Y1" in strokes_tracked:
                        t_mob.next_to(strokes_tracked["X1Y1"][0].get_start(), UP, buff=max(0.14, 2.2 * scale))
                    elif name == "Y1" and "X1Y1" in strokes_tracked:
                        t_mob.next_to(strokes_tracked["X1Y1"][0].get_end(), DOWN, buff=max(0.14, 2.2 * scale))
                    else:
                        all_segs = [s for sm, _ in strokes_tracked.values() for s in extract_segments_from_mobject(sm)]
                        if all_segs and aabb_to_segments_mm(t_mob, all_segs, scale) < 2.0:
                            base = t_pos.copy()
                            for dx_m, dy_m in ((0, 0), (-2, 2), (2, 2), (-2, -2), (2, -2), (-4, 4), (4, 4), (0, -4), (0, 4), (-5, 0), (5, 0)):
                                cand = base + np.array([dx_m * scale, dy_m * scale, 0.0])
                                t_mob.move_to(cand)
                                if aabb_to_segments_mm(t_mob, all_segs, scale) >= 2.0 and all(bbox_clearance_units(t_mob, om) / scale >= 2.0 for _, om in labels_tracked):
                                    break
                    reg_label(name, t_mob)
                    self.play(Write(t_mob), run_time=0.4)
                    step_anim_t += 0.4

                elif op == "inset":
                    new_inset = _build_quadrant_inset(act["dot"], act.get("highlight", []), tok)
                    if active_inset is not None:
                        self.play(FadeOut(active_inset), FadeIn(new_inset), run_time=0.55)
                    else:
                        self.play(FadeIn(new_inset), run_time=0.55)
                    active_inset = new_inset
                    step_anim_t += 0.55

                else:
                    raise ValueError(f"Unsupported op {op!r} in Ex4PointScene ({verified['id']}/{frame_id})")

            if frame_id == "B7":
                avoid = [*geometry_for_overlap, *(lbl for _, lbl in labels_tracked)]
                if active_inset is not None:
                    avoid.append(active_inset)
                result_group, result_txt, result_box_corner = build_result_card(verified, scale, avoid)
                # Ensure RESULT never overlaps the bottom-left inset
                if active_inset is not None and bbox_clearance_units(result_group, active_inset) < 0.0:
                    result_group.to_corner(DOWN + RIGHT, buff=float(tok["card_presets"]["result"]["buff"]))
                    result_box_corner = "bottom-right"
                result_group_ref[0] = result_group
                reg_label("RESULT", result_txt)
                self.play(FadeIn(result_group), run_time=0.7)
                step_anim_t += 0.7

            roller.fade_out(run_time=0.35)
            mid_qc.check_hold_clean(roller.active, strokes_tracked, exported_dots, labels_tracked, step_id=frame_id, stage="hold")
            t_draw_end = float(self.time)
            mid_qc.finalize_step_mid_draw(frame_id, t_draw_start, t_draw_end)
            hold = beat_hold(frame_id, text=step_text)
            self.wait(hold)
            record_beat(frame_id, float(self.time) - t_step_start - hold, hold)

            if idx == stop_idx:
                _run_qc(stop_at)
                write_beat_timestamps(out_dir, verified["id"], beats)
                if env_stop:
                    return

        def _remove_inset_q5() -> None:
            nonlocal active_inset
            if verified["id"] == "ex4_q05" and active_inset is not None:
                self.remove(active_inset)
                active_inset = None

        play_ending_slides(
            self,
            verified,
            step_mgr,
            stop_at,
            record_beat,
            on_stop_qc=lambda tag: (
                _run_qc(tag),
                write_beat_timestamps(out_dir, verified["id"], beats),
                mid_qc.write_pacing_report(out_dir, verified["id"], beats),
            ),
            on_before_slide_c=_remove_inset_q5,
        )
        write_beat_timestamps(out_dir, verified["id"], beats)
        mid_qc.write_pacing_report(out_dir, verified["id"], beats)
