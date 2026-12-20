# OrthoFlow Studio (`orthoflow` Skill)

Modular BIS SP-46 / ADTW Study video pipeline for 102ES Engineering Graphics (Ex.4).

## Directory Map
- `.agent/skills/orthoflow/SKILL.md`: Top-level default entrypoint (only `SKILL.md` under `.agent/skills/orthoflow/`).
- `.agent/skills/orthoflow/CONSTRAINTS.md`: Engine & QC constraint reference (loaded only on engine edits or QC failures).
- `.agent/skills/orthoflow/core/`: `style_tokens.json`, `render_profiles.json`, `arc_radii.json`, `layout.md`, `instruments.md`, `label_placement.md`, `qc_checklist.md`.
- `orthoflow_engine/`: Lazy Manim-free-at-import package (`tokens.py`, `instruments.py`, `geometry.py`, `labels.py`, `slides.py`, `qc.py`).
- `scenes/phase_1_lines_and_points/ex4_line_scene.py`: Slim parameterized `Ex4LineScene`.
- `scenes/assets/`: Calibrated SVGs (`adtw_*.svg`, no `<text>` tags) & `adtw_instruments.py`.
- `goldens/` & `goldens/MANIFEST.sha256`: Approved `640x360` golden keyframes (`ex4_q06`, `ex4_q07`, `ex4_q08`, `ex4_q10`, `ex4_q11`, `ex4_q12`, `ex4_q13`, `ex4_q14`, `ex4_q16`, `ex4_q17`) and per-file tolerances (updated only by `tools/approve_golden.py`).
- `tools/`: `solve_lines.py` (R/O), `diff_actual.py` (R/O), `solve_arcs.py`, `approve_golden.py`, `verify_constraints.py`, `doctor.py`, `render.py`, `push_review.py`, `test_all.py`.
- `problems/ex4/qNN/`: `verified.json` (R/O geometry), `spec.md`, `ref.png`, and `_index.json`.
- `voiceovers/<problem_id>/`: Future voiceover assets (`script.md`, audio, optional `.srt`; see `docs/ROADMAP.md`).
- `tests/`: `expected_ex4.json`, `test_solvers.py` (all 11 routes), `test_golden_drift.py` (integration opt-in via `ORTHOFLOW_INTEGRATION=1`), `test_push_review.py`. Run via `python tools/test_all.py` (`--fast` default, `--full` sets `ORTHOFLOW_INTEGRATION=1`).

## Routing Table (Problem Type -> Route -> Scene Status)
| Problem Type / Given Set | Route | Problems | Frame Path | Scene Status |
|---|---|---|---|---|
| `TL, θ, φ, A` | `TL_THETA_PHI` | Q6, Q12 | `B1→B2→B3-θ→B3-φ→B4→B5→B6→B7` | **Implemented** (`Ex4LineScene`) |
| `TL, TV, FV, A` | `TL_TV_FV` | Q7 | `B1→B2→B3-T1→B3-T2→B4→B5→B6→B7` | **Implemented** (`Ex4LineScene`) |
| `TL, FV, A, B.z` | `TL_FV_BZ` | Q8 | `B1→B2→B3-T2→B4→B5→B6→B3-θ→B7` | **Implemented** (`Ex4LineScene`) |
| `dx, A, B` | `ENDPROJ_POS` | Q9 | `B1→B2→B4→B5→B6→B3-θ→B3-φ→B7` | **Implemented** (`Ex4LineScene`) |
| `TL, θ, β, A` | `TL_THETA_BETA` | Q10 | `B1→B2→B3-θ→B4→B3-β→B6→B3-φ→B7` | **Implemented** (`Ex4LineScene`) |
| `dx, φ, A, B.y` | `ENDPROJ_PHI` | Q11 | `B1→B2→B4→B3-φ→B5→B6→B3-θ→B7` | **Implemented** (`Ex4LineScene`) |
| `α, β, FV, A` | `ALPHA_BETA_FV` | Q13 | `B1→B2→B3-α→B3-β→B4→B5→B6→B3-θ→B3-φ→B7` | **Implemented** (`Ex4LineScene`) |
| `TV, θ, φ, A` | `TV_THETA_PHI` | Q14 | `B1→B2→B3-TV→B3-φ→B4→B5→B6→B7` | **Implemented** (`Ex4LineScene`) |
| `dx, FV, θ, A` | `ENDPROJ_FV_THETA` | Q15 | `B1→B2→B3-θ→B4→B5→B3-φ→B7` | **Implemented** (`Ex4LineScene`) |
| `TL, FV, α, A` | `TL_FV_ALPHA` | Q16 | `B1→B2→B3-α→B3-T2→B4→B5→B6→B3-θ→B7` | **Implemented** (`Ex4LineScene`) |
| `φ, TV, A, B.y` | `PHI_TV_BY` | Q17 | `B1→B2→B3-φ→B4→B5→B6→B3-θ→B7` | **Implemented** (`Ex4LineScene`) |

## How to Add a Route or Family
1. Add givens entry to `tools/givens/*.json` and run `tools/solve_lines.py` (pack owner) to emit `verified.json`, `spec.md`, `ref.png`.
2. Implement any new frame builders (e.g., `B3-T1`, `B3-α`, `B8`) in `orthoflow_engine/` + `ex4_line_scene.py`, flip `implemented: True` in `orthoflow_engine/tokens.py`, and update `docs/STANDARDS.md`.
3. Add expected values to `tests/expected_ex4.json` and tests in `tests/test_solvers.py`, render keyframes via `tools/render.py --keyframes --stop-at B5 B7 SLIDE_A SLIDE_B SLIDE_C --contact-sheet`, verify `diff_actual.py` (`DIFF PASS`), then approve goldens with `tools/approve_golden.py`.

## Changelog
- **wip/q09-q15:** Implemented `ENDPROJ_POS` (Q9, ends `p, q`) and `ENDPROJ_FV_THETA` (Q15); **all Ex.4 Q6-Q17 routes implemented**.
- **v1.8 (`v1.6-q17-q11`):** Pack v2.4 (uppercase quadrant letters in Q11/Q9), approved Q17 and Q11 goldens, merged `PHI_TV_BY` and `ENDPROJ_PHI`.
- **v1.7 (`v1.5-q13-q16`):** Implemented `ALPHA_BETA_FV` (Q13) and `TL_FV_ALPHA` (Q16), added line-of-sight association rules, auto-fit, Tier 3 masked-label support (`masked_pairs` excluded from `min_clearance_mm`), and approved Q13/Q16 goldens.
- **v1.6 (`v1.4-q08-q10`):** Implemented routes `TL_FV_BZ` (Q8) and `TL_THETA_BETA` (Q10), added reusable derived-angle `B3-θ`/`B3-φ` blocks and `B3-β`, approved Q8/Q10 goldens.
- **v1.5 (`v1.3-q07`):** Implemented route `TL_TV_FV` (Ex.4 Q7, reusable `B3-T1`/`B3-T2` blocks), approved Q7 goldens, made golden integration tests opt-in via `ORTHOFLOW_INTEGRATION=1`, and added `tools/test_all.py` (`--fast`/`--full`).
- **v1.4 (`v1.2-arcs`):** Enforced sector containment (`label_side`), `=value` label text rule for given angles only, always-drawn `α`/`β`, precomputed per-problem radii (`tools/solve_arcs.py` → `core/arc_radii.json`), and expanded goldens to Q6, Q12, Q14 (`goldens/MANIFEST.sha256`).
- **v1.3 (v1.1-q14):** Implemented route `TV_THETA_PHI` (Ex.4 Q14, `B3-TV` step + pre-B7 TL suppression).
- Review: `python tools/push_review.py --name <slug> --pack <ids>`
- **v1.2.1 (v1.0.1-skill):** Added `goldens/ex4_q06/` + `MANIFEST.sha256` + `tools/approve_golden.py`, removed legacy `core/lib/`, `core/SKILL.md`, `families/`, `ex4_q06_trial/`, and bootstrap script; made `orthoflow_engine` lazy (Manim-free import); expanded `verify_constraints.py` (reports scan, token bounds, nested SKILL/solver guards) & `tests/`.
- **v1.2:** Extracted `orthoflow_engine/`, slimmed `ex4_line_scene.py`, added `tools/render.py`, `tools/verify_constraints.py`, `tools/doctor.py`, `SLIDE_A/B/C` `STOP_AT` goldens, angle-label fallback QC tracking, `beat_timestamps.json`, and `docs/ROADMAP.md`.
- **v1.1:** Modular `core/lib`, 9-point QC gate, instrument canvas-clamping & UI fade/park, 3-slide ending, `360p15`/`1080p30` profiles.
- **v1.0:** Frozen `edg-adtw-core` baseline (superseded).
