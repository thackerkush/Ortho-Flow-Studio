# Ex.4 Q08 — TL 100, FV 75, A 50 above HP, B 20 above HP

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TL_FV_BZ | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B3-T2 → B4 → B5 → B6 → B3-θ → B7) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); frames not implemented at all: B3-T2 (see docs/frames_extension.md)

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
Faculty sheet (handwritten, reference only): MATCH | diffs {'theta': 0.46, 'phi': 0.59, 'TV': 0.61} (tolerance 2.0 mm / 3.0°) | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B3-T2 → B4 → B5 → B6 → B3-θ → B7 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Vertical scale draws projector through A; plot a' 50 mm above XY, a 25 mm below XY. | 2H + dots | a', a, aligned mm dims |
| 3 | B3-T2 | Mark b2' on FV baseline, a'b2' = FV = 75; drop perpendicular at b2'; compass centre a, r = TL = 100 cuts it at b2 (75.00, -91.14) (gives b depth 91.14 mm). | 2H faint | b2', b2 |
| 4 | B4 | Locus of b': horizontal at 20 mm above XY (given b height); Locus of b: horizontal through b2 (91.14 mm below XY). | Locus dash-dot | Locus of b', Locus of b |
| 5 | B5 | Compass centre a', r = FV = 75 cuts Locus of b' at b'; vertical projector from b' cuts Locus of b at b. | 2H continuous arc | b' |
| 6 | B6 | Locate b (68.74, -91.14); draw thin a'b' and ab (TV = 95.39 measured). | 2H | b |
| 7 | B3-θ | (derived) Compass centre a, r = ab = 95.39, swing b to TV baseline = b1; project to Locus of b' = b1'; a'b1' = TL = 100; protractor reads θ = 17.46° at a'. | 2H faint | b1, b1', θ |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 23.58° and β = 43.9°; RESULT card (appears only after all steps; bottom-right): θ = 17.46° (to HP); φ = 41.41° (to VP); angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 9 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 10 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 11 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.0453 for this problem).
