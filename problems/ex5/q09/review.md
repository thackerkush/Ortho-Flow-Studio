# Independent Review — Ex.5 Q9 (`ex5_q09`)

**Overall Verdict:** PASS (with 1 minor documentation typo in `spec.md`)

**Reviewer:** Independent reviewer subagent (did not author Q9)

## Checklist

| Check | Status | Details |
|---|---|---|
| Verbatim problem text vs `docs/102es_syllabus_rules.txt` | PASS | Exact character-for-character match (Ex.5 Q9, GTU Dec 14). |
| 3D geometry — projector alignment | PASS | Max `|x_tv - x_fv| = 0.0000 mm` across all 8 points (`a..h`). |
| 3D geometry — circle Ø50 / R=25 mm | PASS | 3D radii `24.9967–24.9998 mm` (max err `0.0033 mm`); diameters `49.9934–49.9996 mm`; octagon chords max err `0.0057 mm` (vs `19.1342 mm`). |
| 3D geometry — coplanarity | PASS | Max perpendicular distance from plane `0.003371 mm`; unit normal `[-0.692821, 0.400012, 0.599992]`. |
| 3D geometry — point A on HP | PASS | `A.z = 0.0000 mm`. |
| 3D geometry — plane angle to HP | PASS | `θ = 53.1307°` (expected `acos(30/50) = 53.1301°`). |
| 3D geometry — TV ellipse 50×30 | PASS | Major `g2c2 = 49.9989 mm`, minor `a2e2 = 29.9993 mm`, axes orthogonal (`cos = 0.000000`). |
| 3D geometry — major axis 60° to VP | PASS | `φ = 59.9993°` (expected `60.0°`); `O-g2-c2` collinearity offset `0.0023 mm`. |
| 3D geometry — all 1st quadrant | PASS | `min_d = 17.3500 mm ≥ 0`, `min_z = 0.0000 mm ≥ 0`. |
| Compass transfers (`|dist - r| ≤ 0.05 mm`) | PASS | All 14 `measure` arcs in `verified.json` have `0.0000 mm` error. |
| `ref.png` vs `q5_reference.pdf` p.9 | PASS | All 3 stages, orientation, 8-point labeling (`a..h`), and ellipse shapes match. Drawing shows only given dims (`Ø50`, `30`, `φ=60°`) and symbol `θ` (no numeric leak). Minor style note: Stage 1 omits the hand-drawn inscribed square chords (`hb, bd, df, fh`). |
| `ex5_steps.json["q09"]` vs action order & trig leaks | PASS | Exact 12-frame key match (`B1, P1–P10, B7`); step text matches action order; 0 trig/formula leaks. |
| `spec.md` assumed distances | FAIL (minor typo) | Line 15 states `circle center y = -32 mm below XY`, but `verified.json` and `spec.md`'s own coordinate table have Stage 1 center at `y = -35.0 mm` (`g.y = -10.0`, `c.y = -60.0`). Stage 3 center is `(140.0, -39.0)` with `O = (117.48, 0.0)`. |

## Required Fix
- Update `problems/ex5/q09/spec.md` line 15 from `circle center y = -32 mm below XY` to `circle center y = -35 mm below XY` (and optionally note `cy3 = -39 mm`, `O = (117.48, 0)`).

No geometry, `verified.json`, `ex5_steps.json`, or `ref.png` changes are required.
