# Ex.4 Q09 — PQ, end projectors 60 apart, P in Q1, Q in Q2

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: ENDPROJ_POS | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B4 → B5 → B6 → B3-θ → B3-φ → B7 → B8) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); frames not implemented at all: B8 (see docs/frames_extension.md)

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
Faculty sheet (handwritten, reference only): MATCH | diffs {'TL': 0.05, 'theta': 0.71, 'phi': 0.97} (tolerance 2.0 mm / 3.0°) | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B4 → B5 → B6 → B3-θ → B3-φ → B7 → B8 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Plot p' 5 mm above XY, p 30 mm below XY; end projector 60 mm to the right: plot q' 40 mm above XY, q 50 mm above XY; draw thin p'q' and pq. | 2H + dots | p', p, q', q, aligned mm dims |
| 3 | B4 | Locus of q': horizontal through q' (40 mm above XY); Locus of q: horizontal through q (50 mm above XY). | Locus dash-dot | Locus of q', Locus of q |
| 4 | B5 | Compass centre p, r = pq = TV = 100, swing q to TV baseline = q1; centre p', r = p'q' = FV = 69.46, swing q' to FV baseline = q2'. | 2H continuous arcs | q1, q2' |
| 5 | B6 | Vertical projector from q1 up to Locus of q' = q1' (100.00, 40.00); vertical projector from q2' to Locus of q = q2 (69.46, 50.00). | 2H | q1', q2 |
| 6 | B3-θ | (derived) Join p'q1' = TL = 105.95; protractor reads θ = 19.29° at p'. | 2H faint | θ, TL |
| 7 | B3-φ | (derived) Join pq2 = TL = 105.95; protractor reads φ = 49.03° at p. | 2H faint | φ, TL |
| 8 | B7 | Re-stroke ONLY final p'q' and pq to HB; RESULT card (appears only after all steps; bottom-right): TL = 105.95 mm; θ = 19.29° (to HP); φ = 49.03° (to VP); p in quadrant I; q in quadrant II; angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 9 | B8 | (optional) State quadrants: p in I, q in II. Extend views to XY: VT 22.5 mm right of the p'p projector, 18.12 mm above HP; HT 8.57 mm left of the p'p projector, 41.43 mm in front of VP. | 2H + dots | HT, VT, h', v' |
| 10 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 11 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 12 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.05 for this problem).
