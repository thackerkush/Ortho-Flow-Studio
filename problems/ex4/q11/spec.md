# Ex.4 Q11 — AB, end projectors 60 apart, A in Q4, B in Q3, phi 45

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: ENDPROJ_PHI | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B4 → B3-φ → B5 → B6 → B3-θ → B7 → B8) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); frames not implemented at all: B8 (see docs/frames_extension.md)

## 1. Given & Required (Parameters)
- Problem: The distance between end projectors of a straight line AB is 60 mm. The point A is 10 mm below the H.P. and 20 mm in front of the V.P. The end B is in the third quadrant and 60 mm behind the V.P. Draw the projections of the line if it is inclined at 45° to the V.P. Also, determine its true length and true inclination with the H.P.
- Given: {"dx": 60, "phi": 45, "dz_sign": -1, "A": {"z": -10, "y": 20}, "B": {"y": -60}}
- Required: TL, theta, quadrants
- Assumption: quadrants as stated in the problem

## 2. Verified Coordinates & Step Order
Derived: TL 113.14 | θ 27.89° | φ 45.0° | FV 80.0 | TV 100.0 | α 41.41° | β 53.13° | Δz -52.92 | Δy -80.0 | x-span 60.0
A: 10 mm below HP, 20 mm in front of VP (quadrant IV) | B: 62.92 mm below HP, 60 mm behind VP (quadrant III)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | -10.00 |
| b' | 60.00 | -62.92 |
| a | 0.00 | -20.00 |
| b | 60.00 | 60.00 |
| b1' | 100.00 | -62.92 |
| b1 | 100.00 | -20.00 |
| b2' | 80.00 | -10.00 |
| b2 | 80.00 | 60.00 |

Arcs: centre a' r = 80.0 (b2'→b'); centre a r = 100.0 (b1→b). Loci: b' at y = -62.92; b at y = 60.00.
QC: sin²θ+sin²φ = 0.71875 (≤1) | recompute diff = 0.0 | given-checks pass = True
Faculty sheet (handwritten, reference only): CONFLICT | diffs {'TL': 26.86, 'theta': 17.11} (tolerance 2.0 mm / 3.0°) | Sheet applies the 45° as θ (at a'), but the question gives φ = 45° to the V.P. (depth difference 80 mm gives TL = 113.14 mm). | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B4 → B3-φ → B5 → B6 → B3-θ → B7 → B8 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Plot a' 10 mm below XY, a 20 mm below XY; end projector 60 mm to the right: plot b 60 mm above XY (TV only; b' is found later); draw thin ab (= 100). | 2H + dots | a', a, b, aligned mm dims |
| 3 | B4 | Locus of b: horizontal through b (60 mm above XY). | Locus dash-dot | Locus of b |
| 4 | B3-φ | Protractor at a sets φ = 45° to the TV baseline (rising toward Locus of b); scale runs until it meets Locus of b at b2 (80.00, 60.00): ab2 = TL = 113.14. | 2H faint | φ, b2 |
| 5 | B5 | Project b2 to FV baseline through a' = b2' (a'b2' = FV = 80); compass centre a', r = 80 cuts the vertical projector through b at b' (60.00, -62.92). | 2H continuous arc | b2', b' |
| 6 | B6 | Draw thin a'b' ; Locus of b' through b' (62.92 mm below XY). | 2H / Locus dash-dot | b', Locus of b' |
| 7 | B3-θ | (derived) Compass centre a, r = ab = 100, swing b to TV baseline = b1; project to Locus of b' = b1' (100.00, -62.92); a'b1' = TL = 113.14; protractor reads θ = 27.89° at a'. | 2H faint | b1, b1', θ |
| 8 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 41.41° and β = 53.13°; RESULT card (appears only after all steps; bottom-right): TL = 113.14 mm; θ = 27.89° (to HP); a in quadrant IV; b in quadrant III; angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 9 | B8 | (optional) State quadrants: a in IV, b in III. Extend views to XY: VT 15 mm right of the a'a projector, 23.23 mm below HP; HT 11.34 mm left of the a'a projector, 35.12 mm in front of VP. | 2H + dots | HT, VT, h', v' |
| 10 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 11 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 12 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.05 for this problem).
