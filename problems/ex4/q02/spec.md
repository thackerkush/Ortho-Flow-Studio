# Ex.4 Q02 — Projection of points

STATUS: AWAITING_FACULTY_CONFIRM | route: POINTS | First Angle, mm

## 1. Given & Required
A point P is 30 mm in front of VP, 40 mm above HP and 50 mm from RPP. Draw its projections.

- P: 40 mm above HP
- 30 mm in front of VP
- 50 mm from RPP

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| p' | 0 | 40 |
| p | 0 | -30 |
| p'' | 80 | 40 |
| O | 50 | 0 |

## 3. Antigravity Scene Spec
| Frame | STEP text | Draw |
|---|---|---|
| B1 | Draw reference line XY (2H) and label X, Y. | XY, X, Y |
| P2 | Draw a projector perpendicular to XY. | proj_p |
| P3 | Mark p' 40 mm above XY. | p', ext_p_z, dim_p_z |
| P4 | Mark p 30 mm below XY. | p, ext_p_y, dim_p_y |
| S1 | Draw X1Y1 perpendicular to XY, 50 mm right of the projector, to represent RPP. | X1Y1, X1, Y1, O, ext_profile, dim_profile |
| S2 | Draw a horizontal from p to X1Y1. With centre O, turn it up to XY. | h_tv, arc_side |
| B7 | Draw a vertical from there and a horizontal from p'. They meet at p''. | v_side, h_fv, p'' |

RESULT: p': 40 mm above XY; p: 30 mm below XY; p'': 30 mm from X1Y1, 40 mm above XY
