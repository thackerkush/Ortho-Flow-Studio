# Review Bundle: `20261231-0844-ex5-q01`

- **Date:** 2026-12-31 08:44:50
- **Source commit:** `47fe391` (dirty)
- **Source branch:** `wip/ex5-q01`
- **Profiles & resolutions:** 360p15 (640x360)

## Notes
Ex.5 Q1 pilot (wip/ex5-q01 47fe391, pack committed unchanged at 5c0d003). DIFF PASS (27/27 pts), 360p15 video 205.93s (2.78 MB), pacing QC 0 viols (step=21 inst=79 hold=22 behind_card=12). ONLY QC failures (pack label_at kept untouched): X vs XY = 1.605 mm and Y vs XY = 1.612 mm (< 2.0 mm) on all 9 frames (P3 P4 P5 P6 P8 B7 SLIDE_A SLIDE_B SLIDE_C). No goldens, no merge, no 1080p.

## QC Summary
- `ex5_q01`:
  - `360p15`: FAIL (18 violations) (10 reports, min clearance 1.605 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools/push_review.py --name ex5-q01 --pack ex5_q01 --stops P3 P4 P5 P6 P8 B7 SLIDE_A SLIDE_B SLIDE_C --profile draft --no-render --with-diff --notes Ex.5 Q1 pilot (wip/ex5-q01 47fe391, pack committed unchanged at 5c0d003). DIFF PASS (27/27 pts), 360p15 video 205.93s (2.78 MB), pacing QC 0 viols (step=21 inst=79 hold=22 behind_card=12). ONLY QC failures (pack label_at kept untouched): X vs XY = 1.605 mm and Y vs XY = 1.612 mm (< 2.0 mm) on all 9 frames (P3 P4 P5 P6 P8 B7 SLIDE_A SLIDE_B SLIDE_C). No goldens, no merge, no 1080p.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex5_q01/360p15/actual.json` (1284 bytes)
- `ex5_q01/360p15/beat_timestamps.json` (2699 bytes)
- `ex5_q01/360p15/q01_B7.png` (49487 bytes)
- `ex5_q01/360p15/q01_contact_sheet.png` (204403 bytes)
- `ex5_q01/360p15/q01_P3.png` (20585 bytes)
- `ex5_q01/360p15/q01_P4.png` (21870 bytes)
- `ex5_q01/360p15/q01_P5.png` (25276 bytes)
- `ex5_q01/360p15/q01_P6.png` (31441 bytes)
- `ex5_q01/360p15/q01_P8.png` (39896 bytes)
- `ex5_q01/360p15/q01_pacing_contact_sheet.png` (1089353 bytes)
- `ex5_q01/360p15/q01_SLIDE_A.png` (59176 bytes)
- `ex5_q01/360p15/q01_SLIDE_B.png` (19952 bytes)
- `ex5_q01/360p15/q01_SLIDE_C.png` (43951 bytes)
- `ex5_q01/360p15/qc_report_B7.json` (3508 bytes)
- `ex5_q01/360p15/qc_report_P3.json` (1908 bytes)
- `ex5_q01/360p15/qc_report_P4.json` (2083 bytes)
- `ex5_q01/360p15/qc_report_P5.json` (2322 bytes)
- `ex5_q01/360p15/qc_report_P6.json` (2671 bytes)
- `ex5_q01/360p15/qc_report_P8.json` (3083 bytes)
- `ex5_q01/360p15/qc_report_pacing.json` (2948 bytes)
- `ex5_q01/360p15/qc_report_SLIDE_A.json` (3513 bytes)
- `ex5_q01/360p15/qc_report_SLIDE_B.json` (3513 bytes)
- `ex5_q01/360p15/qc_report_SLIDE_C.json` (3513 bytes)
- `verify_constraints.txt` (2025 bytes)
- `working_tree.patch` (200487 bytes)
