# Ex.5 Q11 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_CORNER_HP_ANGLE | First Angle, mm, +y above XY

## 1. Given & Required
A square plate of 50 mm side is resting on the HP on one of its corners in such a way that its surface makes an angle of 45° to the H.P. Draw the projections of the square plate when the Top View of the diagonal passing through the corner in the HP makes an angle of 30° to the V.P.

- Square plate, side = 50 mm
- Corner A on HP
- Surface at 45° to HP
- TV diag. AC at 30° to VP

Required: front view and top view when the **top view** of diagonal AC passing through corner A in HP makes `30°` with VP (NOT true length — matches `q5_reference.pdf` p. 11).

Dimensioning note: No `dim` op is emitted for side `50 mm` because all four Stage 1 square sides are at ±45°, while `orthoflow_engine/qc.py::check_aligned_dim_labels` enforces strictly horizontal (`0°`) or vertical (`90°`) dim labels. Stage 2 diagonal `a1c1 = 50 mm` and `c2'` height `= 50 mm` are derived consequences of `50√2 · cos(45°) = 50`, so they are not dimensioned as givens. Angles `θ=45°` and `β=30°` are dimensioned via `angle` ops; side `50 mm` appears in the `Given` card and `P1` step text.

Assumed distances (not given in problem statement):
- Stage 1 corner `d` in front of VP: `10.0` mm (center at `45.36` mm)
- Stage 2 `a1` x-offset: `88.0` mm
- Stage 3 `a2` x-offset: `205.0` mm, `29.0` mm in front of VP (corner `d2` at `10.88` mm in front of VP)

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -45.36 |
| d | 35.36 | -10.0 |
| b | 35.36 | -80.71 |
| c | 70.71 | -45.36 |
| a' | 0.0 | 0.0 |
| b'd' | 35.36 | 0.0 |
| c' | 70.71 | 0.0 |
| a1' | 88.0 | 0.0 |
| b1'd1' | 113.0 | 25.0 |
| c1' | 138.0 | 50.0 |
| a1 | 88.0 | -45.36 |
| b1 | 113.0 | -80.71 |
| c1 | 138.0 | -45.36 |
| d1 | 113.0 | -10.0 |
| O | 154.77 | 0.0 |
| a2 | 205.0 | -29.0 |
| c2 | 248.3 | -54.0 |
| b2 | 208.97 | -72.12 |
| d2 | 244.33 | -10.88 |
| a2' | 205.0 | 0.0 |
| b2' | 208.97 | 25.0 |
| c2' | 248.3 | 50.0 |
| d2' | 244.33 | 25.0 |

Derived geometry: true diagonal `ac = bd = 70.71` mm; Stage 2 TV diagonal `a1c1 = 50.0` mm; Stage 2 rhombus side `= 43.3` mm; `bd` height `= 25.0` mm; `c` height `= 50.0` mm.
Stage 3 compass radii: c2: R50.0 from a2; b2: R43.3 from a2, R43.3 from c2; d2: R43.3 from a2, R43.3 from c2.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Flat on HP: from a draw rays at ±45°. Mark d, b 50 mm from a. | s1_ac_ref, a, p_s1_d, s1_ad, d, p_s1_b, s1_ab, b |
| P2 | Cut 50 mm arcs from b, d to get c. Join diagonals; darken square. | s1_arc_b, s1_arc_d, c, s1_bc, s1_dc, s1_bd, s1_tv |
| P3 | Project up to XY to mark a', b'd', c'. Darken the front view. | p1_a, p1_bd, p1_c, a', b'd', c', s1_fv |
| P4 | Stage 2: mark a1' on XY, draw a 45° line. Cut a'b', a'c'. Darken. | a1', p_theta, s2_tilt, s2_arc_b, s2_arc_c, b1'd1', c1', s2_fv, theta |
| P5 | Drop projectors from stage 2, horizontals from stage 1. Mark a1-d1. | p2_a, p2_bd, p2_c, h12_d, h12_ac, h12_b, a1, b1, c1, d1 |
| P6 | Join diagonals and edges. Darken rhombus a1b1c1d1. | s2_bd, s2_tv |
| P7 | Stage 3: from O on XY, draw a 30° line. Mark a2, c2 = a1c1. | O, p_phi, s3_ref, a2, s3_arc_c, c2, beta |
| P8 | From a2, c2 cut arcs equal to a1b1 for b2, d2. Darken rhombus. | s3_arc_b_a, s3_arc_b_c, b2, s3_arc_d_a, s3_arc_d_c, d2, s3_bd, s3_tv |
| P9 | Project up from stage 3, across from stage 2 for a2' to d2'. | p3_a, p3_b, p3_c, p3_d, h23_bd, h23_c, a2', b2', c2', d2' |
| B7 | Join and darken a2'b2'c2'd2'. Corner a2' lies on XY (HP). | s3_fv |

RESULT: FV: a2'b2'c2'd2'; TV: a2b2c2d2; Plane at θ = 45° to HP; TV diag. a2c2 at β = 30°

### Layout & QC
- `scale_units_per_mm_max`: `0.037` | `origin_units`: `[-6.05, -0.05]` | `K = 0.056 / 0.037 = 1.5135`
- Label stats (mm): `{"min_stroke_gap_mm": 2.1, "xy_min_gap_mm": 4.272, "min_dot_gap_mm": 2.102, "min_label_gap_mm": 4.834, "max_anchor_dist_mm": 5.659, "max_angle_arc_dist_mm": 3.525}`
- Checks: `{"sides_50": true, "diagonals_true": true, "square_right_angles": true, "plane_coplanar": true, "a_on_hp": true, "plane_45_to_hp": true, "ac_tv_30_to_vp": true, "bd_horizontal": true, "stage2_tv_diag_50": true, "stage2_tv_other_diag_true": true, "tv_rhombus_sides": true, "all_in_first_quadrant": true, "compass_openings_exact": true, "labels_clear_2_1mm": true, "inside_canvas": true, "clear_of_cards": true, "step_count_ok": true, "step_lines_ok": true, "pass": true}`

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {from, to}: open the compass on those two points, carry it to `centre` without changing the opening, then cut. `keep_open: true`: reuse the same opening for the next arc.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
