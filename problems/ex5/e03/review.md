# Independent Review — Ex.5 Extra 3 (`ex5_e03`)

**Route:** `PLANE_EXTRA_PENT_CORNER`  
**Reviewer:** Independent Reviewer (not author)  
**VERDICT: PASS**

---

## 1. Verbatim Question Check
- Source: `docs/102es_syllabus_rules.txt` (Exercise 5, Extra Problem 3)
- Text match in `verified.json` (`problem_text`) and `spec.md`: **EXACT**
  > ABCDE is a regular pentagonal plate of 40 mm sides. It has its corner A in the HP. The plate is inclined to the HP such that the plan length of edges AB & AE is 35 mm. The side CD is parallel to both the reference planes. Draw the projections of the plate & find its inclination with the HP.

## 2. Independent 3D Geometry & Construction Verification
Computed directly from `problems/ex5/e03/verified.json` (`coordinates_mm_xy_relative`, First Angle: `P = (x_fv, -y_tv, y_fv)`):

- **Stage 1 True Shape TV (`abcde`):**
  - Edge lengths: `|ab| = 39.9986 mm`, `|bc| = 39.9976 mm`, `|cd| = 40.0000 mm`, `|de| = 39.9976 mm`, `|ea| = 39.9986 mm` (all within `0.003 mm` of `40.0 mm`).
  - Interior angles: `a = 108.002°`, `b = 107.999°`, `c = 108.000°`, `d = 108.000°`, `e = 107.999°`.
- **Stage 2 Inclined Construction:**
  - `|a1b1| = 34.9980 mm`, `|a1e1| = 34.9980 mm` (given plan length `35.0 mm`).
  - `|a1'b1'e1'| = 23.5053 mm` (vs `|a'b'e'| = 23.5100 mm`, err `0.0047 mm`).
  - `|a1'c1'd1'| = 61.5565 mm` (vs `|a'c'd'| = 61.5500 mm`, err `0.0065 mm`).
  - Slope angle `a1'→b1'e1' = 55.4513°`; `a1'→c1'd1' = 55.4503°`.
- **Stage 3 Final 3D Coordinates:**
  - `A = (162.0000, 18.0000, 0.0000)` → `z_A = 0.0000 mm` (in HP: **PASS**).
  - `B = (194.3600, 31.3300, 19.3600)`
  - `C = (182.0000, 52.9100, 50.7000)`
  - `D = (142.0000, 52.9100, 50.7000)`
  - `E = (129.6400, 31.3300, 19.3600)`
- **3D Edge Lengths (target `40.0 mm`):**
  - `|AB| = 39.9959 mm` (TV `34.9980 mm`, FV `37.7091 mm`)
  - `|BC| = 40.0083 mm` (TV `24.8690 mm`, FV `33.6892 mm`)
  - `|CD| = 40.0000 mm` (TV `40.0000 mm`, FV `40.0000 mm`)
  - `|DE| = 40.0083 mm` (TV `24.8690 mm`, FV `33.6892 mm`)
  - `|EA| = 39.9959 mm` (TV `34.9980 mm`, FV `37.7091 mm`)
- **Coplanarity:** max distance of any vertex from plane `ABC` is `0.0011 mm` (`D = 0.0007 mm`, `E = 0.0011 mm`). **PASS**.
- **Plan Lengths `AB` and `AE`:** both `34.9980 mm` (within `0.002 mm` of `35.00 mm`). **PASS**.
- **Side `CD` parallel to both HP and VP:** `CD = (-40.0000, 0.0000, 0.0000)` → `dy_CD = 0.0000 mm`, `dz_CD = 0.0000 mm`. **PASS**.
- **Derived Inclination `θ`:**
  - Analytical: `acos(sqrt(35² - (40·sin 54°)²) / (40·cos 54°)) = 55.4508°`.
  - 3D plane normal vs HP: `55.4499°`.
  - Construction-first via locus & compass arcs (`s2_arc_b1`/`e1` → `p2_be` → `s2_arc_be` → `s2_arc_cd`).
  - Drawing angle op displays symbol `"θ"` only; numeric value `55.45°` appears only in `RESULT` / `derived`. **PASS**.

## 3. Compass Arcs & Dimension Rules
- **Compass arc `measure` vs `radius` (limit `<= 0.05 mm`):**
  - `s2_arc_b1`, `s2_arc_e1`: `R = 35.0000 mm`, `measure = None` (given length).
  - `s2_arc_be`: `R = 23.5100 mm`, measured `23.5100 mm`, err `0.0000 mm`.
  - `s2_arc_cd`: `R = 61.5500 mm`, measured `61.5500 mm`, err `0.0000 mm`.
  - `s3_arc_b2`: `R = 35.0000 mm`, measured `34.9980 mm`, err `0.0020 mm`.
  - `s3_arc_e2`: `R = 35.0000 mm`, measured `34.9980 mm`, err `0.0020 mm`.
  - `s3_arc_c2`: `R = 40.2300 mm`, measured `40.2332 mm`, err `0.0032 mm`.
  - `s3_arc_d2`: `R = 40.2300 mm`, measured `40.2332 mm`, err `0.0032 mm`.
  - All measured transfers well within `0.05 mm`. **PASS**.
- **Dimension label placement:**
  - `dim_cd`: horizontal (`[142.0, -62.91]` to `[182.0, -62.91]`, text `'40'`), `label_at = [162.0, -58.33]` (centered horizontally, `4.58 mm` above dimension line). No vertical dimensions present. **PASS**.

## 4. Visual Inspection (`problems/ex5/e03/ref.png`)
- Three stages are clearly separated and balanced along the XY line (`X` to `Y`), well inside frame margins and clear of card regions.
- All vertex dots use consistent per-vertex colors; all labels (`a`..`e`, `a'`..`c'd'`, `a1`..`e1`, `a1'`..`c1'd1'`, `a2`..`e2`, `a2'`..`e2'`, `X`, `Y`, `θ`, `40`) are crisp with no overlaps against lines, dots, or arcs.
- Compass arcs visibly intersect target points; `θ` shows symbol only.
- Minor non-blocking observation: `c2` and `d2` labels sit just inside the Stage 3 TV pentagon outline, with clean clearance from all edges and dots.

## 5. `spec.md` Audit
- Frame sequence (`B1, P1–P9, B7`), coordinates table, action names, compass transfer radii, and `RESULT` line match `verified.json`.
- Zero trigonometric function names or trig derivations in STEP text. **PASS**.

---
**Issues found:** None (all checks PASS).
