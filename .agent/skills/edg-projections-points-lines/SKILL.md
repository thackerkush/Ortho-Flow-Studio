---
name: edg-projections-points-lines
description: "Manim CE scene specs/builders for 102ES Ex.4 (Points Q1-Q5, Lines Q6-Q21, E1-E5). Use for theory (Branch A) or numerical (Branch B) videos. Enforces BIS SP-46 and low-resource rendering."
depends_on: edg-adtw-core
---

# Modes
- `mode: theory`  -> 3D->2D: quadrants I-IV, HP/VP, projectors, HP rotation into XY.
- `mode: numerical` -> one lab problem, stepwise drafting with virtual instruments.
Input for numerical: problem text + faculty-verified values. Missing value -> STOP and ask.

# Standards (non-negotiable)
- First Angle default (FV above XY, TV below). Third Angle only if stated.
- Units mm; Aligned dimensioning; no dims/projectors inside object outlines; no repeated dims.
- Line weights (draw order = darkening order):
  | Element | Style | Weight |
  |---|---|---|
  | Final FV/TV of line, points | Thick continuous (HB) | stroke_width 4 |
  | Projectors, construction, dims, extension | Thin continuous (2H) | 1.5, faint |
  | Centre/locus (`Locus of b'`, `Locus of b`) | Thin dash-dot | 1.5 |
  | Hidden | Medium dashed | 3 |
- Progressive darkening: construction stays faint; only final FV/TV are re-stroked to HB in the last step.
- Lettering: uppercase, single-stroke look, vertical (no italic). Use `Text`, NOT `MathTex`/LaTeX.
- Notation: a', b' (FV); a, b (TV); b1', b2', b1, b2 (rotation points); theta, phi (true inclinations to HP/VP); alpha, beta (apparent, FV/TV).

# Geometry contract (QC gate, check BEFORE any scene code)
Let TL = true length, TV/FV = projected lengths, dz = difference of heights above HP, dy = difference of distances from VP.
- TV = TL*cos(theta) ; FV = TL*cos(phi) ; dz = TL*sin(theta) ; dy = TL*sin(phi)
- TL^2 = TV^2 + dz^2 = FV^2 + dy^2
- Constraint: sin^2(theta) + sin^2(phi) <= 1 (if >1, the data is infeasible -> flag, do not render)
- Apparent angles: tan(alpha) = dz / (horizontal span in FV) ; tan(beta) = dy / (horizontal span in TV)
- Quadrant by sign: z>0/y>0 -> I ; z>0/y<0 -> II ; z<0/y<0 -> III ; z<0/y>0 -> IV (y>0 = in front of VP)
Emit a `verified.json` per problem (all 7 params TL, theta, phi, FV, TV, alpha, beta + end coordinates in mm + traces H/V). Mismatch >0.1 mm / 0.1 deg -> fail.

# Deliverables per problem (compact, deterministic)
1. Given & Required
2. Verified Coordinates & Step Order (XY-relative mm, angles, compass radii)
3. Scene Spec: numbered frames = {instrument action, objects, line weight, label, `wait(s)` for VO}

# Scene constraints (Manim CE)
- One Scene class per problem; one 2D scene (no ThreeDScene except Branch A quadrant intro, and then <=1 per video).
- Scale: 1 mm = fixed unit constant; sheet fits 16:9 frame; XY at fixed y.
- Max 2 simultaneous animations; no particle/ImageMobject/blur effects; reuse VGroups; `run_time` <= 1.5 s.
- Cairo renderer only (never OpenGL on HD 520).
- Bounding-box overlap check on every label (>=2 mm clearance); fail -> reposition.

# Hardware guardrails (i3-6006U / 8 GB / HDD)
- Iteration / Draft: `python -m manim -r 640,360 --fps 15 scene.py SceneName` (`360p15`; legacy `-ql` / `480p15` deprecated).
- Layout checks: `python -m manim -r 640,360 --fps 15 -s scene.py SceneName` (static PNG of key frame; use `STOP_AT` + `-s` instead of full video whenever possible).
- `/swarm`: max 2 parallel CODING agents. NEVER parallel renders; render strictly one at a time (sequential queue).
- Final approved render only: `python -m manim -r 1920,1080 --fps 30 scene.py SceneName` (`1080p30`; legacy `-qm` `720p30` / `-qh` `1080p60` deprecated).
- Single `media_dir` (e.g. `media/`), delete partial_movie_files after final render; no more than 1 ffmpeg job at a time (`-threads 2`).
- Close browser/IDE previews during render; if RAM >6.5 GB or render >10 min for a <=60 s scene -> abort, split the scene.
- Batch by problem: finish (spec -> verify -> `360p15 -s` check -> approve) before starting the next.

# Workflow per problem
1. Verify (QC gate) -> 2. Spec -> 3. Code (Antigravity) -> 4. `360p15 -s` check -> 5. `360p15` draft video -> 6. Faculty/user approval -> 7. Final `1080p30` -> 8. `/learn` updates this skill.

# Branch A topics (theory)
Point in quadrants I–IV; HP/VP rotation; line positions: ∥HP&VP, ⟂HP, ⟂VP, ∥ one & inclined to other, inclined to both; traces.

# Branch B coverage
Q1–Q5 points; Q6–Q17 lines (7-parameter solver); Q18–Q21 + E4/E5 3D room/road/mango (graphical shortest distance, true length by rotation); E1–E3.

## Given-Set Router (ONLY in edg-projections-points-lines)
| Given set | Problems | Frame path |
|---|---|---|
| TL + θ + φ | Q6, Q12 | B1,B2,B3-θ,B3-φ,B4,B5,B6,B7 |
| One angle + one length + end positions (derive TL in QC) | Q11,Q14,Q15,Q17 | B1,B2,derive-TL note, B3 variant for the given angle, B4-B7 |
| Apparent angle α or β given | Q10,Q13,Q16 | Draw given-angle view first, project other view, TL by rotation |
| Lengths and positions only | Q7,Q8,Q9 | Trapezoid/end-projector method, then TL by rotation |

(Re-confirm each assignment against faculty-verified values per problem.)

## Pack Workflow (problems/ex4/qNN)
- **Single source of truth:** Scene code reads `problems/ex4/qNN/verified.json`; no geometry in scene code (never compute or alter geometry inside Manim scripts).
- **Pack files:** `verified.json` (coordinates, loci, arcs, derived values, `result_lines`, `frame_path`, `layout.scale_units_per_mm_max`, `checks`), `spec.md` (frame table), `ref.png` (reference plot).
- **Per-problem loop (sequential):**
  1. Export `actual.json` (`coordinates_mm_xy_relative` + `derived`) and run `python tools/diff_actual.py problems/ex4/qNN/verified.json <actual.json>` -> must print `DIFF PASS`.
  2. Static PNGs only (`STOP_AT=B5`, `STOP_AT=B7`, plus densest frame): `python -m manim -r 640,360 --fps 15 -s --media_dir media <scene.py> Ex4LineScene`.
  3. Compare each PNG with `ref.png` (coordinates, line classes).
  4. Write `qc_report_<frame>.json` (`min_label_label_mm >= 2`, `min_label_stroke_mm >= 2`, `semantic_violations == []`) and stop for approval before video.

# Frame extension for edg-projections-points-lines (NOT for edg-adtw-core, which stays frozen v1.0)
New frame IDs used by problems/ex4 packs. Weights/holds follow the bible; min hold 1.2 s unless stated.
- B3-T1 (trapezoid, TV leg): mark b1 on TV baseline (ab1 = TV), perpendicular at b1, compass centre a' r = TL cuts it at b1' ; protractor reads theta. 2H 1.5 faint.
- B3-T2 (trapezoid, FV leg): mark b2' on FV baseline (a'b2' = FV), perpendicular at b2', compass centre a r = TL cuts it at b2 ; protractor reads phi. 2H 1.5 faint.
- B3-beta: protractor at a sets beta to XY; compass centre a r = ab1 cuts it at b. (Q10)
- "(derived)" B3-theta / B3-phi: after b' and b exist, rotate TV/FV to the baseline and read the true angle. May appear AFTER B6.
- Locus rule: only lines labelled "Locus of ..." are dash-dot; every other compass arc is 2H continuous.
- Points on a plane (z=0 or y=0): a' or a sits ON XY; draw no dimension for 0.
- Behind VP => TV plots ABOVE XY; below HP => FV plots BELOW XY.
- Scale: use scale_units_per_mm_max from each verified.json (Q8 needs ~0.045, not 0.05).
