# Independent Review — Ex.5 Q3(a) (`ex5_q03a`)

**VERDICT: PASS**

## 1. Verbatim Question Check
Matches `docs/102es_syllabus_rules.txt` (Exercise 5, Q3):
> A regular hexagonal plane figure of side 25 mm, has a corner in the VP such that its surface is making an angle of 30° with the VP. Draw the projections of plane when (a) the front view of the diagonal passing through the corner is inclined at 40° to the H.P. (b) the diagonal passing through the corner is inclined at 40° to the H.P.

## 2. Independent 3D Geometry Verification
Reconstructed independently from `problems/ex5/q03a/verified.json` (`X = x_FV = x_TV`, `Y = -y_TV`, `Z = y_FV`):
- Stage 1 FV: regular hexagon, edges `[24.9994, 25.0000, 24.9994, 24.9994, 25.0000, 24.9994] mm` (max err `0.0006 mm`), diagonal `a'd' = 50.0000 mm`.
- Stage 1 TV: `a, bf, ce, d` lie on `XY` (`y = 0.0`).
- Stage 2 TV: `|a1d1| = 49.9989 mm`, `φ_XY = 30.0007°` (target `30°`).
- Stage 2 FV: foreshortened diagonal `a1'd1' = 43.3000 mm` (exact `50·cos(30°) = 43.3013 mm`).
- Stage 3 3D hexagon:
  - Edges: `[25.0017, 24.9983, 24.9956, 25.0017, 24.9983, 24.9956] mm` (max err `0.0044 mm`).
  - Diagonals `AD, BE, CF`: `[49.9976, 50.0028, 49.9906] mm` (max err `0.0094 mm`).
  - 3D interior angles: max error `0.0211°` from `120°`.
  - Coplanarity max residual: `0.00031 mm`.
  - Corner `A` in VP: `A.y = 0.0000 mm`, `A.z = 25.0 mm`.
  - Plane inclination to VP: `φ = 30.0016°` (target `30°`).
  - FV diagonal `a2'd2'`: length `43.2985 mm`, inclination to HP `40.00°` (measured `39.9970°`; true 3D diagonal angle to HP is `33.8228°`).
  - Projector verticality max error: `0.00000 mm`.
  - First quadrant: `True` (all `Y ≥ 0.0`, `Z ≥ 15.37 mm`).
- Compass arcs checked: `16`, max `|radius - measured|` error `0.0043 mm` (`≤ 0.05 mm`).

## 3. Reference Comparison (`ref.png` vs `q5_reference.pdf` p.3)
- `problems/ex5/q03a/ref.png` matches the 3-stage projection layout and construction logic of `q5_reference.pdf` page 3, part `(a)`: Stage 1 hexagon above XY with TV on XY, Stage 2 tilted at `30°` below XY with foreshortened FV `a1'd1' = 43.30 mm`, and Stage 3 FV diagonal placed at `40°` to XY from `O` and projected down to `a2b2c2d2e2f2`.
- Clear, legible labels with no overlaps; `Given`, `STEP`, and `RESULT` regions cleanly reserved.

## 4. Step Text, Drawing Order, Trig Leaks & Spec Check
- `frame_path` matches `verified.json` `steps` IDs and `tools/step_text/ex5_steps.json["q03a"]` keys in exact order (`B1 → P1..P11 → B7`).
- `spec.md` step table matches `verified.json` action order and `ex5_steps.json["q03a"]` text verbatim.
- Zero trig function names or leaks in `ex5_steps.json["q03a"]`.
- `spec.md` explicitly records the assumed height (`a'd'` at `32 mm` above XY), corner `A` in VP (`0 mm`, no zero dimension shown), and the verification note distinguishing foreshortened FV diagonal `43.30 mm` from Q3(b)'s apparent angle `α ≈ 47.9°`.
- Note: `q03a` has no tight-cell label exceptions (`min stroke clearance = 2.11 mm ≥ 2.1 mm`).
