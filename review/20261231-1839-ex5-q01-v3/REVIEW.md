# Review Bundle: `20261231-1839-ex5-q01-v3`

- **Date:** 2026-12-31 18:39:18
- **Source commit:** `dabcdab` (dirty)
- **Source branch:** `wip/ex5-q01`
- **Profiles & resolutions:** 360p15 (640x360)

## Notes
Ex.5 Q1 pack v3 (cef46aa) + features (dabcdab): compass transfer (measure/travel/cut + keep_open), fitted roller scale (roller_behind_card=0, total_behind_card=0), summary pagination (>12 steps, 14-step 2-page sample). Strict render.py on VPS: 0 violations, diff_actual 27/27 PASS, 360p15 video 219.86s. No goldens, no merge, no 1080p.

## QC Summary
- `ex5_q01`:
  - `360p15`: PASS (10 reports, min clearance 2.105 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools/push_review.py --name ex5-q01-v3 --pack ex5_q01 --stops P3 P4 P5 P6 P8 B7 SLIDE_A SLIDE_B SLIDE_C --profile draft --remote-results --include scenes/phase_3_planes/ex5_q01/q01_transfer_sheet.png scenes/phase_3_planes/ex5_q01/sample_14step_SLIDE_A.png scenes/phase_3_planes/ex5_q01/sample_14step_SLIDE_A2.png scenes/phase_3_planes/ex5_q01/transfer_timestamps.json --notes Ex.5 Q1 pack v3 (cef46aa) + features (dabcdab): compass transfer (measure/travel/cut + keep_open), fitted roller scale (roller_behind_card=0, total_behind_card=0), summary pagination (>12 steps, 14-step 2-page sample). Strict render.py on VPS: 0 violations, diff_actual 27/27 PASS, 360p15 video 219.86s. No goldens, no merge, no 1080p.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex5_q01/360p15/actual.json` (1284 bytes)
- `ex5_q01/360p15/beat_timestamps.json` (2709 bytes)
- `ex5_q01/360p15/q01_B7.png` (49490 bytes)
- `ex5_q01/360p15/q01_contact_sheet.png` (204683 bytes)
- `ex5_q01/360p15/q01_P3.png` (20586 bytes)
- `ex5_q01/360p15/q01_P4.png` (21875 bytes)
- `ex5_q01/360p15/q01_P5.png` (26276 bytes)
- `ex5_q01/360p15/q01_P6.png` (31445 bytes)
- `ex5_q01/360p15/q01_P8.png` (39900 bytes)
- `ex5_q01/360p15/q01_pacing_contact_sheet.png` (1084095 bytes)
- `ex5_q01/360p15/q01_SLIDE_A.png` (58114 bytes)
- `ex5_q01/360p15/q01_SLIDE_B.png` (19952 bytes)
- `ex5_q01/360p15/q01_SLIDE_C.png` (43957 bytes)
- `ex5_q01/360p15/qc_report_B7.json` (3136 bytes)
- `ex5_q01/360p15/qc_report_P3.json` (1536 bytes)
- `ex5_q01/360p15/qc_report_P4.json` (1711 bytes)
- `ex5_q01/360p15/qc_report_P5.json` (1950 bytes)
- `ex5_q01/360p15/qc_report_P6.json` (2299 bytes)
- `ex5_q01/360p15/qc_report_P8.json` (2711 bytes)
- `ex5_q01/360p15/qc_report_pacing.json` (684 bytes)
- `ex5_q01/360p15/qc_report_SLIDE_A.json` (3141 bytes)
- `ex5_q01/360p15/qc_report_SLIDE_B.json` (3141 bytes)
- `ex5_q01/360p15/qc_report_SLIDE_C.json` (3141 bytes)
- `included/scenes/phase_3_planes/ex5_q01/q01_transfer_sheet.png` (562593 bytes)
- `included/scenes/phase_3_planes/ex5_q01/sample_14step_SLIDE_A.png` (47146 bytes)
- `included/scenes/phase_3_planes/ex5_q01/sample_14step_SLIDE_A2.png` (49863 bytes)
- `included/scenes/phase_3_planes/ex5_q01/transfer_timestamps.json` (2009 bytes)
- `verify_constraints.txt` (467 bytes)
