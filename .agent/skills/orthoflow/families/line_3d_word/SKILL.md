---
name: orthoflow-line-3d-word
description: "Stub family skill for 102ES Ex.4 3D word problems: Room / Road / Mango (Q18-Q21, E4, E5)."
---

# Family: `line_3d_word` (Q18–Q21, E4, E5) — TODO

## Parameter Schema (TODO)
- `id`: `"ex4_q18"` etc.
- `family`: `"line_3d_word"`
- `mode`: `"numerical"`
- `given`: `{ "room_dims_m": null, "scale_ratio": "1:100", "A_m": [0, 0, 0], "B_m": [0, 0, 0], "bearing_deg": null }`
- `required`: `["projections", "TL_m", "slope_deg", "bearing_deg"]`
- `projection`: `"first"`

## TODO
- Implement `solver.py` (room/bearing to scaled sheet `mm`, rotation TL, convert back to `m`).
- Implement `scene_template.py` subclassing `OrthoFlowBaseScene` (`R0`–`R5` frame template).
- Add unit tests in `tests/`.
