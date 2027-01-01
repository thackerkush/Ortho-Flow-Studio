# Ex.5 Q5(b) — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_RHOMBUS_VP | First Angle, mm, +y above XY

## 1. Given & Required
Draw the projections of a rhombus ABCD having diagonals AC=60 mm and BD=40 mm. Its corner A is in the V.P. and the plane is inclined to the V.P. such that its elevation appears to be a square and (a) the front view of the diagonal AC is inclined at 30° to the H.P. and (b) The diagonal AC is inclined at 30° to the H.P. Also find the inclination of the plane with the V.P.

- Rhombus ABCD, AC = 60, BD = 40 mm
- Corner A in VP
- Elevation appears as a square
- AC at 30° to HP

Required: front view, top view, and plane inclination to V.P. (`φ`). Height of diagonal AC above XY is not given; it is assumed as 28 mm. Corner A is in V.P. (zero dimension omitted).

> **Faculty target note (48.6):** Analytically `α = asin(60·sin(30°)/40) = asin(30/40) = 48.5904° ≈ 48.6°`. This is the **apparent front-view diagonal angle `α`**, NOT the diagonal length (which stays `40 mm`).

## 2. Construction Method & Verified Coordinates
Stage 2 elevation is constructed as a square strictly by **equal perpendicular diagonals bisecting each other** (`b1'd1' = 40 mm`, `a1'c1' = 40 mm`, `20 mm` each side of the midpoint; side = `28.28 mm`). Stage 2 TV cuts the true diagonal `AC = 60 mm` by compass arc from `a1` onto the projector of `c1'`. Exact plane inclination to VP: `φ = acos(40/60) = 48.19°` (measured on drawing as symbol `φ`).

Layout: `scale = 0.038`, `origin = [-6.0, -1.0]`, scene box `x=[-6.92, 3.05], y=[-3.00, 2.06]` (clear of Given, STEP, and RESULT cards).

Clearances: min stroke `2.13 mm`, min dot `2.11 mm`, min label `5.24 mm`, max dot-edge `7.99 mm`.

| Point | x | y |
|---|---|---|
| a' | 0.0 | 28.0 |
| c' | 60.0 | 28.0 |
| b' | 30.0 | 8.0 |
| d' | 30.0 | 48.0 |
| a | 0.0 | 0.0 |
| bd | 30.0 | 0.0 |
| c | 60.0 | 0.0 |
| b1' | 98.0 | 8.0 |
| d1' | 98.0 | 48.0 |
| a1' | 78.0 | 28.0 |
| c1' | 118.0 | 28.0 |
| a1 | 78.0 | 0.0 |
| c1 | 118.0 | -44.72 |
| b1d1 | 98.0 | -22.36 |
| a2' | 142.0 | 28.0 |
| c2' | 168.46 | 58.0 |
| b2' | 170.23 | 29.77 |
| d2' | 140.23 | 56.23 |
| a2 | 142.0 | 0.0 |
| b2 | 170.23 | -22.36 |
| c2 | 168.46 | -44.72 |
| d2 | 140.23 | -22.36 |

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume rhombus || VP. Draw horizontal a'c' = 60 mm above XY. | s1_ac, a', c', ext_a60, ext_c60, dim_ac |
| P2 | Bisect a'c' with vertical b'd' = 40 mm. Join and darken a'b'c'd'. | s1_bd, b', d', s1_ab, s1_bc, s1_cd, s1_da, s1_fv, ext_d40, ext_b40, dim_bd |
| P3 | Corner A is in VP. Project to XY for a, bd, c; darken top view. | p1_a, p1_bd, p1_c, a, bd, c, s1_tv |
| P4 | Stage 2: draw vertical diagonal b1'd1' = 40 mm at the same height. | h12_d, h12_b, s2_bd, b1', d1' |
| P5 | Bisect b1'd1' with horizontal a1'c1' = 40 mm. Darken the square. | h12_ac, s2_arc_a, s2_arc_c, a1', c1', s2_ab, s2_bc, s2_cd, s2_da, s2_fv |
| P6 | Drop projectors from stage 2. From a1, cut true AC = 60 mm to c1. | p2_a, a1, p2_bd, p2_c, s2_arc_ac, c1 |
| P7 | Join and darken a1c1, mark b1d1, and measure angle φ to XY. | s2_tv_line, s2_tv, b1d1, p_phi, phi |
| P8 | Stage 3: draw true AC = 60 mm at θ=30° and the Locus of c2'. | h23_a, a2', p_theta, s3_tl_ac, s3_arc_tl, theta, locus_c2p |
| P9 | Cut a1'c1' = 40 mm onto Locus of c2' for c2'; measure angle α. | s3_arc_c, c2', s3_diag_ac, p_alpha, alpha |
| P10 | Cut arcs of square side a1'b1' from a2', c2' to get b2' and d2'. | s3_arc_b1, s3_arc_b2, b2', s3_arc_d1, s3_arc_d2, d2' |
| P11 | Join and darken square a2'b2'c2'd2' with its diagonal b2'd2'. | s3_diag_bd, s3_ab, s3_bc, s3_cd, s3_da, s3_fv |
| P12 | Project down and across from stage 2 to mark a2, b2, c2 and d2. | h23_bd, h23_c, p3_a, p3_b, p3_d, p3_c, a2, b2, c2, d2 |
| B7 | Join and darken a2b2c2d2. This is the required top view. | s3_tv |

RESULT: FV: a2'b2'c2'd2'; TV: a2b2c2d2; φ ≈ 48.19° (measured); α ≈ 48.6° (measured)

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at (thin chain dash-dot red).
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg, `measure` {from, to}, `keep_open`.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
