# Ex.5 Q04 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_EDGE_VP | First Angle, mm, +y above XY

## 1. Given & Required
A semicircular plate of 80 mm diameter has its straight edge parallel to and 5 mm in front of the V.P. and inclined at 45° to the H.P. The surface of the plate makes an angle of 30° with the V.P. Draw its projections.

- Semicircle, dia = 80 mm
- Straight edge || VP, 5 mm front
- Straight edge at 45° to HP
- Surface at 30° to VP

Required: front view and top view. Height of the lower end A above HP is not given; assumed as 13 mm (straight edge vertical in Stage 1/2, tilted 45° in Stage 3).

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a' | 0.0 | 13.0 |
| e' | 0.0 | 93.0 |
| b' | 28.28 | 24.72 |
| c' | 40.0 | 53.0 |
| d' | 28.28 | 81.28 |
| ae | 0.0 | -5.0 |
| bd | 28.28 | -5.0 |
| c | 40.0 | -5.0 |
| a1e1 | 58.0 | -5.0 |
| b1d1 | 82.49 | -19.14 |
| c1 | 92.64 | -25.0 |
| a1' | 58.0 | 13.0 |
| b1' | 82.49 | 24.72 |
| c1' | 92.64 | 53.0 |
| d1' | 82.49 | 81.28 |
| e1' | 58.0 | 93.0 |
| a2' | 132.0 | 13.0 |
| e2' | 188.57 | 69.57 |
| b2' | 157.6 | 3.96 |
| d2' | 197.6 | 43.96 |
| c2' | 184.78 | 16.79 |
| a2 | 132.0 | -5.0 |
| b2 | 157.6 | -19.14 |
| c2 | 184.78 | -25.0 |
| d2 | 197.6 | -19.14 |
| e2 | 188.57 | -5.0 |

Semicircle divided into 4 equal angular parts (45° each: a, b, c, d, e), matching `q5_reference.pdf` page 4. Smooth arcs and semi-ellipses use 33-point exact `polyline` actions. Compass transfer openings are stored in `verified.json`.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume plate || VP, edge vertical. Draw a'e' = 80 mm and the semicircle. | s1_ae, a', e', ext_a80, ext_e80, dim_diam, s1_semi_2h |
| P2 | Divide the semicircle into 4 equal parts at b', c', d'. Darken the front view. | s1_mb, s1_mc, s1_md, b', c', d', s1_fv |
| P3 | Project down to a line 5 mm below XY to get ae, bd, c. Darken the top view. | locus_5, p1_ae, p1_bd, p1_c, dim_front, ae, bd, c, s1_tv |
| P4 | Stage 2: from a1e1, draw a 30° line below XY. Transfer ae-bd and ae-c. | a1e1, p_phi, s2_tv_line, s2_arc_bd, b1d1, s2_arc_c, c1, s2_tv, phi |
| P5 | Project up from stage 2 and across from stage 1 to mark a1' to e1'. | p2_ae, p2_bd, p2_c, h12_a, h12_b, h12_c, h12_d, h12_e, a1', b1', c1', d1', e1' |
| P6 | Join a1'-e1' with a smooth semi-ellipse. Darken edge a1'e1' and the curve. | s2_fv_2h, s2_fv |
| P7 | Stage 3: draw a 45° line from XY. Mark a2', midpoint, and e2' by compass. | p_theta, s3_line, h23_a, a2', s3_arc_m, s3_arc_e, e2', theta |
| P8 | Cut arcs from a2', midpoint, and e2' using stage 2 FV to get b2', c2', d2'. | s3_arc_b_a, s3_arc_d_e, s3_arc_b_m, s3_arc_d_m, b2', d2', s3_arc_c_m, s3_arc_c_a, c2' |
| P9 | Join a2'-e2' with a smooth semi-ellipse. Darken the final front view. | s3_fv_2h, s3_fv |
| P10 | Project down from stage 3 and across from stage 2 to get a2 to e2. | p3_a, p3_b, p3_c, p3_d, p3_e, h23_bd, h23_c, a2, b2, c2, d2, e2 |
| B7 | Join a2-e2 with a smooth semi-ellipse. Darken the final top view. | s3_tv_2h, s3_tv |

RESULT: FV: a2'b2'c2'd2'e2'; TV: a2b2c2d2e2; AE || VP, 45° to HP; Surface 30° to VP

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {from, to}: open the compass
  on those two points (highlight that edge briefly), carry it to `centre` without changing the opening, then cut.
  `keep_open: true`: the next arc uses the same opening, so carry it straight there and do not measure again.
- `polyline` dense list of points along exact arc/ellipse, `class` (`two_h` | `hb`), `closed` (`false` | `true`).
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
