# Review Bundle: `20261217-1623-arc-fix3`

- **Date:** 2026-12-17 16:23:51
- **Source commit:** `0d58f9c` (clean)
- **Source branch:** `wip/arc-fix`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
sector rule, alpha/beta always drawn, solved radii in arc_radii.json. Goldens not approved.

## QC Summary
- `ex4_q06`:
  - `360p15`: PASS (3 reports, min clearance 2.062 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.062 mm)
- `ex4_q12`:
  - `360p15`: PASS (1 reports, min clearance 2.060 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.060 mm)
- `ex4_q14`:
  - `360p15`: PASS (4 reports, min clearance 2.126 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.126 mm)

## Angle-Label Fallbacks
- `ex4_q14` `φ` (`B5`)
- `ex4_q14` `φ` (`B7`)
- `ex4_q14` `φ` (`SLIDE_C`)
- `ex4_q14` `φ` (`B7`)

## Commands Run
- `tools/push_review.py --name arc-fix3 --pack q06 q12 q14 --stops B7 --profile both --with-diff --include media/diff_masks --notes sector rule, alpha/beta always drawn, solved radii in arc_radii.json. Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q06/1080p30/actual.json` (606 bytes)
- `ex4_q06/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q06/1080p30/q06_B7.png` (165127 bytes)
- `ex4_q06/1080p30/q06_contact_sheet.png` (37890 bytes)
- `ex4_q06/1080p30/qc_report_B7.json` (1922 bytes)
- `ex4_q06/360p15/actual.json` (606 bytes)
- `ex4_q06/360p15/beat_timestamps.json` (1377 bytes)
- `ex4_q06/360p15/q06_B7.png` (41102 bytes)
- `ex4_q06/360p15/q06_contact_sheet.png` (52390 bytes)
- `ex4_q06/360p15/qc_report_B5.json` (1743 bytes)
- `ex4_q06/360p15/qc_report_B7.json` (1922 bytes)
- `ex4_q06/360p15/qc_report_SLIDE_C.json` (1927 bytes)
- `ex4_q12/1080p30/actual.json` (594 bytes)
- `ex4_q12/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q12/1080p30/q12_B7.png` (139452 bytes)
- `ex4_q12/1080p30/q12_contact_sheet.png` (31457 bytes)
- `ex4_q12/1080p30/qc_report_B7.json` (1824 bytes)
- `ex4_q12/360p15/actual.json` (594 bytes)
- `ex4_q12/360p15/beat_timestamps.json` (1071 bytes)
- `ex4_q12/360p15/q12_B7.png` (35272 bytes)
- `ex4_q12/360p15/q12_contact_sheet.png` (31793 bytes)
- `ex4_q12/360p15/qc_report_B7.json` (1824 bytes)
- `ex4_q14/1080p30/actual.json` (609 bytes)
- `ex4_q14/1080p30/beat_timestamps.json` (1067 bytes)
- `ex4_q14/1080p30/q14_B7.png` (150357 bytes)
- `ex4_q14/1080p30/q14_contact_sheet.png` (34510 bytes)
- `ex4_q14/1080p30/qc_report_B7.json` (2400 bytes)
- `ex4_q14/360p15/actual.json` (609 bytes)
- `ex4_q14/360p15/beat_timestamps.json` (1373 bytes)
- `ex4_q14/360p15/q14_B7.png` (37580 bytes)
- `ex4_q14/360p15/q14_contact_sheet.png` (87785 bytes)
- `ex4_q14/360p15/qc_report_B3-TV.json` (1687 bytes)
- `ex4_q14/360p15/qc_report_B5.json` (2017 bytes)
- `ex4_q14/360p15/qc_report_B7.json` (2400 bytes)
- `ex4_q14/360p15/qc_report_SLIDE_C.json` (2405 bytes)
- `included/media/diff_masks/q06_B5_diff.png` (27381 bytes)
- `included/media/diff_masks/q06_B7_diff.png` (37276 bytes)
- `included/media/diff_masks/q06_SLIDE_C_diff.png` (31387 bytes)
- `included/media/diff_masks/q12_B7_diff.png` (31425 bytes)
- `verify_constraints.txt` (464 bytes)
- `working_tree.patch` (146107 bytes)
