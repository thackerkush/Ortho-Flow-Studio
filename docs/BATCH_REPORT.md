# OrthoFlow Ex.5 Batch Report (`wip/ex5-batch`)

Branch: `wip/ex5-batch` (from `wip/ex5-q02` @ `e79c10a`; `main` untouched @ `3f631ff`, tag `v2.0-ex5-q01`, 100 goldens).
Full VPS test suite (`20270101-142953-test-full`, 1746.44s): **100/100 goldens ZERO DRIFT** (`test_render_keyframes_no_drift ... ok`, `test_manifest_and_goldens_match ... ok`); 40/42 passed — the 2 failures were `test_push_review` temp-repo `sys.path`, fixed in `tools/push_review.py` and re-verified (**`test_push_review`: 3/3 OK**, **`test_all --fast`: 39/39 OK**).
Summary: **13/14 PASS** (`ex5_q02` + 12/13 batch packs), **1 BLOCKED (`ex5_q03b`)**, extras skipped per user request.
Limits honored: no goldens approved, no merge to `main`, no 1080p renders, no voiceover, PDFs git-ignored, zero QC rules weakened.

| ID | Status | Commit | Review Folder | Dur (s) | Viols | Behind-Card (Inst) | Assumptions / Scan Mismatches Corrected |
|---|---|---|---|---:|---:|---|---|
| `ex5_q02` | PASS | `e79c10a` | `review/20270101-1336-ex5-q02/` | 210.26 | 0 | 0 | Base parallel to VP; 16/16 pts (prior branch) |
| `ex5_q03a` | PASS | `d741570` | `review/20270101-1955-ex5-q03a/` | 257.59 | 0 | 0 | Corner A in VP (`a'd'` at Z=32); `a1'd1'=43.30 mm` |
| `ex5_q03b` | BLOCKED | `d741570` | — | — | 4 | — | Geometry PASS (`47.92°` = apparent α, NOT diag 43.30). B7 tight cell: `a2'`=1.325mm, `a2`=1.811mm in 8.82mm `[p3_f,p3_a]` corridor (`scale=0.049`) |
| `ex5_q04` | PASS | `a7f84bc` | `review/20270101-1823-ex5-q04/` | 228.06 | 0 | 0 | Fixed scan typo `c1'` → `e1'` |
| `ex5_q05a` | PASS | `a7f84bc` | `review/20270101-1823-ex5-q05a/` | 234.46 | 0 | 0 | Corrected scan `45°` error → `φ=48.19°` (square FV by equal bisecting diags) |
| `ex5_q05b` | PASS | `3661bf4` | `review/20270101-1917-ex5-q05b/` | 248.99 | 0 | 0 | `φ=48.19°`, `48.6°` = apparent α; `alpha` arc r+1mm for θ clearance |
| `ex5_q06` | PASS | `a7f84bc` | `review/20270101-1817-ex5-q06/` | 208.93 | 0 | 0 | `P4 dim_bc` placed above line |
| `ex5_q07` | PASS | `1707f49` | `review/20270101-1817-ex5-q07/` | 231.93 | 0 | 0 | Shared `hi_col=` fix in `ex5_plane_scene.py` (`a01c175`) |
| `ex5_q08` | PASS | `e5b8e5b` | `review/20270101-1858-ex5-q08/` | 220.93 | 0 | 0 | Inclined BIS SP-46 dim QC (`a01c175`); `dim_side` clearance raised |
| `ex5_q09` | PASS | `9bd5372` | `review/20270101-1921-ex5-q09/` | 263.99 | 0 | 2 (compass/Given; roller=0) | `dim_minor` lowered 6mm to clear `p2_cg`; `g2` nudged +1.19mm |
| `ex5_q10` | PASS | `a7f84bc` | `review/20270101-1858-ex5-q10/` | 194.53 | 0 | 5 (compass/STEPS; roller=0) | 30°-60° set-square in VP |
| `ex5_q11` | PASS | `8d0f0ed` | `review/20270101-1926-ex5-q11/` | 209.00 | 0 | 0 | Corner on HP, TV diag at 30° to VP |
| `ex5_q12a` | PASS | `aaacb17` | `review/20270101-1927-ex5-q12a/` | 190.53 | 0 | 1 (compass/Given; roller=0) | Unique isosceles TV `a1b1=b1c1=50 mm`, `θ=54.74°` |
| `ex5_q12b` | PASS | `6079d75` | `review/20270101-1954-ex5-q12b/` | 208.40 | 0 | 1 (compass/Given; roller=0) | `65.37°` = apparent TV angle β (NOT hyp 70.71); `c'`/`a1'b1'` separated |
| `ex5_e01..e05` | SKIPPED | — | — | — | — | — | Skipped per user request |
| `ex4_e01..e05` | SKIPPED | — | — | — | — | — | Skipped per user request |

## Shared Changes on `wip/ex5-batch`
- `69163af`: Scoped `verify_constraints.py --pack`, multi-part pack ID regex (`q03a`/`q03b`/`q05a`/`q05b`/`q12a`/`q12b`), `op: locus`/`polyline`/`class: hidden` in `ex5_plane_scene.py`, PDFs git-ignored.
- `a01c175`: `hi_col=` kwarg fix + inclined BIS SP-46 aligned-dim QC support (`qc.py`).
- `683c3f9`: `sys.path` fix in `push_review.py::resolve_pack_id`.

## Construction-First Audit
- All 15 Ex.5 packs (`q01`–`q12b`): every derived angle (`θ`, `φ`, `α`, `β`) is built by arc/locus first, read by protractor as symbol only, numeric value shown only in `RESULT`.

## Decisions Needed from User
1. **`ex5_q03b` tight-cell labels (`a2'`, `a2`)**: approve enabling Tier-3 masked-label in `ex5_plane_scene.py` (background mask behind `a2'`, `a2` over faint 2H projectors `p3_a`, `p3_f`, matching `Ex4LineScene`) so `ex5_q03b` can pass strict QC without loosening `min_clearance_mm`.
2. **Review & approve** the 13 PASS review bundles above (and note compass-behind-card z-order events in `q09`, `q10`, `q12a`, `q12b`; all have `ROLLER_BEHIND=0` and `inst_max_z=11 < card_min_z=16`).
3. **Approve** goldens capture, merge of `wip/ex5-batch` into `main`, and any 1080p renders.
