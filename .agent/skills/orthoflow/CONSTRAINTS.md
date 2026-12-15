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
- **Angle Labels (No Leaders):** Staggered arcs (`θ`/`φ` inner `r1=20 mm`, `α`/`β` outer `r2=36 mm`), color + name only, **NO leader pointers or arrows** (`angle_leader_violations == []`). Clearances `>= 2.0 mm` from labels/strokes and outside other angle sectors (`check_angle_semantic`). Full-form default (`"θ=30°"`) falls back to symbol (`"θ"`) only if full form cannot keep `>= 2.0 mm` clearance; every fallback is recorded in `angle_label_fallbacks`.
- **Result Card & 3-Slide Ending:** Result card appears **only at `B7`**, formatting `"B: <z> mm above HP,"` + `"   <y> mm in front of VP"` (uppercase `B`, never `"b:"`). Ending plays `SLIDE_A` -> `SLIDE_B` -> `SLIDE_C`.
