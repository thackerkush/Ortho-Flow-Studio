# Independent Review — Ex.5 Q11 (`ex5_q11`)

**Verdict: PASS**  
**Reviewer:** Independent reviewer (non-author)  
**Target:** `problems/ex5/q11/` (`verified.json`, `spec.md`, `ref.png`), `tools/step_text/ex5_steps.json["q11"]`

## 1. Verbatim Problem Statement
- Source: `docs/102es_syllabus_rules.txt` (Exercise 5, Q11, line 158).
- `verified.json` `problem_text` and `spec.md` §1 match the syllabus verbatim:
  > A square plate of 50 mm side is resting on the HP on one of its corners in such a way that its surface makes an angle of 45° to the H.P. Draw the projections of the square plate when the Top View of the diagonal passing through the corner in the HP makes an angle of 30° to the V.P.
- Result: **PASS**

## 2. Independent 3D Geometry & Compass Verification
Reconstructed 3D coordinates from Stage 3 `(x, -y_tv, y_fv)` (First Angle, mm):
- `A = (205.0, 29.0, 0.0)`
- `B = (208.97, 72.12, 25.0)`
- `C = (248.3, 54.0, 50.0)`
- `D = (244.33, 10.88, 25.0)`

| Check | Measured | Expected / Limit | Status |
|---|---|---|---|
| Stage 1 sides (`ab, bc, cd, da`) | 49.9924–50.0066 mm | 50.0 mm | PASS |
| Stage 1 diagonals (`ac, bd`) | 70.7100 mm | 70.7107 mm (50√2) | PASS |
| Stage 1 angles (`a, c`) | 89.9919°, 90.0081° | 90.0° | PASS |
| Stage 2 FV tilt `θ` | 45.0000° | 45.0° | PASS |
| Stage 2 FV `a1'c1'` / `a1'b1'd1'` | 70.7107 / 35.3553 mm | True / half-true | PASS |
| Stage 2 TV diag `a1c1` / `b1d1` | 50.0000 / 70.7100 mm | 50.0 / 70.7107 mm | PASS |
| Stage 2 rhombus sides | 43.2969–43.3051 mm | 43.3013 mm (50√3/2) | PASS |
| Stage 1→2 projector alignment | 0.0000 mm (x and y) | 0.0 mm | PASS |
| Stage 3 3D sides (`AB, BC, CD, DA`) | 50.0010–50.0018 mm | 50.0 mm | PASS |
| Stage 3 3D diagonals (`AC, BD`) | 70.7099 / 70.7154 mm | 70.7107 mm | PASS |
| Stage 3 3D angles (`DAB, ABC, BCD, CDA`) | 89.9955°–90.0045° | 90.0° | PASS |
| Coplanarity (`C` to plane `ABD`) | 0.000000 mm | 0.0 mm | PASS |
| Corner `A` in HP (`Z_A`) | 0.000000 mm | 0.0 mm | PASS |
| Plane angle to HP | 45.0006° | 45.0° | PASS |
| Diagonal `BD` horizontal (`|Z_B - Z_D|`) | 0.000000 mm | 0.0 mm | PASS |
| TV diag `a2c2` angle to VP (`φ`) | 30.0007° (`O` collinear) | 30.0° | PASS |
| TV diag `b2d2` angle to VP | 59.9978° | 60.0° | PASS |
| First quadrant (`Y > 0, Z ≥ 0`) | `Y ∈ [10.88, 72.12]`, `Z ∈ [0, 50]` | All ≥ 0 | PASS |
| Stage 3 projector alignment (`x`) | 0.000000 mm | 0.0 mm | PASS |
| Compass arc openings (9 arcs) | Max err `0.0076 mm` | ≤ 0.05 mm | PASS |

All 9 compass arcs (`s1_arc_b`, `s1_arc_d`, `s2_arc_b`, `s2_arc_c`, `s3_arc_c`, `s3_arc_b_a`, `s3_arc_b_c`, `s3_arc_d_a`, `s3_arc_d_c`) hit their target vertices within their declared `[start_deg, end_deg]` spans.

## 3. `ref.png` vs `q5_reference.pdf` p. 11
- Matches the faculty solution sheet structurally and mathematically:
  - Stage 1 square `abcd` with `ac` horizontal and `bd` vertical (`d` nearer XY), FV on XY.
  - Stage 2 FV tilted at `45°` to XY from `a1'`, foreshortened TV rhombus `a1b1c1d1` (`a1c1 = 50 mm`, `b1d1 = 70.71 mm`).
  - Stage 3 `30°` ray below XY from `O` carrying the **top-view** length `a2c2` (not true length), rhombus `a2b2c2d2`, and final parallelogram FV `a2'b2'c2'd2'` with `a2'` on XY and `b2', d2'` at equal height (`25 mm`).
- Minor clarity improvement over the hand-drawn sheet: `ref.png` cleanly labels `a1'`, `c2` (sheet p.11 omits subscript `2` on `c` and `1` on `a'`), and keeps all labels clear of strokes and card boxes.
- Result: **PASS**

## 4. `ex5_steps.json["q11"]` vs Action Order & Trig Leaks
- Exact frame key parity with `verified.json["frame_path"]` (`B1, P1–P9, B7`; 0 missing, 0 extra).
- Zero trig/numeric leaks (`sin`, `cos`, `tan`, `sqrt`, `43.3`, `0.866`, `0.707`, etc.) across all 11 step texts.
- Step lengths: 44–67 characters; matches `spec.md` §3 verbatim.
- Non-blocking minor wording note: `P6` says `"Join diagonals and edges"` when only `s2_bd` is newly drawn (`h12_ac` was drawn in `P5`, and edges are darkened via `s2_tv`).
- Result: **PASS**

## 5. `spec.md` Assumed Distances
All assumed distances in `spec.md` §1 match `verified.json` `assumed` and actual coordinates:
- Stage 1 `d` in front of VP: `10.0 mm` (center `45.36 mm`).
- Stage 2 `a1` x-offset: `88.0 mm`.
- Stage 3 `a2` x-offset: `205.0 mm`, `29.0 mm` in front of VP (`d2` at `10.88 mm` in front of VP).
- Dimensioning omission note for ±45° side `50 mm` is accurately documented.
- Result: **PASS**
