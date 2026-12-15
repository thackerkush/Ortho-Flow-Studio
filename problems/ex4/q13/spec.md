# Ex.4 Q13 — MN, FV 50, alpha 30, beta 40, M in first quadrant

STATUS: AWAITING_FACULTY_CONFIRM (faculty must confirm against the lab-manual answer) | route: ALPHA_BETA_FV | First Angle, mm
STANDARDS: docs/STANDARDS.md (current; visual and pack rules) | Scene support: PENDING: this route's frame path (B1 → B2 → B3-α → B3-β → B4 → B5 → B6 → B3-θ → B3-φ → B7) differs from the implemented Q6 path (B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7); frames not implemented at all: B3-α, B3-β (see docs/frames_extension.md)

## 1. Given & Required (Parameters)
- Problem: The front view and top view of a line MN is inclined at an angle of 30° and 40° respectively to reference line XY. The front view of line MN measures 50 mm. Point M is 15 mm above H.P. and 10 mm in front of V.P. Draw the projections of line MN and find its true length and true inclinations with the H.P. and the V.P. Assume line MN to be in the first quadrant.
- Given: {"alpha": 30, "beta": 40, "FV": 50, "A": {"z": 15, "y": 10}}
- Required: TL, theta, phi
- Assumption: line in first quadrant

## 2. Verified Coordinates & Step Order
Derived: TL 61.81 | θ 23.86° | φ 36.01° | FV 50.0 | TV 56.53 | α 30.0° | β 40.0° | Δz 25.0 | Δy 36.33 | x-span 43.3
M: 15 mm above HP, 10 mm in front of VP (quadrant I) | N: 40 mm above HP, 46.33 mm in front of VP (quadrant I)

| Point | x | y (XY-relative) |
|---|---|---|
| m' | 0.00 | 15.00 |
| n' | 43.30 | 40.00 |
| m | 0.00 | -10.00 |
| n | 43.30 | -46.33 |
| n1' | 56.53 | 40.00 |
| n1 | 56.53 | -10.00 |
| n2' | 50.00 | 15.00 |
| n2 | 50.00 | -46.33 |

Arcs: centre m' r = 50.0 (n2'→n'); centre m r = 56.53 (n1→n). Loci: n' at y = 40.0; n at y = -46.33.
QC: sin²θ+sin²φ = 0.509184 (≤1) | recompute diff = 0.0 | given-checks pass = True
Faculty sheet (handwritten, reference only): MATCH | diffs {'theta': 0.86, 'phi': 0.01} (tolerance 2.0 mm / 3.0°) | This pack follows the question text, not the drawing.
Step order: Intro → B1 → B2 → B3-α → B3-β → B4 → B5 → B6 → B3-θ → B3-φ → B7 → End A → End B → End C

## 3. Antigravity Scene Spec
Holds are fixed in code (STANDARDS §1: 0.9–1.2 s construction, 2.0 s at B7, end slides 3.2/2.8/2.2 s); voiceover timing is added later. ≤2 simultaneous animations, run_time ≤1.5.
Line classes, colours, radii and label rules are NOT repeated here: see STANDARDS §2–§5 and style_tokens.json.

| # | Frame | Instrument action | Line class | Labels |
|---|---|---|---|---|
| 0 | Intro | Title + wrapped problem card + Given card; fade Title/Question, dock Given top-left, reveal Step card top-right (one detailed step at a time). | - | Title, Given |
| 1 | B1 | Roller scale draws XY (Given already docked top-left). | XY 2H | X, Y |
| 2 | B2 | Vertical scale draws projector through A; plot m' 15 mm above XY, m 10 mm below XY. | 2H + dots | m', m, aligned mm dims |
| 3 | B3-α | Protractor at m' sets α = 30° to the FV baseline; scale marks FV = 50 mm to n' (43.30, 40.00). | 2H faint | α, n' |
| 4 | B3-β | Vertical projector from n' down; protractor at m sets β = 40° to the TV baseline; the ray meets the projector at n (43.30, -46.33). | 2H faint | β, n |
| 5 | B4 | Locus of n': horizontal through n' (40 mm above XY); Locus of n: horizontal through n (46.33 mm below XY). | Locus dash-dot | Locus of n', Locus of n |
| 6 | B5 | Compass centre m, r = mn = TV = 56.53, swing n to the TV baseline = n1; centre m', r = m'n' = FV = 50, swing n' to the FV baseline = n2'. | 2H continuous arcs | n1, n2' |
| 7 | B6 | Vertical projector from n1 up to Locus of n' = n1' (56.53, 40.00); from n2' down to Locus of n = n2 (50.00, -46.33); join m'n1' and mn2 (both = TL = 61.81). | 2H | n1', n2 |
| 8 | B3-θ | (derived) Protractor at m' reads θ = 23.86° on m'n1'. | 2H faint | θ, TL |
| 9 | B3-φ | (derived) Protractor at m reads φ = 36.01° on mn2. | 2H faint | φ, TL |
| 10 | B7 | Re-stroke ONLY final m'n' and mn to HB; show α = 30° and β = 40°; RESULT card (appears only after all steps; bottom-right): TL = 61.81 mm; θ = 23.86° (to HP); φ = 36.01° (to VP); angle arcs are staggered and colour-matched (θ/φ inner, α/β outer), no leaders or arrows; tag FV, TV, TL. | HB | α, β, FV/TV/TL tags, RESULT |
| 11 | End A | Full white backdrop; unabbreviated step summary in 2 columns. | - | Step summary |
| 12 | End B | Split GIVEN / RESULT slide. | - | GIVEN, RESULT |
| 13 | End C | Remove STEP card, fade backdrop out to reveal the clean final figure. | - | - |

## 4. Carried-over geometry rules (from v0; pending merge into STANDARDS.md)
- Behind VP: TV plots ABOVE XY. Below HP: FV plots BELOW XY. A point on a plane (z = 0 or y = 0) sits ON XY and gets no zero dimension.
- Scale = layout.scale_units_per_mm_max from verified.json (0.05 for this problem).
