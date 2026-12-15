# Ex.4 Q07 — TL 80, TV 65, FV 55, A in HP

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TL_TV_FV | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B3-T1 → B3-T2 → B4 → B5 → B6 → B7) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); frames not implemented at all: B3-T1, B3-T2 (see docs/frames_extension.md)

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
QC: sin²θ+sin²φ = 0.867187 (≤1) | recompute diff = 0.0 | given-checks pass = True
Faculty sheet (handwritten, reference only): MATCH | diffs {'theta': 0.66, 'phi': 1.43} (tolerance 2.0 mm / 3.0°) | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B3-T1 → B3-T2 → B4 → B5 → B6 → B7 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Vertical scale draws projector through A; plot a' on XY, a 12 mm below XY. | 2H + dots | a', a, aligned mm dims |
| 3 | B3-T1 | Mark b1 on TV baseline, ab1 = TV = 65; raise perpendicular at b1; compass centre a', r = TL = 80 cuts it at b1' (65.00, 46.64); protractor reads θ = 35.66° at a'. | 2H faint | b1, b1', θ |
| 4 | B3-T2 | Mark b2' on FV baseline, a'b2' = FV = 55; drop perpendicular at b2'; compass centre a, r = TL = 80 cuts it at b2 (55.00, -70.09); protractor reads φ = 46.57° at a. | 2H faint | b2', b2, φ |
| 5 | B4 | Locus of b': horizontal through b1' (46.64 mm above XY); Locus of b: horizontal through b2 (70.09 mm below XY). | Locus dash-dot | Locus of b', Locus of b |
| 6 | B5 | Projectors b1'→b1 (TV baseline) and b2→b2' (FV baseline). Compass: centre a', r = a'b2' = 55 cuts Locus of b' at b'; centre a, r = ab1 = 65 cuts Locus of b at b. | 2H continuous arcs (NOT Locus dash-dot) | b1, b2' |
| 7 | B6 | Vertical projector through b' and b (x = 29.15 from the a'a projector, must align); draw thin a'b' and ab. | 2H | b', b |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 57.99° and β = 63.35°; RESULT card (appears only after all steps; bottom-right): θ = 35.66° (to HP); φ = 46.57° (to VP); angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 9 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 10 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 11 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.05 for this problem).
