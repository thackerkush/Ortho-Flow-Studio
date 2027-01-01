# Ex.5 Extra 1 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_EXTRA_TRUE_SHAPE | First Angle, mm, +y above XY

## 1. Given & Required
The top view of a plate, the surface of which is perpendicular to the V.P. and inclined at 60° to the H.P. is a circle of 60 mm diameter. Draw its three views. Also, draw its true shape.

- TV: circle Ø60 mm
- Surface ⊥ to VP
- Surface at 60° to HP
- Find 3 views & true shape

Required: three views (Top View, Front View, Left-Hand Side View) and True Shape.
Derived measurements (reported in RESULT, not computed in STEP text):
- True shape ellipse: major axis = 120.0 mm (60/cos 60°), minor axis = 60.0 mm
- Side view ellipse (LHSV): height = 103.92 mm (60·tan 60°), width = 60.0 mm

Assumptions (not given in problem):
- Bottom-most point `a'` rests on HP (`y = 0`, on `XY`).
- TV circle center depth `y = -42 mm` below `XY` (so `g` is `12 mm` in front of VP).
- Profile plane `X1Y1` offset `22 mm` right of `e'` (`x = 82 mm`).
- Auxiliary plane `X2Y2` parallel to edge-view FV `a'e'` at `19 mm` offset up-left.

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -42.0 |
| c | 30.0 | -72.0 |
| e | 60.0 | -42.0 |
| g | 30.0 | -12.0 |
| b | 8.79 | -63.21 |
| d | 51.21 | -63.21 |
| f | 51.21 | -20.79 |
| h | 8.79 | -20.79 |
| a' | 0.0 | 0.0 |
| b'h' | 8.79 | 15.22 |
| c'g' | 30.0 | 51.96 |
| d'f' | 51.21 | 88.7 |
| e' | 60.0 | 103.92 |
| a'' | 124.0 | 0.0 |
| b'' | 145.21 | 15.22 |
| c'' | 154.0 | 51.96 |
| d'' | 145.21 | 88.7 |
| e'' | 124.0 | 103.92 |
| f'' | 102.79 | 88.7 |
| g'' | 94.0 | 51.96 |
| h'' | 102.79 | 15.22 |
| a1 | -42.44 | 24.5 |
| b1 | -52.02 | 50.33 |
| c1 | -38.42 | 91.46 |
| d1 | -9.59 | 123.81 |
| e1 | 17.56 | 128.42 |
| f1 | 27.15 | 102.6 |
| g1 | 13.55 | 61.46 |
| h1 | -15.28 | 29.11 |

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Below XY, draw the top view Ø60 circle with diameters ae, cg. | tv_circle_2h, tv_ae, tv_cg, a, c, e, g, ext_g, ext_c, dim_dia |
| P2 | Divide circle into 8 equal parts (a-h) with 45° diameters bf, dh. Darken. | tv_bf, tv_dh, b, d, f, h, tv_circle_hb |
| P3 | Project up to XY. Draw edge-view front view a'e' at 60° to XY. Darken. | p_a, p_bh, p_cg, p_df, p_e, a', p_theta, fv_line, theta, b'h', c'g', d'f', e', fv_hb |
| P4 | Draw vertical line X1Y1 right of FV and a 45° mitre line below XY. | x1y1, X1, Y1, mitre_line, mitre_ang |
| P5 | Carry horizontals from TV to mitre, up to FV projectors, to mark a''-h''. | m_h_g, m_h_hf, m_h_ae, m_h_bd, m_h_c, m_v_g, m_v_hf, m_v_ae, m_v_bd, m_v_c, s_h_bh, s_h_cg, s_h_df, s_h_e, a'', b'', c'', d'', e'', f'', g'', h'' |
| P6 | Join and darken the smooth elliptical side view a''b''c''d''e''f''g''h''. | sv_ellipse_2h, sv_ellipse_hb |
| P7 | Draw X2Y2 parallel to a'e' and project perpendiculars from FV points. | x2y2, X2, Y2, ts_p_a, ts_p_bh, ts_p_cg, ts_p_df, ts_p_e, ts_axis |
| P8 | Transfer TV distances from centerline ae with compass to mark a1-h1. | ts_arc_g, ts_arc_c, ts_arc_h, ts_arc_f, ts_arc_b, ts_arc_d, a1, b1, c1, d1, e1, f1, g1, h1 |
| B7 | Join and darken the smooth elliptical true shape a1b1c1d1e1f1g1h1. | ts_ellipse_2h, ts_ellipse_hb |

RESULT: TV: Ø60 circle (a-h); FV: edge line at 60°; LHSV: 103.92 × 60 ellipse; True shape: 120 × 60 ellipse

### Notes
- 8 equal divisions (`a..h`) matching `ex5_q09`.
- Smooth circle/ellipses rendered via `op: "polyline"` (49 dense points, `closed: true`, `two_h` construction + `hb` darkened).
- First Angle LHSV placed on the right of FV using vertical reference line `X1Y1` and `45°` mitre line below `XY`.
- True shape constructed via auxiliary plane `X2Y2` parallel to edge-view FV `a'e'`, transferring TV perpendicular distances from centerline `ae` using compass (`measure` error = 0.00 mm <= 0.05 mm).
- Given angle `θ=60°` shown with value; no trig formulas or computed values in STEP text.
