# Ex.5 Q12(b) — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_SETSQUARE_HP | First Angle, mm, +y above XY

## 1. Given & Required
A 30°-60° set-square has its shortest side 50 mm long and is in the H.P. The top view of the set square is an isosceles triangle. Draw its projections when, (a) The Top View of hypotenuse is inclined at an angle of 40° with the V.P. (b) The hypotenuse is inclined at an angle of 40° with the V.P. Also find its inclination with the H.P.

- 30°-60° set-square, AB = 50 mm
- Side AB in HP, TV isosceles
- True hyp. AC at 40° to VP
- Find inclination θ with HP

Required: front view, top view, and the inclination θ of the set-square with the H.P.

### Key Geometry
- True 30°-60°-90° set-square: `AB = 50.00 mm`, `BC = 50√3 = 86.60 mm`, hypotenuse `AC = 100.00 mm` (right angle at `B`).
- Stage 2 isosceles TV: with `ab` kept perpendicular to VP and `∠abc = 90°`, the **only** possible isosceles TV is **`a1b1 = b1c1 = 50.00 mm`** (not `a1c1 = b1c1`, which is impossible for a right triangle).
- Foreshortened TV hypotenuse: `a1c1 = 50√2 = 70.71 mm`.
- Inclination with H.P.: **θ = 54.74°** (`acos(50 / 86.6025) = acos(1/√3) = 54.7356° ≈ 54.7°`).
- Height of C above HP: `z_c = 70.71 mm`.
Apparent TV angle of hypotenuse: **β = 65.37°** (from asin(100·sin 40° / 70.7107) = 65.3757° ≈ 65.4°).

> **Faculty note:** The shorthand `12b TV hypotenuse 65.4` refers to the **apparent TV angle β = 65.4°**, NOT the TV hypotenuse length (which remains `a1c1 = 70.71 mm`).


Distances from VP are not given; assumed values:
- Stage 1 `a` in front of VP: 16.0 mm (`b` at 66.0 mm)
- Stage 2 `a1` at x = 104.0 mm
- Stage 3 `a2` at x = 176.0 mm, 16.0 mm in front of VP (`b2` at 33.41 mm, `c2` at 80.28 mm)

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -16.0 |
| b | 0.0 | -66.0 |
| c | 86.6 | -66.0 |
| a'b' | 0.0 | 0.0 |
| c' | 86.6 | 0.0 |
| a1'b1' | 104.0 | 0.0 |
| a1 | 104.0 | -16.0 |
| b1 | 104.0 | -66.0 |
| c1 | 154.0 | -66.0 |
| c1' | 154.0 | 70.71 |
| a2 | 176.0 | -16.0 |
| c2 | 205.47 | -80.28 |
| b2 | 222.87 | -33.41 |
| a2' | 176.0 | 0.0 |
| b2' | 222.87 | 0.0 |
| c2' | 205.47 | 70.71 |

Stage 3 compass radii: c2_tl: R100.0 from a2; c2: R70.71 from a2; b2: R50.0 from a2, R50.0 from c2.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Flat on HP, ab perp to VP: draw ab = 50 mm below XY. | s1_ab, a, b, ext_a, ext_b, dim_ab |
| P2 | At a set 60° and draw horizontal from b for c. Darken abc. | p_s1_a, s1_ac, s1_bc, c, ang_60, ang_30, s1_tv |
| P3 | Project up to XY to mark a'b' and c'. Darken front view. | p1_ab, p1_c, a'b', c', s1_fv |
| P4 | Stage 2: mark a1'b1' on XY, project down; carry a, b across. | a1'b1', p2_ab, h12_a, h12_b, a1, b1, s2_ab |
| P5 | Cut R = a1b1 = 50 mm from b1 on horizontal for c1. Darken. | s2_arc_c, c1, s2_bc, s2_ac, s2_tv |
| P6 | Project c1 up; cut R = a'c' from a1'b1' for c1'. Measure θ. | p2_c, s2_arc_c1p, c1', s2_fv, p_theta, theta |
| P7 | Stage 3: mark a2; draw TL = 100 mm (ac) at 40° to VP. | h12_a_ext, a2, p_phi, s3_tl, s3_arc_tl, phi |
| P8 | Draw Locus of c2 parallel to XY through end of TL. | locus_c2 |
| P9 | From a2 cut R = a1c1 onto Locus of c2 for c2. Measure β. | s3_arc_c2, c2, s3_ac, p_beta, beta |
| P10 | From a2, c2 cut R = a1b1 arcs to mark b2. Darken a2b2c2. | s3_arc_b_a, s3_arc_b_c, b2, s3_ab, s3_bc, s3_tv |
| P11 | Project up from stage 3 and across from stage 2 for FV. | p3_a, p3_b, p3_c, h23_c, a2', b2', c2' |
| B7 | Join and darken a2'b2'c2'. Side a2'b2' lies on XY (HP). | s3_fv |

RESULT: FV: a2'b2'c2'; TV: a2b2c2; θ = 54.74° (with HP); β = 65.37° (TV hyp. to VP)

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at: thin chain dash-dot red, parallel to XY.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: strictly vertical/horizontal, aligned system.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc with optional `measure` {from, to} and `keep_open`.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader (only given angles carry values).
- `text` at.

Colours: a=#16A34A, b=#0284C7, c=#D81B60, O=#D97706. Projectors are 2H continuous. No hidden edges.
