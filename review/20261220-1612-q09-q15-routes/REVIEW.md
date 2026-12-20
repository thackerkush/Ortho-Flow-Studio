# Review Bundle: `20261220-1612-q09-q15-routes`

- **Date:** 2026-12-20 16:12:08
- **Source commit:** `4b5fffd` (clean)
- **Source branch:** `wip/q09-q15`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
ENDPROJ_POS (Q9) and ENDPROJ_FV_THETA (Q15). Q15 PASS (0 violations, 0 fallbacks). Q9 passes B2,B4,B6,B3-theta; B3-phi blocked: q' cell at scale=0.05 (min_scale=0.85, 2.83x3.88 mm) has global max thick=1.41mm nonmask=1.48mm at (61.8,46.6). Goldens not approved.

## QC Summary
- `ex4_q09`:
  - `360p15`: PASS (4 reports, min clearance 1.635 mm)
  - `1080p30`: no QC reports found
- `ex4_q15`:
  - `360p15`: PASS (6 reports, min clearance 2.051 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.051 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools\push_review.py --name q09-q15-routes --pack q09 q15 --stops B7 --profile both --no-render --with-diff --include scenes/phase_1_lines_and_points/ex4_q09 scenes/phase_1_lines_and_points/ex4_q15 --notes ENDPROJ_POS (Q9) and ENDPROJ_FV_THETA (Q15). Q15 PASS (0 violations, 0 fallbacks). Q9 passes B2,B4,B6,B3-theta; B3-phi blocked: q' cell at scale=0.05 (min_scale=0.85, 2.83x3.88 mm) has global max thick=1.41mm nonmask=1.48mm at (61.8,46.6). Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q09/360p15/actual.json` (605 bytes)
- `ex4_q09/360p15/beat_timestamps.json` (870 bytes)
- `ex4_q09/360p15/qc_report_B2.json` (2138 bytes)
- `ex4_q09/360p15/qc_report_B3-theta.json` (2611 bytes)
- `ex4_q09/360p15/qc_report_B4.json` (2259 bytes)
- `ex4_q09/360p15/qc_report_B6.json` (2528 bytes)
- `ex4_q15/1080p30/actual.json` (609 bytes)
- `ex4_q15/1080p30/beat_timestamps.json` (974 bytes)
- `ex4_q15/1080p30/q15_B7.png` (172210 bytes)
- `ex4_q15/1080p30/q15_contact_sheet.png` (37150 bytes)
- `ex4_q15/1080p30/qc_report_B7.json` (2765 bytes)
- `ex4_q15/360p15/actual.json` (609 bytes)
- `ex4_q15/360p15/beat_timestamps.json` (1280 bytes)
- `ex4_q15/360p15/q15_B7.png` (43554 bytes)
- `ex4_q15/360p15/q15_contact_sheet.png` (100276 bytes)
- `ex4_q15/360p15/qc_report_B2.json` (1827 bytes)
- `ex4_q15/360p15/qc_report_B3-phi.json` (2438 bytes)
- `ex4_q15/360p15/qc_report_B3-theta.json` (2019 bytes)
- `ex4_q15/360p15/qc_report_B4.json` (2214 bytes)
- `ex4_q15/360p15/qc_report_B7.json` (2765 bytes)
- `ex4_q15/360p15/qc_report_SLIDE_C.json` (2770 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/actual.json` (605 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/beat_timestamps.json` (870 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/q09_B2.png` (24468 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/q09_B3-θ.png` (33283 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/q09_B4.png` (25334 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/q09_B6.png` (29119 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/qc_report_B2.json` (2138 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/qc_report_B3-theta.json` (2611 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/qc_report_B4.json` (2259 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q09/qc_report_B6.json` (2528 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/actual.json` (609 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/beat_timestamps.json` (1280 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/q15_B2.png` (24218 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/q15_B3-θ.png` (28383 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/q15_B3-φ.png` (40098 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/q15_B4.png` (32527 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/q15_B7.png` (43554 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/q15_contact_sheet.png` (100276 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/q15_SLIDE_C.png` (37372 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/qc_report_B2.json` (1827 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/qc_report_B3-phi.json` (2438 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/qc_report_B3-theta.json` (2019 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/qc_report_B4.json` (2214 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/qc_report_B7.json` (2765 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q15/qc_report_SLIDE_C.json` (2770 bytes)
- `verify_constraints.txt` (466 bytes)
- `working_tree.patch` (74928 bytes)
