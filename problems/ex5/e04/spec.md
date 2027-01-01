# Ex.5 Extra 4 — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_EXTRA_TRUE_SHAPE | First Angle, mm, +y above XY

## 1. Given & Required
The top view of a plane object is a regular hexagon of side 40 mm with two sides of the hexagon parallel to XY-line, when the surface of the object is perpendicular to the V.P., inclined at 45° to the HP, and with a corner on the HP. Determine the true shape of the object.

- TV: reg. hexagon, side 40 mm
- Two sides || to XY-line
- Surface ⊥ VP, θ = 45° to HP
- Corner A on HP

Required: true shape of the object.
Result: elongated symmetrical hexagon `a1b1c1d1e1f1`:
- Length across corners `a1d1` = 113.14 mm (`80 / cos 45°`)
- Height across flats = 69.28 mm (`40√3`)
- Horizontal sides `b1c1 = e1f1` = 56.57 mm (`40 / cos 45°`)
- Inclined sides `a1b1 = c1d1 = d1e1 = f1a1` = 44.72 mm

Distances from VP are not given; assumed values:
- Stage 1 top flat edge `ef` in front of VP: 11.0 mm (centre at 45.64 mm in front of VP)
- Stage 2 rebatment origin `a1'` at x = 96.0 mm on XY

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| b | 20.0 | -80.28 |
| c | 60.0 | -80.28 |
| a | 0.0 | -45.64 |
| d | 80.0 | -45.64 |
| f | 20.0 | -11.0 |
| e | 60.0 | -11.0 |
| a' | 0.0 | 0.0 |
| b'f' | 20.0 | 20.0 |
| c'e' | 60.0 | 60.0 |
| d' | 80.0 | 80.0 |
| a1' | 96.0 | 0.0 |
| b1'f1' | 124.28 | 0.0 |
| c1'e1' | 180.85 | 0.0 |
| d1' | 209.14 | 0.0 |
| a1 | 96.0 | -45.64 |
| b1 | 124.28 | -80.28 |
| c1 | 180.85 | -80.28 |
| d1 | 209.14 | -45.64 |
| e1 | 180.85 | -11.0 |
| f1 | 124.28 | -11.0 |

Max compass `measure`/`radius` error: 0.0043 mm (tolerance <= 0.05 mm).

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Below XY, draw horizontal side bc = 40 mm and mark b and c. | s1_bc, b, c, ext_b, ext_c, dim_side |
| P2 | At b and c, set 120° outward. Cut 40 mm arcs to mark a and d. | p_b, s1_ba, s1_arc_a, a, p_c, s1_cd, s1_arc_d, d |
| P3 | At a and d, set 120°. Mark f and e 40 mm away; darken abcdef. | p_a, s1_af, s1_arc_f, f, p_d, s1_de, s1_arc_e, e, s1_fe, s1_tv |
| P4 | Project up from a, bf, ce, d. From a' on XY draw a 45° line. | p1_a, p1_bf, p1_ce, p1_d, a', p_theta, s1_fv_ray, theta |
| P5 | Mark b'f', c'e', d' on the 45° line and darken the edge view. | b'f', c'e', d', s1_fv |
| P6 | Mark a1' on XY. Transfer a'b'f', a'c'e', a'd' onto XY with arcs. | a1', s2_arc_bf, b1'f1', s2_arc_ce, c1'e1', s2_arc_d, d1', s2_fv |
| P7 | Project across from a to f and drop verticals from a1' to d1'. | h12_a, h12_b, h12_f, p2_a, p2_bf, p2_ce, p2_d |
| P8 | Mark intersections a1, b1, c1, d1, e1, f1. | a1, b1, c1, d1, e1, f1 |
| B7 | Join and darken a1b1c1d1e1f1 for the true shape. | s2_ts |

RESULT: True shape: a1b1c1d1e1f1; Elongated hexagon; a1d1 = 113.14 mm; b1c1 = e1f1 = 56.57 mm

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: horizontal dim label above line; vertical rotated left of line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. `measure` {from, to} opens compass on those two points; `keep_open: true` reuses opening.
- `darken` HB over listed points (closed or open).
- `angle` vertex, start_deg, end_deg, radius, text, label_at.
- `text` at.
