# OrthoFlow Studio (`orthoflow` v1.1)

Modular BIS SP-46 / ADTW Study video pipeline for 102ES Engineering Graphics (Ex.4).

## Tree
```text
.agent/skills/orthoflow/
├── README.md
├── core/ (SKILL.md, style_tokens.json, render_profiles.json, layout.md, instruments.md, qc_checklist.md, lib/)
├── families/ (pts_quadrants, line_TL_theta_phi, line_two_of_six, line_endproj_multiquadrant, line_3d_word)
└── problems/ (ex4_qNN.json)
```

## Family Routing (Ex.4 Q1–Q21, E1–E5)
| Family | Problems | Status |
|---|---|---|
| `pts_quadrants` | Q1–Q5 | Stub |
| `line_TL_theta_phi` | Q6, Q12 | Active |
| `line_two_of_six` | Q7–Q9, Q10, Q13, Q16, E1–E3 | Stub |
| `line_endproj_multiquadrant` | Q11, Q14, Q15, Q17 | Stub |
| `line_3d_word` | Q18–Q21, E4, E5 | Stub |

## 5-Command Workflow
1. Validate JSON & solver: `python -m unittest` (QC gate `sin^2(theta)+sin^2(phi)<=1`).
2. Static mid-frame PNG: `python -m manim -ql -s --media_dir media <scene.py> <Scene> # STOP_AT=B5`.
3. Static final-frame PNG: `python -m manim -ql -s --media_dir media <scene.py> <Scene> # STOP_AT=B7, 0 QC violations`.
4. Draft video (360p15): `python -m manim -r 640,360 --fps 15 --media_dir media <scene.py> <Scene>`.
5. Final video (1080p30): `python -m manim -r 1920,1080 --fps 30 --media_dir media <scene.py> <Scene>` (1 parallel render max, Cairo only).

## Token & New-Family Rules
- **Tokens:** Never hardcode hexes/sizes/timings; load `core/style_tokens.json` & `core/render_profiles.json` via `OrthoFlowBaseScene`.
- **New Family:** Add `families/<name>/SKILL.md`, `solver.py`, `scene_template.py` (subclassing `OrthoFlowBaseScene`), and `tests/`.

## Changelog
- **v1.1:** Modular `core/lib`, 9-point QC gate (`qc.py`), instrument canvas-clamping & UI fade/park, centered Intro, `"Required:"` in Given, uppercase Result, 3-slide ending.
- **v1.0:** Frozen `edg-adtw-core` baseline (superseded).
