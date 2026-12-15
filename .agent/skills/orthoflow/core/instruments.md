# OrthoFlow Virtual Drafting Instruments Contract (v1.1)

All instrument SVGs live in `scenes/assets/` and are wrapped by `core/lib/instruments.py`:
- `adtw_roller_scale.svg` -> `build_roller_scale`, `build_working_roller_scale`, `place_roller_along`, `find_best_roller_placement`
- `adtw_protractor.svg` -> `build_protractor`
- `adtw_compass_needle_arm.svg` + `adtw_compass_pencil_arm.svg` -> `build_compass_at`
- `adtw_french_curve.svg` -> `build_french_curve`

## 1. Instrument Usage Rules
- **Opacity & Z-Order:** All active instruments render at **95% opacity** (`0.95`). Z-order: `lines/arcs (2..4) < instruments (8) < dots (12) < halo_labels (14) < locus_labels (16) < paper_folder (18) < cards (20)`.
- **Full 140 mm Roller Scale:** Use the clean full `140 mm` ADTW curved-trapezoid roller scale (`adtw_roller_scale.svg`, `break_edge: false`) with `edge_gap = 0.055` strictly offset away from the drawn line toward the ruler body so every line is 100% visible.
- **Paper-Folder Margin Masks (`z=18`):** 4 opaque `#FFFFFF` margin masks frame the central drawing window so any overhanging ruler tail slides cleanly behind the paper folder while `GIVEN`, `STEP`, and `RESULT` cards sit on top at `z=20`.
- **Placement Search:** Search both sides (`flip_side`) and 3 offsets in mm to minimize overlap with labels/dots; track fallback count.
- **Mutual Exclusion & Tray Park:** NEVER keep the roller scale parked or visible when the protractor or compass is active — fade/park to the fixed bottom-left tray before the next step's labels appear, and NEVER leave the roller scale on the final frame.
- **Protractor:** Mandatory on **all** angle-marking steps (`θ`, `φ`) with `radius = 1.60`, smooth mark, and `wait(0.8)`.
- **Compass:** Used strictly for swinging arcs (`b1`, `b2'`, locus intersections).

## 2. Drawing-Zone Clipping & Clamping
- **Drawing-Zone Clip (`clip_to_drawing_zone`):** Instruments must stay inside the drawing-zone rect and NEVER overlap UI cards (`Given`, `Step`, `Result`) or safe margins.
- **Canvas Clamping (`clamp_to_canvas`):** All active/parked instruments stay inside `[-7.11, 7.11] x [-4.0, 4.0]`.
