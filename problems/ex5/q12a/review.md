# Independent Review — Ex.5 Q12(a) (`ex5_q12a`)

**Verdict: PASS** (0 blocking issues)

## 1. Verbatim Problem Statement
- **Status:** PASS
- `problems/ex5/q12a/verified.json` (`problem_text`) and `problems/ex5/q12a/spec.md` match `docs/102es_syllabus_rules.txt` (Exercise 5, Q12) verbatim.

## 2. Independent 3D Geometry Verification
- **Status:** PASS
- **Stage 1 (flat on HP, AB perp to VP):** `ab = 50.0000 mm`, `bc = 86.6000 mm`, `ac = 99.9978 mm`, right angle at `b` (`dot = 0.000000`). `a'b' = [0.0, 0.0]`, `c' = [86.6, 0.0]` on XY.
- **Stage 2 (inclined to HP, TV isosceles):** `a1b1 = 50.0000 mm`, `b1c1 = 50.0000 mm`, TV hyp `a1c1 = 70.7107 mm`, `z_c1 = 70.7100 mm`, 3D lengths `a1c1_3d = 99.9995 mm`, `b1c1_3d = 86.6020 mm`. Plane inclination `θ = 54.7354°` (exact `acos(1/√3) = 54.7356°`).
- **Stage 3 (TV hyp at 40° to VP):**
  - TV: `a2b2 = 50.0005 mm`, `b2c2 = 50.0005 mm`, `a2c2 = 70.7113 mm`.
  - TV hyp angle to XY (VP): `39.9975°` (target `40°`). `O → a2` at `-39.9971°`, `O → c2` at `-39.9974°` (collinear).
  - 3D: `a2b2_3d = 50.0005 mm`, `b2c2_3d = 86.6023 mm`, `a2c2_3d = 100.0000 mm`, right angle at `B` (`dot = 0.000000`), plane angle to HP `54.7351°`.
  - AB in HP: `a2'.y = 0.0`, `b2'.y = 0.0`.
- **First quadrant check:** 0 violations (all FV `y ≥ 0`, all TV `y ≤ 0`).
- **Compass openings (≤ 0.05 mm):** Max measure error = `0.0007 mm` (`P7.s3_arc_c2`). PASS.

## 3. Reference Comparison (`ref.png` vs `q5_reference.pdf` p.12)
- **Status:** PASS
- Matches `q5_reference.pdf` p.12(a): Stage 1 right triangle `abc` with `ab` perp to XY and `a'b'c'` on XY; Stage 2 isosceles right TV `a1b1 = b1c1 = 50 mm` and `c1'` elevated at `θ ≈ 54.7°`; Stage 3(a) TV hyp `a2c2` at `40°` to VP, `b2` via `R50` arcs, `a2'b2'c2'` projected with `a2'b2'` on XY.
- Clean spacing inside canvas; clear of GIVEN, STEP, and RESULT cards.

## 4. `ex5_steps.json["q12a"]` & `spec.md` Audit
- **Status:** PASS
- `frame_path` == `steps` IDs == `ex5_steps.json["q12a"]` keys (`B1, P1–P9, B7`).
- Every step text in `ex5_steps.json["q12a"]` matches `spec.md` action order verbatim.
- No trig leaks (`sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sqrt`) in `ex5_steps.json["q12a"]`.
- `spec.md` clearly documents assumed distances from VP (`stage1_a = 16.0 mm`, `b = 66.0 mm`, `stage2_a1_x = 104.0 mm`, `stage3_a2_x = 190.0 mm`, `a2 = 16.0 mm`, `b2 = 65.81 mm`, `c2 = 61.45 mm`).
