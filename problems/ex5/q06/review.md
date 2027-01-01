# Ex.5 Q06 — Independent Review (Preliminary: Code & Geometry)

- **Reviewer role**: Independent reviewer (did not author Q6)
- **Target**: `ex5_q06` (`PLANE_RECT_HP`, First Angle, mm)
- **Overall verdict**: **PASS** (VPS sheets pending render)

> [!NOTE]
> This is a preliminary code, geometry, step-text, and `ref.png` vs faculty-sheet review. Rendered VPS sheets are not yet checked and must be reviewed once generated.

## 1. Verbatim Problem Statement — PASS
Compared line-for-line against `docs/102es_syllabus_rules.txt` (Ex.5, Q6):
> A thin rectangular plate of sides 60 mm x 30 mm has its shorter side in the H.P. and inclined at 30° to the V.P. Draw its projections if its top view is a square of 30 mm long sides. Find the inclination of the plane with any reference plane.

- `problems/ex5/q06/verified.json["problem_text"]`: **exact match**.
- `problems/ex5/q06/spec.md`: **exact match**.

## 2. Independent 3D Geometry & Compass Verification — PASS
Verified with a standalone Python script (did **not** import `tools/solve_planes_q06.py`):

| Check | Measured | Target | Error | Status |
|---|---|---|---|---|
| Stage 1 TV `abcd` | 30.0000 × 60.0000 mm, dot = 0.000000 | 30 × 60 rect | 0.0000 mm | PASS |
| Stage 1 FV `a'b'-c'd'` | 60.0000 mm on XY (`y = 0.0`) | 60 mm on XY | 0.0000 mm | PASS |
| Stage 2 TV `a1b1c1d1` | 30.0000 × 30.0000 mm, diag 42.4264 mm, dot = 0.000000 | 30 × 30 square | 0.0000 mm | PASS |
| Stage 2 FV `a1'b1'-c1'd1'` | len 59.9987 mm, θ = 59.9993° | 60 mm, 60.0° | 0.0013 mm / 0.0007° | PASS |
| S1→S2 horizontal alignment | Δy = 0.0000 for `a,b,c,d` | 0.0 mm | 0.0000 mm | PASS |
| S2→S3 height alignment | Δy = 0.0000 for `a',b',c',d'` | 0.0 mm | 0.0000 mm | PASS |
| Stage 3 TV `a2b2c2d2` | 29.9993 × 29.9993 mm, diag 42.4255 mm, dot = 0.000000 | 30 × 30 square | 0.0007 mm | PASS |
| `s3_ref` & `a2b2` angle to XY | `O→a2` 29.9975°, `a2→b2` 30.0007°, `s3_ref` -29.9984° | 30.0° below XY | ≤ 0.0025° | PASS |
| `s3_ad_guide` perpendicularity | -120.0041° | -120.0° (90° from `a2b2`) | 0.0041° | PASS |
| 3D reconstructed plate `ABCD` | AB = CD = 29.9993, BC = DA = 59.9983 mm; AC = BD = 67.0803 mm (exp. 67.0820) | 60 × 30 rect | ≤ 0.0017 mm | PASS |
| 3D orthogonality & planarity | all edge dot products = 0.000000; dist(C, plane ABD) = 0.000000 mm | 0 | 0.000000 | PASS |
| Shorter side AB in HP | `z_A = 0.0`, `z_B = 0.0` mm | 0.0 mm | 0.0000 mm | PASS |
| Shorter side AB to VP | 30.0007° | 30.0° | 0.0007° | PASS |
| Plane inclination to HP | 59.9998° (to VP: 41.4102°) | 60.0° | 0.0002° | PASS |
| First quadrant | A(152,18,0), B(177.98,33,0), C(162.98,58.98,51.96), D(137,43.98,51.96); all `y≥0, z≥0` | Q1 | — | PASS |

### Compass Arcs (tolerance ≤ 0.05 mm)
All 7 compass arcs have `|measure_len - radius| = 0.000000 mm` and pass cleanly through their target points:
- `P4 s2_arc_d`: R=30.0, measure `a1→b1` = 30.0, err 0.0000, hits `d1` (0.00° in `[-9, 9]`), `keep_open=true`
- `P4 s2_arc_c`: R=30.0, measure `a1→b1` = 30.0, err 0.0000, hits `c1` (0.00° in `[-9, 9]`), `keep_open=false`
- `P5 s2_arc_tl`: R=60.0, measure `a'b'→c'd'` = 60.0, err 0.0000, hits `c1'd1'` (60.00° in `[53, 67]`), `keep_open=false`
- `P7 s3_arc_b`: R=30.0, measure `a1→b1` = 30.0, err 0.0000, hits `b2` (-30.00° in `[-38, -22]`), `keep_open=false`
- `P8 s3_arc_d`: R=30.0, measure `a1→b1` = 30.0, err 0.0000, hits `d2` (-120.00° in `[-128, -112]`), `keep_open=true`
- `P8 s3_arc_c_b`: R=30.0, measure `a1→b1` = 30.0, err 0.0000, hits `c2` (-120.00° in `[-128, -112]`), `keep_open=true`
- `P8 s3_arc_c_d`: R=30.0, measure `a1→b1` = 30.0, err 0.0000, hits `c2` (-30.00° in `[-38, -22]`), `keep_open=false`

## 3. Visual Comparison: `ref.png` vs `q5_reference.pdf` page 6 — PASS
- Stage layout, orientation, and projection order match page 6 of `q5_reference.pdf`:
  - Stage 1: `abcd` rectangle (60×30) below XY with shorter side `ab` perpendicular to VP; FV `a'b'-c'd'` on XY.
  - Stage 2: `a1'b1'` on XY, square `a1b1c1d1` (30×30) below XY, `c1d1` projected up to meet the 60 mm arc at `c1'd1'`.
  - Stage 3: reference line down-right at 30° below XY, square `a2b2c2d2` hanging down-left from `a2b2`, vertical projectors up to horizontals from Stage 2 forming closed parallelogram `a2'b2'c2'd2'`.
- `ref.png` is clean and collision-free across all labels, arcs, and given dimensions (`30`, `60`, `φ=30°`).
- Derived angle `θ` is shown symbol-only on `ref.png` (no `60°` leak; faculty sheet writes `θ=60°`).
- Projectors on `ref.png` stop cleanly with uniform overshoot instead of running excessively high as on the hand-drawn sheet.

## 4. STEP Text Audit (`tools/step_text/ex5_steps.json["q06"]`) — PASS (minor nits)
`frame_path`, `verified.json["steps"]`, and `ex5_steps.json["q06"]` all match identically: `B1, P1, P2, P3, P4, P5, P6, P7, P8, P9, B7` (11/11). No derived/trig angle value leaks before `RESULT`:
- `B1`–`P4`: Match action order exactly.
- `P5`: Matches (`p2_cd`, `s2_arc_tl`, `c1'd1'`). *Minor nit*: text says `(a'c')`; `spec.md` says `a'b'-c'd'` (both 60 mm).
- `P6`: Matches (`s2_fv_line`, `s2_fv`, `p_theta`, `theta`). Symbol `θ` only — no numeric leak.
- `P7`: Matches (`O`, `p_phi`, `s3_ref`, `a2`, `s3_arc_b`, `b2`, `phi`). `30°` is given `φ`.
- `P8`: *Minor wording/order nit*: text omits mentioning protractor `p_sq_a` / guide `s3_ad_guide`, and `dot:d2` is ordered after `s3_arc_c_d` (intersection already exists geometrically before `s3_arc_c_d` is swung).
- `P9`: Matches (`h23_cd`, `p3_a`, `p3_b`, `p3_d`, `p3_c`, `a2'`, `b2'`, `c2'`, `d2'`).
- `B7`: Matches (`s3_fv`). Text reads `"Join and darken a2'b2'c2'd2'. Side a2'b2' lies on XY; θ is read in RESULT."` — clean, no leak.

## 5. `spec.md` Check — PASS (1 minor stale text item)
- Assumed distances are stated cleanly on line 14: `side AB is 18 mm in front of VP; Stage 2 at x = 76 mm; Stage 3 vertex a2 at x = 152 mm.` (verified consistent with `coordinates_mm_xy_relative`, including `O` at `152 - 18/tan(30°) = 120.82 mm`).
- **Minor stale-text finding (non-blocking for JSON/video)**: `spec.md` table row `B7` reads `"Join and darken a2'b2'c2'd2'. Side a2'b2' lies on XY; plane is at 60° to HP."` which leaks `60°` and diverges from `tools/step_text/ex5_steps.json["q06"]["B7"]`. Recommend syncing `spec.md` row `B7` to `"θ is read in RESULT."`.

## Pending Items
- VPS rendered contact sheets / frames must be inspected once rendered.
