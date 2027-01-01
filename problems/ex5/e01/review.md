# Independent Review — Ex.5 Extra 1 (`ex5_e01`)

**VERDICT: PASS**

- **Route:** `PLANE_EXTRA_TRUE_SHAPE`
- **Status:** `AWAITING_FACULTY_CONFIRM`
- **Projection:** First Angle, mm, `+y` above `XY`
- **Files reviewed:** `docs/102es_syllabus_rules.txt`, `problems/ex5/e01/verified.json`, `problems/ex5/e01/spec.md`, `problems/ex5/e01/ref.png`

---

## 1. Verbatim Problem Check
Source: `docs/102es_syllabus_rules.txt` (Ex.5, Extra Problems for Practice #1):
> The top view of a plate, the surface of which is perpendicular to the V.P. and inclined at 60° to the H.P. is a circle of 60 mm diameter. Draw its three views. Also, draw its true shape.

Matches `verified.json` (`problem_text`) and `spec.md` (§1) verbatim.

---

## 2. Independent 3D Geometry Verification (`verified.json`)

| Check | Measured Value | Expected Value | Error / Status |
|---|---|---|---|
| TV circle center | `(30.0000, -42.0000)` | — | OK |
| TV points `a..h` radius (Ø60.0 mm) | `29.9955 – 30.0000 mm` | `30.0000 mm` | max `-0.0045 mm` (PASS) |
| TV 8-part angular spacing | `45°` increments (`0°..±180°`) | `45.00°` | `0.00°` (PASS) |
| FV vertical projector alignment (`a'`, `b'h'`, `c'g'`, `d'f'`, `e'`) | `x_err = 0.0000 mm` | `0.0000 mm` | `0.0000 mm` (PASS) |
| FV edge-view inclination `θ` | `59.9923° – 60.0005°` | `60.0000°` | max `0.0077°` (PASS) |
| FV edge-view length `a'e'` | `119.9974 mm` | `120.0000 mm` (`60/cos 60°`) | `-0.0026 mm` (PASS) |
| LHSV `X1Y1` / 45° mitre line | `x1 = 82.0 mm`, `(82, 0) → (162, -80)` | `45°` below `XY` | `0.0000 mm` (PASS) |
| LHSV width (`c'' - g''`) | `60.0000 mm` | `60.0000 mm` | `0.0000 mm` (PASS) |
| LHSV height (`e'' - a''`) | `103.9200 mm` | `103.9230 mm` (`60·tan 60°`) | `-0.0030 mm` (PASS) |
| LHSV alignment (`y_err`, `mitre_x_err` for `a''..h''`) | `0.0000 mm` | `0.0000 mm` | `0.0000 mm` (PASS) |
| LHSV ellipse equation (`a''..h''`) | `0.999814 – 1.000000` | `1.000000` | max `0.000186` (PASS) |
| `X2Y2` auxiliary plane parallel to `a'e'` | `60.0002°` | `60.0000°` | `+0.0002°` (PASS) |
| True shape major axis (`a1 - e1`) | `119.9974 mm` | `120.0000 mm` (`60/cos 60°`) | `-0.0026 mm` (PASS) |
| True shape minor axis (`c1 - g1`) | `60.0073 mm` | `60.0000 mm` | `+0.0073 mm` (PASS) |
| True shape axes center diff / orthogonality | `diff = 0.0050 mm`, `dot = 0.000083` | `0 mm`, `0` | PASS |
| True shape TV distance transfer (`a1..h1`) | max diff `0.0080 mm` | `0.0000 mm` | PASS |
| True shape ellipse equation (`a1..h1`) | `0.999567 – 1.000330` | `1.000000` | max `0.000433` (PASS) |

### Compass Arcs (`measure` vs `radius` & target point distance)
Limit: `<= 0.05 mm`. All 6 compass arcs in step `P8` pass:

| Arc | Centre | Radius (mm) | Measure span (mm) | `|measure - r|` | Dist to target pt (mm) | `|dist - r|` |
|---|---|---|---|---|---|---|
| `ts_arc_g` | `[-12.44, 76.46]` | `30.0000` | `30.0000` | `0.0000` | `30.0080` (`g1`) | `0.0080` |
| `ts_arc_c` | `[-12.44, 76.46]` | `30.0000` | `30.0000` | `0.0000` | `29.9993` (`c1`) | `0.0007` |
| `ts_arc_h` | `[-33.65, 39.72]` | `21.2100` | `21.2100` | `0.0000` | `21.2139` (`h1`) | `0.0039` |
| `ts_arc_f` | `[8.78, 113.2]` | `21.2100` | `21.2100` | `0.0000` | `21.2089` (`f1`) | `0.0011` |
| `ts_arc_b` | `[-33.65, 39.72]` | `21.2100` | `21.2100` | `0.0000` | `21.2139` (`b1`) | `0.0039` |
| `ts_arc_d` | `[8.78, 113.2]` | `21.2100` | `21.2100` | `0.0000` | `21.2139` (`d1`) | `0.0039` |

Max error across all arcs: **`0.0080 mm`** (well within `<= 0.05 mm`).

### Vertical Dimension `Ø60`
- Action `dim_dia` in `P1`: `from: [-9.0, -72.0]`, `to: [-9.0, -12.0]`, `text: "Ø60"`, `align: "aligned"`, `label_at: [-15.79, -42.0]`.
- Label is positioned `6.79 mm` **left** of the vertical dim line at its midpoint and rendered **rotated 90°** (Aligned System per BIS SP-46). PASS.

---

## 3. Visual Inspection (`problems/ex5/e01/ref.png`)
- **Card clearance:** GIVEN (top-left), STEP (top-right), and RESULT (bottom-right) boxes all have comfortable whitespace from the true shape ellipse, LHSV ellipse, and 45° mitre line. No clipping or collisions.
- **TV circle (`a..h`):** Smooth HB circle, crisp construction diameters, all 8 point labels legible and non-overlapping. Vertical `Ø60` dimension cleanly placed to the left of its dim line and rotated 90°.
- **FV edge view (`a'..e'`):** Crisp HB line at `60°` to `XY`. Labels `a'`, `b'h'`, `c'g'`, `d'f'`, `e'` are distinct and clear. Angle arc `θ=60°` and label are legible above `XY`.
- **LHSV (`a''..h''`):** Smooth, symmetric HB ellipse aligned cleanly with FV projectors and `45°` mitre line projections. All 8 labels are crisp and separated. `X1`, `Y1`, and `45°` labels are clearly placed.
- **True shape (`a1..h1`):** Smooth HB ellipse parallel to `X2Y2`. `X2`, `Y2` labels cleanly placed. All 8 point labels are crisp and unobstructed.

---

## 4. `spec.md` Alignment & Text Checks
- **Coordinates:** All 29 points match `verified.json` (`0` mismatches).
- **`frame_path` & actions:** Exact 1:1 match across all 10 steps (`B1`, `P1..P8`, `B7`), `0` action list mismatches.
- **Trig leaks in STEP text:** None (zero occurrences of `sin`, `cos`, `tan`, `sqrt`, or derived values `103.92`/`120` in STEP text).
- **Given angle label:** `θ=60°` shown with `=60°` (`op: "angle"`, `text: "θ=60°"`).

---

## 5. Non-Blocking Observations
1. In `P8`, the `measure` metadata on `ts_arc_h`, `ts_arc_f`, `ts_arc_b`, and `ts_arc_d` spans **horizontally** from the vertical diameter `cg` (`x = 30.0`) rather than **vertically** from the centerline `ae` (`y = -42.0`). Because `b, d, f, h` are at 45° on the circle, both distances are identical (`21.21 mm`, error `0.0000 mm`), so geometry and animation accuracy are unaffected.
