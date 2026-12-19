# Review Bundle: `20261219-1708-q13-fix4`

- **Date:** 2026-12-19 17:08:12
- **Source commit:** `929d6c4` (dirty)
- **Source branch:** `wip/q13-q16`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
masked-label tier for n2', rule sampling fixes. q13 goldens not approved.

## QC Summary
- `ex4_q13`:
  - `360p15`: PASS (6 reports, min clearance 2.311 mm)
  - `1080p30`: PASS (1 reports, min clearance n/a)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools/push_review.py --name q13-fix4 --pack q13 --stops B7 --profile both --no-render --with-diff --include scenes/phase_1_lines_and_points/ex4_q13 --notes masked-label tier for n2', rule sampling fixes. q13 goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q13/1080p30/actual.json` (605 bytes)
- `ex4_q13/1080p30/beat_timestamps.json` (1279 bytes)
- `ex4_q13/1080p30/q13_B7.png` (144570 bytes)
- `ex4_q13/1080p30/q13_contact_sheet.png` (31921 bytes)
- `ex4_q13/1080p30/qc_report_B7.json` (3425 bytes)
- `ex4_q13/360p15/actual.json` (605 bytes)
- `ex4_q13/360p15/beat_timestamps.json` (1585 bytes)
- `ex4_q13/360p15/q13_B7.png` (36945 bytes)
- `ex4_q13/360p15/q13_contact_sheet.png` (94123 bytes)
- `ex4_q13/360p15/qc_report_B3-alpha.json` (2069 bytes)
- `ex4_q13/360p15/qc_report_B3-beta.json` (2396 bytes)
- `ex4_q13/360p15/qc_report_B3-phi.json` (3176 bytes)
- `ex4_q13/360p15/qc_report_B6.json` (3069 bytes)
- `ex4_q13/360p15/qc_report_B7.json` (3425 bytes)
- `ex4_q13/360p15/qc_report_SLIDE_C.json` (3430 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/actual.json` (605 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/beat_timestamps.json` (1585 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-α.png` (24777 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-β.png` (28193 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-φ.png` (35064 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B6.png` (31350 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B7.png` (36945 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_contact_sheet.png` (94123 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_SLIDE_C.png` (30732 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-alpha.json` (2069 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-beta.json` (2396 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-phi.json` (3176 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B6.json` (3069 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B7.json` (3425 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_SLIDE_C.json` (3430 bytes)
- `verify_constraints.txt` (466 bytes)
- `working_tree.patch` (162563 bytes)
