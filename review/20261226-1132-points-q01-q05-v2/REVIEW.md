# Review Bundle: `20261226-1132-points-q01-q05-v2`

- **Date:** 2026-12-26 11:32:51
- **Source commit:** `45dd282` (dirty)
- **Source branch:** `wip/points`
- **Profiles & resolutions:** 360p15 (640x360)

## Notes
Aligned BIS SP-46 dim rotation/side/QC (vertical +90 deg LEFT, horizontal ABOVE, slide along line only) and separate Q3 RESULT lines (b: on XY / B: on VP, between quadrants I and II). Removed untracked install_pack.py and zip. q01-q05 DIFF PASS, 0 QC violations, 0 dim_alignment_violations, min clearance 2.15 mm. VPS test --full (20261226-054009-test-full): 36/36 OK, zero drift on Q6-Q17 goldens. No goldens approved, no 1080p, no merge.

## QC Summary
- `ex4_q01`:
  - `360p15`: PASS (8 reports, min clearance 2.150 mm)
- `ex4_q02`:
  - `360p15`: PASS (10 reports, min clearance 2.150 mm)
- `ex4_q03`:
  - `360p15`: PASS (8 reports, min clearance 2.150 mm)
- `ex4_q04`:
  - `360p15`: PASS (11 reports, min clearance 2.150 mm)
- `ex4_q05`:
  - `360p15`: PASS (8 reports, min clearance 2.150 mm)

## Angle-Label Fallbacks
- None

## Commands Run
- `tools/push_review.py --name points-q01-q05-v2 --pack q01 q02 q03 q04 q05 --stops B7 SLIDE_A SLIDE_B SLIDE_C --profile draft --no-render --with-diff --notes Aligned BIS SP-46 dim rotation/side/QC (vertical +90 deg LEFT, horizontal ABOVE, slide along line only) and separate Q3 RESULT lines (b: on XY / B: on VP, between quadrants I and II). Removed untracked install_pack.py and zip. q01-q05 DIFF PASS, 0 QC violations, 0 dim_alignment_violations, min clearance 2.15 mm. VPS test --full (20261226-054009-test-full): 36/36 OK, zero drift on Q6-Q17 goldens. No goldens approved, no 1080p, no merge.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q01/360p15/actual.json` (139 bytes)
- `ex4_q01/360p15/beat_timestamps.json` (992 bytes)
- `ex4_q01/360p15/q01_B7.png` (19234 bytes)
- `ex4_q01/360p15/q01_contact_sheet.png` (87907 bytes)
- `ex4_q01/360p15/q01_SLIDE_A.png` (23332 bytes)
- `ex4_q01/360p15/q01_SLIDE_B.png` (16261 bytes)
- `ex4_q01/360p15/q01_SLIDE_C.png` (15488 bytes)
- `ex4_q01/360p15/qc_report_B1.json` (1084 bytes)
- `ex4_q01/360p15/qc_report_B7.json` (1381 bytes)
- `ex4_q01/360p15/qc_report_P2.json` (1115 bytes)
- `ex4_q01/360p15/qc_report_P3.json` (1211 bytes)
- `ex4_q01/360p15/qc_report_P4.json` (1301 bytes)
- `ex4_q01/360p15/qc_report_SLIDE_A.json` (1386 bytes)
- `ex4_q01/360p15/qc_report_SLIDE_B.json` (1386 bytes)
- `ex4_q01/360p15/qc_report_SLIDE_C.json` (1386 bytes)
- `ex4_q02/360p15/actual.json` (222 bytes)
- `ex4_q02/360p15/beat_timestamps.json` (1174 bytes)
- `ex4_q02/360p15/q02_B7.png` (23456 bytes)
- `ex4_q02/360p15/q02_contact_sheet.png` (125296 bytes)
- `ex4_q02/360p15/q02_SLIDE_A.png` (31223 bytes)
- `ex4_q02/360p15/q02_SLIDE_B.png` (18769 bytes)
- `ex4_q02/360p15/q02_SLIDE_C.png` (18838 bytes)
- `ex4_q02/360p15/qc_report_B1.json` (1101 bytes)
- `ex4_q02/360p15/qc_report_B7.json` (1697 bytes)
- `ex4_q02/360p15/qc_report_P2.json` (1132 bytes)
- `ex4_q02/360p15/qc_report_P3.json` (1222 bytes)
- `ex4_q02/360p15/qc_report_P4.json` (1312 bytes)
- `ex4_q02/360p15/qc_report_S1.json` (1476 bytes)
- `ex4_q02/360p15/qc_report_S2.json` (1532 bytes)
- `ex4_q02/360p15/qc_report_SLIDE_A.json` (1702 bytes)
- `ex4_q02/360p15/qc_report_SLIDE_B.json` (1702 bytes)
- `ex4_q02/360p15/qc_report_SLIDE_C.json` (1702 bytes)
- `ex4_q03/360p15/actual.json` (137 bytes)
- `ex4_q03/360p15/beat_timestamps.json` (1001 bytes)
- `ex4_q03/360p15/q03_B7.png` (18527 bytes)
- `ex4_q03/360p15/q03_contact_sheet.png` (82761 bytes)
- `ex4_q03/360p15/q03_SLIDE_A.png` (23315 bytes)
- `ex4_q03/360p15/q03_SLIDE_B.png` (15199 bytes)
- `ex4_q03/360p15/q03_SLIDE_C.png` (14238 bytes)
- `ex4_q03/360p15/qc_report_B1.json` (1073 bytes)
- `ex4_q03/360p15/qc_report_B7.json` (1295 bytes)
- `ex4_q03/360p15/qc_report_P2.json` (1104 bytes)
- `ex4_q03/360p15/qc_report_P3.json` (1200 bytes)
- `ex4_q03/360p15/qc_report_P4.json` (1214 bytes)
- `ex4_q03/360p15/qc_report_SLIDE_A.json` (1300 bytes)
- `ex4_q03/360p15/qc_report_SLIDE_B.json` (1300 bytes)
- `ex4_q03/360p15/qc_report_SLIDE_C.json` (1300 bytes)
- `ex4_q04/360p15/actual.json` (224 bytes)
- `ex4_q04/360p15/beat_timestamps.json` (1263 bytes)
- `ex4_q04/360p15/q04_B7.png` (25831 bytes)
- `ex4_q04/360p15/q04_contact_sheet.png` (139634 bytes)
- `ex4_q04/360p15/q04_SLIDE_A.png` (34416 bytes)
- `ex4_q04/360p15/q04_SLIDE_B.png` (20547 bytes)
- `ex4_q04/360p15/q04_SLIDE_C.png` (22118 bytes)
- `ex4_q04/360p15/qc_report_B1.json` (1097 bytes)
- `ex4_q04/360p15/qc_report_B7.json` (1717 bytes)
- `ex4_q04/360p15/qc_report_P2.json` (1128 bytes)
- `ex4_q04/360p15/qc_report_P3.json` (1221 bytes)
- `ex4_q04/360p15/qc_report_P4.json` (1311 bytes)
- `ex4_q04/360p15/qc_report_S1.json` (1475 bytes)
- `ex4_q04/360p15/qc_report_S2.json` (1531 bytes)
- `ex4_q04/360p15/qc_report_S3.json` (1609 bytes)
- `ex4_q04/360p15/qc_report_SLIDE_A.json` (1722 bytes)
- `ex4_q04/360p15/qc_report_SLIDE_B.json` (1722 bytes)
- `ex4_q04/360p15/qc_report_SLIDE_C.json` (1722 bytes)
- `ex4_q05/360p15/actual.json` (393 bytes)
- `ex4_q05/360p15/beat_timestamps.json` (996 bytes)
- `ex4_q05/360p15/q05_B7.png` (35955 bytes)
- `ex4_q05/360p15/q05_contact_sheet.png` (139556 bytes)
- `ex4_q05/360p15/q05_SLIDE_A.png` (27679 bytes)
- `ex4_q05/360p15/q05_SLIDE_B.png` (28498 bytes)
- `ex4_q05/360p15/q05_SLIDE_C.png` (29197 bytes)
- `ex4_q05/360p15/qc_report_B1.json` (1104 bytes)
- `ex4_q05/360p15/qc_report_B7.json` (2218 bytes)
- `ex4_q05/360p15/qc_report_C1.json` (1335 bytes)
- `ex4_q05/360p15/qc_report_C2.json` (1570 bytes)
- `ex4_q05/360p15/qc_report_C3.json` (1804 bytes)
- `ex4_q05/360p15/qc_report_SLIDE_A.json` (2223 bytes)
- `ex4_q05/360p15/qc_report_SLIDE_B.json` (2223 bytes)
- `ex4_q05/360p15/qc_report_SLIDE_C.json` (2223 bytes)
- `verify_constraints.txt` (467 bytes)
- `working_tree.patch` (103682 bytes)
