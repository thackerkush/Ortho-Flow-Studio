# Ex.5 Q08 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_CORNER_HP_DIAG | First Angle, mm, +y above XY

## 1. Given & Required
A square plate of 40 mm side is held on a corner on the ground with a diagonal horizontal and inclined at 45° to V.P. The plate is seen as rhombus in the top view, with one of its diagonals measuring 40 mm. Draw its projections and determine the angle, it makes with the ground.

- Square plate, side = 40 mm
- Corner A on ground (HP)
- TV diagonal AC = 40 mm
- Diag. horizontal, 45° to VP

Required: front view, top view, and the angle θ the plate makes with the ground (HP).
Result: θ = 45.0° (from acos(40 / (40√2)) = 45.00°).
Both diagonal conditions hold simultaneously in 3D: diagonal BD is horizontal (z = 20 mm) and inclined at 45° to VP; the top view of diagonal AC (a2c2) is also inclined at 45° to VP.

Distances from VP are not given; assumed values:
- Stage 1 center distance in front of VP: 39.28 mm (corner d at 11.0 mm in front of VP)
- Stage 2 a1 at x = 72.0 mm
- Stage 3 a2 at x = 154.0 mm, 30.0 mm in front of VP (corner d2 at 24.14 mm in front of VP)

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -39.28 |
| d | 28.28 | -11.0 |
| b | 28.28 | -67.57 |
| c | 56.57 | -39.28 |
| a' | 0.0 | 0.0 |
| b'd' | 28.28 | 0.0 |
| c' | 56.57 | 0.0 |
| a1 | 72.0 | -39.28 |
| c1 | 112.0 | -39.28 |
| b1 | 92.0 | -67.57 |
| d1 | 92.0 | -11.0 |
| a1' | 72.0 | 0.0 |
| c1' | 112.0 | 40.0 |
| b1'd1' | 92.0 | 20.0 |
| O | 124.0 | 0.0 |
| a2 | 154.0 | -30.0 |
| c2 | 182.28 | -58.28 |
| b2 | 148.14 | -64.14 |
| d2 | 188.14 | -24.14 |
| a2' | 154.0 | 0.0 |
| b2' | 148.14 | 20.0 |
| c2' | 182.28 | 40.0 |
| d2' | 188.14 | 20.0 |

Stage 3 compass radii: c2: R40.0 from a2; b2: R34.64 from a2, R34.64 from c2; d2: R34.64 from a2, R34.64 from c2.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Flat on HP: from a draw rays at ±45°. Mark d, b 40 mm from a. | s1_ac_ref, a, p_s1_d, s1_ad, d, p_s1_b, s1_ab, b, ext_a40, ext_b40, dim_side |
| P2 | Cut 40 mm arcs from b, d to get c. Join diagonals; darken square. | s1_arc_b, s1_arc_d, c, s1_bc, s1_dc, s1_bd, s1_tv |
| P3 | Project up to XY to mark a', b'd', c' and darken the front view. | p1_a, p1_bd, p1_c, a', b'd', c', s1_fv |
| P4 | Stage 2: project a, b, d across. Mark c1 with a1c1 = 40 mm. | h12_a, h12_d, h12_b, a1, c1, ext_a1, ext_c1, dim_diag |
| P5 | At midpoint of a1c1, mark b1, d1 on horizontals. Darken rhombus. | s2_bd, b1, d1, s2_ab, s2_bc, s2_cd, s2_da, s2_tv |
| P6 | Project up; cut R=a'c' from a1' to get c1'. Measure θ. | p2_a, p2_bd, p2_c, a1', s2_arc_c, c1', b1'd1', s2_fv, p_theta, theta |
| P7 | Stage 3: from O on XY, draw a 45° line. Mark a2, c2 = a1c1. | O, p_phi, s3_ref, a2, s3_arc_c, c2, phi |
| P8 | From a2, c2 cut arcs of radius a1b1 for b2, d2. Darken rhombus. | s3_arc_b_a, s3_arc_b_c, b2, s3_arc_d_a, s3_arc_d_c, d2, s3_bd, s3_tv |
| P9 | Project up from stage 3 and across from stage 2 for a2' to d2'. | p3_a, p3_b, p3_c, p3_d, h23_bd, h23_c, a2', b2', c2', d2' |
| B7 | Join and darken a2'b2'c2'd2'. Corner a2' lies on XY (ground). | s3_fv |

RESULT: FV: a2'b2'c2'd2'; TV: a2b2c2d2; Angle with HP: θ = 45.0°; BD || HP, 45° to VP

### Layout
- `scale_units_per_mm_max`: 0.045
- `origin_units`: [-5.9, 0.3]
- Label clearance stats: {'min_stroke_gap_mm': 0.72, 'min_dot_gap_mm': 2.12, 'min_label_gap_mm': 2.53, 'max_anchor_dist_mm': 6.88}

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned to segment.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {from, to}: open compass on those two points, carry to `centre`, then cut. `keep_open: true` reuses the open compass directly.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
