# OrthoFlow Machine-Checkable QC Checklist (v1.1)

Every scene MUST pass all checks with **0 violations** on EVERY step's `-s` PNG (`B1`..`B7`) before full video rendering. `core/lib/qc.py` writes `qc_report_<frame>.json` and raises `RuntimeError` if any violation list is non-empty.

| # | Check | Machine Check in `qc.py` | Pass Threshold |
|---|---|---|---|
| 1 | **Label-to-Label Clearance** | `bbox_clearance_units(lbl_a, lbl_b) / scale` | `>= 1.5 mm` |
| 2 | **Label-to-Segment Clearance** | `aabb_to_segments_mm(lbl, non_owner_segs, scale)` | `>= 1.5 mm` |
| 3 | **Label-to-Card Clearance** | `bbox_clearance_units(lbl, card) / scale` | `>= 1.5 mm` |
| 4 | **Label Canvas-Edge** | Inside safe margin `[-6.68, 6.68] x [-3.76, 3.76]` | `0` out-of-bounds |
| 5 | **Leader Crossing** | Leader polyline vs other leaders / non-owner segments / labels | `0` crossings |
| 6 | **Card Padding & Zone** | Card-to-card / card-to-drawing-zone clearance | `>= 3.0 mm` |
| 7 | **Instrument Clearance** | Active instrument (95% opacity) vs cards & visible labels | `0` overlaps |
| 8 | **Locus Regression** | Locus extents & label gap (`4.0 mm`) vs `style_tokens.json["locus"]` | `<= 0.5 mm` error |
| 9 | **Semantic Angle Sector** | `check_angle_semantic(name, anchor_mm, angle_specs)` | `0` collisions |
