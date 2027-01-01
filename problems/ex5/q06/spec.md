# Ex.5 Q06 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_RECT_HP | First Angle, mm, +y above XY

## 1. Given & Required
A thin rectangular plate of sides 60 mm x 30 mm has its shorter side in the H.P. and inclined at 30° to the V.P. Draw its projections if its top view is a square of 30 mm long sides. Find the inclination of the plane with any reference plane.

- Rectangle 60 x 30 mm
- Shorter side AB in HP
- AB at 30° to VP
- TV is a 30 mm square

Required: front view, top view, and inclination of the plane with HP (derived θ = 60.0°).
Assumed distances: side AB is 18 mm in front of VP; Stage 2 at x = 76 mm; Stage 3 vertex a2 at x = 152 mm.

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -18.0 |
| b | 0.0 | -48.0 |
| c | 60.0 | -48.0 |
| d | 60.0 | -18.0 |
| a'b' | 0.0 | 0.0 |
| c'd' | 60.0 | 0.0 |
| a1'b1' | 76.0 | 0.0 |
| a1 | 76.0 | -18.0 |
| b1 | 76.0 | -48.0 |
| d1 | 106.0 | -18.0 |
| c1 | 106.0 | -48.0 |
| c1'd1' | 106.0 | 51.96 |
| O | 120.82 | 0.0 |
| a2 | 152.0 | -18.0 |
| b2 | 177.98 | -33.0 |
| d2 | 137.0 | -43.98 |
| c2 | 162.98 | -58.98 |
| a2' | 152.0 | 0.0 |
| b2' | 177.98 | 0.0 |
| c2' | 162.98 | 51.96 |
| d2' | 137.0 | 51.96 |

Compass transfers: `s2_arc_d`/`s2_arc_c` R=30 mm from `a1b1`; `s2_arc_tl` R=60 mm from `a'b'-c'd'`; `s3_arc_b`/`s3_arc_d`/`s3_arc_c_b`/`s3_arc_c_d` R=30 mm from `a1b1`.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume plate flat on HP, shorter side ab perp to VP. Draw abcd (60 x 30 mm). | s1_ab, s1_bc, s1_cd, s1_da, a, b, c, d, s1_tv, ext_a, ext_b, dim_ab, ext_b_h, ext_c_h, dim_bc |
| P2 | Project up to XY to get a'b' and c'd'. Darken this front view on XY. | p1_ab, p1_cd, a'b', c'd', s1_fv |
| P3 | Stage 2: mark a1'b1' on XY and project down. Carry horizontals to get a1 and b1. | a1'b1', p2_ab, h12_ad, h12_bc, a1, b1 |
| P4 | Cut 30 mm arcs from a1 and b1 to locate d1 and c1. Darken square a1b1c1d1. | s2_arc_d, s2_arc_c, d1, c1, s2_dc, s2_tv |
| P5 | Project c1d1 up. From a1'b1', cut R=60 mm arc (a'c') to mark c1'd1'. | p2_cd, s2_arc_tl, c1'd1' |
| P6 | Join and darken a1'b1'-c1'd1'. Measure inclination θ with the protractor. | s2_fv_line, s2_fv, p_theta, theta |
| P7 | Stage 3: from O on XY, draw a 30° line below XY. Mark a2 and b2, 30 mm apart. | O, p_phi, s3_ref, a2, s3_arc_b, b2, phi |
| P8 | Draw the 30 mm square a2b2c2d2 perpendicular to a2b2 using compass arcs. Darken. | p_sq_a, s3_ad_guide, s3_arc_d, s3_arc_c_b, s3_arc_c_d, d2, c2, s3_bc, s3_dc, s3_tv |
| P9 | Project up from Stage 3 and across from Stage 2 to mark a2', b2', c2' and d2'. | h23_cd, p3_a, p3_b, p3_d, p3_c, a2', b2', c2', d2' |
| B7 | Join and darken a2'b2'c2'd2'. Side a2'b2' lies on XY; plane is at 60° to HP. | s3_fv |

RESULT: FV: a2'b2'c2'd2'; TV: a2b2c2d2 (square); AB in HP, 30° to VP; Plane 60.0° to HP

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated left of line, horizontal centered below line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg, `measure` {from, to}, `keep_open`.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader. Derived `θ` is symbol-only on drawing.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
