# OrthoFlow Label Placement & Declutter Specification (v1.1)

## 1. Label Spec Schema
Every label is declared as a `LabelSpec`:
```python
LabelSpec(
    text="a'",
    anchor=(0.0, 20.0),          # mm
    kind="point",                 # "point" | "angle" | "line" | "locus" | "dim"
    visible_from_step="B2",
    fade_at_step=None,            # e.g. "B7" for construction declutter
    locked=False,                 # True for locus labels
)
```

## 2. Priority & Placement Scoring (mm-Units)
Priority order (highest first): `locked (locus) > point > angle > line > dim`.

- **Locked (`locus`):** `anchor = (line_right_end_x + 4.0 mm, line_y)`, left-center aligned, `#B91C1C`, `font_size=15`, `z_index=12`.
- **`point`:** 8 directions (`0°, 45°, ..., 315°`) x `{4, 7} mm`, prioritizing the direction opposite the sum of incident unit vectors; never on projectors, arcs, or loci.
- **`angle`:** Bisector at `arc_r + 5 mm`, then `10 mm` outside wedge, then 8 dirs x `{4, 7} mm`.
- **`line` (`FV`, `TV`, `TL`):** Parallel at midpoint offset `3 mm` (both sides), then `{0.35, 0.65}` x `{3, 5} mm`.
- **Scorer:** Checks overlaps (`< 1.5 mm`) with segments, already-placed labels, point dots, UI cards, angle sectors, and safe canvas margins (`6%`). Picks minimum-score candidate (`0.0` = clean).

## 3. Halos & Auto-Fit
- **Background Halo:** All non-locked labels get a `0.6 mm` `#FFFFFF` background stroke halo (`set_stroke("#FFFFFF", width=..., background=True)`), `z_index=14` (`locus` at `z_index=16`).
- **Final Declutter:** Keep `TL` labels visible alongside `FV` and `TV` in the final frame (fade auxiliary points `b1'`, `b2'`, `b1`, `b2` + construction strokes to `25%` opacity; NEVER hide `TL`).
- **Auto-Fit:** Before placing non-locked labels, scale the drawing to fill the central drawing zone with `10%` margin using the bounding box of ALL visible objects **including** locked locus labels.

## 4. Curved Leaders (Angle Labels Only)
Used **ONLY** if every direct candidate + `10 mm` for an `angle` label scores `> 0`:
- Quadratic Bezier (`curvature = 0.25`, `20`-sample polyline overlap check: flip bulge -> lengthen -> margin).
- `~2.0 mm` solid arrowhead touching the angle arc at the bisector, matching the arc's color and `1.5` stroke weight.
- **NEVER** used on `point`, `FV`/`TV`/`TL`, or `locus` labels.
