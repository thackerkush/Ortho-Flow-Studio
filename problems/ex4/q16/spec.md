# Ex.4 Q16 — AB, TL 90, FV 65 at 45 to XY, A in VP below HP, B in third quadrant

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TL_FV_ALPHA | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B3-α → B3-T2 → B4 → B5 → B6 → B3-θ → B7) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); frames not implemented at all: B3-α, B3-T2 (see docs/frames_extension.md)

## 1. Given & Required (Parameters)
- Problem: The front view of a line AB, 90 mm long, measures 65 mm and is inclined at 45° to the XY line. The point A is 20 mm below the H.P. and in the V.P. The point B is in the third quadrant. Draw the projections of the line and find its inclinations with the H.P. and the V.P.
- Given: {"TL": 90, "FV": 65, "alpha": 45, "dz_sign": -1, "dy_sign": -1, "A": {"z": -20, "y": 0}}
- Required: theta, phi
- Assumption: quadrants as stated in the problem

## 2. Verified Coordinates & Step Order
Derived: TL 90.0 | θ 30.71° | φ 43.76° | FV 65.0 | TV 77.38 | α 45.0° | β 53.56° | Δz -45.96 | Δy -62.25 | x-span 45.96
A: 20 mm below HP, in VP (quadrant in VP, below HP (boundary III/IV)) | B: 65.96 mm below HP, 62.25 mm behind VP (quadrant III)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | -20.00 |
| b' | 45.96 | -65.96 |
| a | 0.00 | 0.00 |
| b | 45.96 | 62.25 |
| b1' | 77.38 | -65.96 |
| b1 | 77.38 | 0.00 |
| b2' | 65.00 | -20.00 |
| b2 | 65.00 | 62.25 |

Arcs: centre a' r = 65.0 (b2'→b'); centre a r = 77.38 (b1→b). Loci: b' at y = -65.96; b at y = 62.25.
QC: sin²θ+sin²φ = 0.739198 (≤1) | recompute diff = 0.0 | given-checks pass = True
Faculty sheet (handwritten, reference only): CONFLICT | diffs {'theta': 19.29, 'phi': 15.76} (tolerance 2.0 mm / 3.0°) | Sheet uses FV = 60 (question says 65) and shows θ and φ swapped; FV = 60 would give θ 28.13°, φ 48.19°. | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B3-α → B3-T2 → B4 → B5 → B6 → B3-θ → B7 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Vertical scale draws projector through A; plot a' 20 mm below XY, a on XY. | 2H + dots | a', a, aligned mm dims |
| 3 | B3-α | Protractor at a' sets α = 45° to the FV baseline; scale marks FV = 65 mm to b' (45.96, -65.96). | 2H faint | α, b' |
| 4 | B3-T2 | Mark b2' on the FV baseline, a'b2' = FV = 65; raise the perpendicular at b2'; compass centre a, r = TL = 90 cuts it at b2 (65.00, 62.25); protractor reads φ = 43.76° at a. | 2H faint | b2', b2, φ |
| 5 | B4 | Locus of b': horizontal through b' (65.96 mm below XY); Locus of b: horizontal through b2 (62.25 mm above XY). | Locus dash-dot | Locus of b', Locus of b |
| 6 | B5 | Vertical projector from b' cuts Locus of b at b (45.96, 62.25). | 2H | b |
| 7 | B6 | Draw thin a'b' and ab (TV = 77.38). | 2H | b', b |
| 8 | B3-θ | (derived) Compass centre a, r = ab = 77.38, swing b to the TV baseline = b1; project to Locus of b' = b1' (77.38, -65.96); a'b1' = TL = 90; protractor reads θ = 30.71° at a'. | 2H faint | b1, b1', θ |
| 9 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 45° and β = 53.56°; RESULT card (appears only after all steps; bottom-right): θ = 30.71° (to HP); φ = 43.76° (to VP); angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 10 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 11 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 12 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.0499 for this problem).
