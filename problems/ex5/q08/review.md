# Independent Review — Ex.5 Q08 (`ex5_q08`)

**Overall Verdict:** **FAIL (QC gate blocker)** — Geometry, verbatim statement, reference sheet match, step order, leak check, and `spec.md` assumed distances all **PASS**, but both aligned dimensions in `verified.json` **will fail `check_aligned_dim_labels`** when rendered through `Ex5PlaneScene`.

## 1. Verbatim Question Check
- **Source:** `docs/102es_syllabus_rules.txt` (Exercise 5, Q8)
- **Match:** **PASS** — character-for-character match with `verified.json["problem_text"]`.
  > "A square plate of 40 mm side is held on a corner on the ground with a diagonal horizontal and inclined at 45° to V.P. The plate is seen as rhombus in the top view, with one of its diagonals measuring 40 mm. Draw its projections and determine the angle, it makes with the ground."

## 2. Independent 3D Geometry Check (no `solve_planes_q08.py` import)
Reconstructed directly from `verified.json["coordinates_mm_xy_relative"]` (First Angle: TV `(x, -y_front)`, FV `(x, z_above)`):

| Check | Measured | Expected | Status |
|---|---|---|---|
| Stage 1 square sides (`ab, bc, cd, da`) | `40.0010, 40.0081, 40.0010, 39.9940 mm` | `40.0 mm` | PASS |
| Stage 1 diagonals (`ac, bd`) | `56.5700, 56.5700 mm` | `56.5685 mm` | PASS |
| Stage 1 `dot(ab, ad)` / FV on XY | `-0.2828` / `y = 0.0` (x err `0.0`) | `0.0` / `0.0` | PASS |
| Stage 2 TV diagonal `a1c1` / `b1d1` | `40.0000` / `56.5700 mm` (`dot = 0.0`) | `40.0` / `56.5685 mm` | PASS |
| Stage 2 TV rhombus sides | `34.6457, 34.6457, 34.6375, 34.6375 mm` | `34.6410 mm` | PASS |
| Stage 2 FV `a1'c1'` / `θ` / `b1'd1'` midpoint err | `56.5685 mm` / `45.0000°` / `0.0000 mm` | `56.5685 mm` / `45.0°` / `0.0` | PASS |
| Stage 2/3 projector errors (x and y) | `0.0000 mm` everywhere | `0.0 mm` | PASS |
| Stage 3 3D edges (`AB, BC, CD, DA`) | `39.9985 mm` (all 4) | `40.0 mm` | PASS |
| Stage 3 3D diagonals (`AC, BD`) | `56.5643` / `56.5685 mm` | `56.5685 mm` | PASS |
| Stage 3 3D corner angles (`BAD, ABC, BCD, ADC`) | `90.0043°, 89.9957°, 90.0043°, 89.9957°` | `90.0°` | PASS |
| Planarity (dist of `C` from plane `ABD`) | `0.00000 mm` | `0.0 mm` | PASS |
| Corner `A` on HP (`z_A`) | `0.000 mm` | `0.0 mm` | PASS |
| Diagonal `BD` horizontal (`Δz`) | `0.0000 mm` (`z = 20.0 mm`) | `0.0 mm` | PASS |
| Diagonal `BD` angle to VP | `45.0000°` (TV dir `+45.0°`) | `45.0°` | PASS |
| TV diagonal `a2c2` length & angle to VP | `39.9940 mm`, `45.0000°` (collinear with `O`, err `0.0`) | `40.0 mm`, `45.0°` | PASS |
| TV rhombus `a2b2c2d2` sides & perp diagonals | `34.6393 mm` (all 4), `dot = 0.0` | `34.6410 mm`, `0.0` | PASS |
| Plane inclination to HP (`θ`) | `45.0043°` | `45.0°` | PASS |
| All points 1st quadrant | min `y_front = 11.0 mm`, min `z = 0.0 mm` | `≥ 0` | PASS |
| Compass openings vs `measure` (8 arcs) | max err `0.0060 mm` (`s1_arc_b/d`: `39.9940` vs `40.0`; `s3_arc_*`: `34.6457` vs `34.64`) | `≤ 0.05 mm` | PASS |
| All arcs pass through targets within sweep | 8/8 hit target within `≤ 0.05 mm` and inside `[start_deg, end_deg]` | 8/8 | PASS |

- **Verdict:** **PASS** (all errors are 2-decimal rounding only; max `0.0081 mm`, `0.0043°`).

## 3. Visual Comparison: `problems/ex5/q08/ref.png` vs `q5_reference.pdf` p.8
- **Stage 1:** Identical square orientation (`ac` horizontal, `d` above, `b` below, `a` left, `c` right), FV `a', b'd', c'` on XY. `ref.png` adds clean dimension `40` on `ab` and orange compass arcs at `c`.
- **Stage 2:** Identical rhombus `a1b1c1d1` narrowed along `a1c1` between horizontals from `b` and `d`, FV `a1'–b1'd1'–c1'` inclined at `45°` to XY. `ref.png` omits the numeric `45°` on `θ` (correctly avoiding leaking the answer) and shows dimension `40` on `a1c1`.
- **Stage 3:** Identical orientation — `O` on XY with `-45°` line through `a2, c2`; `b2` lower-left (further from VP), `d2` upper-right (closer to VP); final FV parallelogram `a2'b2'c2'd2'` has `a2'` on XY, `b2'` left at `b1'd1'` height, `c2'` top-right at `c1'` height, `d2'` right at `b1'd1'` height.
- **Verdict:** **PASS** (exact structural and orientation match).

## 4. `tools/step_text/ex5_steps.json["q08"]` vs `verified.json["steps"]`
- **IDs & order:** Exact match (`B1, P1, P2, P3, P4, P5, P6, P7, P8, P9, B7`), matching `frame_path` and `spec.md` table.
- **Action-order alignment:** **PASS** across all 11 frames.
  - Minor phrasing note on `P2`: says *"Join diagonals"* although `s1_ac_ref` was already drawn in `P1` and only `s1_bd` is newly joined in `P2`. Harmless.
- **No trig / derived angle leak before `RESULT`:** **PASS**.
  - `P1` mentions `±45°` (standard square orientation construction, not a derived result).
  - `P6` says *"Measure θ."* and the angle action text is `"θ"` (no `=45°`).
  - `P7` says *"draw a 45° line"* and `phi` text is `"φ=45°"` (explicitly given).
  - No `sin/cos/tan/acos`, `√`, `56.57`, `34.64`, `20.0`, or `θ = 45.0°` appears in any step text.

## 5. `spec.md` Assumed Distances & `check_aligned_dim_labels` Risk
- **`spec.md` assumed distances:** **PASS** — explicitly lists Stage 1 center distance `39.28 mm` (`d` at `11.0 mm` in front of VP), Stage 2 `a1` at `x = 72.0 mm`, and Stage 3 `a2` at `x = 154.0 mm`, `30.0 mm` in front of VP (`d2` at `24.14 mm` in front of VP).
- **`orthoflow_engine/qc.py` `check_aligned_dim_labels` (via `Ex5PlaneScene._build_dim_at`):** **FAIL — 2 guaranteed violations:**
  1. **`dim_side` (`P1`, `-45°`):** `u = (0.7071, -0.7071)`. In `_build_dim_at`, `is_vert = abs(unit[1]) >= abs(unit[0])` evaluates `True` → `exp_deg = 90.0`, while `act_deg = -45.0`. `|(-45.0) - 90.0| = 135.0 > 1.0` **will trigger `dim_rotation_mismatch` (`expected_deg=90.0, actual_deg=-45.0`)**.
     - *Root cause:* `check_aligned_dim_labels` only supports axis-aligned `0°`/`90°` dimensions and has no general angled-dim mode.
  2. **`dim_diag` (`P4`, `0°`):** `is_vert = False`, `exp_deg = 0.0`, `act_deg = 0.0`, **but** `label_at = [92.0, -79.55]` is **below** the dim line (`anchor_y = -75.07`). `ly <= ay + 1e-6` **will trigger `horizontal_dim_not_above_line` (`label_y=-79.55, line_y=-75.07`)**.
- **Recommended fix before rendering:** Place `dim_diag` label above its dim line (e.g., `y > -75.07`) and either update `check_aligned_dim_labels` / `_build_dim_at` to support angled aligned dimensions (expected angle = line angle folded to `(-90°, 90°]`) or dimension the square side/diagonal along an axis-aligned line.
