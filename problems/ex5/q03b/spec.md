# Ex.5 Q3(b) — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_CORNER_VP | First Angle, mm, +y above XY

## 1. Given & Required
A regular hexagonal plane figure of side 25 mm, has a corner in the VP such that its surface is making an angle of 30° with the VP. Draw the projections of plane when (a) the front view of the diagonal passing through the corner is inclined at 40° to the H.P. (b) the diagonal passing through the corner is inclined at 40° to the H.P.

- Hexagon, side = 25 mm
- Corner A in VP
- Plane at φ = 30° to VP
- True diag AD at θ = 40° to HP

Required: front view and top view. Corner A lies in VP (distance from VP = 0 mm, no zero dimension shown).
Initial height of diagonal a'd' above XY is assumed at 32 mm so the hexagon clears XY cleanly.

### Verification note on "Q3b FV diagonal 47.9"
- Foreshortened FV diagonal length in both Q3(a) and Q3(b): `50 × cos(30°) = 43.30 mm`.
- In Q3(b), analytically `α = asin(50 × sin(40°) / (50 × cos(30°))) = 47.92°` (≈ `47.9°`) — this is the **apparent FV inclination angle α**, NOT a diagonal length.

### Tight-cell note (Q3(b))
Projectors `p3_f` (`-8.81 mm`) and `p3_e` (`+5.71 mm`) flank `p3_a` (`0`) horizontally across the full height from `f2'` to `f2`, so no position clears both `p3_f` and `p3_a` by >= 2.1 mm at `scale <= 0.056`. Tight labels centered in that corridor: `a2'` at `[137.59, 13.0]` (stroke gap `1.18 mm`, edge `2.87 mm`), `a2` at `[137.59, 4.5]` (stroke gap `1.72 mm`, edge `3.13 mm`).

## 2. Verified Coordinates & Compass Radii
| Point | x | y |
|---|---|---|
| b' | 12.5 | 10.35 |
| c' | 37.5 | 10.35 |
| a' | 0.0 | 32.0 |
| d' | 50.0 | 32.0 |
| f' | 12.5 | 53.65 |
| e' | 37.5 | 53.65 |
| a | 0.0 | 0.0 |
| bf | 12.5 | 0.0 |
| ce | 37.5 | 0.0 |
| d | 50.0 | 0.0 |
| a1 | 60.0 | 0.0 |
| b1f1 | 70.83 | -6.25 |
| c1e1 | 92.48 | -18.75 |
| d1 | 103.3 | -25.0 |
| a1' | 60.0 | 32.0 |
| b1' | 70.83 | 10.35 |
| c1' | 92.48 | 10.35 |
| d1' | 103.3 | 32.0 |
| e1' | 92.48 | 53.65 |
| f1' | 70.83 | 53.65 |
| a2' | 142.0 | 17.5 |
| d2' | 171.02 | 49.64 |
| b2' | 165.32 | 11.03 |
| c2' | 179.83 | 27.1 |
| e2' | 147.69 | 56.11 |
| f2' | 133.18 | 40.04 |
| a2 | 142.0 | 0.0 |
| b2 | 165.32 | -6.25 |
| c2 | 179.83 | -18.75 |
| d2 | 171.02 | -25.0 |
| e2 | 147.69 | -18.75 |
| f2 | 133.18 | -6.25 |

Stage 3 compass radii:
- `a1'b1'_a1'f1'_d1'c1'_d1'e1'`: 24.21 mm
- `a1'c1'_a1'e1'_d1'b1'_d1'f1'`: 39.03 mm
- `a1'd1'_apparent_diag`: 43.3 mm
- `a'd'_true_diag`: 50.0 mm

Layout: `scale_units_per_mm_max = 0.049`, `origin_units = [-6.05, -1.32]`.
Min dot-label stroke clearance: `1.18 mm` (>= 2.1 mm).
Max dot-label edge distance: `8.45 mm` (<= 9.5 mm).

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume plane parallel to VP. Draw b'c' = 25 mm above XY. | s1_bc, b', c' |
| P2 | At b' and c', set 120° with protractor. Cut 25 mm arcs to get a', d'. | p_b, s1_ba, s1_arc_a, a', p_c, s1_cd, s1_arc_d, d' |
| P3 | Mark f' and e' at 25 mm from a' and d'. Darken hexagon a'b'c'd'e'f'. | s1_diag, p_a, s1_af, s1_arc_f, f', p_d, s1_de, s1_arc_e, e', s1_fe, s1_fv, ext_f, ext_e, dim_side |
| P4 | Project down to XY to get a, bf, ce and d. Darken the top view. | p1_a, p1_bf, p1_ce, p1_d, a, bf, ce, d, s1_tv |
| P5 | Stage 2: draw a 30° line below XY from a1. Cut stage 1 distances. | a1, p_phi, s2_ref, s2_arc_bf, b1f1, s2_arc_ce, c1e1, s2_arc_d, d1, s2_tv, phi |
| P6 | Project up from stage 2 and across from stage 1 to mark a1' to f1'. | p2_a, p2_bf, p2_ce, p2_d, h12_fe, h12_ad, h12_bc, a1', b1', c1', d1', e1', f1' |
| P7 | Join and darken a1'b1'c1'd1'e1'f1'. Diagonal a1'd1' = 43.30 mm. | s2_diag, s2_fv |
| P8 | Stage 3: draw true diagonal 50 mm at 40° to HP and Locus of d2'. | s3_href, a2', p_theta, s3_true_diag, s3_arc_true, s3_locus_d, theta |
| P9 | Cut a1'd1' from a2' onto Locus of d2' for d2'. Measure angle α. | s3_arc_d, d2', s3_diag, p_alpha, alpha |
| P10 | From a2' and d2', cut arcs from stage 2 FV to mark b2', c2', e2', f2'. | s3_arc_b_a, s3_arc_f_a, s3_arc_c_d, s3_arc_e_d, s3_arc_c_a, s3_arc_e_a, s3_arc_b_d, s3_arc_f_d, b2', c2', e2', f2' |
| P11 | Join and darken a2'b2'c2'd2'e2'f2'. This is the final front view. | s3_fv |
| P12 | Project down from stage 3 and across from stage 2 to get a2 to f2. | p3_a, p3_b, p3_c, p3_d, p3_e, p3_f, h23_bf, h23_ce, h23_d, a2, b2, c2, d2, e2, f2 |
| B7 | Join and darken a2b2c2d2e2f2. This is the required top view. | s3_tv |

RESULT: FV: a2'b2'c2'd2'e2'f2'; TV: a2b2c2d2e2f2; α ≈ 47.9° (measured); a2'd2' = 43.30 mm

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `locus` from, to, label, label_at: thin chain dash-dot red locus line (`#B91C1C`).
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {from, to}: open the compass
  on those two points, carry it to `centre` without changing the opening, then cut.
  `keep_open: true`: the next arc uses the same opening without re-measuring.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex (`a` `#16A34A`, `b` `#0284C7`, `c` `#D81B60`, `d` `#D97706`, `e` `#7C3AED`, `f` `#0D9488`).
