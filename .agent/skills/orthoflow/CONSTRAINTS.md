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
- **Angle Labels & Arcs (No Leaders):** Radii formula `θ=20`, `φ=20+s`, `α=36`, `β=36+s` (`s=6` default, raise up to `10`, else shift `α/β` together in `2 mm` steps); `arc_arc_gap >= 4.0 mm` across active arcs (`>= 50` pts/arc); arc end `< 1.5 mm` from foreign line emits WARNING (avoid via `1 mm` shift if within gap rules). **Label text rule:** `=value` ONLY for keys in `verified["given"]` (`angle_label_text`); computed angles are symbol-only (`label_text_violations == []`). **Placement:** `label_side` within sweep half-plane or `2°` wedge extension; cascade `(a)` full inside wedge band `[own, next_out or +12]` → `(b)` full outer side on baseline sweep side → `(c)` given-only symbol inside wedge (logged fallback) → `(d)` violation. Keep `>= 2.0 mm` clearance, NO leaders, `label_arc_distance <= 9.0 mm` (closer to own arc), `check_angle_semantic == []`.
- **Result Card & 3-Slide Ending:** Result card appears **only at `B7`**, formatting `"B: <z> mm above HP,"` + `"   <y> mm in front of VP"` (uppercase `B`, never `"b:"`). Ending plays `SLIDE_A` -> `SLIDE_B` -> `SLIDE_C`.
