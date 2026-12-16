# Review Bundle: `20261216-1710-arc-fix`

- **Date:** 2026-12-16 17:10:19
- **Source commit:** `94576b2` (clean)
- **Source branch:** `wip/arc-fix`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
Staggered arc radii, arc_arc_gap, label_side rules. Goldens not approved.

## QC Summary
- `ex4_q06`:
  - `360p15`: PASS (3 reports, min clearance 2.038 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.038 mm)
- `ex4_q12`:
  - `360p15`: PASS (1 reports, min clearance 2.543 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.543 mm)
- `ex4_q14`:
  - `360p15`: PASS (1 reports, min clearance 2.040 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.040 mm)

## Angle-Label Fallbacks
- `ex4_q12` `θ` (`B7`)
- `ex4_q12` `θ` (`B7`)
- `ex4_q14` `φ` (`B7`)
- `ex4_q14` `φ` (`B7`)

## Commands Run
- `tools/push_review.py --name arc-fix --pack q06 q12 q14 --stops B7 --profile both --with-diff --include media/diff_masks --notes Staggered arc radii, arc_arc_gap, label_side rules. Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q06/1080p30/actual.json` (606 bytes)
- `ex4_q06/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q06/1080p30/q06_B7.png` (165470 bytes)
- `ex4_q06/1080p30/q06_contact_sheet.png` (37960 bytes)
- `ex4_q06/1080p30/qc_report_B7.json` (1668 bytes)
- `ex4_q06/360p15/actual.json` (606 bytes)
- `ex4_q06/360p15/beat_timestamps.json` (1377 bytes)
- `ex4_q06/360p15/q06_B7.png` (41157 bytes)
- `ex4_q06/360p15/q06_contact_sheet.png` (52409 bytes)
- `ex4_q06/360p15/qc_report_B5.json` (1489 bytes)
- `ex4_q06/360p15/qc_report_B7.json` (1668 bytes)
- `ex4_q06/360p15/qc_report_SLIDE_C.json` (1673 bytes)
- `ex4_q12/1080p30/actual.json` (594 bytes)
- `ex4_q12/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q12/1080p30/q12_B7.png` (137975 bytes)
- `ex4_q12/1080p30/q12_contact_sheet.png` (31279 bytes)
- `ex4_q12/1080p30/qc_report_B7.json` (1649 bytes)
- `ex4_q12/360p15/actual.json` (594 bytes)
- `ex4_q12/360p15/beat_timestamps.json` (1071 bytes)
- `ex4_q12/360p15/q12_B7.png` (34985 bytes)
- `ex4_q12/360p15/q12_contact_sheet.png` (31561 bytes)
- `ex4_q12/360p15/qc_report_B7.json` (1649 bytes)
- `ex4_q14/1080p30/actual.json` (609 bytes)
- `ex4_q14/1080p30/beat_timestamps.json` (1067 bytes)
- `ex4_q14/1080p30/q14_B7.png` (150266 bytes)
- `ex4_q14/1080p30/q14_contact_sheet.png` (34481 bytes)
- `ex4_q14/1080p30/qc_report_B7.json` (1710 bytes)
- `ex4_q14/360p15/actual.json` (609 bytes)
- `ex4_q14/360p15/beat_timestamps.json` (1067 bytes)
- `ex4_q14/360p15/q14_B7.png` (37534 bytes)
- `ex4_q14/360p15/q14_contact_sheet.png` (35214 bytes)
- `ex4_q14/360p15/qc_report_B7.json` (1710 bytes)
- `included/media/diff_masks/q06_B5_diff.png` (27562 bytes)
- `included/media/diff_masks/q06_B7_diff.png` (37463 bytes)
- `included/media/diff_masks/q06_SLIDE_C_diff.png` (31568 bytes)
- `included/media/diff_masks/q12_B7_diff.png` (31854 bytes)
- `verify_constraints.txt` (329 bytes)
- `working_tree.patch` (0 bytes)
