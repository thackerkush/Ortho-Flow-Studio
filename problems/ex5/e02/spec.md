# Ex.5 E2 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_EXTRA_HEX_DIAG | First Angle, mm, +y above XY

## 1. Given & Required
A thin hexagonal lamina of 30 mm side is resting on H.P. on one of its corner. Draw the projections of lamina when diagonal through resting corner is inclined at 30° to both the H.P. and the V.P.

- Hexagon, side = 30 mm
- Corner A on HP
- Diag. AD at θ = 30° to HP
- Diag. AD at φ = 30° to VP

Required: front view and top view. Corner A rests on HP (`z = 0`).
Initial distance of diagonal AD in front of VP is assumed at 34.0 mm so the hexagon clears XY cleanly.

## 2. Verified Coordinates & Compass Radii
| Point | x | y |
|---|---|---|
| b | 15.0 | -59.98 |
| c | 45.0 | -59.98 |
| a | 0.0 | -34.0 |
| d | 60.0 | -34.0 |
| f | 15.0 | -8.02 |
| e | 45.0 | -8.02 |
| a' | 0.0 | 0.0 |
| b'f' | 15.0 | 0.0 |
| c'e' | 45.0 | 0.0 |
| d' | 60.0 | 0.0 |
| a1' | 82.0 | 0.0 |
| b1'f1' | 94.99 | 7.5 |
| c1'e1' | 120.97 | 22.5 |
| d1' | 133.96 | 30.0 |
| a1 | 82.0 | -34.0 |
| b1 | 94.99 | -59.98 |
| c1 | 120.97 | -59.98 |
| d1 | 133.96 | -34.0 |
| e1 | 120.97 | -8.02 |
| f1 | 94.99 | -8.02 |
| a2 | 180.0 | -34.0 |
| d2 | 222.43 | -64.0 |
| b2 | 175.61 | -62.71 |
| c2 | 196.82 | -77.71 |
| e2 | 226.82 | -35.29 |
| f2 | 205.61 | -20.29 |
| a2' | 180.0 | 0.0 |
| b2' | 175.61 | 7.5 |
| c2' | 196.82 | 22.5 |
| d2' | 222.43 | 30.0 |
| e2' | 226.82 | 22.5 |
| f2' | 205.61 | 7.5 |

Stage 3 compass radii:
- `a1b1_a1f1_d1c1_d1e1`: 29.05 mm
- `a1c1_a1e1_d1b1_d1f1`: 46.84 mm
- `a1d1_apparent_diag`: 51.96 mm
- `ad_true_diag`: 60.0 mm

Layout: `scale_units_per_mm_max = 0.041`, `origin_units = [-6.25, 1.05]`.
Min dot-label stroke clearance: `1.5 mm` (>= 2.1 mm).
Max dot-label edge distance: `8.82 mm` (<= 9.5 mm).

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume lamina flat on HP. Draw bc = 30 mm parallel to XY. | s1_bc, b, c, ext_b, ext_c, dim_side |
| P2 | At b and c, set 120° with protractor. Cut 30 mm arcs for a and d. | p_b, s1_ba, s1_arc_a, a, p_c, s1_cd, s1_arc_d, d |
| P3 | Mark f and e at 30 mm from a and d. Join diagonal ad and darken. | s1_diag, p_a, s1_af, s1_arc_f, f, p_d, s1_de, s1_arc_e, e, s1_fe, s1_tv |
| P4 | Project up to XY to get a', b'f', c'e' and d'. Darken front view. | p1_a, p1_bf, p1_ce, p1_d, a', b'f', c'e', d', s1_fv |
| P5 | Stage 2: draw a 30° line above XY from a1'. Cut stage 1 distances. | a1', p_theta, s2_ref, s2_arc_bf, b1'f1', s2_arc_ce, c1'e1', s2_arc_d, d1', s2_fv, theta |
| P6 | Project down from stage 2 and across from stage 1 to mark a1 to f1. | p2_a, p2_bf, p2_ce, p2_d, h12_fe, h12_ad, h12_bc, a1, b1, c1, d1, e1, f1 |
| P7 | Join and darken a1b1c1d1e1f1. Diagonal a1d1 = 51.96 mm. | s2_diag, s2_tv |
| P8 | Stage 3: draw true diagonal 60 mm at 30° to VP and Locus of d2. | h23_a, a2, p_phi, s3_true_diag, s3_arc_true, s3_locus_d, phi |
| P9 | Cut a1d1 from a2 onto Locus of d2 for d2. Measure angle β. | s3_arc_d, d2, s3_diag, p_beta, beta |
| P10 | From a2 and d2, cut arcs from stage 2 TV to mark b2, c2, e2, f2. | s3_arc_b_a, s3_arc_f_a, s3_arc_c_d, s3_arc_e_d, s3_arc_c_a, s3_arc_e_a, s3_arc_b_d, s3_arc_f_d, b2, c2, e2, f2 |
| P11 | Join and darken a2b2c2d2e2f2. This is the final top view. | s3_tv |
| P12 | Project up from stage 3 and across from stage 2 for a2' to f2'. | p3_a, p3_b, p3_c, p3_d, p3_e, p3_f, h23_bf, h23_ce, h23_d, a2', b2', c2', d2', e2', f2' |
| B7 | Join and darken a2'b2'c2'd2'e2'f2'. This is the final front view. | s3_fv |

RESULT: FV: a2'b2'c2'd2'e2'f2'; TV: a2b2c2d2e2f2; β ≈ 35.26° (measured); a2d2 = 51.96 mm

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at: thin chain dash-dot red locus line (`#B91C1C`).
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {from, to}: open the compass
  on those two points, carry it to `centre` without changing the opening, then cut.
  `keep_open: true`: the next arc uses the same opening without re-measuring.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex (`a` `#16A34A`, `b` `#0284C7`, `c` `#D81B60`, `d` `#D97706`, `e` `#7C3AED`, `f` `#0D9488`).
