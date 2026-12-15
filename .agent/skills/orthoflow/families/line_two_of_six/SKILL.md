---
name: orthoflow-line-two-of-six
description: "Stub family skill for 102ES Ex.4 Straight Lines given 2 of 6 parameters or apparent angles (Q7-Q10, Q13, Q16, E1-E3)."
---

# Family: `line_two_of_six` (Q7–Q10, Q13, Q16, E1–E3) — TODO

## Parameter Schema (TODO)
- `id`: `"ex4_q07"` etc.
- `family`: `"line_two_of_six"`
- `mode`: `"numerical"`
- `given`: `{ "TL_mm": null, "FV_mm": null, "TV_mm": null, "theta_deg": null, "phi_deg": null, "alpha_deg": null, "beta_deg": null, "A_above_HP_mm": 0, "A_in_front_VP_mm": 0 }`
- `required`: `["projections", "TL_length", "theta_deg", "phi_deg"]`
- `projection`: `"first"`

## TODO
- Implement `solver.py` (trapezoid / end-projector / apparent-angle solver with `sin^2(theta)+sin^2(phi)<=1` gate).
- Implement `scene_template.py` subclassing `OrthoFlowBaseScene`.
- Add unit tests in `tests/`.
