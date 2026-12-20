# Review Bundle: `20261220-0804-q17-q11-routes`

- **Date:** 2026-12-20 08:04:34
- **Source commit:** `311d352` (clean)
- **Source branch:** `wip/q17-q11`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
PHI_TV_BY and ENDPROJ_PHI routes. Goldens not approved.

## QC Summary
- `ex4_q17`:
  - `360p15`: PASS (6 reports, min clearance 2.073 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.073 mm)
- `ex4_q11`:
  - `360p15`: PASS (6 reports, min clearance 2.067 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.067 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools\push_review.py --name q17-q11-routes --pack q17 q11 --stops B7 --profile both --no-render --with-diff --include scenes/phase_1_lines_and_points/ex4_q17 scenes/phase_1_lines_and_points/ex4_q11 --notes PHI_TV_BY and ENDPROJ_PHI routes. Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q11/1080p30/actual.json` (611 bytes)
- `ex4_q11/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q11/1080p30/q11_B7.png` (166903 bytes)
- `ex4_q11/1080p30/q11_contact_sheet.png` (39824 bytes)
- `ex4_q11/1080p30/qc_report_B7.json` (2731 bytes)
- `ex4_q11/360p15/actual.json` (611 bytes)
- `ex4_q11/360p15/beat_timestamps.json` (1377 bytes)
- `ex4_q11/360p15/q11_B7.png` (41627 bytes)
- `ex4_q11/360p15/q11_contact_sheet.png` (103036 bytes)
- `ex4_q11/360p15/qc_report_B2.json` (1795 bytes)
- `ex4_q11/360p15/qc_report_B3-phi.json` (1973 bytes)
- `ex4_q11/360p15/qc_report_B3-theta.json` (2376 bytes)
- `ex4_q11/360p15/qc_report_B6.json` (2176 bytes)
- `ex4_q11/360p15/qc_report_B7.json` (2731 bytes)
- `ex4_q11/360p15/qc_report_SLIDE_C.json` (2736 bytes)
- `ex4_q17/1080p30/actual.json` (607 bytes)
- `ex4_q17/1080p30/beat_timestamps.json` (1071 bytes)
- `ex4_q17/1080p30/q17_B7.png` (155764 bytes)
- `ex4_q17/1080p30/q17_contact_sheet.png` (34228 bytes)
- `ex4_q17/1080p30/qc_report_B7.json` (2646 bytes)
- `ex4_q17/360p15/actual.json` (607 bytes)
- `ex4_q17/360p15/beat_timestamps.json` (1377 bytes)
- `ex4_q17/360p15/q17_B7.png` (39466 bytes)
- `ex4_q17/360p15/q17_contact_sheet.png` (94031 bytes)
- `ex4_q17/360p15/qc_report_B3-phi.json` (1807 bytes)
- `ex4_q17/360p15/qc_report_B3-theta.json` (2323 bytes)
- `ex4_q17/360p15/qc_report_B4.json` (1939 bytes)
- `ex4_q17/360p15/qc_report_B6.json` (2175 bytes)
- `ex4_q17/360p15/qc_report_B7.json` (2646 bytes)
- `ex4_q17/360p15/qc_report_SLIDE_C.json` (2651 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/actual.json` (611 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/beat_timestamps.json` (1377 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/q11_B2.png` (23431 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/q11_B3-θ.png` (36778 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/q11_B3-φ.png` (24606 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/q11_B6.png` (31251 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/q11_B7.png` (41627 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/q11_contact_sheet.png` (103036 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/q11_SLIDE_C.png` (35418 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/qc_report_B2.json` (1795 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/qc_report_B3-phi.json` (1973 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/qc_report_B3-theta.json` (2376 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/qc_report_B6.json` (2176 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/qc_report_B7.json` (2731 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q11/qc_report_SLIDE_C.json` (2736 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/actual.json` (607 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/beat_timestamps.json` (1377 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/q17_B3-θ.png` (36636 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/q17_B3-φ.png` (22817 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/q17_B4.png` (27108 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/q17_B6.png` (33059 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/q17_B7.png` (39466 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/q17_contact_sheet.png` (94031 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/q17_SLIDE_C.png` (33437 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/qc_report_B3-phi.json` (1807 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/qc_report_B3-theta.json` (2323 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/qc_report_B4.json` (1939 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/qc_report_B6.json` (2175 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/qc_report_B7.json` (2646 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q17/qc_report_SLIDE_C.json` (2651 bytes)
- `verify_constraints.txt` (466 bytes)
- `working_tree.patch` (69866 bytes)
