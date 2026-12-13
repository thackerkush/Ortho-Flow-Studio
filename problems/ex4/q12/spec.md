# Ex.4 Q12 — 70 mm line, theta 30, phi 45, A in HP and VP

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TL_THETA_PHI | First Angle, mm

## 1. Given & Required (Parameters)
- Problem: A line AB, 70 mm long, has its end A in both the H.P. and the V.P. It is inclined at 30° to the H.P. and at 45° to the V.P. Draw its projections.
- Given: {"TL": 70, "theta": 30, "phi": 45, "A": {"z": 0, "y": 0}}
- Required: FV, TV, alpha, beta
- Assumption: line in first quadrant

## 2. Verified Coordinates & Step Order
Derived: TL 70.0 | θ 30.0° | φ 45.0° | FV 49.5 | TV 60.62 | α 45.0° | β 54.74° | Δz 35.0 | Δy 49.5 | x-span 35.0
A: in HP, in VP (quadrant in HP and VP (on XY)) | B: 35 mm above HP, 49.5 mm in front of VP (quadrant I)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | 0.00 |
| b' | 35.00 | 35.00 |
| a | 0.00 | 0.00 |
| b | 35.00 | -49.50 |
| b1' | 60.62 | 35.00 |
| b1 | 60.62 | 0.00 |
| b2' | 49.50 | 0.00 |
| b2 | 49.50 | -49.50 |

Arcs: centre a' r = 49.5 (b2'→b'); centre a r = 60.62 (b1→b). Loci: b' at y = 35.0; b at y = -49.50.
QC: sin²θ+sin²φ = 0.75 (≤1) | recompute diff = 0.0 | given-checks pass = True
Step order: B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7

## 3. Antigravity Scene Spec
wait = max(min hold, VO length) + 0.5 s. ≤2 simultaneous animations, run_time ≤1.5.

| # | Frame | Instrument action | Line weight | Labels | Min hold (s) |
|---|---|---|---|---|---|
| 1 | B1 | Pin Givens top-left; scale draws XY. | XY 2H 2.0 #1E293B | Given, X, Y | 1.5 |
| 2 | B2 | Mark a' = a on XY (A is in HP and VP). | 2H 1.5 + dots 4.0 | a', a, aligned mm dims | 1.2 |
| 3 | B3-θ | Protractor at a' sets θ = 30° to the FV baseline; scale marks TL = 70 mm to b1' (60.62, 35.00). | 2H 1.5 faint | θ, b1' | 1.2 |
| 4 | B3-φ | Protractor at a sets φ = 45° to the TV baseline; scale marks TL = 70 mm to b2 (49.50, -49.50). | 2H 1.5 faint | φ, b2 | 1.2 |
| 5 | B4 | Locus of b': horizontal through b1' (35 mm above XY); Locus of b: horizontal through b2 (49.5 mm below XY). | dash-dot 1.5 #B91C1C | Locus of b', Locus of b | 1.0 |
| 6 | B5 | Projectors b1'→b1 (TV baseline) and b2→b2' (FV baseline). Compass: centre a', r = a'b2' = 49.5 cuts Locus of b' at b'; centre a, r = ab1 = 60.62 cuts Locus of b at b. | 2H 1.5 continuous arcs (NOT dash-dot) | b1, b2' | 1.2 |
| 7 | B6 | Vertical projector through b' and b (x = 35 from the a'a projector, must align); draw thin a'b' and ab. | 2H 1.5 | b', b | 1.0 |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 45° and β = 54.74°; RESULT box bottom-right: FV (a'b') = 49.5 mm; TV (ab) = 60.62 mm; α = 45.00°; β = 54.74°. | HB 4.0 #0F172A | α, β, RESULT | 2.0 |
