# Review Bundle: `20261219-0719-q08-q10-routes`

- **Date:** 2026-12-19 07:21:12
- **Source commit:** `82e9dff` (dirty)
- **Source branch:** `wip/q08-q10`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
TL_FV_BZ, TL_THETA_BETA, generic derived-angle blocks. Goldens not approved.

## QC Summary
- `ex4_q08`:
  - `360p15`: PASS (5 reports, min clearance 2.047 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.053 mm)
- `ex4_q10`:
  - `360p15`: PASS (5 reports, min clearance 2.192 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.192 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools/push_review.py --name q08-q10-routes --pack q08 q10 --stops B7 --profile both --with-diff --include scenes/phase_1_lines_and_points/ex4_q08 scenes/phase_1_lines_and_points/ex4_q10 --notes TL_FV_BZ, TL_THETA_BETA, generic derived-angle blocks. Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\render.py --pack q10 --draft --keyframes --stop-at B7 --contact-sheet --parallel 1`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q08/1080p30/actual.json` (609 bytes)
- `ex4_q08/1080p30/beat_timestamps.json` (1067 bytes)
- `ex4_q08/1080p30/q08_B7.png` (158427 bytes)
- `ex4_q08/1080p30/q08_contact_sheet.png` (34746 bytes)
- `ex4_q08/1080p30/qc_report_B7.json` (2394 bytes)
- `ex4_q08/360p15/actual.json` (609 bytes)
- `ex4_q08/360p15/beat_timestamps.json` (1373 bytes)
- `ex4_q08/360p15/q08_B7.png` (40175 bytes)
- `ex4_q08/360p15/q08_contact_sheet.png` (92064 bytes)
- `ex4_q08/360p15/qc_report_B3-T2.json` (1956 bytes)
- `ex4_q08/360p15/qc_report_B3-theta.json` (2248 bytes)
- `ex4_q08/360p15/qc_report_B6.json` (2109 bytes)
- `ex4_q08/360p15/qc_report_B7.json` (2394 bytes)
- `ex4_q08/360p15/qc_report_SLIDE_C.json` (2399 bytes)
- `ex4_q10/1080p30/actual.json` (607 bytes)
- `ex4_q10/1080p30/beat_timestamps.json` (1078 bytes)
- `ex4_q10/1080p30/q10_B7.png` (149484 bytes)
- `ex4_q10/1080p30/q10_contact_sheet.png` (33211 bytes)
- `ex4_q10/1080p30/qc_report_B7.json` (1850 bytes)
- `ex4_q10/360p15/actual.json` (607 bytes)
- `ex4_q10/360p15/beat_timestamps.json` (1078 bytes)
- `ex4_q10/360p15/q10_B7.png` (37133 bytes)
- `ex4_q10/360p15/q10_contact_sheet.png` (33149 bytes)
- `ex4_q10/360p15/qc_report_B3-beta.json` (1539 bytes)
- `ex4_q10/360p15/qc_report_B3-phi.json` (1729 bytes)
- `ex4_q10/360p15/qc_report_B3-theta.json` (1391 bytes)
- `ex4_q10/360p15/qc_report_B7.json` (1850 bytes)
- `ex4_q10/360p15/qc_report_SLIDE_C.json` (1855 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/actual.json` (609 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/beat_timestamps.json` (1373 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/q08_B3-T2.png` (29335 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/q08_B3-θ.png` (37573 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/q08_B6.png` (32978 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/q08_B7.png` (40175 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/q08_contact_sheet.png` (92064 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/q08_SLIDE_C.png` (33830 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/qc_report_B3-T2.json` (1956 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/qc_report_B3-theta.json` (2248 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/qc_report_B6.json` (2109 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/qc_report_B7.json` (2394 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q08/qc_report_SLIDE_C.json` (2399 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/actual.json` (607 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/beat_timestamps.json` (1078 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/q10_B3-β.png` (25883 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/q10_B3-θ.png` (20644 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/q10_B3-φ.png` (35682 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/q10_B7.png` (37133 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/q10_contact_sheet.png` (33149 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/q10_SLIDE_C.png` (31018 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/qc_report_B3-beta.json` (1539 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/qc_report_B3-phi.json` (1729 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/qc_report_B3-theta.json` (1391 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/qc_report_B7.json` (1850 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q10/qc_report_SLIDE_C.json` (1855 bytes)
- `verify_constraints.txt` (465 bytes)
- `working_tree.patch` (74876 bytes)
