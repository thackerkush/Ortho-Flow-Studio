# Ex.4 Q07 — TL 80, TV 65, FV 55, A in HP

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TL_TV_FV | First Angle, mm

## 1. Given & Required (Parameters)
- Problem: The top view of an 80 mm long straight line AB, measures 65 mm, while the length of its front view is 55 mm. The end A is in the H.P. and 12 mm in front of the V.P. Draw the projections of the line and find its inclinations with the H.P. and the V.P. Assume line AB to be in the first quadrant.
- Given: {"TL": 80, "TV": 65, "FV": 55, "A": {"z": 0, "y": 12}}
- Required: theta, phi
- Assumption: line in first quadrant

## 2. Verified Coordinates & Step Order
Derived: TL 80.0 | θ 35.66° | φ 46.57° | FV 55.0 | TV 65.0 | α 57.99° | β 63.35° | Δz 46.64 | Δy 58.09 | x-span 29.15
A: in HP, 12 mm in front of VP (quadrant in HP, in front of VP (boundary I/IV)) | B: 46.64 mm above HP, 70.09 mm in front of VP (quadrant I)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | 0.00 |
| b' | 29.15 | 46.64 |
| a | 0.00 | -12.00 |
| b | 29.15 | -70.09 |
| b1' | 65.00 | 46.64 |
| b1 | 65.00 | -12.00 |
| b2' | 55.00 | 0.00 |
| b2 | 55.00 | -70.09 |

Arcs: centre a' r = 55.0 (b2'→b'); centre a r = 65.0 (b1→b). Loci: b' at y = 46.64; b at y = -70.09.
QC: sin²θ+sin²φ = 0.867188 (≤1) | recompute diff = 0.0 | given-checks pass = True
Step order: B1 → B2 → B3-T1 → B3-T2 → B4 → B5 → B6 → B7

## 3. Antigravity Scene Spec
wait = max(min hold, VO length) + 0.5 s. ≤2 simultaneous animations, run_time ≤1.5.

| # | Frame | Instrument action | Line weight | Labels | Min hold (s) |
|---|---|---|---|---|---|
| 1 | B1 | Pin Givens top-left; scale draws XY. | XY 2H 2.0 #1E293B | Given, X, Y | 1.5 |
| 2 | B2 | Vertical scale draws projector through A; plot a' on XY, a 12 mm below XY. | 2H 1.5 + dots 4.0 | a', a, aligned mm dims | 1.2 |
| 3 | B3-T1 | Mark b1 on TV baseline, ab1 = TV = 65; raise perpendicular at b1; compass centre a', r = TL = 80 cuts it at b1' (65.00, 46.64); protractor reads θ = 35.66° at a'. | 2H 1.5 faint | b1, b1', θ | 1.2 |
| 4 | B3-T2 | Mark b2' on FV baseline, a'b2' = FV = 55; drop perpendicular at b2'; compass centre a, r = TL = 80 cuts it at b2 (55.00, -70.09); protractor reads φ = 46.57° at a. | 2H 1.5 faint | b2', b2, φ | 1.2 |
| 5 | B4 | Locus of b': horizontal through b1' (46.64 mm above XY); Locus of b: horizontal through b2 (70.09 mm below XY). | dash-dot 1.5 #B91C1C | Locus of b', Locus of b | 1.0 |
| 6 | B5 | Projectors b1'→b1 (TV baseline) and b2→b2' (FV baseline). Compass: centre a', r = a'b2' = 55 cuts Locus of b' at b'; centre a, r = ab1 = 65 cuts Locus of b at b. | 2H 1.5 continuous arcs (NOT dash-dot) | b1, b2' | 1.2 |
| 7 | B6 | Vertical projector through b' and b (x = 29.15 from the a'a projector, must align); draw thin a'b' and ab. | 2H 1.5 | b', b | 1.0 |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 57.99° and β = 63.35°; RESULT box bottom-right: θ = 35.66° (to HP); φ = 46.57° (to VP). | HB 4.0 #0F172A | α, β, RESULT | 2.0 |
