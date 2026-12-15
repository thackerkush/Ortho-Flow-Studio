# Ex.4 Q15 — AB, end projectors 70, FV 90, theta 30, B below HP, both ends in front

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: ENDPROJ_FV_THETA | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B3-θ → B4 → B5 → B3-φ → B7) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); same frame IDs but different order/content (see docs/frames_extension.md)

## 1. Given & Required (Parameters)
- Problem: The distance between the end projectors of a line AB is 70 mm and its elevation length is 90 mm. The line is inclined at 30° to the H.P. and both the ends of the line are in front of the V.P. The end A is 40 mm above the H.P. and the end B is below the H.P. Draw the projections of line AB if end A is 5 mm from V.P. Find the true length of the line and its inclination with V.P.
- Given: {"dx": 70, "FV": 90, "theta": 30, "dz_sign": -1, "dy_sign": 1, "A": {"z": 40, "y": 5}}
- Required: TL, phi
- Assumption: quadrants as stated in the problem

## 2. Verified Coordinates & Step Order
Derived: TL 113.14 | θ 30.0° | φ 37.3° | FV 90.0 | TV 97.98 | α 38.94° | β 44.4° | Δz -56.57 | Δy 68.56 | x-span 70.0
A: 40 mm above HP, 5 mm in front of VP (quadrant I) | B: 16.57 mm below HP, 73.56 mm in front of VP (quadrant IV)

| Point | x | y (XY-relative) |
|---|---|---|
| a' | 0.00 | 40.00 |
| b' | 70.00 | -16.57 |
| a | 0.00 | -5.00 |
| b | 70.00 | -73.56 |
| b1' | 97.98 | -16.57 |
| b1 | 97.98 | -5.00 |
| b2' | 90.00 | 40.00 |
| b2 | 90.00 | -73.56 |

Arcs: centre a' r = 90.0 (b2'→b'); centre a r = 97.98 (b1→b). Loci: b' at y = -16.57; b at y = -73.56.
QC: sin²θ+sin²φ = 0.617188 (≤1) | recompute diff = 0.0 | given-checks pass = True
Faculty sheet (handwritten, reference only): MATCH | diffs {'TL': 1.14, 'phi': 0.3} (tolerance 2.0 mm / 3.0°) | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B3-θ → B4 → B5 → B3-φ → B7 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Plot a' 40 mm above XY, a 5 mm below XY; end projector 70 mm to the right; compass centre a', r = FV = 90 cuts it at b' (70.00, -16.57). | 2H + dots | a', a, b', aligned mm dims |
| 3 | B3-θ | Locus of b': horizontal through b' (16.57 mm below XY); protractor at a' sets θ = 30°; scale meets Locus of b' at b1' (97.98, -16.57): a'b1' = TL = 113.14. | Locus dash-dot | θ, b1', Locus of b' |
| 4 | B4 | Project b1' to the TV baseline through a = b1 (ab1 = TV = 97.98); compass centre a, r = TV cuts the end projector at b (70.00, -73.56); Locus of b: horizontal through b (73.56 mm below XY). | Locus dash-dot | b1, b, Locus of b |
| 5 | B5 | Draw thin a'b' and ab; check end projector alignment (70 mm). | 2H | b', b |
| 6 | B3-φ | (derived) Compass centre a', r = FV = 90 swing b' to the FV baseline = b2'; project to Locus of b = b2 (90.00, -73.56); ab2 = TL = 113.14; protractor reads φ = 37.3° at a. | 2H faint | b2', b2, φ |
| 7 | B7 | Re-stroke ONLY final a'b' and ab to HB; show α = 38.94° and β = 44.4°; RESULT card (appears only after all steps; bottom-right): TL = 113.14 mm; φ = 37.30° (to VP); angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 8 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 9 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 10 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.05 for this problem).
