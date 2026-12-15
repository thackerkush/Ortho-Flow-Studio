---
name: orthoflow-line-tl-theta-phi
description: Family skill for straight lines given TL, theta, phi, and end A position (Ex.4 Q6, Q12, etc.).
---

# Family: `line_TL_theta_phi`

## Param Schema (`problems/*.json`)
- `given`: `TL_mm`, `theta_deg`, `phi_deg`, `A_above_HP_mm`, `A_in_front_VP_mm`
- `required`: `["projections", "FV_length", "TV_length", "alpha_deg", "beta_deg", "B_position"]`
- `quadrant`: `"first"` | `projection`: `"first"` | `sheet_frame`: `bool`
- `notation`: `space_ends`, `fv_ends`, `tv_ends`, `aux_fv`, `aux_tv`, `loci`, `angles`
- `voiceover_waits`: keys `B1`, `B2`, `B3-theta`, `B3-phi`, `B4`, `B5`, `B6`, `B7`

## Solver Contract (`solver.py`)
`solve(problem: dict | str | Path) -> dict`
- Validates `sin^2(theta) + sin^2(phi) <= 1.0` (raises `ValueError` otherwise).
- Returns `params`, `coords_mm`, `loci`, `b_position_text`, `checks`.

## Fixed 8-Step Template (`STEP 1 of 8` .. `STEP 8 of 8`)
- **Step 1 (B1)**: Draw `XY` with roller scale; dock vertical multi-line `GIVEN` + `Required:` top-left.
- **Step 2 (B2)**: Vertical projector at `x=0`; plot `{a}'` and `{a}` with aligned mm dims.
- **Step 3 (B3-θ)**: Fade out roller; protractor at `{a}'` (`0.8s` wait) sets `theta`; scale marks `TL` to `{b1}'`.
- **Step 4 (B3-φ)**: Fade out roller; protractor at `{a}` (`0.8s` wait) sets `phi`; scale marks `TL` to `{b2}`.
- **Step 5 (B4)**: Draw horizontal dash-dot `Locus of {b}'` and `Locus of {b}`.
- **Step 6 (B5)**: Project `{b1}'->{b1}` and `{b2}->{b2}'`; fade out roller; compass arcs locate `{b}'` and `{b}`.
- **Step 7 (B6)**: Vertical projector `{b}'-{b}`; draw HB `{a}'{b}'` (`FV`) & `{a}{b}` (`TV`); mark `alpha`, `beta` (`r1=20mm`, `r2=34mm`).
- **Step 8 (B7)**: Fade auxiliary points/construction strokes (`25%`), keep `FV`/`TV`/`TL` & `alpha`/`beta` at `100%`; show `RESULT` + 3-slide ending.
