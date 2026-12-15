Archive. Do not read from code.
STATUS: FROZEN v0 (reconstructed strictly from installed pack documents: `docs/ANTIGRAVITY_BRIEF.md`, `docs/frames_extension.md`, `README.md`, `problems/ex4/*/spec.md`, `problems/ex4/_index.json`, and `problems/ex4/qNN/verified.json`).

## 1. Role Split & Geometry Ownership
- **QC Gate (Claude chat / `tools/solve_lines.py`):** Solves every problem analytically (`sin²θ + sin²φ ≤ 1`, tolerance `0.1 mm` / `0.1°`) and ships `problems/ex4/qNN/{verified.json, spec.md, ref.png}` plus `problems/ex4/_index.json`.
- **Antigravity:** Writes/runs Manim scene code (`Ex4LineScene(problem_path)`) and logs PC telemetry. **NEVER** computes or changes geometry and **NEVER** edits `tools/solve_lines.py`. `verified.json` is the single source of truth.
- **Target Skill:** `.agent/skills/edg-projections-points-lines/SKILL.md` (`edg-adtw-core` stays FROZEN v1.0, untouched).

## 2. Result Box & UI Conventions (v0)
- **Result box (`B7`):** Positioned `bottom-right` (`bottom-left` only on overlap), populated directly from `verified["result_lines"]` (e.g., `q06`: `FV (a'b') = 56.57 mm`, `TV (ab) = 69.28 mm`, `α = 45.00°`, `β = 54.74°`, `"b: 60 mm above HP"`, `"b: 66.57 mm in front of VP"` — lowercase `b:` on separate lines; `q07` spec lists `θ = 35.66° (to HP); φ = 46.57° (to VP)`).
- **Givens box:** Pinned `top-left` from `problem_text` summary at `B1`.

## 3. Frame IDs, Step Order & Drafting Rules (v0)
- **Standard Line Path (`TL_THETA_PHI`):** `B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7` (with optional `B8` traces).
- **Extended Frame IDs (`docs/frames_extension.md`):**
  - `B3-T1` (trapezoid TV leg: `ab1 = TV`, perpendicular at `b1`, compass at `a'` `r = TL` cuts `b1'`, protractor reads `θ`, `2H 1.5` faint).
  - `B3-T2` (trapezoid FV leg: `a'b2' = FV`, perpendicular at `b2'`, compass at `a` `r = TL` cuts `b2`, protractor reads `φ`, `2H 1.5` faint).
  - `B3-beta` (protractor at `a` sets `β` to `XY`; compass at `a` `r = ab1` cuts `b` — Q10).
  - `"(derived)" B3-theta / B3-phi` (rotate finished TV/FV to baseline after `B6` to read true inclination).
- **Line Classes & Geometry Rules:**
  - First Angle projection default; mm aligned dimensions; no dims/projectors inside object outlines; points on a plane (`z = 0` or `y = 0`) plot on `XY` with no zero dimension. Behind VP → TV plots ABOVE `XY`; below HP → FV plots BELOW `XY`.
  - `HB` (`4.0`, `#0F172A`) **only at `B7`**; `XY` (`2H 2.0 #1E293B`); construction/projectors/dims/unlabelled compass arcs (`2H 1.5` continuous); `Locus of ...` (`dash-dot 1.5 #B91C1C`); hidden (`dashed 3.0`).
  - Scale from `layout.scale_units_per_mm_max` per problem (`q08` needs `~0.045`, not `0.05`).
- **Animation & Clearance Rules:** Upright `Text` only (no LaTeX/italics), `<= 2` simultaneous animations, `run_time <= 1.5 s`, `wait = max(min hold, VO length) + 0.5 s` (`spec.md` min holds: `B1: 1.5, B2: 1.2, B3-*: 1.2, B4: 1.0, B5: 1.2, B6: 1.0, B7: 2.0`; extension default `1.2 s`), label-label & label-stroke `>= 2 mm`, semantic angle-sector check.

## 4. Render Flags, Sequential Loop & Install (v0)
- **Hardware:** Windows, i3-6006U, 8 GB RAM, HDD, Cairo only; single rendering agent; max 2 parallel coding agents; **never parallel renders**.
- **Per-Problem Loop (`C1–C4`):**
  1. Export `actual.json` (`coordinates_mm_xy_relative` + `derived`) and run `python tools/diff_actual.py problems/ex4/qNN/verified.json <actual.json>` (`DIFF PASS`).
  2. Static PNGs only (`STOP_AT=B5`, `STOP_AT=B7`, plus densest frame): `python -m manim -ql -s --media_dir media <scene.py> Ex4LineScene`.
  3. Compare PNGs against `ref.png`, write `qc_report_<frame>.json`, STOP for approval.
  4. Videos: `-ql` (`480p15`) sequentially after approval (log wall-clock + peak RAM); `-qm` (`720p30`) for final approved render.
- **Pack Order:** `q06 → q12 → q07 → q10 → q08 → q09 → q11`.
- **Pack Install / Regeneration (`README.md`):** `python install_pack.py --target "F:\Projects\OrthoFlow Studio"`; regenerate via `python tools/solve_lines.py --givens tools/givens/ex4_lines_q06_q12.json --out problems/ex4`.

## 5. Pack Schema (v0)
- `problems/ex4/qNN/verified.json`: `id`, `exercise`, `question`, `title`, `status`, `projection`, `units`, `route` (`TL_THETA_PHI`, `TL_TV_FV`, `TL_FV_BZ`, `ENDPROJ_POS`, `TL_THETA_BETA`, `ENDPROJ_PHI`), `ends`, `problem_text`, `given`, `asked`, `derived` (`TL, theta, phi, FV, TV, alpha, beta, dz, dy`), `positions`, `quadrants`, `coordinates_mm_xy_relative`, `coordinates_note`, `loci` (`y`, `through`), `arcs` (`centre, radius, from, to, class`), `traces` (`HT, VT`), `result_lines` (raw `solve_lines.py` strings), `layout` (`extent_mm`, `scale_units_per_mm_max`, `result_box`, `givens_box`), `checks`, `tolerance` (`mm: 0.1, deg: 0.1`), `frame_path`.
- `problems/ex4/qNN/spec.md`: `1. Given & Required (Parameters)`, `2. Verified Coordinates & Step Order`, `3. Antigravity Scene Spec`.
- `problems/ex4/qNN/ref.png`: Independent Matplotlib reference plot.
