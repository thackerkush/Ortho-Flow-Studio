# Ex.5 Q09 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_CIRCLE_ELLIPSE | First Angle, mm, +y above XY

## 1. Given & Required
A circular plate of negligible thickness and 50 mm diameter appears as an ellipse in the top view, having its major axis 50 mm long and minor axis 30 mm long. Draw its front view when the major axis of ellipse makes an angle of 60° to V.P. (GTU Dec 14)

- Circle Ø50 mm
- TV: ellipse 50 x 30 mm
- Major axis at 60° to VP
- Negligible thickness (on HP)

Required: front view (ellipse) when major axis makes 60° to VP. Also measured: θ = 53.13° (acos(30/50) = 53.1301°).
Assumed distances (not given in problem): circle center y = -32 mm below XY; stage x positions (0..50, x2=68, cx3=140).

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -35.0 |
| c | 25.0 | -60.0 |
| e | 50.0 | -35.0 |
| g | 25.0 | -10.0 |
| b | 7.32 | -52.68 |
| d | 42.68 | -52.68 |
| f | 42.68 | -17.32 |
| h | 7.32 | -17.32 |
| a' | 0.0 | 0.0 |
| b'h' | 7.32 | 0.0 |
| c'g' | 25.0 | 0.0 |
| d'f' | 42.68 | 0.0 |
| e' | 50.0 | 0.0 |
| a1' | 68.0 | 0.0 |
| a1 | 68.0 | -35.0 |
| e1 | 98.0 | -35.0 |
| e1' | 98.0 | 40.0 |
| b1'h1' | 72.39 | 5.86 |
| c1'g1' | 83.0 | 20.0 |
| d1'f1' | 93.61 | 34.14 |
| b1 | 72.39 | -52.68 |
| c1 | 83.0 | -60.0 |
| d1 | 93.61 | -52.68 |
| f1 | 93.61 | -17.32 |
| g1 | 83.0 | -10.0 |
| h1 | 72.39 | -17.32 |
| O | 117.48 | 0.0 |
| g2 | 127.5 | -17.35 |
| c2 | 152.5 | -60.65 |
| a2 | 127.01 | -46.5 |
| e2 | 152.99 | -31.5 |
| b2 | 139.65 | -59.61 |
| d2 | 158.02 | -49.01 |
| f2 | 140.35 | -18.39 |
| h2 | 121.98 | -28.99 |
| a2' | 127.01 | 0.0 |
| b2' | 139.65 | 5.86 |
| c2' | 152.5 | 20.0 |
| d2' | 158.02 | 34.14 |
| e2' | 152.99 | 40.0 |
| f2' | 140.35 | 34.14 |
| g2' | 127.5 | 20.0 |
| h2' | 121.98 | 5.86 |

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume plate flat on HP. Below XY, draw Ø50 circle (diameters ae, cg). | s1_circle_2h, s1_ae, s1_cg, a, c, e, g, ext_g, ext_c, dim_dia |
| P2 | Divide circle into 8 equal parts (a-h) with 45° diameters bf, dh. Darken. | s1_bf, s1_dh, b, d, f, h, s1_circle_hb |
| P3 | Project up to XY to get a', b'h', c'g', d'f', e'. Darken FV on XY. | p1_a, p1_bh, p1_cg, p1_df, p1_e, a', b'h', c'g', d'f', e', s1_fv |
| P4 | Stage 2: mark a1' on XY, a1 below it, and minor axis e1 = 30 mm right. | a1', p2_a, h12_ae, a1, e1, ext_a1, ext_e1, dim_minor |
| P5 | Project e1 up. Cut R=50 mm arc (a'e') from a1' to get e1'. Darken FV. | p2_e, s2_arc_e, e1', s2_fv_line, s2_fv |
| P6 | Measure θ with protractor. Cut a'b', a'c', a'd' onto a1'e1' for FV points. | p_theta, theta, s2_arc_b, s2_arc_c, s2_arc_d, b1'h1', c1'g1', d1'f1' |
| P7 | Drop projectors and carry horizontals to mark a1-h1. Darken TV ellipse. | p2_bh, p2_cg, p2_df, h12_g, h12_hf, h12_bd, h12_c, b1, c1, d1, f1, g1, h1, s2_ellipse_2h, s2_ellipse_hb |
| P8 | Stage 3: from O on XY, draw 60° line. Mark g2c2=50 and perp a2e2=30. | O, p_phi, s3_ref, s3_arc_g, s3_arc_c, g2, c2, s3_ref_horiz, phi, s3_minor_axis, s3_arc_a, s3_arc_e, a2, e2 |
| P9 | Mark chord feet on g2c2; cut arcs to get b2,d2,f2,h2. Darken TV ellipse. | s3_arc_fu, s3_arc_fd, s3_chord_hf, s3_chord_bd, s3_arc_h, s3_arc_f, s3_arc_b, s3_arc_d, b2, d2, f2, h2, s3_ellipse_2h, s3_ellipse_hb |
| P10 | Project up from Stage 3 and across from Stage 2 to mark a2' to h2'. | p3_a, p3_b, p3_c, p3_d, p3_e, p3_f, p3_g, p3_h, h23_bh, h23_cg, h23_df, h23_e, a2', b2', c2', d2', e2', f2', g2', h2' |
| B7 | Draw and darken the smooth elliptical FV a2'b2'c2'd2'e2'f2'g2'h2'. | s3_fv_2h, s3_fv_hb |

RESULT: FV: a2'-h2' (ellipse); TV: a2-h2 (50 x 30); θ = 53.13° (measured); Major axis 60° to VP

### Notes
- 8 equal divisions (`a..h`) matching `q5_reference.pdf` page 9.
- Smooth circle/ellipses rendered via `op: "polyline"` (49 dense points, `closed: true`, `two_h` construction + `hb` darkened).
- Only given values dimensioned on drawing (`Ø50`, `30` minor axis, `φ=60°`). Derived inclination `θ` shown as symbol only on drawing; numeric value `53.13°` in RESULT.
- Compass transfers include `measure: {from, to}` with |dist - r| <= 0.05 mm.
