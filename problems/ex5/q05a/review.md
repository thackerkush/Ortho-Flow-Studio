# Independent Review — Ex.5 Q5(a) (`ex5_q05a`)

**VERDICT: PASS**

## 1. Verbatim Question Check
Matches `docs/102es_syllabus_rules.txt` (Exercise 5, Q5):
> Draw the projections of a rhombus ABCD having diagonals AC=60 mm and BD=40 mm. Its corner A is in the V.P. and the plane is inclined to the V.P. such that its elevation appears to be a square and (a) the front view of the diagonal AC is inclined at 30° to the H.P. and (b) The diagonal AC is inclined at 30° to the H.P. Also find the inclination of the plane with the V.P.

## 2. Independent 3D Geometry Verification
Reconstructed independently from `problems/ex5/q05a/verified.json` (`X=x_FV=x_TV, Y=-y_TV, Z=y_FV`; `solve_planes_q05.py` not imported):
- Stage 1 FV: `AC = 60.0000 mm`, `BD = 40.0000 mm`, midpoint difference `0.0000 mm`, sides `[36.0555, 36.0555, 36.0555, 36.0555] mm`.
- Stage 1 TV: `a, bd, c` lie on `XY` (`y = 0.0`).
- Stage 2 FV square: `a1'c1' = 40.0000 mm`, `b1'd1' = 40.0000 mm`, sides `28.2843 mm`.
- Stage 2 TV: `|a1c1| = 59.9990 mm`, `φ_XY = 48.1888°`.
- Stage 3 3D rhombus: `AC = 59.9984 mm`, `BD = 39.9991 mm`, midpoint difference `0.0000 mm`, `∠AC,BD = 90.0000°`.
- Stage 3 3D sides: `[36.0546, 36.0546, 36.0546, 36.0546] mm` (exact `√1300 = 36.0555 mm`).
- Corner `A` in VP: `A.y = 0.0000 mm`.
- Plane inclination to VP: `φ = 48.1894°` (exact `acos(40/60) = 48.1897°`).
- FV diagonal `a2'c2'` angle to HP: `30.0007°` (target `30°`); true 3D `AC` angle to HP: `19.4718°`.
- Stage 3 FV square: `d1 = 39.9991 mm`, `d2 = 39.9991 mm`, `⊥ = 90.0000°`, sides `28.2836 mm`.
- Projector verticality max error: `0.00000 mm`.
- First quadrant: `True` (all `y, z ≥ 0`).
- Compass arcs checked: `8`, max radius/measure error `0.00427 mm` (`≤ 0.05 mm`).

## 3. Forbidden "45" / "45°" Check
- Zero mentions of `45` or `45°` in `given_lines`, `result_lines`, `problem_text`, `title`, `ex5_steps.json["q05a"]`, step action labels/text, or `spec.md`.

## 4. Reference Comparison (`ref.png` vs `q5_reference.pdf` p.5)
- `problems/ex5/q05a/ref.png` matches the construction layout and 3-stage projection logic of `q5_reference.pdf` page 5 (left/top half, part `(a)`), with clean readability, proper `θ=30°` and `φ` arcs, and no overlapping labels.
- **Note on reference PDF error:** The hand-drawn `q5_reference.pdf` p.5 incorrectly labels `45° = φ`. Our verified drawing correctly uses `φ ≈ 48.19°`.

## 5. Step Text, Drawing Order, Trig Leaks & Spec Check
- `frame_path` matches `ex5_steps.json["q05a"]` keys and `verified.json` `steps` IDs in exact drawing order (`B1 → P1..P11 → B7`).
- Zero trig function names or numerical `φ`/`α` values leaked before `RESULT`.
- `spec.md` explicitly states the assumed height (`28 mm` above XY) and zero distance (`Corner A is in V.P.`).
