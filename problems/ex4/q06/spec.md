# Ex.4 Q06 — 80 mm line, theta 30, phi 45, A in first quadrant

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TL_THETA_PHI | First Angle, mm

## 1. Given & Required (Parameters)
- Problem: An 80 mm long line AB is inclined at an angle of 30° to the H.P. and 45° to the V.P. Its one end A is 20 mm above the H.P. and 10 mm in front of the V.P. Draw its projections. Find the position of the point B from the HP & the VP. Assume line AB to be in the first quadrant.
- Given: {"TL": 80, "theta": 30, "phi": 45, "A": {"z": 20, "y": 10}}
- Required: FV, TV, alpha, beta, B_pos
- Assumption: line in first quadrant

## 2. Verified Coordinates & Step Order
Derived: TL 80.0 | θ 30.0° | φ 45.0° | FV 56.57 | TV 69.28 | α 45.0° | β 54.74° | Δz 40.0 | Δy 56.57 | x-span 40.0
A: 20 mm above HP, 10 mm in front of VP (quadrant I) | B: 60 mm above HP, 66.57 mm in front of VP (quadrant I)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | 20.00 |
| b' | 40.00 | 60.00 |
| a | 0.00 | -10.00 |
| b | 40.00 | -66.57 |
| b1' | 69.28 | 60.00 |
| b1 | 69.28 | -10.00 |
| b2' | 56.57 | 20.00 |
| b2 | 56.57 | -66.57 |

Arcs: centre a' r = 56.57 (b2'→b'); centre a r = 69.28 (b1→b). Loci: b' at y = 60.0; b at y = -66.57.
QC: sin²θ+sin²φ = 0.75 (≤1) | recompute diff = 0.0 | given-checks pass = True
Step order: B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7

## 3. Antigravity Scene Spec
wait = max(min hold, VO length) + 0.5 s. ≤2 simultaneous animations, run_time ≤1.5.

| # | Frame | Instrument action | Line weight | Labels | Min hold (s) |
|---|---|---|---|---|---|
| 1 | B1 | Pin Givens top-left; scale draws XY. | XY 2H 2.0 #1E293B | Given, X, Y | 1.5 |
| 2 | B2 | Vertical scale draws projector through A; plot a' 20 mm above XY, a 10 mm below XY. | 2H 1.5 + dots 4.0 | a', a, aligned mm dims | 1.2 |
| 3 | B3-θ | Protractor at a' sets θ = 30° to the FV baseline; scale marks TL = 80 mm to b1' (69.28, 60.00). | 2H 1.5 faint | θ, b1' | 1.2 |
| 4 | B3-φ | Protractor at a sets φ = 45° to the TV baseline; scale marks TL = 80 mm to b2 (56.57, -66.57). | 2H 1.5 faint | φ, b2 | 1.2 |
| 5 | B4 | Locus of b': horizontal through b1' (60 mm above XY); Locus of b: horizontal through b2 (66.57 mm below XY). | dash-dot 1.5 #B91C1C | Locus of b', Locus of b | 1.0 |
| 6 | B5 | Projectors b1'→b1 (TV baseline) and b2→b2' (FV baseline). Compass: centre a', r = a'b2' = 56.57 cuts Locus of b' at b'; centre a, r = ab1 = 69.28 cuts Locus of b at b. | 2H 1.5 continuous arcs (NOT dash-dot) | b1, b2' | 1.2 |
| 7 | B6 | Vertical projector through b' and b (x = 40 from the a'a projector, must align); draw thin a'b' and ab. | 2H 1.5 | b', b | 1.0 |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 45° and β = 54.74°; RESULT box bottom-right: FV (a'b') = 56.57 mm; TV (ab) = 69.28 mm; α = 45.00°; β = 54.74°; b: 60 mm above HP; b: 66.57 mm in front of VP. | HB 4.0 #0F172A | α, β, RESULT | 2.0 |
