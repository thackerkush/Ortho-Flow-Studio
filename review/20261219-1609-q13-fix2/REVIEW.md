# Review Bundle: `20261219-1609-q13-fix2`

- **Date:** 2026-12-19 16:09:06
- **Source commit:** `e7a7ec3` (dirty)
- **Source branch:** `wip/q13-q16`
- **Profiles & resolutions:** 360p15 (640x360), 1080p30 (1920x1080)

## Notes
calibrated line-of-sight association rules (<=10mm), q13 re-solved at scale 0.07 (20,26,36,41, fb=[], warn=0). n2' cell mathematically blocked (4.25mm label + 4mm margins = 8.25mm vs 6.70/6.53mm half-corridors). Goldens not approved.

## QC Summary
- `ex4_q13`:
  - `360p15`: PASS (6 reports, min clearance 2.005 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.005 mm)
- `ex4_q16`:
  - `360p15`: PASS (6 reports, min clearance 2.032 mm)
  - `1080p30`: PASS (1 reports, min clearance 2.032 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools/push_review.py --name q13-fix2 --pack q13 q16 --stops B7 --profile both --no-render --with-diff --include scenes/phase_1_lines_and_points/ex4_q13 scenes/phase_1_lines_and_points/ex4_q16 --notes calibrated line-of-sight association rules (<=10mm), q13 re-solved at scale 0.07 (20,26,36,41, fb=[], warn=0). n2' cell mathematically blocked (4.25mm label + 4mm margins = 8.25mm vs 6.70/6.53mm half-corridors). Goldens not approved.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q13/1080p30/actual.json` (605 bytes)
- `ex4_q13/1080p30/beat_timestamps.json` (1279 bytes)
- `ex4_q13/1080p30/q13_B7.png` (143915 bytes)
- `ex4_q13/1080p30/q13_contact_sheet.png` (32150 bytes)
- `ex4_q13/1080p30/qc_report_B7.json` (3018 bytes)
- `ex4_q13/360p15/actual.json` (605 bytes)
- `ex4_q13/360p15/beat_timestamps.json` (683 bytes)
- `ex4_q13/360p15/q13_B7.png` (36908 bytes)
- `ex4_q13/360p15/q13_contact_sheet.png` (31918 bytes)
- `ex4_q13/360p15/qc_report_B3-alpha.json` (1872 bytes)
- `ex4_q13/360p15/qc_report_B3-beta.json` (2182 bytes)
- `ex4_q13/360p15/qc_report_B3-phi.json` (2769 bytes)
- `ex4_q13/360p15/qc_report_B6.json` (2551 bytes)
- `ex4_q13/360p15/qc_report_B7.json` (3018 bytes)
- `ex4_q13/360p15/qc_report_SLIDE_C.json` (3023 bytes)
- `ex4_q16/1080p30/actual.json` (610 bytes)
- `ex4_q16/1080p30/beat_timestamps.json` (1171 bytes)
- `ex4_q16/1080p30/q16_B7.png` (150187 bytes)
- `ex4_q16/1080p30/q16_contact_sheet.png` (33509 bytes)
- `ex4_q16/1080p30/qc_report_B7.json` (2599 bytes)
- `ex4_q16/360p15/actual.json` (610 bytes)
- `ex4_q16/360p15/beat_timestamps.json` (1477 bytes)
- `ex4_q16/360p15/q16_B7.png` (37888 bytes)
- `ex4_q16/360p15/q16_contact_sheet.png` (98057 bytes)
- `ex4_q16/360p15/qc_report_B3-alpha.json` (1747 bytes)
- `ex4_q16/360p15/qc_report_B3-T2.json` (1974 bytes)
- `ex4_q16/360p15/qc_report_B3-theta.json` (2310 bytes)
- `ex4_q16/360p15/qc_report_B6.json` (2109 bytes)
- `ex4_q16/360p15/qc_report_B7.json` (2599 bytes)
- `ex4_q16/360p15/qc_report_SLIDE_C.json` (2604 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/actual.json` (605 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/beat_timestamps.json` (683 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-α.png` (24309 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-β.png` (27690 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B3-φ.png` (34504 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B6.png` (30660 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_B7.png` (36908 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_contact_sheet.png` (31918 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/q13_SLIDE_C.png` (30682 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-alpha.json` (1872 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-beta.json` (2182 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B3-phi.json` (2769 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B6.json` (2551 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_B7.json` (3018 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q13/qc_report_SLIDE_C.json` (3023 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/actual.json` (610 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/beat_timestamps.json` (1477 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B3-T2.png` (30580 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B3-α.png` (22223 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B3-θ.png` (36119 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B6.png` (30614 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_B7.png` (37888 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_contact_sheet.png` (98057 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/q16_SLIDE_C.png` (31638 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B3-alpha.json` (1747 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B3-T2.json` (1974 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B3-theta.json` (2310 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B6.json` (2109 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_B7.json` (2599 bytes)
- `included/scenes/phase_1_lines_and_points/ex4_q16/qc_report_SLIDE_C.json` (2604 bytes)
- `verify_constraints.txt` (466 bytes)
- `working_tree.patch` (128408 bytes)
