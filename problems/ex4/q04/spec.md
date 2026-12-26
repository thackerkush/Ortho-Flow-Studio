# Ex.4 Q04 — Projection of points

STATUS: AWAITING_FACULTY_CONFIRM | route: POINTS | First Angle, mm

## 1. Given & Required
Point "C" is 20 mm above HP and 30 mm in front of VP and 25 mm from LPP. Draw its projections and state the quadrant in which the point is situated.

- C: 20 mm above HP
- 30 mm in front of VP
- 25 mm from LPP

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| c' | 0 | 20 |
| c | 0 | -30 |
| c'' | -55 | 20 |
| O | -25 | 0 |

## 3. Antigravity Scene Spec
| Frame | STEP text | Draw |
|---|---|---|
| B1 | Draw reference line XY (2H) and label X, Y. | XY, X, Y |
| P2 | Draw a projector perpendicular to XY. | proj_c |
| P3 | Mark c' 20 mm above XY. | c', ext_c_z, dim_c_z |
| P4 | Mark c 30 mm below XY. | c, ext_c_y, dim_c_y |
| S1 | Draw X1Y1 perpendicular to XY, 25 mm left of the projector, to represent LPP. | X1Y1, X1, Y1, O, ext_profile, dim_profile |
| S2 | Draw a horizontal from c to X1Y1. With centre O, turn it up to XY. | h_tv, arc_side |
| S3 | Draw a vertical from there and a horizontal from c'. They meet at c''. | v_side, h_fv, c'' |
| B7 | C is above HP and in front of VP: first quadrant. | quadrant inset |

RESULT: c': 20 mm above XY; c: 30 mm below XY; c'': 30 mm from X1Y1, 20 mm above XY; C is in the first quadrant
