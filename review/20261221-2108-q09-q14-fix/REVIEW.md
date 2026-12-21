# Review Bundle: `20261221-2108-q09-q14-fix`

- **Date:** 2026-12-21 21:15:50
- **Source commit:** `feab15c` (dirty)
- **Source branch:** `wip/q09-q15`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
q09 tiers (figure scale 0.80 + Tier 4 faint-ray mask), q14 TL_tv fix with diff masks vs approved golden. q09/q14 goldens not approved.

## QC Summary
- `ex4_q09`:
  - `360p15`: PASS (7 reports, min clearance 2.108 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.108 mm)
- `ex4_q14`:
  - `360p15`: PASS (4 reports, min clearance 2.126 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.126 mm)

## Angle-Label Fallbacks
- `ex4_q14` `φ` (`B5`)
- `ex4_q14` `φ` (`B7`)
- `ex4_q14` `φ` (`SLIDE_C`)
- `ex4_q14` `φ` (`B7`)

## Commands Run
- `tools\push_review.py --name q09-q14-fix --pack q09 q14 --stops B7 --profile both --with-diff --include scenes/phase_1_lines_and_points/ex4_q09 --include media/diff_masks --notes q09 tiers (figure scale 0.80 + Tier 4 faint-ray mask), q14 TL_tv fix with diff masks vs approved golden. q09/q14 goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\render.py --pack q14 --draft --keyframes --stop-at B7 --contact-sheet --parallel 1`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\render.py --pack q14 --final --keyframes --stop-at B7 --contact-sheet --parallel 1 --out F:\Projects\OrthoFlow Studio\media\_review_cache\ex4_q14\1080p30`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q09/1080p30/actual.json` (605 bytes)
- `ex4_q09/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q09/1080p30/q09_B7.png` (168244 bytes)
- `ex4_q09/1080p30/q09_contact_sheet.png` (37548 bytes)
- `ex4_q09/1080p30/qc_report_B7.json` (3261 bytes)
- `ex4_q09/360p15/actual.json` (605 bytes)
- `ex4_q09/360p15/beat_timestamps.json` (1377 bytes)
- `ex4_q09/360p15/q09_B7.png` (40747 bytes)
- `ex4_q09/360p15/q09_contact_sheet.png` (137634 bytes)
- `ex4_q09/360p15/qc_report_B2.json` (2245 bytes)
- `ex4_q09/360p15/qc_report_B3-phi.json` (2884 bytes)
- `ex4_q09/360p15/qc_report_B3-theta.json` (2769 bytes)
- `ex4_q09/360p15/qc_report_B4.json` (2366 bytes)
- `ex4_q09/360p15/qc_report_B6.json` (2686 bytes)
- `ex4_q09/360p15/qc_report_B7.json` (3261 bytes)
- `ex4_q09/360p15/qc_report_SLIDE_C.json` (3266 bytes)
- `ex4_q14/1080p30/actual.json` (609 bytes)
- `ex4_q14/1080p30/beat_timestamps.json` (1067 bytes)
- `ex4_q14/1080p30/q14_B7.png` (150486 bytes)
- `ex4_q14/1080p30/q14_contact_sheet.png` (34540 bytes)
- `ex4_q14/1080p30/qc_report_B7.json` (3158 bytes)
- `ex4_q14/360p15/actual.json` (609 bytes)
- `ex4_q14/360p15/beat_timestamps.json` (1067 bytes)
- `ex4_q14/360p15/q14_B7.png` (37531 bytes)
- `ex4_q14/360p15/q14_contact_sheet.png` (35192 bytes)
- `ex4_q14/360p15/qc_report_B3-TV.json` (1617 bytes)
- `ex4_q14/360p15/qc_report_B5.json` (1934 bytes)
- `ex4_q14/360p15/qc_report_B7.json` (3158 bytes)
- `ex4_q14/360p15/qc_report_SLIDE_C.json` (2303 bytes)
- `included/media/diff_masks/ex4_q14_q14_B7_diff.png` (34716 bytes)
- `included/media/diff_masks/ex4_q14_q14_SLIDE_C_diff.png` (28802 bytes)
- `included/media/diff_masks/q06_B5_diff.png` (27381 bytes)
- `included/media/diff_masks/q06_B7_diff.png` (37276 bytes)
- `included/media/diff_masks/q06_SLIDE_C_diff.png` (31387 bytes)
- `included/media/diff_masks/q12_B7_diff.png` (31425 bytes)
- `verify_constraints.txt` (466 bytes)
- `working_tree.patch` (103081 bytes)
