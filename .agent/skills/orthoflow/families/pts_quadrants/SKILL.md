---
name: orthoflow-pts-quadrants
description: "Stub family skill for 102ES Ex.4 Points in Quadrants I-IV (Q1-Q5)."
---

# Family: `pts_quadrants` (Q1–Q5) — TODO

## Parameter Schema (TODO)
- `id`: `"ex4_q01"` .. `"ex4_q05"`
- `family`: `"pts_quadrants"`
- `mode`: `"numerical"`
- `given`: `{ "points": [{ "label": "A", "z_mm": 0, "y_mm": 0, "x_profile_mm": null }], "side_view": false }`
- `required`: `["projections", "quadrant"]`
- `projection`: `"first"`

## TODO
- Implement `solver.py` (quadrant classification, profile/side view `a''` coordinates).
- Implement `scene_template.py` subclassing `OrthoFlowBaseScene`.
- Add unit tests in `tests/`.
