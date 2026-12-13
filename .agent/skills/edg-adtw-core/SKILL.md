---
name: edg-adtw-core
description: "Core ADTW Study visual style bible and BIS SP-46 drafting standards (v1.0 FROZEN) for 102ES Engineering Graphics and Design."
---
STATUS: FROZEN v1.0 | sha256: 2d5878194ddcb9636592fc84f79b959e8c1672c74f2b58edd2aeef18d53b4973
# edg-adtw-core — Unified Style Bible (Phase 1: Points & Lines)

**Sources & Priority:**
- `6_2RtX5oMwY` (ADTW Study, `primary`) → Projection of Points
- `ViQ9V1pfg8M` (ADTW Study, `primary`) → 9 Key Positions of Straight Lines
- `-VH2qsRg2UQ` (Tikle's Academy, `secondary`) → Line Inclined to Both Planes
- Conflict rule: **ADTW pacing wins**; **102ES / BIS SP-46 wins on geometry**.

## 1. Palette & Line Weights (BIS SP-46 Mapped)
| Role | BIS SP-46 Style | Stroke Width | Hex | Notes |
|---|---|---|---|---|
| Sheet background | Clean drafting paper | — | `#FFFFFF` | No watermarks, no grid fill in 2D |
| Final FV / TV & points | **HB** thick continuous | `4.0` | `#0F172A` | Re-stroked in final darkening step |
| Projectors, TL, dims, unlabelled arcs, `XY` | **2H** thin continuous | `1.5` (`XY`: `2.0`) | `#64748B` (`XY`: `#1E293B`) | Unlabelled compass arcs stay 2H; `XY` darker for visibility |
| Loci & centre lines | Thin **dash-dot** | `1.5` | `#B91C1C` | Any line/arc labelled `"Locus of ..."` |
| Hidden edges | Medium **dashed** | `3.0` | `#334155` | Dashes reserved strictly for hidden edges |
| Branch A 3D planes (VP/HP) | Translucent fill + grid | `1.0` | `#BAE6FD` | `opacity=0.28`, hinge `#DC2626` |
| Accents / Angle arcs / Callouts | Thin highlight | `1.5` | `#0284C7` / `#7C3AED` | `θ`, `φ`, `α`, `β` arcs; badges |

## 2. Notation, Typography & VO Timing
- **Font:** Upright, single-stroke geometric sans-serif via Manim `Text` (**never** `MathTex`/LaTeX, no italics).
- **Views & Rotation:** FV `a'`, `b'` (above `XY` in 1st Angle); TV `a`, `b` (below `XY`); side view `a''` (First Angle: RHSV left of FV, LHSV right of FV); FV rotation/TL endpoint `b1'` (and `b2'` from TV), TV rotation/TL endpoint `b2` (and `b1` from FV).
- **Angles & Loci:** `θ` (HP), `φ` (VP), `α` (apparent FV), `β` (apparent TV); `Locus of b'`, `Locus of b`; `mm`, **Aligned dimensioning**.
- **VO-driven holds:** `wait = max(table_hold, SRT_narration_length_for_step) + 0.5 s`. Shot table holds below are minimums; actual `wait` follows VO timing.

## 3. Standard Frame Templates (Shot Table Skeletons)

### Branch A — Theory (3D Quadrants → 2D Orthographic)
| Frame | Beat | Action / Geometry | Weight & Labels | Min Hold (s) |
|---|---|---|---|---|
| A1 | Title & Scope | Show top-left title + condition badge | `Text` `#111827`, `#0284C7` | 1.5 |
| A2 | 3D Setup | Render VP/HP planes + object in 1st/Nth quadrant | Translucent `#BAE6FD`, hinge `#DC2626` | 1.5 |
| A3 | Orthogonal Rays | Project object onto VP (FV) and HP (TV) | **2H thin continuous** `1.5` `#64748B` | 1.2 |
| A4 | HP Rotation | Rotate HP **90° CW** about `XY` into VP plane | Smooth `run_time <= 1.5` | 1.5 |
| A5 | 2D Orthographic | Clean 2D sheet (`XY`, aligned `a'b'`, `ab`) | `HB` `#0F172A`, aligned dims | 2.0 |

### Branch B1 — Line Solver (Q6–Q17, E1–E3)
| Frame | Step | Virtual Instrument Action | Line Weight | Labels | Min Hold (s) |
|---|---|---|---|---|---|
| B1 | Givens & `XY` | Pin Givens top-left; scale draws `XY` | `2H` `2.0` `#1E293B` | `Given`, `X`, `Y` | 1.5 |
| B2 | End-A Projector | Vertical scale draws projector; plot `a'`, `a` | `2H` `1.5` + dots `4.0` | `a'`, `a`, aligned mm | 1.2 |
| B3-θ | FV TL at `θ` | Protractor sets `θ` at `a'`; scale marks `TL` | `2H` `1.5` (faint) | `θ`, `b1'` | 1.2 |
| B3-φ | TV TL at `φ` | Protractor sets `φ` at `a`; scale marks `TL` | `2H` `1.5` (faint) | `φ`, `b2` | 1.2 |
| B4 | Locus Lines | Horizontal scale draws `Locus of b'` / `Locus of b` | Dash-dot `1.5` `#B91C1C` | `Locus of b'`, `Locus of b` | 1.0 |
| B5 | Arc & Projector | Compass swings unlabelled arc (`2H` continuous); vertical projector | `2H` `1.5` `#64748B` | `b1` / `b2'` | 1.2 |
| B6 | Locate `b'`, `b` | Intersect end-projector with locus (`b'`, `b`) | `2H` `1.5` | `b'`, `b` | 1.0 |
| B7 | Final Darkening | Re-stroke **only** final `a'b'` (FV) and `ab` (TV) | **HB** `4.0` `#0F172A` | `α`, `β`, `RESULT` | 2.0 |
| B8 | Trace/Quadrant *(opt)* | Extend views to `XY`, project to `HT`/`VT`; state quadrant | `2H` `1.5` + dots `4.0` | `HT`, `VT`, `h'`, `v` | 1.5 |

*(Use **B8** for Q9, Q11, Q14–Q16 where the problem asks for the quadrant or the line crosses planes.)*

### Branch B2 — Points (Q1–Q5; 3D HP rotation stays in Branch A only)
| Frame | Step | Action | Line Weight | Labels | Min Hold (s) |
|---|---|---|---|---|---|
| P1 | `XY` & Projector | Draw `XY` + vertical projector | `2H` (`2.0` / `1.5`) | `X`, `Y` | 1.2 |
| P1b | Profile Ref *(opt)* | Draw profile-plane reference line; plot x-distance from RPP/LPP | `2H` `1.5` | `X1`, `Y1`, aligned mm | 1.2 |
| P2 | Plot `a'`, `a` | Plot `a'` at given height, `a` at given distance | `2H` dims + dots `4.0` | `a'`, `a`, aligned mm | 1.5 |
| P2b | Side View `a''` *(opt)* | Project side view `a''` (First Angle: RHSV left of FV, LHSV right of FV) | `2H` `1.5` + dot `4.0` | `a''` | 1.2 |
| P3 | Quadrant Statement | State quadrant from signs (`above/below`, `in front of / behind`) | `Text` callout | `Quadrant I–IV` | 1.5 |
| P4 | HB Re-stroke | Darken final `a'`, `a` (and `a''` if present) points | **HB** `4.0` `#0F172A` | `a'`, `a`, `a''` | 1.5 |

*(Q5 inverse mode: run **P3** [quadrant from view positions] BEFORE **P2** [assume suitable distances].)*

### Branch B3 — Room / Road / Mango (Q18–Q21, E4, E5)
| Frame | Step | Action | Line Weight | Labels | Min Hold (s) |
|---|---|---|---|---|---|
| R0 | Space & Bearing | Floor=HP, one wall=VP, adj. wall=PP (Q18,Q20,Q21); N-S TV bearing e.g. `"30° east of south"` (Q19,E5) | `2H` `1.5` | `HP`, `VP`, `PP`, `N-S` | 1.5 |
| R1 | Scaled Plan/Elev | Draw scaled plan & elevation of room/space | `2H` `1.5` | `Scale 1:k`, `X`, `Y` | 1.5 |
| R2 | Plot Both Points | Plot endpoints `a'`, `b'` (FV) and `a`, `b` (TV) | `2H` `1.5` + dots `4.0` | `a'`, `b'`, `a`, `b` | 1.5 |
| R3 | TL by Rotation | Rotate TV/FV to horizontal; project to find `TL` | `2H` `1.5` + dash-dot | `b1'`, `Locus of b'` | 1.5 |
| R4 | Convert to Metres | Multiply measured sheet `mm` by scale factor → `m` | `Text` calc block | `TL (mm) → m` | 1.5 |
| R5 | Final Answer | Re-stroke `a'b'`, `ab` (`HB`); state answer, scale, slope & direction if asked | **HB** `4.0` `#0F172A` | `RESULT + Scale` | 2.0 |

## 4. Do / Don't Guardrails
- **DO** enforce First Angle default (`FV` above `XY`, `TV` below `XY`), fixed `XY` y-coordinate, and 16:9 margins (`>=6%`).
- **DO** cap simultaneous animations at **max 2**, `run_time <= 1.5s`, Cairo backend only, `>=2 mm` label clearance (`<=6` new labels/beat; `<=14` active callouts).
- **DO** keep Givens top-left and `RESULT` bottom-right default (bottom-left only on overlap); pass QC gate (`sin^2 θ + sin^2 φ <= 1`, tolerance `0.1 mm / 0.1°`) before coding.
- **DON'T** use `MathTex`/LaTeX, OpenGL, blur/glow pulses, duplicate right-side cheat-sheets, or `ThreeDScene` outside `<=1` Branch A intro.
- **DON'T** place dims/projectors inside object outlines or repeat dims.

## 5. Reference Divergences (102ES / BIS SP-46 Always Wins)
1. **Swapped `θ`/`φ` (`ViQ9V1pfg8M` Pos 8–9):** ADTW put `φ` in FV and `θ` in TV without `α`/`β`. **102ES:** `θ`=HP, `φ`=VP, `α`/`β`=apparent FV/TV.
2. **Verbose point labels (`6_2RtX5oMwY`):** ADTW writes `"Projection of front view"`. **102ES:** `a'`, `b'` (FV) and `a`, `b` (TV).
3. **Line weights & loci (`ADTW`, `-VH2qsRg2UQ`):** References draw thick red lines, solid red loci, and dark `TL`. **102ES:** Only final `a'b'`, `ab` are **HB** (`4.0`); `TL`/projectors/rays/unlabelled arcs stay **2H** (`1.5`, continuous); any `"Locus of ..."` line/arc is **dash-dot** (`1.5`, `#B91C1C`).
4. **Dimension orientation (`6_2RtX5oMwY`, `-VH2qsRg2UQ`):** Horizontal numbers inside vertical arrows. **102ES:** **Aligned dimensioning** in `mm`.
