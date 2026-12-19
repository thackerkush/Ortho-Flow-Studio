# OrthoFlow Constraints Reference (Engine & QC Only)

Load this file **only** when editing `orthoflow_engine/`, `scenes/`, or debugging a failed `verify_constraints.py` / `qc.py` run.

## 1. Static Pre-Render Constraints (`tools/verify_constraints.py`)
- **Renderer & Text:** `config.renderer == "cairo"`, `#FFFFFF` sheet background, upright `Arial` `Text` only (`font.latex_allowed == false`, `font.italics_allowed == false`). `MathTex`, `Tex`, `SingleStringMathTex`, `ThreeDScene`, and italics are forbidden.
- **Timings & Concurrency:** `timings.max_simultaneous_animations <= 2`, `run_time <= 1.5 s`, `one_parallel_render_max == 1` for video renders.
- **SVG Assets (`scenes/assets/*.svg`):** Zero `<text>` or `<tspan>` tags; compass SVGs (`adtw_compass_*_arm.svg`) have no inner crossbar `<rect>`.
- **Legacy Render Flags:** Repo-wide scan forbids unmarked `-ql`, `-qm`, `-qh`, `480p`, `720p`, `1080p60`, `240p10` outside frozen archives (`docs/archive/`, `.agent/skills/edg-adtw-core/`) and lines marked `legacy`. Draft = `360p15` (`640x360`, 15 fps); Final = `1080p30` (`1920x1080`, 30 fps).
- **Z-Order Hierarchy (`style_tokens.json`):** `lines_arcs (2) < instruments (8) < dots (12) < halo_labels (14) < locus_labels (16) < cards (20)` (and scene dot `z_index >= 6`).

## 2. Runtime & Geometry QC (`orthoflow_engine/qc.py`)
- **Line Classes & Progressive Darkening:** `HB` (`4.0`, `#0F172A`) ONLY at `B7` (`a'b'`, `ab`); `XY` (`2.0`, `#1E293B`); `2H` continuous (`1.5`, `#64748B`); `Locus of ...` dash-dot (`1.5`, `#B91C1C`); hidden dashed (`3.0`, `#334155`).
- **Instruments:** Roller length `max(140, vertical_span + scale_margin_mm)` with `edge_gap`; rigid 2-arm compass; protractor marks rim tick + ray before fading. Zero bbox overlap (`instrument_overlaps == []`) between active/parked instruments and UI cards, visible labels, or dots; instruments stay inside canvas/drawing zone.
- **Locus Labels Locked:** Placed `RIGHT` of `locus_max_x` with `locus.label_gap_mm` (`4.0 mm`), vertically centered on locus y, color `#B91C1C`. `check_locus_regression` fails if y or gap drifts `> 0.5 mm`.
- **Angle Labels & Arcs (No Leaders):** Precomputed in `core/arc_radii.json` via `tools/solve_arcs.py` (`[14, 50] mm`, `α >= max(30, θ+8)`, `β >= φ+8`, `arc_arc_gap >= 4.0 mm` across active arcs `>= 50` pts/arc; `α`/`β` always drawn at `B7`). Arc end `< 1.5 mm` from foreign line emits WARNING (`1 mm` shift if feasible). **Label text rule:** `=value` ONLY for keys in `verified["given"]` (`angle_label_text`); computed angles symbol-only (`label_text_violations == []`). **Sector containment:** `label_side` requires center inside `[0, sweep] ± 2°` from own vertex; cascade `(a)` full inside sector `[own, next_out]` → `(b)` full inside sector inside `own_arc` → `(c)` given-only symbol inside sector (logged fallback) → `(d)` violation. Keep `>= 2.0 mm` clearance, NO leaders, `label_arc_distance <= 9.0 mm`, `check_angle_semantic == []`.
- **Association Rules (`qc.py`, Line of Sight):** `point_label_association` requires every point label centre `<= 10.0 mm` from its own dot with no non-incident stroke crossing the straight dot→label segment. `segment_tag_association` requires every `FV`/`TV`/`TL` tag centre `<= 10.0 mm` from its own segment's nearest point with no other stroke crossing the straight tag→nearest-point segment.
- **Result Card & 3-Slide Ending:** Result card appears **only at `B7`**, formatting `"B: <z> mm above HP,"` + `"   <y> mm in front of VP"` (uppercase `B`, never `"b:"`). Ending plays `SLIDE_A` -> `SLIDE_B` -> `SLIDE_C`.
