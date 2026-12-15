# Ex.4 Q10 — TL 90, theta 45, TV at beta 50 to XY, A in VP

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: TL_THETA_BETA | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B3-θ → B4 → B3-β → B6 → B3-φ → B7) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); frames not implemented at all: B3-β (see docs/frames_extension.md)

## 1. Given & Required (Parameters)
- Problem: A line AB, 90 mm long, is inclined at 45° to the H.P. and its top view makes an angle of 50° with the V.P. The end A is 10 mm above the H.P. and in the V.P. Draw its projections and find its true inclination with the V.P. Assume line AB to be in the first quadrant.
- Given: {"TL": 90, "theta": 45, "beta": 50, "A": {"z": 10, "y": 0}}
- Required: phi
- Assumption: line in first quadrant

## 2. Verified Coordinates & Step Order
Derived: TL 90.0 | θ 45.0° | φ 32.8° | FV 75.65 | TV 63.64 | α 57.27° | β 50.0° | Δz 63.64 | Δy 48.75 | x-span 40.91
A: 10 mm above HP, in VP (quadrant in VP, above HP (boundary I/II)) | B: 73.64 mm above HP, 48.75 mm in front of VP (quadrant I)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | 10.00 |
| b' | 40.91 | 73.64 |
| a | 0.00 | 0.00 |
| b | 40.91 | -48.75 |
| b1' | 63.64 | 73.64 |
| b1 | 63.64 | 0.00 |
| b2' | 75.65 | 10.00 |
| b2 | 75.65 | -48.75 |

Arcs: centre a' r = 75.65 (b2'→b'); centre a r = 63.64 (b1→b). Loci: b' at y = 73.64; b at y = -48.75.
QC: sin²θ+sin²φ = 0.793412 (≤1) | recompute diff = 0.0 | given-checks pass = True
Faculty sheet (handwritten, reference only): MATCH | diffs {'phi': 0.2} (tolerance 2.0 mm / 3.0°) | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B3-θ → B4 → B3-β → B6 → B3-φ → B7 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Vertical scale draws projector through A; plot a' 10 mm above XY, a on XY. | 2H + dots | a', a, aligned mm dims |
| 3 | B3-θ | Protractor at a' sets θ = 45° to the FV baseline; scale marks TL = 90 mm to b1' (63.64, 73.64). | 2H faint | θ, b1' |
| 4 | B4 | Locus of b': horizontal through b1' (73.64 mm above XY); projector b1'→b1 on TV baseline gives TV = ab1 = 63.64. | Locus dash-dot | Locus of b', b1 |
| 5 | B3-β | Protractor at a sets β = 50° to XY (TV direction toward the front); compass centre a, r = ab1 = 63.64 cuts it at b (40.91, -48.75). | 2H faint + arc | β, b |
| 6 | B6 | Vertical projector from b cuts Locus of b' at b' (40.91, 73.64); draw thin a'b' (FV = 75.65) and ab. | 2H | b', b |
| 7 | B3-φ | (derived) Compass centre a', r = a'b' = 75.65, swing b' to FV baseline = b2'; project to horizontal through b = b2 (75.65, -48.75); ab2 = TL = 90; protractor reads φ = 32.8° at a. | 2H faint | b2', b2, φ |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 57.27° and β = 50°; RESULT card (appears only after all steps; bottom-right): φ = 32.80° (to VP); angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 9 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 10 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 11 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.05 for this problem).
