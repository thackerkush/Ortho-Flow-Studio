# Independent Review — Ex.5 Extra 4 (`ex5_e04`)

**Route:** `PLANE_EXTRA_TRUE_SHAPE` | **Projection:** First Angle (mm, +y above XY)  
**VERDICT: PASS**

---

## 1. Verbatim Problem Check
Checked against `docs/102es_syllabus_rules.txt` (Ex.5 Extra 4, line 162):
> The top view of a plane object is a regular hexagon of side 40 mm with two sides of the hexagon parallel to XY-line, when the surface of the object is perpendicular to the V.P., inclined at 45° to the HP, and with a corner on the HP. Determine the true shape of the object.

Matches `verified.json` (`problem_text`) and `spec.md` (§1) verbatim.

---

## 2. Independent 3D Geometry Verification (`verified.json`)
Reconstructed 3D vertices from TV (`x, -y_tv`) and FV (`z = y_fv`):
- `A = (0.00, 45.64, 0.00)`, `B = (20.00, 80.28, 20.00)`, `C = (60.00, 80.28, 60.00)`
- `D = (80.00, 45.64, 80.00)`, `E = (60.00, 11.00, 60.00)`, `F = (20.00, 11.00, 20.00)`

| Check | Measured / Computed | Expected / Analytical | Error | Status |
|---|---|---|---|---|
| TV side `bc`, `ef` | `40.0000 mm` | `40.0 mm` | `0.0000 mm` | PASS |
| TV sides `ab`, `cd`, `de`, `fa` | `39.9991 mm` | `40.0 mm` | `0.0009 mm` | PASS |
| TV two sides parallel to XY | `dy(b,c) = 0.0000`, `dy(e,f) = 0.0000` | `0.0 mm` | `0.0000 mm` | PASS |
| TV width `ad` / height `bf` | `80.0000 mm` / `69.2800 mm` | `80.0 mm` / `69.2820 mm` | `0.0020 mm` | PASS |
| Surface ⊥ VP | `x - z = 0.0000` for all 6 vertices | coplanar, normal `(1,0,-1)/√2` | `0.0000` | PASS |
| Surface inclined to HP | `θ = 45.0000°` at `b'f'`, `c'e'`, `d'` | `45.0°` | `0.0000°` | PASS |
| Corner `A` on HP | `a' = (0.0, 0.0)` | `y = 0.0` | `0.0000 mm` | PASS |
| True shape `a1d1` | `113.1400 mm` | `113.1371 mm` (`80/cos 45°`) | `0.0029 mm` | PASS |
| True shape flat sides `b1c1`, `e1f1` | `56.5700 mm` | `56.5685 mm` (`40/cos 45°`) | `0.0015 mm` | PASS |
| True shape height `b1f1`, `c1e1` | `69.2800 mm` | `69.2820 mm` (`40√3`) | `0.0020 mm` | PASS |
| True shape inclined `a1b1`, `f1a1` | `44.7179 mm` | `44.7214 mm` | `0.0035 mm` | PASS |
| True shape inclined `c1d1`, `d1e1` | `44.7242 mm` | `44.7214 mm` | `0.0028 mm` | PASS |
| Stage 2 rebatment alignment | `proj_dy = 0.0000`, `vert_dx = 0.0000` | `0.0 mm` | `0.0000 mm` | PASS |

### Compass Arc `measure` / `radius` Errors (tolerance <= 0.05 mm)
- `P2 s1_arc_a`: measure `40.0000`, radius `40.0000`, err `0.0000 mm`
- `P2 s1_arc_d`: measure `40.0000`, radius `40.0000`, err `0.0000 mm`
- `P3 s1_arc_f`: measure `40.0000`, radius `40.0000`, err `0.0000 mm`
- `P3 s1_arc_e`: measure `40.0000`, radius `40.0000`, err `0.0000 mm`
- `P6 s2_arc_bf`: measure `28.2843`, radius `28.2800`, err `0.0043 mm`
- `P6 s2_arc_ce`: measure `84.8528`, radius `84.8500`, err `0.0028 mm`
- `P6 s2_arc_d`: measure `113.1371`, radius `113.1400`, err `0.0029 mm`
- **Max compass error:** `0.0043 mm` (PASS, <= 0.05 mm)

### Dimension & Angle Placement
- `P1 dim_side` (`"40"`): horizontal from `(20.0, -90.78)` to `(60.0, -90.78)`, `label_at = [40.0, -85.46]` — strictly above the dimension line. (No vertical dimensions present.)
- `P4 theta`: `text = "θ=45°"`, shows `=45°`, `label_at = [28.75, 4.5]`.

---

## 3. Visual Inspection (`ref.png`)
- Clean, legible layout with zero overlapping labels or strokes.
- All views, labels (`X`, `Y`, `a`–`f`, `a'`, `b'f'`, `c'e'`, `d'`, `a1'`–`d1'`, `a1`–`f1`, `40`, `θ=45°`), compass arcs, and projection lines remain completely clear of the `GIVEN`, `STEP`, and `RESULT` card regions.
- Edge-view darkening, TV darkening, and true-shape darkening are crisp and unambiguous.

---

## 4. `spec.md` Consistency Check
- All coordinates, derived/assumed values, max compass error (`0.0043 mm`), frame path (`B1, P1–P8, B7`), and action names match `verified.json`.
- Zero trig leaks (`sin`, `cos`, `tan`, `√`, etc.) in any `STEP text` entry of §3.
- Given angle explicitly displays `θ=45°` in both `verified.json` and `ref.png`.

---

## Issues
None.
