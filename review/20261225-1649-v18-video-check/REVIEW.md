# Review Bundle: `20261225-1649-v18-video-check`

- **Date:** 2026-12-25 16:49:51
- **Source commit:** `b7e8edf` (dirty)
- **Source branch:** `main`
- **Profiles & resolutions:** 360p15 (640x360)

## Notes
12 timestamped contact sheets (1 frame / 4 s) for v1.8-linux-goldens FINAL 1080p30 MP4s (q06-q17). No MP4s included.

## QC Summary
- `ex4_q06`:
  - `360p15`: PASS (3 reports, min clearance 2.053 mm)
- `ex4_q12`:
  - `360p15`: PASS (2 reports, min clearance 2.060 mm)
- `ex4_q14`:
  - `360p15`: PASS (4 reports, min clearance 2.125 mm)

## Angle-Label Fallbacks
- `ex4_q14` `φ` (`B5`)
- `ex4_q14` `φ` (`B7`)
- `ex4_q14` `φ` (`SLIDE_C`)

## Commands Run
- `tools/push_review.py --name v18-video-check --no-render --include media/video_contact_sheets --notes 12 timestamped contact sheets (1 frame / 4 s) for v1.8-linux-goldens FINAL 1080p30 MP4s (q06-q17). No MP4s included.`
- `C:\Users\admin\AppData\Local\Programs\Python\Python313\python.exe F:\Projects\OrthoFlow Studio\tools\verify_constraints.py`

## Files
- `ex4_q06/360p15/actual.json` (560 bytes)
- `ex4_q06/360p15/beat_timestamps.json` (1294 bytes)
- `ex4_q06/360p15/q06_B7.png` (41102 bytes)
- `ex4_q06/360p15/q06_contact_sheet.png` (52390 bytes)
- `ex4_q06/360p15/qc_report_B5.json` (1743 bytes)
- `ex4_q06/360p15/qc_report_B7.json` (2671 bytes)
- `ex4_q06/360p15/qc_report_SLIDE_C.json` (1927 bytes)
- `ex4_q12/360p15/actual.json` (548 bytes)
- `ex4_q12/360p15/beat_timestamps.json` (1294 bytes)
- `ex4_q12/360p15/q12_B7.png` (35272 bytes)
- `ex4_q12/360p15/q12_contact_sheet.png` (42426 bytes)
- `ex4_q12/360p15/qc_report_B5.json` (1645 bytes)
- `ex4_q12/360p15/qc_report_B7.json` (2492 bytes)
- `ex4_q14/360p15/actual.json` (563 bytes)
- `ex4_q14/360p15/beat_timestamps.json` (1290 bytes)
- `ex4_q14/360p15/q14_B7.png` (37580 bytes)
- `ex4_q14/360p15/q14_contact_sheet.png` (87785 bytes)
- `ex4_q14/360p15/qc_report_B3-TV.json` (1687 bytes)
- `ex4_q14/360p15/qc_report_B5.json` (2017 bytes)
- `ex4_q14/360p15/qc_report_B7.json` (3026 bytes)
- `ex4_q14/360p15/qc_report_SLIDE_C.json` (2405 bytes)
- `verify_constraints.txt` (466 bytes)
