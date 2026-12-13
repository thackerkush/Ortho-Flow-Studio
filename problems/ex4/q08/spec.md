# Ex.4 Q08 — TL 100, FV 75, A 50 above HP, B 20 above HP

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TL_FV_BZ | First Angle, mm

## 1. Given & Required (Parameters)
- Problem: The front view of 100 mm long line AB measures 75 mm. A is 50 mm above H.P. and 25 mm in front of the V.P. B is 20 mm above H.P. Draw the projections of the line and find its inclinations with both the reference planes. Assume line AB to be in the first quadrant.
- Given: {"TL": 100, "FV": 75, "A": {"z": 50, "y": 25}, "B": {"z": 20}}
- Required: theta, phi
- Assumption: line in first quadrant

## 2. Verified Coordinates & Step Order
Derived: TL 100.0 | θ 17.46° | φ 41.41° | FV 75.0 | TV 95.39 | α 23.58° | β 43.9° | Δz -30.0 | Δy 66.14 | x-span 68.74
A: 50 mm above HP, 25 mm in front of VP (quadrant I) | B: 20 mm above HP, 91.14 mm in front of VP (quadrant I)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | 50.00 |
| b' | 68.74 | 20.00 |
| a | 0.00 | -25.00 |
| b | 68.74 | -91.14 |
| b1' | 95.39 | 20.00 |
| b1 | 95.39 | -25.00 |
| b2' | 75.00 | 50.00 |
| b2 | 75.00 | -91.14 |

Arcs: centre a' r = 75.0 (b2'→b'); centre a r = 95.39 (b1→b). Loci: b' at y = 20.0; b at y = -91.14.
QC: sin²θ+sin²φ = 0.5275 (≤1) | recompute diff = 0.0 | given-checks pass = True
Step order: B1 → B2 → B3-T2 → B4 → B5 → B6 → B3-θ → B7

## 3. Antigravity Scene Spec
wait = max(min hold, VO length) + 0.5 s. ≤2 simultaneous animations, run_time ≤1.5.

| # | Frame | Instrument action | Line weight | Labels | Min hold (s) |
|---|---|---|---|---|---|
| 1 | B1 | Pin Givens top-left; scale draws XY. | XY 2H 2.0 #1E293B | Given, X, Y | 1.5 |
| 2 | B2 | Vertical scale draws projector through A; plot a' 50 mm above XY, a 25 mm below XY. | 2H 1.5 + dots 4.0 | a', a, aligned mm dims | 1.2 |
| 3 | B3-T2 | Mark b2' on FV baseline, a'b2' = FV = 75; drop perpendicular at b2'; compass centre a, r = TL = 100 cuts it at b2 (75.00, -91.14) (gives b depth 91.14 mm). | 2H 1.5 faint | b2', b2 | 1.2 |
| 4 | B4 | Locus of b': horizontal at 20 mm above XY (given b height); Locus of b: horizontal through b2 (91.14 mm below XY). | dash-dot 1.5 #B91C1C | Locus of b', Locus of b | 1.0 |
| 5 | B5 | Compass centre a', r = FV = 75 cuts Locus of b' at b'; vertical projector from b' cuts Locus of b at b. | 2H 1.5 continuous arc | b' | 1.2 |
| 6 | B6 | Locate b (68.74, -91.14); draw thin a'b' and ab (TV = 95.39 measured). | 2H 1.5 | b | 1.0 |
| 7 | B3-θ | (derived) Compass centre a, r = ab = 95.39, swing b to TV baseline = b1; project to Locus of b' = b1'; a'b1' = TL = 100; protractor reads θ = 17.46° at a'. | 2H 1.5 faint | b1, b1', θ | 1.2 |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 23.58° and β = 43.9°; RESULT box bottom-right: θ = 17.46° (to HP); φ = 41.41° (to VP). | HB 4.0 #0F172A | α, β, RESULT | 2.0 |
