# Independent Review — Ex.5 Q07 (`ex5_q07`)

**Verdict:** **PASS** (with 3 minor non-blocking notes)  
**Scope:** Independent verification (did not author Q7; did not import `solve_planes_q07.py`). No project files modified except this review.

---

## 1. Verbatim Problem Statement
Checked against `docs/102es_syllabus_rules.txt` (Exercise 5, Q7):
> `A thin regular pentagonal plate of 30 mm long edges has one of its edges in the H.P. and inclined at 30° to the V.P, while its farthest corner is 30 mm above the H.P. Draw the projections of the plate.`

- `verified.json["problem_text"]`: **EXACT MATCH** (character-for-character, including `V.P,`).
- `spec.md` §1: **EXACT MATCH**.

---

## 2. Independent 3D Geometry Verification (from Stage 3 projections)
Reconstructed 3D coordinates `(x, y_front_VP = -TV.y, z_above_HP = FV.y)` directly from `verified.json["coordinates_mm_xy_relative"]`:

| Vertex | x (mm) | y in front of VP (mm) | z above HP (mm) |
|---|---:|---:|---:|
| A | 171.00 | 29.00 | 0.00 |
| B | 196.98 | 44.00 | 0.00 |
| C | 194.17 | 67.42 | 18.54 |
| D | 166.45 | 66.89 | 30.00 |
| E | 152.13 | 43.15 | 18.54 |

- **Side lengths (target 30.0 mm):** `|AB|=29.9993`, `|BC|=30.0021`, `|CD|=30.0002`, `|DE|=29.9997`, `|EA|=30.0005` mm (max err `0.0021 mm`). **PASS**
- **Pentagon diagonals (target `30*(1+√5)/2 = 48.5410 mm`):** `|AC|=48.5456`, `|BD|=48.5390`, `|CE|=48.5427`, `|DA|=48.5423`, `|EB|=48.5384` mm (max err `0.0046 mm`). **PASS**
- **Coplanarity (signed distance to plane ABD):** `C=-0.0016 mm`, `E=-0.0030 mm`. **PASS**
- **Edge AB in HP:** `A.z=0.0000 mm`, `B.z=0.0000 mm`. **PASS**
- **Edge AB inclination to VP:** `30.0007°` (`atan2` and `asin`); `O->a2` = `-29.9997°`, `O->b2` = `-30.0001°`, `s3_ref` = `-30.0010°`. **PASS**
- **Farthest corner D:** perpendicular distance from line `AB` is `C=28.5318`, `D=46.1650`, `E=28.5335` mm; `D.z=30.0000 mm`. **PASS**
- **Plane inclination to HP (`θ`):** analytical altitude `30(sin 72° + sin 36°) = 46.1653 mm`, `asin(30 / 46.1653) = 40.5295°`; 3D normal inclination = `40.5298°`; Stage 2 FV `a1'd1'` = `40.5286°` (`s2_tilt` = `40.5252°`); `derived.theta = 40.53°`. **PASS**
- **First quadrant (all stages):** all FV points have `y >= 0`, all TV points have `y < 0`, `O` on XY (`y=0`). **PASS**
- **Projector & congruence alignment:** all `h12_*`, `p2_*`, `h23_*` offsets are `0.0000 mm`; max Stage 2 TV vs Stage 3 TV pairwise error is `0.0040 mm`; `stage3_arc_radii` match both Stage 2 and Stage 3 within `0.0080 mm`. **PASS**
- **Compass openings (threshold `<= 0.05 mm`):** max `|measure - radius|` = `0.0079 mm` (`s3_arc_e_a`, `s3_arc_c_b`); max target-on-arc error = `0.0080 mm`; every target angle lies inside `[start_deg, end_deg]`. **PASS**

| Step | Arc | `measure` (mm) | `R` (mm) | Opening err (mm) | Target err (mm) | Span OK |
|---|---|---:|---:|---:|---:|:---:|
| P3 | `s1_arc_e` | 30.0000 | 30.0000 | 0.0000 | 0.0034 | Yes |
| P3 | `s1_arc_c` | 30.0000 | 30.0000 | 0.0000 | 0.0034 | Yes |
| P6 | `s2_arc_d` | 46.1700 | 46.1700 | 0.0000 | 0.0039 | Yes |
| P6 | `s2_arc_ce` | 28.5300 | 28.5300 | 0.0000 | 0.0040 | Yes |
| P8 | `s3_arc_b` | 30.0000 | 30.0000 | 0.0000 | 0.0007 | Yes |
| P9 | `s3_arc_e_a` | 23.5879 | 23.5800 | 0.0079 | 0.0060 | Yes |
| P9 | `s3_arc_c_b` | 23.5879 | 23.5800 | 0.0079 | 0.0080 | Yes |
| P9 | `s3_arc_c_a` | 44.8619 | 44.8600 | 0.0019 | 0.0059 | Yes |
| P9 | `s3_arc_e_b` | 44.8619 | 44.8600 | 0.0019 | 0.0019 | Yes |
| P9 | `s3_arc_d_a` | 38.1616 | 38.1600 | 0.0016 | 0.0022 | Yes |
| P9 | `s3_arc_d_b` | 38.1616 | 38.1600 | 0.0016 | 0.0020 | Yes |

---

## 3. Visual Comparison: `ref.png` vs `q5_reference.pdf` page 7
- Stage sequence (left-to-right: Stage 1 true pentagon/edge FV -> Stage 2 tilted FV/foreshortened TV -> Stage 3 rotated TV/final FV) **matches**.
- Stage 1 pentagon orientation (`ab` vertical perpendicular to VP, `a` above `b`, `e` upper-right, `c` lower-right, `d` rightmost) **matches**.
- Stage 2 `Locus of d1'` horizontal above XY, `a1'b1'` on XY, `d1'` on locus **matches**.
- Stage 3 `30°` ray down-right from `O` on XY, `a2` upper-left and `b2` lower-right on ray, `e2` left, `d2` bottom-left, `c2` bottom-right **matches**.
- Stage 3 final FV: `a2'b2'` on XY, `e2'` left, `c2'` right on `c1'e1'` horizontal, `d2'` peak on `Locus of d1'` **matches**.
- BIS SP-46 presentation: aligned dimensions (`30` side, `30` height above HP, `φ=30°` given), red dash-dot locus, clear labels (`min` label-to-other-dot distance `11.12 mm`), no overlaps.
- Minor difference: hand scan labels Stage 2 mid-point `e1'c1'`, whereas `ref.png` uses alphabetical `c1'e1'` (consistent with Stage 1 `c'e'`).

---

## 4. Step Text & Drawing Order (`tools/step_text/ex5_steps.json["q07"]` vs `verified.json["steps"]`)
- `frame_path`, `verified.json["steps"]`, `ex5_steps.json["q07"]`, and `spec.md` §3 match on all 12 step IDs (`B1, P1–P10, B7`) and exact action lists/text. **PASS**
- No derived angle leak (`40.5`, `40.53`, `40°`, `41°`) appears in any step text or drawing label; on-canvas `theta` shows symbol `θ` only; `40.53°` appears only in `derived.theta`, `result_lines`, and `spec.md` §1/RESULT. **PASS**
- Minor note: `P6` text omits explicitly mentioning darkening `s2_fv` at the end of `P6`, though the step order itself matches.

---

## 5. `spec.md` Assumed Distances & Minor Non-Blocking Notes
- `spec.md` cleanly states: `Distance from VP is not given; assumed stage1_a_y = 25 mm, stage3_a_y = 29 mm.` Both match the actual coordinates (`a = [0.0, -25.0]`, `a2 = [171.0, -29.0]`). **PASS**

### Minor non-blocking notes
1. **Stale metadata in `verified.json["faculty_sheet"]["note"]`:** states `stage3_a_y=17 mm`, which disagrees with the actual coordinate `a2 = [171.0, -29.0]` and `spec.md` (`stage3_a_y = 29 mm`).
2. **Stale `extent_mm.xmin`:** `verified.json["layout"]["extent_mm"]["xmin"]` is `-12.5`, while `X` label `at` is `[-14.5, 0.0]` (`ref.png` still renders `X` cleanly inside the canvas).
3. **Minor wording/order notes:** `P6` step text does not mention darkening `s2_fv`; `q5_reference.pdf` p.7 prints `e1'c1'` while `ref.png` uses `c1'e1'`.
