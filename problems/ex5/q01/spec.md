# Ex.5 Q01 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_SIDE_HP | First Angle, mm, +y above XY

## 1. Given & Required
A pentagonal plane of 30 mm sides has one of its sides in the H.P. and inclined at 60° to the V.P. The plane itself is inclined at 45° to the H.P. Draw its projections.

- Pentagon, side = 30 mm
- Side AE in HP
- AE at 60° to VP
- Plane at 45° to HP

Required: front view and top view. Distance from VP is not given; it is assumed.

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -25.0 |
| e | 0.0 | -55.0 |
| b | 28.53 | -15.73 |
| d | 28.53 | -64.27 |
| c | 46.17 | -40.0 |
| a'e' | 0.0 | 0.0 |
| b'd' | 28.53 | 0.0 |
| c' | 46.17 | 0.0 |
| a1'e1' | 70.0 | 0.0 |
| b1'd1' | 90.17 | 20.17 |
| c1' | 102.64 | 32.64 |
| a1 | 70.0 | -25.0 |
| b1 | 90.17 | -15.73 |
| c1 | 102.64 | -40.0 |
| d1 | 90.17 | -64.27 |
| e1 | 70.0 | -55.0 |
| O | 110.88 | 0.0 |
| a2 | 130.0 | -33.12 |
| e2 | 145.0 | -59.1 |
| b2 | 142.84 | -15.0 |
| d2 | 167.11 | -57.04 |
| c2 | 165.77 | -29.78 |
| a2' | 130.0 | 0.0 |
| b2' | 142.84 | 20.17 |
| c2' | 165.77 | 32.64 |
| d2' | 167.11 | 20.17 |
| e2' | 145.0 | 0.0 |

Stage 3 compass radii: b2: R22.2 from a2, R44.15 from e2; c2: R35.93 from a2, R35.93 from e2; d2: R44.15 from a2, R22.2 from e2.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume the plane flat on HP with ae perpendicular to VP. Below XY, draw ae = 30 mm. | s1_ae, a, e, ext_a, ext_e, dim_ae |
| P2 | At a and e, set 108° with the protractor. Mark b and d, 30 mm away. | p_a, s1_ab, b, p_e, s1_ed, d |
| P3 | From b and d, cut 30 mm arcs to locate c. Join and darken the true shape abcde. | s1_arc_b, s1_arc_d, c, s1_bc, s1_dc, s1_tv |
| P4 | Project up to XY to get a'e', b'd' and c'. This front view lies on XY; darken it. | p1_ae, p1_bd, p1_c, a'e', b'd', c', s1_fv |
| P5 | Stage 2: mark a1'e1' on XY and draw a 45° line. Cut a'b' and a'c' from stage 1 to get b1'd1', c1'. Darken. | a1'e1', p_theta, s2_tilt, s2_arc_b, s2_arc_c, b1'd1', c1', s2_fv, theta |
| P6 | Drop projectors from stage 2 and draw horizontals from stage 1. Join and darken a1b1c1d1e1. | p2_ae, p2_bd, p2_c, h12_a, h12_b, h12_c, h12_d, h12_e, a1, b1, c1, d1, e1, s2_tv |
| P7 | Stage 3: from point O on XY, draw a line at 60° to XY. Mark a2 and e2 on it, 30 mm apart. | O, p_phi, s3_ref, a2, s3_arc_e, e2, phi |
| P8 | From a2 and e2, cut arcs equal to the stage 2 top view distances. Join and darken a2b2c2d2e2. | s3_arc_b_a, s3_arc_d_e, s3_arc_d_a, s3_arc_b_e, b2, d2, s3_arc_c_a, s3_arc_c_e, c2, s3_tv |
| P9 | Project up from stage 3 and across from stage 2 to mark a2' to e2'. | p3_a, p3_b, p3_c, p3_d, p3_e, h23_bd, h23_c, a2', b2', c2', d2', e2' |
| B7 | Join and darken a2'b2'c2'd2'e2'. Edge a2'e2' lies on XY because side ae is in HP. | s3_fv |

RESULT: FV: a2'b2'c2'd2'e2'; TV: a2b2c2d2e2; AE in HP, 60° to VP; Plane 45° to HP

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {from, to}: open the compass
  on those two points (highlight that edge briefly), carry it to `centre` without changing the opening, then cut.
  `keep_open: true`: the next arc uses the same opening, so carry it straight there and do not measure again.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
