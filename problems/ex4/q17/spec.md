# Ex.4 Q17 — AB, phi 30, TV 60, A 10 above HP 60 in front, B 20 in front

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: PHI_TV_BY | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B3-φ → B4 → B5 → B6 → B3-θ → B7) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); same frame IDs but different order/content (see docs/frames_extension.md)

## 1. Given & Required (Parameters)
- Problem: A line AB, inclined at 30° to the V.P. has its end A 10 mm above the H.P. and 60 mm in front of the V.P., while the end B is 20 mm in front of the V.P. The top view of the line measures 60 mm. Draw the projections of the line and find its true length and true inclination with the H.P. Assume line AB to be in the first quadrant.
- Given: {"phi": 30, "TV": 60, "A": {"z": 10, "y": 60}, "B": {"y": 20}}
- Required: TL, theta
- Assumption: line in first quadrant

## 2. Verified Coordinates & Step Order
Derived: TL 80.0 | θ 41.41° | φ 30.0° | FV 69.28 | TV 60.0 | α 49.8° | β 41.81° | Δz 52.92 | Δy -40.0 | x-span 44.72
A: 10 mm above HP, 60 mm in front of VP (quadrant I) | B: 62.92 mm above HP, 20 mm in front of VP (quadrant I)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | 10.00 |
| b' | 44.72 | 62.92 |
| a | 0.00 | -60.00 |
| b | 44.72 | -20.00 |
| b1' | 60.00 | 62.92 |
| b1 | 60.00 | -60.00 |
| b2' | 69.28 | 10.00 |
| b2 | 69.28 | -20.00 |

Arcs: centre a' r = 69.28 (b2'→b'); centre a r = 60.0 (b1→b). Loci: b' at y = 62.92; b at y = -20.00.
QC: sin²θ+sin²φ = 0.6875 (≤1) | recompute diff = 0.0 | given-checks pass = True
Faculty sheet (handwritten, reference only): MATCH | diffs {'TL': 0.0, 'theta': 1.41} (tolerance 2.0 mm / 3.0°) | Sheet writes B as 10 mm below XY; the question says 20 mm in front of the V.P. (only 20 mm gives TL = 80). | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B3-φ → B4 → B5 → B6 → B3-θ → B7 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Vertical scale draws projector through A; plot a' 10 mm above XY, a 60 mm below XY. | 2H + dots | a', a, aligned mm dims |
| 3 | B3-φ | Protractor at a sets φ = 30° to the TV baseline (rising toward the front line of b); scale runs until it meets Locus of b (20 mm below XY) at b2 (69.28, -20.00): ab2 = TL = 80. | 2H faint | φ, b2 |
| 4 | B4 | Locus of b: horizontal through b2 (20 mm below XY); compass centre a, r = TV = 60 cuts Locus of b at b (44.72, -20.00). | Locus dash-dot | Locus of b, b |
| 5 | B5 | Project b2 to the FV baseline through a' = b2' (a'b2' = FV = 69.28); compass centre a', r = FV cuts the vertical projector through b at b' (44.72, 62.92). | 2H continuous arc | b2', b' |
| 6 | B6 | Draw thin a'b' ; Locus of b': horizontal through b' (62.92 mm above XY). | 2H / Locus dash-dot | b', Locus of b' |
| 7 | B3-θ | (derived) Compass centre a, r = ab = 60, swing b to the TV baseline = b1; project to Locus of b' = b1' (60.00, 62.92); a'b1' = TL = 80; protractor reads θ = 41.41° at a'. | 2H faint | b1, b1', θ |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 49.8° and β = 41.81°; RESULT card (appears only after all steps; bottom-right): TL = 80 mm; θ = 41.41° (to HP); angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 9 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 10 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 11 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.05 for this problem).
