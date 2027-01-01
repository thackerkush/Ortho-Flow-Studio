# Independent Review — Ex.5 Q3(b) (`ex5_q03b`)

**VERDICT: PASS**

## 1. Verbatim Question Check
Matches `docs/102es_syllabus_rules.txt` (Exercise 5, Q3):
> A regular hexagonal plane figure of side 25 mm, has a corner in the VP such that its surface is making an angle of 30° with the VP. Draw the projections of plane when (a) the front view of the diagonal passing through the corner is inclined at 40° to the H.P. (b) the diagonal passing through the corner is inclined at 40° to the H.P.

## 2. Independent 3D Geometry Verification
Reconstructed independently from `problems/ex5/q03b/verified.json` (`X = x_FV = x_TV`, `Y = -y_TV`, `Z = y_FV`):
- Stage 1 FV: regular hexagon, edges `[24.9994, 25.0000, 24.9994, 24.9994, 25.0000, 24.9994] mm` (max err `0.0006 mm`), diagonal `a'd' = 50.0000 mm`.
- Stage 1 TV: `a, bf, ce, d` lie on `XY` (`y = 0.0`).
- Stage 2 TV: `|a1d1| = 49.9989 mm`, `φ_XY = 30.0007°` (target `30°`).
- Stage 2 FV: foreshortened diagonal `a1'd1' = 43.3000 mm` (exact `50·cos(30°) = 43.3013 mm`).
- Stage 3 3D hexagon:
  - Edges: `[24.9949, 25.0007, 24.9946, 25.0042, 25.0007, 24.9981] mm` (max err `0.0054 mm`).
  - Diagonals `AD, BE, CF`: `[50.0014, 49.9927, 49.9992] mm` (max err `0.0073 mm`).
  - 3D interior angles: max error `0.0187°` from `120°`.
  - Coplanarity max residual: `0.00335 mm`.
  - Corner `A` in VP: `A.y = 0.0000 mm`, `A.z = 17.5 mm`.
  - Plane inclination to VP: `φ = 29.9991°` (target `30°`).
  - True 3D diagonal `AD` angle to HP: `39.9996°` (target `40°`).
  - FV diagonal `a2'd2'`: length `43.3029 mm`, apparent angle `α = 47.9203°` (matches `asin(50·sin(40°)/(50·cos(30°))) = 47.92° ≈ 47.9°`).
  - Projector verticality max error: `0.00000 mm`.
  - First quadrant: `True` (all `Y ≥ 0.0`, `Z ≥ 11.03 mm`).
- Compass arcs checked: `17`, max `|radius - measured|` error `0.0043 mm` (`≤ 0.05 mm`).

## 3. Reference Comparison (`ref.png` vs `q5_reference.pdf` p.3)
- `problems/ex5/q03b/ref.png` matches the 3-stage projection layout and construction logic of `q5_reference.pdf` page 3, part `(b)`: Stage 1 and 2 match Q3(a), and Stage 3 plots true diagonal `50 mm` at `40°` to HP, horizontal `Locus of d2'` (red dash-dot), compass cut `a1'd1' = 43.30 mm` onto `Locus of d2'` to locate `d2'`, apparent angle `α`, and projects down to `a2b2c2d2e2f2`.
- Clear, legible labels and reserved `Given`, `STEP`, and `RESULT` regions.

## 4. Tight-Cell Label Note
- Projectors `p3_f` (`-8.81 mm`) and `p3_e` (`+5.71 mm`) flank `p3_a` (`0`) horizontally across the full height from `f2'` to `f2`, so no position clears both `p3_f` and `p3_a` by `≥ 2.1 mm` at `scale ≤ 0.056`.
- Tight labels centered in that corridor are documented in `spec.md` and visually legible in `ref.png`:
  - `a2'` at `[137.59, 13.0]` (stroke gap `1.18 mm`, edge `2.87 mm`).
  - `a2` at `[137.59, 4.5]` (stroke gap `1.72 mm`, edge `3.13 mm`).

## 5. Step Text, Drawing Order, Trig Leaks & Spec Check
- `frame_path` matches `verified.json` `steps` IDs and `tools/step_text/ex5_steps.json["q03b"]` keys in exact order (`B1 → P1..P12 → B7`).
- `spec.md` step table matches `verified.json` action order and `ex5_steps.json["q03b"]` text verbatim.
- Zero trig function names or leaks in `ex5_steps.json["q03b"]`.
- `spec.md` explicitly records the assumed height (`a'd'` at `32 mm` above XY), corner `A` in VP (`0 mm`, no zero dimension shown), and the verification note clarifying that `47.9°` (`47.92°`) is the apparent FV inclination angle `α`, NOT the diagonal length (`43.30 mm`).
