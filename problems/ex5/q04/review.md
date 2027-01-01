# Independent Review — Ex.5 Q04 (`ex5_q04`)

**VERDICT: PASS**

## 1. Verbatim Question Check
Matches `docs/102es_syllabus_rules.txt` (Exercise 5, Q4) character-for-character:
> A semicircular plate of 80 mm diameter has its straight edge parallel to and 5 mm in front of the V.P. and inclined at 45° to the H.P. The surface of the plate makes an angle of 30° with the V.P. Draw its projections.

## 2. Independent 3D Geometry Verification
Reconstructed independently from `problems/ex5/q04/verified.json` (`X = x_FV = x_TV`, `Y = -y_TV`, `Z = y_FV`):
- **Stage 1 FV:** `|a'e'| = 80.0000 mm`; radii from midpoint `[40.0, 39.994, 40.0, 39.994, 40.0] mm`; Stage 1 TV all at `y = -5.0 mm`; projector `x` diff `0.0000 mm`.
- **Stage 2 TV & FV:** `|a1e1-c1| = 39.9991 mm`, `|a1e1-b1d1| = 28.2790 mm`, angle to XY `30.0007°` (target `30°`), TV depth from edge `20.0 mm`, FV semi-minor `34.64 mm`; projector `x` and horizontal `y` diffs `0.0000 mm`.
- **Stage 3 3D semicircle:** `|AE| = 80.0021 mm`; 3D radii from midpoint `M`: `[40.001, 40.0038, 40.0001, 39.9938, 40.001] mm`; angular spacing in 3D plane `[-90.0°, -45.009°, 0.0°, 44.995°, 90.0°]`.
- **Coplanarity:** max out-of-plane error `0.00144 mm`.
- **Straight edge AE:** `A.y = 5.0 mm`, `E.y = 5.0 mm` (angle to VP `0.0°`, parallel to and 5 mm in front of VP); angle to HP `45.0°`.
- **Plane inclination to VP:** `29.9999°` (target `30.0°`).
- **First quadrant:** `min Y = 5.0 mm ≥ 0`, `min Z = 3.96 mm ≥ 0` (`True` for all vertices).
- **Projectors & horizontals (Stage 3):** max `x` diff `0.0000 mm`; max TV `y` diff `0.0000 mm`.
- **Polylines (33 pts each):** Stage 1 max radius error `0.00604 mm`; Stage 2/3 max normalized ellipse error `0.00035` (S2 FV), `0.00031` (S3 FV), `0.00059` (S3 TV).
- **Compass arcs (`10` checked):** max `measure` opening error `0.00986 mm` (`≤ 0.05 mm`); max dot-on-arc intersection error `0.00810 mm` (`≤ 0.05 mm`).

## 3. Reference Comparison (`ref.png` vs `q5_reference.pdf` p.4)
- `problems/ex5/q04/ref.png` matches `q5_reference.pdf` page 4 in construction logic, 3-stage projection order, 4-part semicircular division (`a`–`e` at 45°), Stage 2 `φ = 30°` TV inclination, and Stage 3 `θ = 45°` straight-edge tilt.
- Clean drafting presentation: HB/2H hierarchy, aligned `80` and `5` dimensions, `φ=30°` and `θ=45°` angle arcs, and no overlapping labels.

## 4. Step Text, Action Order, Trig Leaks & Spec Check
- `frame_path` (`B1, P1..P10, B7`) matches `verified.json["steps"]` IDs and `tools/step_text/ex5_steps.json["q04"]` keys in exact drawing order.
- Step text in `spec.md` matches `ex5_steps.json["q04"]` verbatim.
- Zero trig function names or derived numerical leaks (`0.866`, `34.64`, `20.0`) in `ex5_steps.json["q04"]`.
- `spec.md` explicitly states the ungiven assumed distance: lower end `A` height above HP assumed as `13 mm` (straight edge vertical in Stages 1–2, tilted 45° in Stage 3).
