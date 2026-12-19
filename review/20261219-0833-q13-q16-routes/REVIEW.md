# Review Bundle: `20261219-0833-q13-q16-routes`

- **Date:** 2026-12-19 08:35:31
- **Source commit:** `a616781` (dirty)
- **Source branch:** `wip/q13-q16`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
ALPHA_BETA_FV (ends m,n), TL_FV_ALPHA, B3-alpha block. Goldens not approved.

## QC Summary
- `ex4_q13`:
  - `360p15`: PASS (6 reports, min clearance 2.005 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.005 mm)
- `ex4_q16`:
  - `360p15`: PASS (6 reports, min clearance 2.032 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.032 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools/push_review.py --name q13-q16-routes --pack q13 q16 --stops B7 --profile both --with-diff --include scenes/phase_1_lines_and_points/ex4_q13 scenes/phase_1_lines_and_points/ex4_q16 --notes ALPHA_BETA_FV (ends m,n), TL_FV_ALPHA, B3-alpha block. Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\render.py --pack q13 --draft --keyframes --stop-at B7 --contact-sheet --parallel 1`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q13/1080p30/actual.json` (605 bytes)
- `ex4_q13/1080p30/beat_timestamps.json` (1279 bytes)
- `ex4_q13/1080p30/q13_B7.png` (143915 bytes)
- `ex4_q13/1080p30/q13_contact_sheet.png` (32150 bytes)
- `ex4_q13/1080p30/qc_report_B7.json` (3018 bytes)
- `ex4_q13/360p15/actual.json` (605 bytes)
- `ex4_q13/360p15/beat_timestamps.json` (1279 bytes)
- `ex4_q13/360p15/q13_B7.png` (36908 bytes)
- `ex4_q13/360p15/q13_contact_sheet.png` (31918 bytes)
- `ex4_q13/360p15/qc_report_B3-alpha.json` (1952 bytes)
- `ex4_q13/360p15/qc_report_B3-beta.json` (2279 bytes)
- `ex4_q13/360p15/qc_report_B3-phi.json` (2769 bytes)
- `ex4_q13/360p15/qc_report_B6.json` (2662 bytes)
- `ex4_q13/360p15/qc_report_B7.json` (3018 bytes)
- `ex4_q13/360p15/qc_report_SLIDE_C.json` (3023 bytes)
- `ex4_q16/1080p30/actual.json` (610 bytes)
- `ex4_q16/1080p30/beat_timestamps.json` (1171 bytes)
- `ex4_q16/1080p30/q16_B7.png` (150311 bytes)
- `ex4_q16/1080p30/q16_contact_sheet.png` (33572 bytes)
- `ex4_q16/1080p30/qc_report_B7.json` (2509 bytes)
- `ex4_q16/360p15/actual.json` (610 bytes)
- `ex4_q16/360p15/beat_timestamps.json` (1477 bytes)
- `ex4_q16/360p15/q16_B7.png` (37935 bytes)
- `ex4_q16/360p15/q16_contact_sheet.png` (98178 bytes)
- `ex4_q16/360p15/qc_report_B3-alpha.json` (1658 bytes)
- `ex4_q16/360p15/qc_report_B3-T2.json` (1885 bytes)
- `ex4_q16/360p15/qc_report_B3-theta.json` (2220 bytes)
- `ex4_q16/360p15/qc_report_B6.json` (2021 bytes)
- `ex4_q16/360p15/qc_report_B7.json` (2509 bytes)
- `ex4_q16/360p15/qc_report_SLIDE_C.json` (2514 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/actual.json` (605 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/beat_timestamps.json` (1279 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-α.png` (24309 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-β.png` (27690 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-φ.png` (34504 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B6.png` (30660 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B7.png` (36908 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_contact_sheet.png` (31918 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_SLIDE_C.png` (30682 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-alpha.json` (1952 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-beta.json` (2279 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-phi.json` (2769 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B6.json` (2662 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B7.json` (3018 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_SLIDE_C.json` (3023 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/actual.json` (610 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/beat_timestamps.json` (1477 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B3-T2.png` (30577 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B3-α.png` (22230 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B3-θ.png` (36070 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B6.png` (30622 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B7.png` (37935 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_contact_sheet.png` (98178 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_SLIDE_C.png` (31783 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B3-alpha.json` (1658 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B3-T2.json` (1885 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B3-theta.json` (2220 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B6.json` (2021 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B7.json` (2509 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_SLIDE_C.json` (2514 bytes)
- `verify_constraints.txt` (466 bytes)
- `working_tree.patch` (99744 bytes)
