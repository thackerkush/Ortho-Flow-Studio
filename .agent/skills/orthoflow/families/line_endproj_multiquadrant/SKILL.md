---
name: orthoflow-line-endproj-multiquadrant
description: "Stub family skill for 102ES Ex.4 Straight Lines with end-projector/multi-quadrant crossings and traces (Q11, Q14, Q15, Q17)."
---

# Family: `line_endproj_multiquadrant` (Q11, Q14, Q15, Q17) — TODO

## Parameter Schema (TODO)
- `id`: `"ex4_q11"` etc.
- `family`: `"line_endproj_multiquadrant"`
- `mode`: `"numerical"`
- `given`: `{ "end_projector_dist_mm": 0, "A_z_mm": 0, "A_y_mm": 0, "B_z_mm": null, "B_y_mm": null, "theta_deg": null, "phi_deg": null, "TL_mm": null }`
- `required`: `["projections", "traces_HT_VT", "quadrants"]`
- `projection`: `"first"`

## TODO
- Implement `solver.py` (multi-quadrant signed `z`/`y`, `HT`/`VT` trace intersection solver).
- Implement `scene_template.py` subclassing `OrthoFlowBaseScene` (include `B8` trace/quadrant frame).
- Add unit tests in `tests/`.
