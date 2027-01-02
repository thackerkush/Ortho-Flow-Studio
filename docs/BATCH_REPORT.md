# OrthoFlow Ex.5 Batch Report (`wip/ex5-batch`)
Branch: `wip/ex5-batch` (code @ `b25fbba`; `main` untouched @ `3f631ff`, tag `v2.0-ex5-q01`, 100 goldens).
Review branch: `origin/review` → `review/20270102-0943-ex5-all-final-frames/` (20× `B7.png` + 4×5 index contact sheet, 2.41 MB).
VPS full suite (`20270102-041254-test-full`, 1640.78s): **46/47 passed**, **100/100 goldens ZERO DRIFT**.
Only VPS fail: `test_all_ex5_solvers_regenerate_verified_json_identically` (`solve_planes_q03.py::plot()` needs `matplotlib`, absent on VPS; passed **5/5 OK** locally in 288.25s).
Limits honored: no goldens approved, no merge to `main`, no 1080p, no voiceover, PDFs git-ignored, zero QC rules weakened.

| ID | Title | B7 QC | BC | Dur(s) | Key Review Fixes / Notes |
|---|---|---|---:|---:|---|
| `ex5_q01` | Q1 | PASS | 0 | — | Golden (`v2.0-ex5-q01`); unchanged, byte-identical solver output |
| `ex5_q02` | Q2 | PASS | 0 | 210.26 | Base parallel to VP; unchanged, byte-identical solver output |
| `ex5_q03a` | Q3(a) | PASS | 0 | 257.59 | Apparent angle fixed `θ→α` (`α=40°`) in drawing/STEP/cards |
| `ex5_q03b` | Q3(b) | PASS | 0 | 270.99 | `α ≈ 48°` (whole deg); Tier-3 2H mask on `a2'`,`a2` (`p3_a`,`p3_f`) |
| `ex5_q04` | Q4 | PASS | 0 | 228.06 | Fixed scan typo `c1'→e1'`; clean |
| `ex5_q05a` | Q5(a) | PASS | 0 | 234.46 | Apparent angle fixed `θ→α` (`α=30°`); `φ ≈ 48°`; STEP updated |
| `ex5_q05b` | Q5(b) | PASS | 0 | 248.99 | `φ ≈ 48°`, `α ≈ 49°`; `alpha` r=63.0, `θ` moved in solver |
| `ex5_q06` | Q6 | PASS | 0 | 208.93 | Whole-deg `Plane ≈60° to HP` |
| `ex5_q07` | Q7 | PASS | 0 | 231.93 | Whole-deg `θ ≈ 41° (measured)` |
| `ex5_q08` | Q8 | PASS | 0 | 220.93 | Whole-deg `θ ≈ 45°` |
| `ex5_q09` | Q9 | PASS | 0 | 263.99 | `dim_minor` lowered 6mm, `c1`/`g2` in solver; `θ ≈ 53°`; card-clear |
| `ex5_q10` | Q10 | PASS | 0 | 194.53 | `ORIGIN_Y=-1.35` + compass flip/compact; `P8`/`P9` clear of `STEPS` |
| `ex5_q11` | Q11 | PASS | 0 | 209.00 | Apparent angle fixed `φ→β` (`β=30°`) in solver & cards |
| `ex5_q12a` | Q12(a) | PASS | 0 | 190.53 | Apparent angle fixed `φ→β` (`β=40°`); `θ ≈ 55°`; card-clear |
| `ex5_q12b` | Q12(b) | PASS | 0 | 208.40 | `θ ≈ 55°`, `β ≈ 65°`; `c'`/`a1'b1'` in solver; card-clear |
| `ex5_e01` | Extra 1 | PASS* | 0 | 210.06 | `derived.theta=60.0`; *stale/flagged `qc_report_P3.json`: `θ` `own_arc_mm=11.407>9.0` |
| `ex5_e02` | Extra 2 | PASS | 0 | 271.99 | `β ≈ 35°`; Tier-3 2H mask on `c2'` (`h23_ce`,`h23_d`); protractor fit |
| `ex5_e03` | Extra 3 | PASS | 0 | 225.79 | Whole-deg `Plane ≈55° to HP` |
| `ex5_e04` | Extra 4 | PASS | 0 | 188.53 | `SCALE=0.036, ORIGIN=[-3.65,-0.10]`; `θ` nudged +0.6mm; card-clear |
| `ex5_e05` | Extra 5 | PASS | 0 | 196.00 | Aux semicircle flipped below `a''b''`; `2''5''` & `φ=60°` clean |

## Key Shared Fixes (`1d2440f`..`b25fbba`)
- **Titles & symbols:** `format_question_label()` (`Q3(a)`, `Extra 1`, never `Qe03`/`QExtra 1`); `α`/`β` apparent, `θ`/`φ` true; whole-deg `≈`.
- **Solvers & QC:** `_index.json` mixed `str`/`int` sort fix (`solve_planes.py`, Q1/Q2 byte-identical); all hand edits moved into solvers; `verify_constraints` fails on `instrument_behind_card` in `phase_3_planes` (`BC=0`, `RB=0` on all 20); Tier-3 mask restricted to faint 2H (`p1_/p2_/p3_/h12_/h23_`).
- **Instruments:** card-clearing protractor radius fit + compass `flip`/`max_apex_h` (incl. `measure` step) in `ex5_plane_scene.py`.

## Open Note & Decisions Needed
- `ex5_e01`: `B7` passes (`0` viols), but `qc_report_P3.json` flags `θ` `own_arc_mm=11.407 > 9.0` after `6b4b1b0` pinned `label_at=[40.11,5.64]` outside `p_cg`.
- Approve: (1) whether to nudge `e01` `θ` closer to `arc_theta` + add `matplotlib` or `--no-png` guard for VPS regen test; (2) review `origin/review`, capture Ex.5 goldens, merge to `main`, and 1080p renders.
