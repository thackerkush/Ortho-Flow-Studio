# Review Bundle: `20261216-1810-arc-fix2`

- **Date:** 2026-12-16 18:10:17
- **Source commit:** `edbdfe4` (clean)
- **Source branch:** `wip/arc-fix`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
label text rule (=value only for given angles), label_side 2deg, radii formula. Goldens not approved.

## QC Summary
- `ex4_q06`:
  - `360p15`: PASS (3 reports, min clearance 2.062 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.062 mm)
- `ex4_q12`:
  - `360p15`: PASS (1 reports, min clearance 2.277 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.277 mm)
- `ex4_q14`:
  - `360p15`: PASS (1 reports, min clearance 2.004 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.004 mm)

## Angle-Label Fallbacks
- `ex4_q14` `θ` (`B7`)
- `ex4_q14` `φ` (`B7`)
- `ex4_q14` `θ` (`B7`)
- `ex4_q14` `φ` (`B7`)

## Commands Run
- `tools/push_review.py --name arc-fix2 --pack q06 q12 q14 --stops B7 --profile both --with-diff --include media/diff_masks --notes label text rule (=value only for given angles), label_side 2deg, radii formula. Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q06/1080p30/actual.json` (606 bytes)
- `ex4_q06/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q06/1080p30/q06_B7.png` (165446 bytes)
- `ex4_q06/1080p30/q06_contact_sheet.png` (37927 bytes)
- `ex4_q06/1080p30/qc_report_B7.json` (1849 bytes)
- `ex4_q06/360p15/actual.json` (606 bytes)
- `ex4_q06/360p15/beat_timestamps.json` (1377 bytes)
- `ex4_q06/360p15/q06_B7.png` (41167 bytes)
- `ex4_q06/360p15/q06_contact_sheet.png` (52401 bytes)
- `ex4_q06/360p15/qc_report_B5.json` (1670 bytes)
- `ex4_q06/360p15/qc_report_B7.json` (1849 bytes)
- `ex4_q06/360p15/qc_report_SLIDE_C.json` (1854 bytes)
- `ex4_q12/1080p30/actual.json` (594 bytes)
- `ex4_q12/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q12/1080p30/q12_B7.png` (139416 bytes)
- `ex4_q12/1080p30/q12_contact_sheet.png` (31514 bytes)
- `ex4_q12/1080p30/qc_report_B7.json` (1782 bytes)
- `ex4_q12/360p15/actual.json` (594 bytes)
- `ex4_q12/360p15/beat_timestamps.json` (1071 bytes)
- `ex4_q12/360p15/q12_B7.png` (35311 bytes)
- `ex4_q12/360p15/q12_contact_sheet.png` (31799 bytes)
- `ex4_q12/360p15/qc_report_B7.json` (1782 bytes)
- `ex4_q14/1080p30/actual.json` (609 bytes)
- `ex4_q14/1080p30/beat_timestamps.json` (1067 bytes)
- `ex4_q14/1080p30/q14_B7.png` (145909 bytes)
- `ex4_q14/1080p30/q14_contact_sheet.png` (33769 bytes)
- `ex4_q14/1080p30/qc_report_B7.json` (1992 bytes)
- `ex4_q14/360p15/actual.json` (609 bytes)
- `ex4_q14/360p15/beat_timestamps.json` (1067 bytes)
- `ex4_q14/360p15/q14_B7.png` (36527 bytes)
- `ex4_q14/360p15/q14_contact_sheet.png` (34487 bytes)
- `ex4_q14/360p15/qc_report_B7.json` (1992 bytes)
- `included/media/diff_masks/q06_B5_diff.png` (27602 bytes)
- `included/media/diff_masks/q06_B7_diff.png` (37461 bytes)
- `included/media/diff_masks/q06_SLIDE_C_diff.png` (31558 bytes)
- `included/media/diff_masks/q12_B7_diff.png` (31471 bytes)
- `verify_constraints.txt` (343 bytes)
- `working_tree.patch` (108374 bytes)
