# Ex.4 Q09 — PQ, end projectors 60 apart, P in Q1, Q in Q2

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: ENDPROJ_POS | First Angle, mm

## 1. Given & Required (Parameters)
- Problem: The distance between the end projectors of a straight line PQ is 60 mm. Point P is 5 mm above H.P. and 30 mm in front of the V.P. Point Q is 40 mm above the H.P. and 50 mm behind the V.P. Draw the projections. Find true length of the line PQ and its inclinations with the H.P. and the V.P.
- Given: {"dx": 60, "A": {"z": 5, "y": 30}, "B": {"z": 40, "y": -50}}
- Required: TL, theta, phi, quadrants
- Assumption: quadrants as stated in the problem

## 2. Verified Coordinates & Step Order
Derived: TL 105.95 | θ 19.29° | φ 49.03° | FV 69.46 | TV 100.0 | α 30.26° | β 53.13° | Δz 35.0 | Δy -80.0 | x-span 60.0
P: 5 mm above HP, 30 mm in front of VP (quadrant I) | Q: 40 mm above HP, 50 mm behind VP (quadrant II)

| Point | x | y (XY-relative) |
|---|---|---|
| p' | 0.00 | 5.00 |
| q' | 60.00 | 40.00 |
| p | 0.00 | -30.00 |
| q | 60.00 | 50.00 |
| q1' | 100.00 | 40.00 |
| q1 | 100.00 | -30.00 |
| q2' | 69.46 | 5.00 |
| q2 | 69.46 | 50.00 |

Arcs: centre p' r = 69.46 (q2'→q'); centre p r = 100.0 (q1→q). Loci: q' at y = 40.0; q at y = 50.00.
QC: sin²θ+sin²φ = 0.679287 (≤1) | recompute diff = 0.0 | given-checks pass = True
Step order: B1 → B2 → B4 → B5 → B6 → B3-θ → B3-φ → B7 → B8

## 3. Antigravity Scene Spec
wait = max(min hold, VO length) + 0.5 s. ≤2 simultaneous animations, run_time ≤1.5.

| # | Frame | Instrument action | Line weight | Labels | Min hold (s) |
|---|---|---|---|---|---|
| 1 | B1 | Pin Givens top-left; scale draws XY. | XY 2H 2.0 #1E293B | Given, X, Y | 1.5 |
| 2 | B2 | Plot p' 5 mm above XY, p 30 mm below XY; end projector 60 mm to the right: plot q' 40 mm above XY, q 50 mm above XY; draw thin p'q' and pq. | 2H 1.5 + dots 4.0 | p', p, q', q, aligned mm dims | 1.2 |
| 3 | B4 | Locus of q': horizontal through q' (40 mm above XY); Locus of q: horizontal through q (50 mm above XY). | dash-dot 1.5 #B91C1C | Locus of q', Locus of q | 1.0 |
| 4 | B5 | Compass centre p, r = pq = TV = 100, swing q to TV baseline = q1; centre p', r = p'q' = FV = 69.46, swing q' to FV baseline = q2'. | 2H 1.5 continuous arcs | q1, q2' | 1.2 |
| 5 | B6 | Vertical projector from q1 up to Locus of q' = q1' (100.00, 40.00); vertical projector from q2' to Locus of q = q2 (69.46, 50.00). | 2H 1.5 | q1', q2 | 1.0 |
| 6 | B3-θ | (derived) Join p'q1' = TL = 105.95; protractor reads θ = 19.29° at p'. | 2H 1.5 faint | θ, TL | 1.2 |
| 7 | B3-φ | (derived) Join pq2 = TL = 105.95; protractor reads φ = 49.03° at p. | 2H 1.5 faint | φ, TL | 1.2 |
| 8 | B7 | Re-stroke ONLY final p'q' and pq to HB; RESULT box bottom-right: TL = 105.95 mm; θ = 19.29° (to HP); φ = 49.03° (to VP); p in quadrant I; q in quadrant II. | HB 4.0 #0F172A | RESULT | 2.0 |
| 9 | B8 | (optional) State quadrants: p in I, q in II. Extend views to XY: VT 22.5 mm right of the p'p projector, 18.12 mm above HP; HT 8.57 mm left of the p'p projector, 41.43 mm in front of VP. | 2H 1.5 + dots 4.0 | HT, VT, h', v' | 1.5 |
