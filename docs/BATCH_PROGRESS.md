# OrthoFlow Batch Progress (`wip/ex5-batch`)

Base branch: `wip/ex5-q02` (`e79c10a`) | Main: `3f631ff` (`v2.0-ex5-q01`, 100 goldens)
Rules: No goldens, no merge, no 1080p, no voiceover. Never commit `Scanned_20260512_094332.pdf` or `q5_reference.pdf`.
User update: **SKIPPED** Ex.5 extra 1–5 and Ex.4 extra 1–5 for now.
Full suite VPS job: `20270101-142953-test-full` — **100/100 goldens ZERO DRIFT** (40/42; 2 `test_push_review` `sys.path` failures fixed and re-verified locally).

| ID | Exercise | Route | Status | Commit | Review Bundle | Violations | Notes |
|---|---|---|---|---|---|---|---|
| `ex5_q02` | Ex.5 Q2 | `PLANE_BASE_PARALLEL_VP` | PASS (pending user review) | `e79c10a` | `review/20270101-1336-ex5-q02/` | 0 | 210.26s, 16/16 pts, BEHIND_CARD=0 |
| `ex5_q03a` | Ex.5 Q3(a) | `PLANE_CORNER_VP` | PASS | `d741570` | `review/20270101-1955-ex5-q03a/` | 0 | 257.59s, DIFF PASS, BEHIND_CARD=0 |
| `ex5_q03b` | Ex.5 Q3(b) | `PLANE_CORNER_VP` | BLOCKED (tight cell) | `d741570` | — | 4 (`B7` `a2'`,`a2` vs `p3_a`,`p3_f`) | `a2'`=1.325mm, `a2`=1.811mm in 8.82mm corridor; geometry PASS (47.92° α) |
| `ex5_q04` | Ex.5 Q4 | `PLANE_EDGE_VP` | PASS | `a7f84bc` | `review/20270101-1823-ex5-q04/` | 0 | 228.06s, DIFF PASS, BEHIND_CARD=0; fixed scan `c1'`→`e1'` |
| `ex5_q05a` | Ex.5 Q5(a) | `PLANE_RHOMBUS_VP` | PASS | `a7f84bc` | `review/20270101-1823-ex5-q05a/` | 0 | 234.46s, DIFF PASS, BEHIND_CARD=0; corrected scan `45°`→`φ=48.19°` |
| `ex5_q05b` | Ex.5 Q5(b) | `PLANE_RHOMBUS_VP` | PASS | `3661bf4` | `review/20270101-1917-ex5-q05b/` | 0 | 248.99s, DIFF PASS, BEHIND_CARD=0; `48.6°` apparent α |
| `ex5_q06` | Ex.5 Q6 | `PLANE_RECT_HP` | PASS | `a7f84bc` | `review/20270101-1817-ex5-q06/` | 0 | 208.93s, DIFF PASS, BEHIND_CARD=0 |
| `ex5_q07` | Ex.5 Q7 | `PLANE_SIDE_HP_Z` | PASS | `1707f49` | `review/20270101-1817-ex5-q07/` | 0 | 231.93s, DIFF PASS, BEHIND_CARD=0 |
| `ex5_q08` | Ex.5 Q8 | `PLANE_CORNER_HP_DIAG` | PASS | `e5b8e5b` | `review/20270101-1858-ex5-q08/` | 0 | 220.93s, DIFF PASS, BEHIND_CARD=0 |
| `ex5_q09` | Ex.5 Q9 | `PLANE_CIRCLE_ELLIPSE` | PASS | `9bd5372` | `review/20270101-1921-ex5-q09/` | 0 | 263.99s, DIFF PASS, BEHIND_CARD=2 (compass behind Given; ROLLER_BEHIND=0) |
| `ex5_q10` | Ex.5 Q10 | `PLANE_SETSQUARE_VP` | PASS | `a7f84bc` | `review/20270101-1858-ex5-q10/` | 0 | 194.53s, DIFF PASS, BEHIND_CARD=5 (compass behind STEPS; ROLLER_BEHIND=0) |
| `ex5_q11` | Ex.5 Q11 | `PLANE_CORNER_HP_ANGLE` | PASS | `8d0f0ed` | `review/20270101-1926-ex5-q11/` | 0 | 209.00s, DIFF PASS, BEHIND_CARD=0 |
| `ex5_q12a` | Ex.5 Q12(a) | `PLANE_SETSQUARE_HP` | PASS | `aaacb17` | `review/20270101-1927-ex5-q12a/` | 0 | 190.53s, DIFF PASS, BEHIND_CARD=1 (compass behind Given; ROLLER_BEHIND=0) |
| `ex5_q12b` | Ex.5 Q12(b) | `PLANE_SETSQUARE_HP` | PASS | `6079d75` | `review/20270101-1954-ex5-q12b/` | 0 | 208.40s, DIFF PASS, BEHIND_CARD=1 (compass behind Given; ROLLER_BEHIND=0) |
| `ex5_e01..e05` | Ex.5 Extra 1–5 | — | SKIPPED | — | — | — | Skipped per user request |
| `ex4_e01..e05` | Ex.4 Extra 1–5 | — | SKIPPED | — | — | — | Skipped per user request |
