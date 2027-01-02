# Ex.5 Extra 5 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_EXTRA_CIRCLE_AB | First Angle, mm, +y above XY

## 1. Given & Required
Draw a projection of a circle of 75 mm diameter having the end A of the diameter AB in the H.P. and the end B in the V.P. and the surface inclined at 30° to the H.P. and at 60° to the V.P.

- Circle Ø75 mm
- End A of AB in HP
- End B of AB in VP
- Surface: 30° to HP, 60° to VP

Required: front view and top view of the circle.
Because `θ + φ = 30° + 60° = 90°`, the plane is perpendicular to the Profile Plane (PP).
In the Left-Hand Side View (on PP), the circle appears as a true straight edge `a''b'' = 75 mm` inclined at `30°` to HP (`XY`) and `60°` to VP (`X1Y1`), with `a''` on `XY` and `b''` on `X1Y1`.
Assumed: FV/TV center x = 37.5 mm; profile line `X1Y1` at x = 92.0 mm.

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| O | 92.0 | 0.0 |
| a'' | 156.95 | 0.0 |
| b'' | 92.0 | 37.5 |
| p1 | 134.18 | -17.47 |
| p2 | 105.73 | -13.73 |
| p3 | 88.25 | 9.04 |
| 1''6'' | 147.44 | 5.49 |
| 2''5'' | 124.48 | 18.75 |
| 3''4'' | 101.51 | 32.01 |
| a' | 37.5 | 0.0 |
| b' | 37.5 | 37.5 |
| 1' | 64.02 | 5.49 |
| 2' | 75.0 | 18.75 |
| 3' | 64.02 | 32.01 |
| 4' | 10.98 | 32.01 |
| 5' | 0.0 | 18.75 |
| 6' | 10.98 | 5.49 |
| a | 37.5 | -64.95 |
| 1 | 64.02 | -55.44 |
| 2 | 75.0 | -32.48 |
| 3 | 64.02 | -9.51 |
| b | 37.5 | 0.0 |
| 4 | 10.98 | -9.51 |
| 5 | 0.0 | -32.48 |
| 6 | 10.98 | -55.44 |

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw XY and vertical profile line X1Y1 intersecting at O. | XY, X, Y, X1Y1, X1, Y1, O |
| P1 | From O, draw the 45° mitre line into the lower-right quadrant. | p_mitre, mitre_line, ang_mitre |
| P2 | Draw edge view a''b'' = 75 mm at 30° to XY and 60° to X1Y1 (a'' on XY, b'' on X1Y1). | p_theta, sv_edge_2h, sv_edge_ext, sv_edge_hb, a'', b'', phi, theta |
| P3 | On a''b'', draw auxiliary semicircle (R=37.5) and divide into 4 equal parts. | sv_semi, sv_rad_p1, sv_rad_p2, sv_rad_p3, sv_perp_1, sv_perp_2, sv_perp_3, p1, p2, p3, 1''6'', 2''5'', 3''4'' |
| P4 | Project a''..b'' left for FV; step off semicircle chord widths across center axis. | fv_axis, h_sv_fv_16, h_sv_fv_25, h_sv_fv_34, h_sv_fv_b, a', b', fv_arc_2, fv_arc_5, fv_arc_1, fv_arc_6, fv_arc_3, fv_arc_4, 1', 2', 3', 4', 5', 6' |
| P5 | Darken the smooth elliptical Front View (75 × 37.5 mm). | fv_ellipse_2h, fv_ellipse_hb |
| P6 | Project a''..b'' down to 45° mitre line and across left into the TV zone. | p_sv_m_16, p_sv_m_25, p_sv_m_34, p_sv_m_a, h_m_tv_34, h_m_tv_25, h_m_tv_16, h_m_tv_a |
| P7 | Drop vertical projectors from FV to meet depth lines; mark a, 1–6, b. | p_fv_tv_ab, p_fv_tv_13, p_fv_tv_2, p_fv_tv_46, p_fv_tv_5, a, 1, 2, 3, b, 4, 5, 6 |
| B7 | Draw and darken the smooth elliptical Top View (75 × 64.95 mm). | tv_ellipse_2h, tv_ellipse_hb, ext_5, ext_2, dim_dia |

RESULT: SV: a''b'' edge = 75 mm; FV: ellipse 75 × 37.5 mm; TV: ellipse 75 × 64.95 mm; A in HP, B in VP (θ+φ=90°)

### Notes
- Auxiliary semicircle (R = 37.5 mm) below `a''b''` divided into 4 equal parts gives 8 circle points (`a, 1, 2, 3, b, 4, 5, 6`).
- Smooth ellipses rendered via `op: "polyline"` (49 dense points, `closed: true`, `two_h` construction + `hb` darkened).
- Compass transfers include `measure: {from, to}` with |dist - r| <= 0.05 mm.
- Horizontal/aligned dim labels placed cleanly clear of strokes; given angles labelled `θ=30°` and `φ=60°`.
