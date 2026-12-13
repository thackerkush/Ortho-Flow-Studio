# ANTIGRAVITY BRIEF — OrthoFlow pack workflow (read fully before acting)

ROLE SPLIT
- QC gate (Claude chat) SOLVES every problem and ships the pack: problems/ex4/qNN/{verified.json, spec.md, ref.png}.
- You (Antigravity) write/run Manim code and measure the PC. You NEVER compute or change geometry. verified.json is the single source of truth.
- Hardware: Windows, i3-6006U, 8 GB, HDD. Cairo only. Single agent for rendering; /swarm max 2 CODING agents; never parallel renders.

PACK LAYOUT (already installed in the project root)
- problems/ex4/qNN/verified.json  (coordinates, loci, arcs, derived values, result_lines, frame_path, layout.scale_units_per_mm_max, checks)
- problems/ex4/qNN/spec.md        (Given/Required, verified coordinates, frame table with instrument actions, weights, labels, holds)
- problems/ex4/qNN/ref.png        (independent Matplotlib reference drawing)
- tools/diff_actual.py, tools/solve_lines.py (do NOT edit solve_lines.py), docs/frames_extension.md

STEP A — one-time skill update (edg-adtw-core stays FROZEN v1.0, do not touch it)
Append to .agent/skills/edg-projections-points-lines/SKILL.md: (1) pack workflow above, (2) contents of docs/frames_extension.md, (3) the rule "scene code reads verified.json; no geometry in scene code". Keep YAML frontmatter valid (line 1 = ---, UTF-8 no BOM, LF).

STEP B — generic scene (one class for all line problems)
Refactor Ex4Q06Scene into Ex4LineScene(problem_path) that reads problems/ex4/qNN/verified.json and builds frames in frame_path order from spec.md. Requirements: SCALE = layout.scale_units_per_mm_max; upright Text only; <=2 simultaneous animations; run_time <=1.5; line classes per bible (HB only at B7; loci dash-dot; unlabelled arcs 2H continuous); RESULT box bottom-right = result_lines; Givens box top-left = problem_text summary; keep label-label and label-stroke QC (>=2 mm) plus semantic check. Support STOP_AT=<frame id>.
Regression: Ex4LineScene on q06 must reproduce the approved Q6 B3P/B5/B7 PNGs (same coordinates).

STEP C — per problem loop (sequential; stop and report after C4)
C1 export actual.json (coordinates_mm_xy_relative + derived) from the scene; run: python tools/diff_actual.py problems/ex4/qNN/verified.json <actual.json>  -> must print DIFF PASS.
C2 static PNGs only: set STOP_AT=B5 and STOP_AT=B7 (plus one extra at the densest frame): python -m manim -ql -s --media_dir media <scene.py> Ex4LineScene
C3 compare each PNG with ref.png (coordinates, line classes).
C4 write qc_report_<frame>.json and report: diff result, min label-label mm, min label-stroke mm, semantic violations, defects. STOP. No video until QC gate approves.

ORDER: q06 (regression) -> q12 (simplest new: A on XY) -> q07 -> q10 -> q08 -> q09 -> q11.
Report format after each: table of diff / clearances / violations + PNG paths. Do not start the next problem without approval.
Videos: -ql only after approval, one at a time, log wall-clock time and peak RAM; -qm only for the final approved render.
