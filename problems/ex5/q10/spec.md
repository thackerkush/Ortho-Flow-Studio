# Ex.5 Q10 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_SETSQUARE_VP | First Angle, mm, +y above XY

## 1. Given & Required
A 30°-60° set-square of 80 mm longest side is so kept that the longest side is in the V.P. making an angle of 30° with the H.P. and the set-square itself inclined at 45° to the V.P. Draw the projections of the set-square.

- 30°-60° set-square
- Longest side AC = 80 mm
- AC in VP, 30° to HP
- Plane at 45° to VP

Required: front view and top view of the set-square.
Derived true dimensions:
- Short leg BC = 40.0 mm (80 sin 30°)
- Long leg AB = 69.28 mm (80 cos 30°)
- Altitude from B to AC = 34.64 mm (40 cos 30°)

Height of corner A above HP and horizontal stage positions are not given; assumed values:
- Stage 1 `a'` height above HP: 10.0 mm
- Stage 1 `a'c'` at x = 0.0 mm
- Stage 2 `a1c1` at x = 54.0 mm
- Stage 3 `O` on XY at x = 104.0 mm (`a2'` at x = 121.32 mm)

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a' | 0.0 | 10.0 |
| c' | 0.0 | 90.0 |
| b' | 34.64 | 70.0 |
| ac | 0.0 | 0.0 |
| b | 34.64 | 0.0 |
| a1c1 | 54.0 | 0.0 |
| b1 | 78.49 | -24.49 |
| a1' | 54.0 | 10.0 |
| b1' | 78.49 | 70.0 |
| c1' | 54.0 | 90.0 |
| O | 104.0 | 0.0 |
| a2' | 121.32 | 10.0 |
| c2' | 190.6 | 50.0 |
| b2' | 161.03 | 61.21 |
| a2 | 121.32 | 0.0 |
| b2 | 161.03 | -24.49 |
| c2 | 190.6 | 0.0 |

Compass transfer radii: b1: R34.64 from a1c1; c2': R80.0 from a2'; b2': R64.81 from a2', R31.62 from c2'.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Set-square || VP, longest side vertical. Draw a'c' = 80 mm above XY. | s1_ac, a', c', ext_a80, ext_c80, dim_hyp |
| P2 | At a' draw 30° ray and at c' draw 60° ray to meet at b'. Darken. | p_s1_a, s1_ab, ang_30, p_s1_c, s1_cb, ang_60, b', s1_fv |
| P3 | Project down to XY to get ac and b. Darken the top view on XY. | p1_ac, p1_b, ac, b, s1_tv |
| P4 | Stage 2: mark a1c1 on XY. Draw a 45° ray down into the 1st quadrant. | a1c1, p_phi, s2_ray, phi |
| P5 | Cut arc R=ac-b from a1c1 to locate b1. Darken the top view line. | s2_arc_b, b1, s2_tv |
| P6 | Project up from stage 2 and across from stage 1 for a1', b1', c1'. | p2_ac, p2_b, h12_a, h12_b, h12_c, a1', b1', c1' |
| P7 | Join and darken the foreshortened front view a1'b1'c1'. | s2_fv |
| P8 | Stage 3: from O on XY draw a 30° line. Mark a2' and c2' = 80 mm. | O, p_theta, s3_ray, h23_a, a2', s3_arc_c, c2', theta |
| P9 | Cut arcs R=a1'b1' from a2' and R=c1'b1' from c2' for b2'. Darken. | s3_arc_b_a, s3_arc_b_c, b2', s3_fv |
| P10 | Project down from stage 3 and across from b1 for a2, b2, c2. | p3_a, p3_b, p3_c, h23_b, a2, b2, c2 |
| B7 | Join and darken a2b2c2. Longest side a2c2 lies on XY (in VP). | s3_tv |

RESULT: FV: a2'b2'c2'; TV: a2b2c2; AC in VP, 30° to HP; Plane at 45° to VP

### Layout
- `scale_units_per_mm_max`: 0.039
- `origin_units`: [-3.05, -1.35]
- Label clearance stats: {'min_stroke_gap_mm': 2.12, 'min_dot_gap_mm': 2.1, 'min_label_gap_mm': 2.34, 'max_anchor_dist_mm': 6.24, 'max_angle_arc_dist_mm': 9.0}

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: strictly vertical/horizontal aligned dim.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {from, to}: open compass on those two points, carry to `centre`, then cut.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
