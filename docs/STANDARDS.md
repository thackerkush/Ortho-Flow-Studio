# OrthoFlow Studio — Current Visual & Pack Standards (Q6 Working Spec)
Machine-readable tokens live in `.agent/skills/orthoflow/core/style_tokens.json` (`tokens`) and `.agent/skills/orthoflow/core/render_profiles.json` (`profiles`). All scene code reads them instead of duplicating constants.

## 1. Layout, Projection, Fonts & Timings
- First Angle projection (`FV` above `XY`, `TV` below `XY`; behind VP → `TV` plots ABOVE `XY`; below HP → `FV` plots BELOW `XY`; point on a plane `z = 0` or `y = 0` sits ON `XY` with no zero dimension). Cairo renderer only (`colors.sheet_bg` `#FFFFFF`); upright `font.family` via Manim `Text` only (`font.latex_allowed=false`, `font.italics_allowed=false`, sizes in `font.sizes`).
- Sheet transform: `xy_y` vertically centers `[ymin, ymax]`; `x0` uses `layout.x0_compact` when `xmax <= layout.xmax_wide_threshold_mm` else `layout.x0_wide`. `scale = verified.layout.scale_units_per_mm_max`.
- Limits: `<= timings.max_simultaneous_animations`, `run_time <= timings.max_run_time`, code wait holds per beat (`0.9–1.2 s` construction, `2.0 s` final `B7`, `3.2/2.8/2.2 s` end slides); clearances `>= layout.label_clearance_min_mm` (label-label and label-stroke) and `0` semantic violations in `qc_report_<frame>.json`.

## 2. Line Weights, Colors, Loci & Points
- **Line classes (`colors`, `strokes`):** `HB` (`a'b'`, `ab`) **only at `B7`**; `XY` (`colors.xy`, `strokes.xy`, span `[layout.xy_min_x_mm, max(xy_max_x_min_mm, xmax+xy_max_x_extra_mm)]`); `2H` continuous construction/projectors/aligned dims/unlabelled compass arcs (`colors.two_h`, `strokes.two_h`); `Locus of <p'>` / `Locus of <p>` dash-dot (`locus.*`), label placed `RIGHT` of `locus_max_x` (`locus.label_gap_mm`); hidden lines medium dashed (`colors.hidden`, `strokes.hidden_dashed`).
- **Active stroke highlight:** Strokes flash `colors.active_highlight` (`locus_highlight` for loci/compass) at `+strokes.active_highlight_delta` during `Create`, then settle to canonical colors before step exit.
- **Distinct point dots:** `make_point_dot` uses `colors.points.*` (`a_ref`, `tl_endpoints`, `aux_feet`, `b_solved`, `a_final`) with `strokes.point_rim*` (`radii.dot_*`) at `layout.scene_z_order.dots` (`6`, strictly above all line ends).

## 3. Angle Arcs & View Labels (No Leaders)
- **Deterministic staggered role radii:** `θ=20 mm`, `φ=26 mm` (`colors.angle`), `α=36 mm`, `β=42 mm` (`colors.accent`), with `arc_stagger_step_mm=6.0` and `arc_arc_min_gap_mm=4.0`. Every active angle-arc pair (`>= 50` sampled pts/arc, including concentric arcs) must maintain `arc_arc_gap >= 4.0 mm`; if base radii violate `arc_arc_gap`, stagger step increases (logged, max `10.0 mm`).
- **Label placement (`angles.no_leaders=true`):** Angle labels default to `"θ=30°"` and fall back to `"θ"` only when `< 2.0 mm` clearance forces it (logged per `label`, `problem_id`). `label_side`: label center must lie on the same side of the arc's baseline ray as the sweep or within `±8°` wedge extension; prefers bisector at `r + 5 mm`. `label_arc_distance`: `<= 9.0 mm` to own arc and strictly closer to own arc than any other; zero leaders, `>= 2.0 mm` clearance. `FV`/`TV`/`TL` placed at `B7`.

## 4. Virtual Instruments (`scenes/assets/*.svg`)
- **Roller scale (`adtw_roller_scale.svg`):** Curved-corner trapezoid body; graduated `0..max(instruments.roller_length_mm, vertical_span + scale_margin_mm)` mm so long vertical end-projectors (`b'↔b`) fit; placed with `layout.roller_edge_gap` perpendicular offset so lines stay visible; glides via `Transform`, parks scaled (`instruments.roller_park_scale`) bottom-left (`B5`), fades out at `B7`.
- **Protractor (`adtw_protractor.svg`):** Radius `radii.protractor_default` centered at `a'`/`a`; draws rim tick + short ray at `θ`/`φ` directly on rim before fading as roller glides in.
- **Compass (`adtw_compass_*_arm.svg`) & French curve (`adtw_french_curve.svg`):** Rigid 2-arm hinge (no inner crossbar/floating rect); French curve SVG staged for Curves unit.

## 5. Cards, Result Format, Frame Sequence & 3-Slide Ending
- **Intro:** Title + wrapped `problem_text` card (`card_presets.question`) + `Given` card -> fade Title/Question, dock `Given` top-left (`card_presets.given`), reveal `Step` card (`card_presets.step`, 1 detailed step `STEP k of N` at a time).
- **Result card (`B7` only):** Appears **only after all steps complete**, corner `DOWN+RIGHT` (`DOWN+LEFT` on overlap; `card_presets.result`). `format_result_lines` outputs `verified["result_lines"]` as data, normalizing paired `"b: ..."` space-point lines to uppercase `"B: <z> mm above HP,"` + `"   <y> mm in front of VP"` (`result_format`).
- **Implemented `Ex4LineScene` steps:** `B1` (`XY`) -> `B2` (end-A projector, `a'`, `a`, dims `dim_offset_a_mm`) -> `B3-θ` (`ref_ap`, protractor + TL `b1'`) / `B3-TV` (`ref_a`, `b1` at TV with dim, `proj_b1`, protractor `θ` at `a'` to `b1'`, no pre-B7 TL dim) -> `B3-φ` (`ref_a`, protractor + ray to `b2`) -> `B4` (fade step dims, draw loci) -> `B5` (project missing baseline feet, park roller, compass arcs) -> `B6` (`b'`, `b`, end projector, faint views) -> `B7` (HB `FV`/`TV`, `α`/`β`, `FV`/`TV`/`TL` tags, `RESULT`).
- **3-Slide Ending (`STOP_AT` unset):** Full `#FFFFFF` backdrop (`layout.backdrop_width x height`, `scene_z_order.backdrop`) -> **Slide A** (2-column unabbreviated `full_step_records`, `card_presets.summary_card`) -> **Slide B** (split `GIVEN | RESULT`, `card_presets.slide_b`) -> **Slide C** (remove `steps_box` & content behind backdrop, fade backdrop out to reveal clean final figure).
- **Render profiles (`profiles`):** Keyframe/draft `360p15` (`640x360`, 15 fps; static PNGs via `-r 640,360 --fps 15 -s`, legacy `-ql` forbidden); Final `1080p30` (`1920x1080`, 30 fps); Cairo + CPU `libx264`; sequential renders (`profiles.one_parallel_render_max=1`).

## 6. Route Coverage (`Ex4LineScene` vs `docs/frames_extension.md`)
| Route | Frame Path | Scene Status |
|---|---|---|
| `TL_THETA_PHI` (Q6, Q12) | `B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7` | Implemented (`Ex4LineScene`) |
| `TL_TV_FV` (Q7) | `B1 → B2 → B3-T1 → B3-T2 → B4 → B5 → B6 → B7` | Pending (`B3-T1`, `B3-T2`) |
| `TL_FV_BZ` (Q8) | `B1 → B2 → B3-T2 → B4 → B5 → B6 → B3-θ → B7` | Pending (`B3-T2`, post-B6 `B3-θ`) |
| `ENDPROJ_POS` (Q9) | `B1 → B2 → B4 → B5 → B6 → B3-θ → B3-φ → B7 → B8` | Pending (post-B6 `B3-θ/φ`, `B8`) |
| `TL_THETA_BETA` (Q10) | `B1 → B2 → B3-θ → B4 → B3-β → B6 → B3-φ → B7` | Pending (`B3-β`, post-B6 `B3-φ`) |
| `ENDPROJ_PHI` (Q11) | `B1 → B2 → B4 → B3-φ → B5 → B6 → B3-θ → B7 → B8` | Pending (order, post-B6 `B3-θ`, `B8`) |
| `ALPHA_BETA_FV` (Q13) | `B1 → B2 → B3-α → B3-β → B4 → B5 → B6 → B3-θ → B3-φ → B7` | Pending (`B3-α`, `B3-β`, post-B6 `B3-θ/φ`) |
| `TV_THETA_PHI` (Q14) | `B1 → B2 → B3-TV → B3-φ → B4 → B5 → B6 → B7` | Implemented (`Ex4LineScene`) |
| `ENDPROJ_FV_THETA` (Q15) | `B1 → B2 → B3-θ → B4 → B5 → B3-φ → B7` | Pending (`B2` variant, order) |
| `TL_FV_ALPHA` (Q16) | `B1 → B2 → B3-α → B3-T2 → B4 → B5 → B6 → B3-θ → B7` | Pending (`B3-α`, `B3-T2`, post-B6 `B3-θ`) |
| `PHI_TV_BY` (Q17) | `B1 → B2 → B3-φ → B4 → B5 → B6 → B3-θ → B7` | Pending (order, TV radius, post-B6 `B3-θ`) |

## 7. Pack Schema (`problems/ex4/qNN/`, `schema_version` `"1.0"`)
- **`verified.json` fields read by `ex4_line_scene.py`:**
  - `schema_version?: str` (default `"1.0"`), `id: str`, `exercise: str`, `question: int`, `ends: list[str]` (default `["a","b"]`), `problem_text: str`, `frame_path: list[str]` (step IDs).
  - `layout: {scale_units_per_mm_max: float (units/mm), extent_mm: {xmax: float, ymin: float, ymax: float} (mm)}`.
  - `given: {TL?: float, theta?: float, phi?: float, FV?: float, TV?: float, A?: {z: float, y: float}}` (mm/deg; builds `Given` card).
  - `derived: dict[str, float]` (`TL`, `theta`, `phi`, `alpha`, `beta` in mm/deg; echoed to `actual.json`).
  - `coordinates_mm_xy_relative: dict[str, [float, float]]` (keys `<p1>'`, `<p2>'`, `<p1>`, `<p2>`, `<p2>1'`, `<p2>1`, `<p2>2'`, `<p2>2` in XY-relative mm).
  - `loci: dict[str, {y: float}]` (keys `"Locus of <b'>"`, `"Locus of <b>"` in mm); `arcs: list[{centre: str, from: str, to: str, radius: float}]` (mm).
  - `result_lines: list[str]` (scalar lines e.g. `"FV (a'b') = 56.57 mm"`, `"α = 45.00°"`, plus two `"b: <val> mm ..."` HP/VP lines normalized by `format_result_lines` to `"B: <z>,\n   <y>"`).
  - `faculty_sheet?: dict` (optional handwritten-sheet comparison with `values`, `diffs`, `status`: `MATCH`/`CONFLICT`; informational only — follow `problem_text`, never change geometry to match it).
  - `voiceover?: {file: str, segments: list[{beat: str, start: float, end: float}]}` (optional, currently ignored; reserved per `docs/ROADMAP.md`).
- **`spec.md` & `ref.png`:** `spec.md` provides `1. Given & Required`, `2. Verified Coordinates & Step Order`, and `3. Antigravity Scene Spec`; `ref.png` is the Matplotlib ground-truth plot checked against B7 renders.
