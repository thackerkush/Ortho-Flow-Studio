# Ex.5 Q02 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_BASE_PARALLEL_VP | First Angle, mm, +y above XY

## 1. Given & Required
An isosceles thin triangular plate of base AB equal to 40 mm and altitude equal to 55 mm has its base parallel to and 20 mm in front of the V.P. such that its elevation is an equilateral triangle. Draw projections of the plate when its base AB is inclined at 70° to the H.P. Also find the inclination of the plane with the V.P.

- Base AB 40, altitude 55 mm
- AB || VP, 20 mm in front
- Front view equilateral
- AB at 70° to HP

Required: front view and top view. Distance from VP is not given; it is assumed.

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a' | 0.0 | 50.0 |
| b' | 0.0 | 10.0 |
| c' | 55.0 | 30.0 |
| ab | 0.0 | -20.0 |
| c | 55.0 | -20.0 |
| a1' | 80.0 | 50.0 |
| b1' | 80.0 | 10.0 |
| c1' | 114.64 | 30.0 |
| a1b1 | 80.0 | -20.0 |
| c1 | 114.64 | -62.72 |
| b2' | 145.0 | 10.0 |
| a2' | 158.68 | 47.59 |
| c2' | 184.39 | 16.95 |
| b2 | 145.0 | -20.0 |
| a2 | 158.68 | -20.0 |
| c2 | 184.39 | -62.72 |

Compass radii are in verified.json.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume the plate parallel to VP with AB vertical. Above XY, draw a'b' = 40 mm. | s1_ab, a', b', ext_a40, ext_b40, dim_base |
| P2 | From the midpoint of a'b', draw the 55 mm altitude to c'. Join and darken a'b'c'. | s1_alt, c', s1_ac, s1_bc, s1_fv, ext_m55, ext_c55, dim_alt |
| P3 | Project down to a line 20 mm below XY to get ab and c. Darken this top view. | locus_20, p3_ab, p3_c, ab, c, s1_tv, dim_front |
| P4 | Stage 2: redraw a1'b1'. Cut 40 mm arcs from both ends to get c1'. Darken the triangle. | h12_a, h12_b, s2_ab, a1', b1', s2_arc_a, s2_arc_b, c1', s2_ac, s2_bc, s2_fv |
| P5 | Project a1'b1' and c1' down. From a1b1, cut an arc of 55 mm (the altitude) to get c1. | p5_ab, a1b1, p5_c, s2_arc_alt, c1 |
| P6 | Join and darken a1b1c1. Measure its angle with XY: about 51°. | s2_tv_line, s2_tv, p_phi, phi |
| P7 | Stage 3: draw a line at 70° to XY. Mark b2' and a2' on it, 40 mm apart. | p_theta, s3_line, h23_b, b2', s3_arc_len, a2', theta |
| P8 | From a2' and b2', cut 40 mm arcs to get c2'. Join and darken a2'b2'c2'. | s3_arc_a, s3_arc_b, c2', s3_ac, s3_bc, s3_fv |
| P9 | Project down from stage 3 and across from stage 2 to get a2, b2 and c2. | p3_b, p3_a, p3_c2, h23_c, b2, a2, c2 |
| B7 | Join and darken a2b2c2. This is the required top view. | s3_tv |

RESULT: FV: a2'b2'c2'; TV: a2b2c2; φ ≈ 51° (measured); AB at 70° to HP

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
