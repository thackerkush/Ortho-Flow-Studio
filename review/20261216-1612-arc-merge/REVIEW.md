# Review Bundle: `20261216-1612-arc-merge`

- **Date:** 2026-12-16 16:18:49
- **Source commit:** `071416d` (dirty)
- **Source branch:** `main`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
Problem: same-colour angle arcs (theta/phi, alpha/beta) merge into one long arc, worst in Q12 where a' and a coincide; Q14 milder. Uncommitted label_arc_distance work is in working_tree.patch. Goldens NOT approved.

## QC Summary
- `ex4_q06`: PASS (5 reports, min clearance 2.032 mm)
- `1080p30`: PASS (1 reports, min clearance 2.032 mm)
- `ex4_q12`: PASS (2 reports, min clearance 2.156 mm)
- `1080p30`: PASS (1 reports, min clearance 2.156 mm)
- `ex4_q14`: PASS (4 reports, min clearance 2.034 mm)
- `1080p30`: PASS (1 reports, min clearance 2.034 mm)

## Angle-Label Fallbacks
- `ex4_q12` `θ` (`B5`)
- `ex4_q12` `φ` (`B5`)
- `ex4_q12` `θ` (`B7`)
- `ex4_q12` `φ` (`B7`)

## Commands Run
- `tools/push_review.py --name arc-merge --pack q06 q12 q14 --stops B7 --profile both --with-diff --include media/diff_masks --notes Problem: same-colour angle arcs (theta/phi, alpha/beta) merge into one long arc, worst in Q12 where a' and a coincide; Q14 milder. Uncommitted label_arc_distance work is in working_tree.patch. Goldens NOT approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\render.py --pack q06 --final --keyframes --stop-at B7 --contact-sheet --parallel 1 --out F:\Projects\OrthoFlow Studio\media\_review_cache\ex4_q06\1080p30`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\render.py --pack q12 --final --keyframes --stop-at B7 --contact-sheet --parallel 1 --out F:\Projects\OrthoFlow Studio\media\_review_cache\ex4_q12\1080p30`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\render.py --pack q14 --final --keyframes --stop-at B7 --contact-sheet --parallel 1 --out F:\Projects\OrthoFlow Studio\media\_review_cache\ex4_q14\1080p30`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q06/1080p30/actual.json` (606 bytes)
- `ex4_q06/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q06/1080p30/q06_B7.png` (164299 bytes)
- `ex4_q06/1080p30/q06_contact_sheet.png` (37727 bytes)
- `ex4_q06/1080p30/qc_report_B7.json` (1350 bytes)
- `ex4_q06/360p15/actual.json` (606 bytes)
- `ex4_q06/360p15/beat_timestamps.json` (1377 bytes)
- `ex4_q06/360p15/q06_B7.png` (41041 bytes)
- `ex4_q06/360p15/q06_contact_sheet.png` (151677 bytes)
- `ex4_q06/360p15/qc_report_B5.json` (1171 bytes)
- `ex4_q06/360p15/qc_report_B7.json` (1350 bytes)
- `ex4_q06/360p15/qc_report_SLIDE_A.json` (1355 bytes)
- `ex4_q06/360p15/qc_report_SLIDE_B.json` (1355 bytes)
- `ex4_q06/360p15/qc_report_SLIDE_C.json` (1355 bytes)
- `ex4_q06/actual.json` (606 bytes)
- `ex4_q06/beat_timestamps.json` (1377 bytes)
- `ex4_q06/qc_report_B5.json` (1171 bytes)
- `ex4_q06/qc_report_B7.json` (1350 bytes)
- `ex4_q06/qc_report_SLIDE_A.json` (1355 bytes)
- `ex4_q06/qc_report_SLIDE_B.json` (1355 bytes)
- `ex4_q06/qc_report_SLIDE_C.json` (1355 bytes)
- `ex4_q12/1080p30/actual.json` (594 bytes)
- `ex4_q12/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q12/1080p30/q12_B7.png` (135742 bytes)
- `ex4_q12/1080p30/q12_contact_sheet.png` (30853 bytes)
- `ex4_q12/1080p30/qc_report_B7.json` (1406 bytes)
- `ex4_q12/360p15/actual.json` (594 bytes)
- `ex4_q12/360p15/beat_timestamps.json` (1071 bytes)
- `ex4_q12/360p15/q12_B7.png` (34536 bytes)
- `ex4_q12/360p15/q12_contact_sheet.png` (41740 bytes)
- `ex4_q12/360p15/qc_report_B5.json` (1227 bytes)
- `ex4_q12/360p15/qc_report_B7.json` (1406 bytes)
- `ex4_q12/actual.json` (594 bytes)
- `ex4_q12/beat_timestamps.json` (1071 bytes)
- `ex4_q12/qc_report_B5.json` (1227 bytes)
- `ex4_q12/qc_report_B7.json` (1406 bytes)
- `ex4_q14/1080p30/actual.json` (609 bytes)
- `ex4_q14/1080p30/beat_timestamps.json` (1067 bytes)
- `ex4_q14/1080p30/q14_B7.png` (151077 bytes)
- `ex4_q14/1080p30/q14_contact_sheet.png` (34610 bytes)
- `ex4_q14/1080p30/qc_report_B7.json` (1321 bytes)
- `ex4_q14/360p15/actual.json` (609 bytes)
- `ex4_q14/360p15/beat_timestamps.json` (1373 bytes)
- `ex4_q14/360p15/q14_B7.png` (37603 bytes)
- `ex4_q14/360p15/q14_contact_sheet.png` (88231 bytes)
- `ex4_q14/360p15/qc_report_B3-TV.json` (887 bytes)
- `ex4_q14/360p15/qc_report_B5.json` (1142 bytes)
- `ex4_q14/360p15/qc_report_B7.json` (1321 bytes)
- `ex4_q14/360p15/qc_report_SLIDE_C.json` (1326 bytes)
- `ex4_q14/actual.json` (609 bytes)
- `ex4_q14/beat_timestamps.json` (1373 bytes)
- `ex4_q14/qc_report_B3-TV.json` (887 bytes)
- `ex4_q14/qc_report_B5.json` (1142 bytes)
- `ex4_q14/qc_report_B7.json` (1321 bytes)
- `ex4_q14/qc_report_SLIDE_C.json` (1326 bytes)
- `included/media/diff_masks/q06_B5_new_vs_golden_diff.png` (27623 bytes)
- `included/media/diff_masks/q06_B5_pre_vs_approved_diff.png` (27845 bytes)
- `included/media/diff_masks/q06_B7_new_vs_golden_diff.png` (37890 bytes)
- `included/media/diff_masks/q06_B7_pre_vs_approved_diff.png` (38215 bytes)
- `included/media/diff_masks/q06_SLIDE_C_new_vs_golden_diff.png` (31979 bytes)
- `included/media/diff_masks/q06_SLIDE_C_pre_vs_approved_diff.png` (32321 bytes)
- `verify_constraints.txt` (562 bytes)
- `working_tree.patch` (34464 bytes)
