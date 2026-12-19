# Review Bundle: `20261219-0644-q07-route`

- **Date:** 2026-12-19 06:44:41
- **Source commit:** `4ed9a15` (clean)
- **Source branch:** `wip/q07`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
TL_TV_FV route, reusable B3-T1/B3-T2. Goldens not approved.

## QC Summary
- `ex4_q07`:
  - `360p15`: PASS (5 reports, min clearance 2.153 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.153 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools/push_review.py --name q07-route --pack q07 --stops B7 --profile both --with-diff --include scenes/phase_1_lines_and_points/ex4_q07 --notes TL_TV_FV route, reusable B3-T1/B3-T2. Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q07/1080p30/actual.json` (606 bytes)
- `ex4_q07/1080p30/beat_timestamps.json` (1063 bytes)
- `ex4_q07/1080p30/q07_B7.png` (155976 bytes)
- `ex4_q07/1080p30/q07_contact_sheet.png` (33427 bytes)
- `ex4_q07/1080p30/qc_report_B7.json` (1983 bytes)
- `ex4_q07/360p15/actual.json` (606 bytes)
- `ex4_q07/360p15/beat_timestamps.json` (1369 bytes)
- `ex4_q07/360p15/q07_B7.png` (38065 bytes)
- `ex4_q07/360p15/q07_contact_sheet.png` (84404 bytes)
- `ex4_q07/360p15/qc_report_B3-T1.json` (1482 bytes)
- `ex4_q07/360p15/qc_report_B3-T2.json` (1625 bytes)
- `ex4_q07/360p15/qc_report_B5.json` (1804 bytes)
- `ex4_q07/360p15/qc_report_B7.json` (1983 bytes)
- `ex4_q07/360p15/qc_report_SLIDE_C.json` (1988 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/actual.json` (606 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/beat_timestamps.json` (1369 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/q07_B3-T1.png` (26211 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/q07_B3-T2.png` (31220 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/q07_B5.png` (28948 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/q07_B7.png` (38065 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/q07_contact_sheet.png` (84404 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/q07_SLIDE_C.png` (31825 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/qc_report_B3-T1.json` (1482 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/qc_report_B3-T2.json` (1625 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/qc_report_B5.json` (1804 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/qc_report_B7.json` (1983 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q07/qc_report_SLIDE_C.json` (1988 bytes)
- `verify_constraints.txt` (465 bytes)
- `working_tree.patch` (44350 bytes)
