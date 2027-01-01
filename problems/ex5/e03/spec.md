# Ex.5 Extra 3 (`e03`) — Projections of planes

STATUS: AWAITING_FACULTY_CONFIRM | route: PLANE_EXTRA_PENT_CORNER | First Angle, mm, +y above XY

## 1. Given & Required
ABCDE is a regular pentagonal plate of 40 mm sides. It has its corner A in the HP. The plate is inclined to the HP such that the plan length of edges AB & AE is 35 mm. The side CD is parallel to both the reference planes. Draw the projections of the plate & find its inclination with the HP.

- Pentagon, side = 40 mm
- Corner A in HP
- Plan AB = AE = 35 mm
- Side CD || HP & VP

Required: front view, top view, and inclination of the plate with HP (derived θ = 55.45°).
Assumed distances: Stage 1 symmetry axis at y = -46 mm; Stage 2 at x = 82 mm; Stage 3 corner a2 at (162, -18) mm.

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
| a | 0.0 | -46.0 |
| b | 23.51 | -13.64 |
| e | 23.51 | -78.36 |
| c | 61.55 | -26.0 |
| d | 61.55 | -66.0 |
| a' | 0.0 | 0.0 |
| b'e' | 23.51 | 0.0 |
| c'd' | 61.55 | 0.0 |
| a1 | 82.0 | -46.0 |
| b1 | 95.33 | -13.64 |
| e1 | 95.33 | -78.36 |
| a1' | 82.0 | 0.0 |
| b1'e1' | 95.33 | 19.36 |
| c1'd1' | 116.91 | 50.7 |
| c1 | 116.91 | -26.0 |
| d1 | 116.91 | -66.0 |
| a2 | 162.0 | -18.0 |
| b2 | 194.36 | -31.33 |
| e2 | 129.64 | -31.33 |
| c2 | 182.0 | -52.91 |
| d2 | 142.0 | -52.91 |
| a2' | 162.0 | 0.0 |
| b2' | 194.36 | 19.36 |
| c2' | 182.0 | 50.7 |
| d2' | 142.0 | 50.7 |
| e2' | 129.64 | 19.36 |

Compass transfers: `s2_arc_b1`/`s2_arc_e1` R=35 mm; `s2_arc_be` R=23.51 mm from `a'-b'e'`; `s2_arc_cd` R=61.55 mm from `a'-c'd'`; `s3_arc_b2`/`s3_arc_e2` R=35 mm from `a1-b1`; `s3_arc_c2`/`s3_arc_d2` R=40.23 mm from `a1-c1`.

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
| B1 | Draw the reference line XY and mark X and Y. | XY, X, Y |
| P1 | Assume plate flat on HP, cd perp to VP. Draw ab, ae = 40 mm at ±54° from axis. | s1_axis, a, p_a_b, s1_ab, b, p_a_e, s1_ae, e |
| P2 | At b and e, set 108° and mark c, d at 40 mm. Darken true shape abcde. | p_b, s1_bc, c, p_e, s1_ed, d, s1_cd, s1_tv |
| P3 | Project up to XY to get a', b'e' and c'd'. Darken this front view on XY. | p1_a, p1_be, p1_cd, a', b'e', c'd', s1_fv |
| P4 | Stage 2: mark a1 and draw loci from b, e. Cut R=35 mm arcs from a1 for b1, e1. | h12_a, h12_b, h12_e, a1, s2_arc_b1, s2_arc_e1, b1, e1 |
| P5 | Project b1, e1 up. From a1' on XY, cut R=a'b' arc to locate b1'e1'. | a1', p2_a, p2_be, s2_arc_be, b1'e1' |
| P6 | Extend a1'-b1'e1' and cut R=a'c' for c1'd1'. Darken FV and measure θ. | s2_fv_ray, s2_arc_cd, c1'd1', s2_fv, p_theta, theta |
| P7 | Drop projector from c1'd1' to meet loci from c, d at c1, d1. Darken TV. | h12_c, h12_d, p2_cd, c1, d1, s2_tv |
| P8 | Stage 3: rotate TV 90° so c2d2 is parallel to XY using compass arcs. Darken. | s3_axis, h3_be, h3_cd, a2, s3_arc_b2, s3_arc_e2, b2, e2, s3_arc_c2, s3_arc_d2, c2, d2, s3_tv, ext_c2, ext_d2, dim_cd |
| P9 | Project up from Stage 3 and across from Stage 2 to mark a2' to e2'. | h23_be, h23_cd, p3_a, p3_b, p3_e, p3_c, p3_d, a2', b2', c2', d2', e2' |
| B7 | Join and darken a2'b2'c2'd2'e2'. Corner a2' lies on XY; c2'd2' is parallel to both planes. | s3_fv |

RESULT: FV: a2'b2'c2'd2'e2'; TV: a2b2c2d2e2; CD || HP & VP; A in HP; Plane 55.45° to HP

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated left of line, horizontal centered above line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg, `measure` {from, to}, `keep_open`.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader. Derived `θ` is symbol-only on drawing.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
