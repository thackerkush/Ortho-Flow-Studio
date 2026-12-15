# Ex.4 Q14 — AB, TV 80, theta 45, phi 30, B in third quadrant

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TV_THETA_PHI | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B3-TV → B3-φ → B4 → B5 → B6 → B7) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); frames not implemented at all: B3-TV (see docs/frames_extension.md)

## 1. Given & Required (Parameters)
- Problem: A line AB is having its end A 10 mm above the H.P. and 30 mm in front of the V.P. It is inclined at 45° to H.P. and 30° to V.P. The end B is below H.P. and behind V.P. Draw the projections of the line AB if the plan length is 80 mm. Also, find the true length of the line. (Plan = Top View, Elevation = Front View)
- Given: {"TV": 80, "theta": 45, "phi": 30, "dz_sign": -1, "dy_sign": -1, "A": {"z": 10, "y": 30}}
- Required: TL
- Assumption: quadrants as stated in the problem

## 2. Verified Coordinates & Step Order
Derived: TL 113.14 | θ 45.0° | φ 30.0° | FV 97.98 | TV 80.0 | α 54.74° | β 45.0° | Δz -80.0 | Δy -56.57 | x-span 56.57
A: 10 mm above HP, 30 mm in front of VP (quadrant I) | B: 70 mm below HP, 26.57 mm behind VP (quadrant III)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | 10.00 |
| b' | 56.57 | -70.00 |
| a | 0.00 | -30.00 |
| b | 56.57 | 26.57 |
| b1' | 80.00 | -70.00 |
| b1 | 80.00 | -30.00 |
| b2' | 97.98 | 10.00 |
| b2 | 97.98 | 26.57 |

Arcs: centre a' r = 97.98 (b2'→b'); centre a r = 80.0 (b1→b). Loci: b' at y = -70.0; b at y = 26.57.
QC: sin²θ+sin²φ = 0.75 (≤1) | recompute diff = 0.0 | given-checks pass = True
Faculty sheet (handwritten, reference only): MATCH | diffs {'TL': 0.86} (tolerance 2.0 mm / 3.0°) | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B3-TV → B3-φ → B4 → B5 → B6 → B7 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Vertical scale draws projector through A; plot a' 10 mm above XY, a 30 mm below XY. | 2H + dots | a', a, aligned mm dims |
| 3 | B3-TV | Mark b1 on the TV baseline (ab1 = TV = 80); raise the projector at b1; protractor at a' sets θ = 45°; the ray cuts the projector at b1' (80.00, -70.00): a'b1' = TL = 113.14. | 2H faint | b1, b1', θ |
| 4 | B3-φ | Protractor at a sets φ = 30° to the TV baseline; scale marks TL = 113.14 mm to b2 (97.98, 26.57). | 2H faint | φ, b2 |
| 5 | B4 | Locus of b': horizontal through b1' (70 mm below XY); Locus of b: horizontal through b2 (26.57 mm above XY). | Locus dash-dot | Locus of b', Locus of b |
| 6 | B5 | Projectors b1'→b1 (TV baseline) and b2→b2' (FV baseline). Compass: centre a', r = a'b2' = 97.98 cuts Locus of b' at b'; centre a, r = ab1 = 80 cuts Locus of b at b. | 2H continuous arcs (NOT Locus dash-dot) | b1, b2' |
| 7 | B6 | Vertical projector through b' and b (x = 56.57 from the a'a projector, must align); draw thin a'b' and ab. | 2H | b', b |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 54.74° and β = 45°; RESULT card (appears only after all steps; bottom-right): TL = 113.14 mm; angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 9 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 10 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 11 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.05 for this problem).
