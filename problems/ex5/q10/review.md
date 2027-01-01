# Ex.5 Q10 — Independent Review (`ex5_q10`)

**Verdict: PASS** (with 1 minor non-blocking visual layout note on `ref.png`).

Reviewer did not author `ex5_q10`.

## 1. Verbatim Problem Text
- Checked `verified.json["problem_text"]` against `docs/102es_syllabus_rules.txt` (Exercise 5, item 10).
- Result: **PASS** — exact character-for-character match.

## 2. Independent 3D & 2D Geometry Verification
Recomputed independently from `coordinates_mm_xy_relative` (First Angle: `x`, `y_HP = y_FV`, `z_VP = -y_TV`):

| Check | Measured | Expected | Status |
|---|---|---|---|
| Stage 1 FV `AC` | `80.0000 mm` | `80.0000 mm` | PASS |
| Stage 1 FV `AB` | `69.2815 mm` | `69.2820 mm` | PASS |
| Stage 1 FV `BC` | `39.9991 mm` | `40.0000 mm` | PASS |
| Stage 1 angles `A, B, C` | `29.9993°, 90.0015°, 59.9993°` | `30°, 90°, 60°` | PASS |
| Stage 1 TV altitude `ac–b` | `34.6400 mm` | `34.6410 mm` | PASS |
| Stage 2 TV angle to XY | `-45.0000°` | `-45°` (45° to VP) | PASS |
| Stage 2 H/V alignment errors | `0.0000 mm` (all) | `0.0000 mm` | PASS |
| Stage 3 3D sides `AC, AB, BC` | `79.9982, 69.2756, 39.9976 mm` | `80, 69.282, 40 mm` | PASS |
| Stage 3 3D right angle at `B` | `90.0083°` | `90°` | PASS |
| Hypotenuse `AC` in VP (`A_z, C_z`) | `0.0000, 0.0000 mm` | `0.0000 mm` | PASS |
| Hypotenuse `AC` to HP | `30.0007°` | `30°` | PASS |
| Plane normal angle to VP | `44.9960°` | `45°` | PASS |
| First quadrant (`y >= 0, z >= 0`) | `A(121.32, 10.0, 0.0)`, `B(161.03, 61.21, 24.49)`, `C(190.6, 50.0, 0.0)` | All `>= 0` | PASS |
| Stage 3 ray `O -> a2', c2'` | `30.0007°, 30.0007°` | `30°` | PASS |
| Stage 3 V-alignment & `b2_y - b1_y` | `0.0000 mm` (all) | `0.0000 mm` | PASS |

### Compass Openings (`<= 0.05 mm`)
| Step / Arc | Measure Len (mm) | Arc Radius (mm) | `|meas - r|` | Target Dist (mm) | `|td - r|` | Status |
|---|---|---|---|---|---|---|
| `P5` `s2_arc_b` (`ac-b` -> `b1`) | `34.6400` | `34.6400` | `0.0000` | `34.6341` | `0.0059` | PASS |
| `P8` `s3_arc_c` (`a1'-c1'` -> `c2'`) | `80.0000` | `80.0000` | `0.0000` | `79.9982` | `0.0018` | PASS |
| `P9` `s3_arc_b_a` (`a1'-b1'` -> `b2'`) | `64.8056` | `64.8100` | `0.0044` | `64.8024` | `0.0076` | PASS |
| `P9` `s3_arc_b_c` (`c1'-b1'` -> `b2'`) | `31.6190` | `31.6200` | `0.0010` | `31.6236` | `0.0036` | PASS |

Dimensions: `P1 dim_hyp` is strictly vertical (`dx = 0.0000, dy = 80.0000`, text `80`).

## 3. `ref.png` vs `q5_reference.pdf` p.10
- **Stage 1**: Vertical hypotenuse `a'c' = 80 mm`, `30°` at `a'` (bottom), `60°` at `c'` (top), right angle at `b'` to the right; TV on XY from `ac` to `b`. Matches faculty sheet.
- **Stage 2**: `a1c1` on XY, `a1c1-b1` inclined `45°` down-right below XY; projected up with horizontals from Stage 1 to form foreshortened FV `a1'b1'c1'`. Matches faculty sheet.
- **Stage 3**: Ray from `O` on XY at `30°` up-right; `a2'` on horizontal from `a1'`, `c2'` at `80 mm` along ray; `b2'` located above `a2'c2'` by compass arcs; projected down to `a2c2` on XY (in VP) and `b2` on horizontal from `b1` to form darkened TV `a2b2c2`. Matches faculty sheet.
- **Minor non-blocking layout note**: In `ref.png`, the bottom-left corner of the dashed `STEP` placeholder box slightly crosses the upper-left portion of the `b2'–c2'` edge and the right wing of the `s3_arc_b_a` compass arc near `b2'` (`b2'` at `[161.03, 61.21]` -> `[3.23, 1.687]` units; `c2'` at `[190.6, 50.0]` -> `[4.383, 1.25]` units). The `b2'` dot and label itself sit outside the box, and `verified.json` reports `clear_of_cards: true`, but shifting `origin_units` slightly left/down or lowering `scale_units_per_mm_max` slightly would give `b2'–c2'` extra breathing room below the `STEP` card during rendering.

## 4. `tools/step_text/ex5_steps.json["q10"]` & `spec.md`
- **Keys & order**: 12 frames (`B1, P1–P10, B7`) match `verified.json["steps"]` order and action sequences exactly.
- **Sync with `spec.md`**: All 12 STEP texts and action lists match `spec.md` verbatim.
- **No trig leaks**: Regex scan for `sin, cos, tan, arcsin, arccos, arctan, asin, acos, atan, sqrt, 0.866, 0.707, 0.5` returned 0 hits.

## 5. `spec.md` Assumed Distances
All 5 assumed parameters in `verified.json["assumed"]` are explicitly documented in `spec.md` Section 1:
- Stage 1 `a'` height above HP: `10.0 mm`
- Stage 1 `a'c'` at `x = 0.0 mm`
- Stage 2 `a1c1` at `x = 54.0 mm`
- Stage 3 `O` on XY at `x = 104.0 mm` (`a2'` at `x = 121.32 mm`)
