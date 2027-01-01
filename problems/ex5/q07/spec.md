# Ex.5 Q07 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_SIDE_HP_Z | First Angle, mm, +y above XY

## 1. Given & Required
A thin regular pentagonal plate of 30 mm long edges has one of its edges in the H.P. and inclined at 30° to the V.P, while its farthest corner is 30 mm above the H.P. Draw the projections of the plate.

- Pentagon, side = 30 mm
- Edge AB in HP
- AB at 30° to VP
- Farthest corner D: 30 mm above HP

Required: front view and top view (and plane inclination θ measured ≈ 40.53°).
Distance from VP is not given; assumed `stage1_a_y = 25 mm`, `stage3_a_y = 29 mm`.
Comparison target: `Q7 40.5` (`asin(30 / 46.1653) = 40.53°`).

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -25.0 |
| b | 0.0 | -55.0 |
| e | 28.53 | -15.73 |
| c | 28.53 | -64.27 |
| d | 46.17 | -40.0 |
| a'b' | 0.0 | 0.0 |
| c'e' | 28.53 | 0.0 |
| d' | 46.17 | 0.0 |
| a1'b1' | 72.0 | 0.0 |
| d1' | 107.09 | 30.0 |
| c1'e1' | 93.69 | 18.54 |
| a1 | 72.0 | -25.0 |
| b1 | 72.0 | -55.0 |
| c1 | 93.69 | -64.27 |
| d1 | 107.09 | -40.0 |
| e1 | 93.69 | -15.73 |
| O | 120.77 | 0.0 |
| a2 | 171.0 | -29.0 |
| b2 | 196.98 | -44.0 |
| e2 | 152.13 | -43.15 |
| c2 | 194.17 | -67.42 |
| d2 | 166.45 | -66.89 |
| a2' | 171.0 | 0.0 |
| b2' | 196.98 | 0.0 |
| c2' | 194.17 | 18.54 |
| d2' | 166.45 | 30.0 |
| e2' | 152.13 | 18.54 |

Stage 3 compass radii: c2: R44.86 from a2, R23.58 from b2; d2: R38.16 from a2, R38.16 from b2; e2: R23.58 from a2, R44.86 from b2.
Stage 1 FV length `a'd'` = 46.17 mm.
Scale: `0.044` units/mm | Origin: `[-6.1, -0.05]` | `K = 1.2727`.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume plate flat on HP, ab perpendicular to VP. Draw ab = 30 mm below XY. | s1_ab, a, b, ext_a, ext_b, dim_ab |
| P2 | At a and b, set 108° with the protractor. Mark e and c, 30 mm away. | p_a, s1_ae, e, p_b, s1_bc, c |
| P3 | From e and c, cut 30 mm arcs to locate d. Join and darken abcde. | s1_arc_e, s1_arc_c, d, s1_ed, s1_cd, s1_tv |
| P4 | Project up to XY to get a'b', c'e' and d'. Darken the front view on XY. | p1_ab, p1_ce, p1_d, a'b', c'e', d', s1_fv |
| P5 | Stage 2: draw Locus of d1' parallel to XY, 30 mm above it. | locus_d1p, dim_h |
| P6 | Mark a1'b1' on XY, cut a'd' onto Locus of d1' for d1'. Measure θ; mark c1'e1'. | a1'b1', s2_arc_d, d1', s2_tilt, p_theta, theta, s2_arc_ce, c1'e1', s2_fv |
| P7 | Drop projectors from stage 2, draw horizontals from stage 1. Darken a1b1c1d1e1. | p2_ab, p2_ce, p2_d, h12_a, h12_b, h12_c, h12_d, h12_e, a1, b1, c1, d1, e1, s2_tv |
| P8 | Stage 3: from O on XY, draw a 30° line. Mark a2 and b2, 30 mm apart. | O, p_phi, s3_ref, a2, s3_arc_b, b2, phi |
| P9 | From a2 and b2, cut Stage 2 TV arc distances to locate c2, d2, e2. Darken. | s3_arc_e_a, s3_arc_c_b, s3_arc_c_a, s3_arc_e_b, e2, c2, s3_arc_d_a, s3_arc_d_b, d2, s3_tv |
| P10 | Project up from Stage 3 and across from Stage 2 to mark a2' to e2'. | p3_a, p3_b, p3_c, p3_d, p3_e, h23_ce, a2', b2', c2', d2', e2' |
| B7 | Join and darken a2'b2'c2'd2'e2'. Edge a2'b2' lies on XY as AB is in HP. | s3_fv |

RESULT: FV: a2'b2'c2'd2'e2'; TV: a2b2c2d2e2; θ ≈ 40.53° (measured); AB in HP, 30° to VP; D = 30 mm above HP

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at: thin chain dash-dot red (`#B91C1C`).
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg, `measure` {from, to}, `keep_open`.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
  Computed `θ` shows symbol only on the drawing; given `φ` shows `φ=30°`.
- `text` at.

Colours: one per vertex (`a=#16A34A, b=#0284C7, c=#D81B60, d=#D97706, e=#7C3AED`).
No hidden edges. Only given dimensions (`30` side, `30` height above HP, `30°`).
