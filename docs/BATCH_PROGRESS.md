# OrthoFlow Batch Progress (`wip/ex5-batch`)

Base branch: `wip/ex5-q02` (`e79c10a`) | Main: `3f631ff` (`v2.0-ex5-q01`, 100 goldens)
Paused cleanly: subagent quota exhausted (`RESOURCE_EXHAUSTED 429`, resets ~3h17m from `2027-01-01T09:06Z`).
Rules: No goldens, no merge, no 1080p, no voiceover. Never commit `Scanned_20260512_094332.pdf` or `q5_reference.pdf`.
User update: **SKIPPED** Ex.5 extra 1–5 and Ex.4 extra 1–5 for now.

| ID | Exercise | Route | Status | Commit | Review Bundle | Violations | Notes |
|---|---|---|---|---|---|---|---|
| `ex5_q02` | Ex.5 Q2 | `PLANE_BASE_PARALLEL_VP` | PASS (pending user review) | `e79c10a` | `review/20270101-1336-ex5-q02/` | 0 | 210.26s, 16/16 pts, 0 behind-card |
| `ex5_q03a` | Ex.5 Q3(a) | `PLANE_CORNER_VP` | PARTIAL (on disk) | — | — | — | `tools/solve_planes_q03.py` & `problems/ex5/q03a/` on disk; stopped on 429 |
| `ex5_q03b` | Ex.5 Q3(b) | `PLANE_CORNER_VP` | PARTIAL (on disk) | — | — | — | `tools/solve_planes_q03.py` on disk; note 47.9° is apparent angle α |
| `ex5_q04` | Ex.5 Q4 | `PLANE_EDGE_VP` | PARTIAL (on disk) | — | — | — | `tools/solve_planes_q04.py` & `problems/ex5/q04/` on disk; stopped on 429 |
| `ex5_q05a` | Ex.5 Q5(a) | `PLANE_RHOMBUS_VP` | AUTHORED (uncommitted) | — | — | — | `checks.pass=true`, `verify_constraints` PASS, zero mentions of 45°; needs register + review + render |
| `ex5_q05b` | Ex.5 Q5(b) | `PLANE_RHOMBUS_VP` | AUTHORED (uncommitted) | — | — | — | `checks.pass=true`, `verify_constraints` PASS, zero mentions of 45° (48.6° is apparent angle α) |
| `ex5_q06` | Ex.5 Q6 | `PLANE_RECT_HP` | NEEDS_FIX | `4dfd2a5` | — | 1 (`P4 dim_bc`) | Prelim review PASS; VPS failed at P4 `dim_bc`: `horizontal_dim_not_above_line` (`-3.0944 < -2.893`) |
| `ex5_q07` | Ex.5 Q7 | `PLANE_SIDE_HP_Z` | RENDERING (VPS) | `1707f49` | — | — | Prelim review PASS; VPS job `20270101-090547-ex5-q07` running |
| `ex5_q08` | Ex.5 Q8 | `PLANE_CORNER_HP_DIAG` | NEEDS_SHARED_FIX | — | — | 1 (`P1 dim_side`) | `P4 dim_diag` fixed & PASS; `P1 dim_side` (`-45°`) hits `check_aligned_dim_labels` `dim_rotation_mismatch` (expects 90°) |
| `ex5_q09` | Ex.5 Q9 | `PLANE_CIRCLE_ELLIPSE` | PARTIAL (on disk) | — | — | — | `tools/solve_planes_q09.py` on disk; stopped on 429 |
| `ex5_q10` | Ex.5 Q10 | `PLANE_SETSQUARE_VP` | AUTHORED (uncommitted) | — | — | — | `checks.pass=true`, `verify_constraints` PASS; registered in steps/index; needs review + render |
| `ex5_q11` | Ex.5 Q11 | `PLANE_CORNER_HP_ANGLE` | AUTHORED (uncommitted) | — | — | — | `checks.pass=true`, `verify_constraints` PASS; registered in steps/index; needs review + render |
| `ex5_q12a` | Ex.5 Q12(a) | `PLANE_SETSQUARE_HP` | PARTIAL (on disk) | — | — | — | `tools/solve_planes_q12.py` & `problems/ex5/q12a/` on disk; stopped on 429 |
| `ex5_q12b` | Ex.5 Q12(b) | `PLANE_SETSQUARE_HP` | PARTIAL (on disk) | — | — | — | `tools/solve_planes_q12.py` & `problems/ex5/q12b/` on disk; note 65.4° is apparent TV angle β |
| `ex5_e01..e05` | Ex.5 Extra 1–5 | — | SKIPPED | — | — | — | Skipped per user request |
| `ex4_e01..e05` | Ex.4 Extra 1–5 | — | SKIPPED | — | — | — | Skipped per user request |

## Resume Steps (after quota reset)
1. Check VPS job `20270101-090547-ex5-q07` (`python tools/remote.py status 20270101-090547-ex5-q07`), pull & push review.
2. Fix `ex5_q06` `P4 dim_bc` label above line; re-run solver & VPS render.
3. Batch single shared fix in `orthoflow_engine/qc.py::check_aligned_dim_labels` to support genuinely inclined BIS SP-46 aligned dims (`atan2(dy, dx)` + readable-side normal) for `ex5_q08`.
4. Register `ex5_q05a`/`ex5_q05b`, run independent reviewers on `q05a/b`, `q10`, `q11`, finish partial `q03a/b`, `q04`, `q09`, `q12a/b`, render on VPS, push review bundles.
5. Run full test suite once and write `docs/BATCH_REPORT.md`.
