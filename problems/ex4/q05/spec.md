# Ex.4 Q05 — Projection of points

STATUS: AWAITING_FACULTY_CONFIRM | route: POINTS | First Angle, mm

## 1. Given & Required
Draw and state the quadrants in which the following points are located. Assume any suitable distance: (1) Front View below XY line and top view above XY line (2) Front View and Top View are below XY line (3) Front View and top view are above XY line (4) Front View above XY line and top view below XY line

- Four cases by position of views
- Distances assumed

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| d' | 0 | -20 |
| d | 0 | 35 |
| e' | 40 | -35 |
| e | 40 | -20 |
| f' | 80 | 25 |
| f | 80 | 40 |
| g' | 120 | 30 |
| g | 120 | -20 |

## 3. Antigravity Scene Spec
| Frame | STEP text | Draw |
|---|---|---|
| B1 | Draw reference line XY (2H) and label X, Y. | XY, X, Y |
| C1 | (1) FV below XY, TV above XY: below HP, behind VP. Third quadrant. | proj_d, d', ext_d_z, dim_d_z, d, ext_d_y, dim_d_y, case_1 |
| C2 | (2) Both below XY: below HP, in front of VP. Fourth quadrant. | proj_e, e', ext_e_z, dim_e_z, e, ext_e_y, dim_e_y, case_2 |
| C3 | (3) Both above XY: above HP, behind VP. Second quadrant. | proj_f, f', ext_f_z, dim_f_z, f, ext_f_y, dim_f_y, case_3 |
| B7 | (4) FV above XY, TV below XY: above HP, in front of VP. First quadrant. | proj_g, g', ext_g_z, dim_g_z, g, ext_g_y, dim_g_y, case_4 |

RESULT: (1) Quadrant III; d': 20 below XY, d: 35 above XY; (2) Quadrant IV; e': 35 below XY, e: 20 below XY; (3) Quadrant II; f': 25 above XY, f: 40 above XY; (4) Quadrant I; g': 30 above XY, g: 20 below XY
