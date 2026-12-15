---
name: orthoflow-core
description: "OrthoFlow Studio v1.1 core drafting bible, BIS SP-46 standards, layout/instrument contracts, and 9-point QC gate for 102ES Engineering Graphics."
---

# OrthoFlow Core Standards (v1.1)

Supersedes `edg-adtw-core` v1.0 (`sha256: 2d5878194ddcb9636592fc84f79b959e8c1672c74f2b58edd2aeef18d53b4973`).
All colors, stroke widths, radii, and timings MUST be read from `core/style_tokens.json` and `core/render_profiles.json`.

## 1. BIS SP-46 Drafting Standards (Non-Negotiable)
- **Projection:** First Angle default (`FV` above `XY`, `TV` below `XY`; RHSV left of FV, LHSV right of FV). Third Angle only if explicitly stated.
- **Units & Dimensioning:** Millimetres (`mm`), **aligned dimensioning** (numbers aligned with dimension line, readable from bottom/right). Never place dims or projectors inside object outlines; never repeat dims.
- **Typography:** Upright, single-stroke geometric sans-serif (`Arial`) via Manim `Text`. Never use `MathTex`/LaTeX or italics.
- **Notation:**
  - Views: `a'`, `b'` (FV); `a`, `b` (TV); `a''`, `b''` (side view).
  - Rotation / TL endpoints: `b1'`, `b2'` (FV); `b1`, `b2` (TV).
  - Angles: `θ` (inclination to HP, in FV), `φ` (inclination to VP, in TV), `α` (apparent FV), `β` (apparent TV).
  - Loci: `Locus of b'`, `Locus of b`.
  - Space points in problem/result text: uppercase (`A`, `B`), e.g. `"B is 60 mm above HP and 66.57 mm in front of VP"`.

## 2. Line-Weight & Color Hierarchy (`style_tokens.json`)
| Role | Style | Width | Hex |
|---|---|---|---|
| Sheet background | Clean drafting paper | — | `#FFFFFF` |
| Final FV (`a'b'`), TV (`ab`), points | **HB** thick continuous | `4.0` | `#0F172A` |
| Projectors, TL, dims, unlabelled arcs | **2H** thin continuous | `1.5` | `#64748B` |
| Reference line `XY` | **2H** darker continuous | `2.0` | `#1E293B` |
| Loci (`Locus of ...`) & centre lines | Thin **dash-dot** | `1.5` | `#B91C1C` |
| Hidden edges | Medium **dashed** | `3.0` | `#334155` |
| Angle arcs (`θ`, `φ`) / Step accent | Thin highlight | `1.5` | `#7C3AED` |
| Apparent angles (`α`, `β`) / Active accent | Thin highlight | `1.5` | `#0284C7` |

- **Progressive darkening:** Construction stays faint (`2H`); only final `a'b'` and `ab` are re-stroked to `HB` (`4.0`) in the final darkening step.

## 3. Geometry QC Gate (Before Any Scene Code)
- `TV = TL * cos(theta)`, `FV = TL * cos(phi)`, `dz = TL * sin(theta)`, `dy = TL * sin(phi)`.
- `TL^2 = TV^2 + dz^2 = FV^2 + dy^2`.
- **Feasibility:** `sin^2(theta) + sin^2(phi) <= 1`. If `> 1`, data is infeasible -> fail and stop.
- **Tolerance:** Solver vs analytical values must match within `0.1 mm` / `0.1°` (unit tests target `<= 0.01`).

## 4. Nine Mandatory QC Rules (§5)
1. **Instrument clearance & clamping:** Instruments must NEVER cover labels, `Step` card, or `Given`/`Result` cards; park or fade to `0.30` opacity before any label/card appears, and clamp inside `[-7.11, 7.11] x [-4.0, 4.0]`.
2. **Protractor on all angle steps:** Every `θ` and `φ` angle-marking step uses `build_protractor(radius=1.60)` with `wait >= 1.5 s`.
3. **Structured Intro & Given:** Centered `Intro` problem card -> `Given` card with `"Required:"` line -> dock `Given` top-left.
4. **Uppercase space-point Result:** `Result` card (bottom-right) states space position in uppercase (`"B is ..."`).
5. **Auto-scaled Drawing zone:** Scale drawing via `world_units: mm_via_scale` so it fills the central drawing zone without colliding with UI cards.
6. **Single active Step + Stroke highlight:** Top-right `Step` box shows one active step; active strokes flash `+1.8` width in `#0284C7` before settling.
7. **Zero-overlap QC gate:** `label-label >= 2 mm`, `label-stroke >= 2 mm`, `instrument-to-ui/label` clear, `canvas-edge` clear, semantic angle-sector check -> `0` violations on `-s` PNG frames (`qc_report_<frame>.json`) before video render.
8. **VO & Resource Guardrails:** Explicit `voiceover_waits`, `run_time <= 1.5 s`, max `2` simultaneous animations, `cairo` renderer only, `one_parallel_render_max: 1`.
9. **3-Slide White-Backdrop Ending:** `Slide A` (all steps summary) -> `Slide B` (`Given | Result`) -> `Slide C` (clean final figure without `Step` box), plus optional `sheet_frame: true`.
