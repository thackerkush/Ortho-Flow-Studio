# OrthoFlow Layout & Zone Specification (v1.1)

Canvas: 16:9 Manim world coordinates `x in [-7.11, 7.11]`, `y in [-4.0, 4.0]`.
Safe margins: `>= 6%` (`x in [-6.68, 6.68]`, `y in [-3.76, 3.76]`) for all UI cards and labels.

## 1. Screen Zones
| Zone | Position | Keep-Out / Styling |
|---|---|---|
| **Intro Problem Card** | Horizontally & vertically centered | `corner_radius=0.10`, `stroke=#0284C7`, `fill=#F8FAFC`. Shown at start, faded out before docking `Given`. |
| **Given Card** | Top-left (`UP + LEFT`, `buff=0.30`) | Vertical multi-line card, `font_size=15`, `corner_radius=0.08`, `stroke=#0284C7`, `fill=#F8FAFC`. Lines: `GIVEN (...)`, `TL = ...`, `θ = ...`, `φ = ...`, `A: ...`, `Required: ...`. |
| **Step Card** | Top-right (`UP + RIGHT`, `buff=0.30`) | Fixed `3.10 x 2.10`, `corner_radius=0.08`, `stroke=#7C3AED`, `fill=#F5F3FF`. Single active step (`STEP k of N`) with **consistent fixed font size** (`14` header, `13` body — never scale/shrink per step). |
| **Drawing Zone** | Center sheet (`XY` at fixed `y`) | Auto-scaled (`mm_via_scale`) to fill `[-3.85, 3.65] x [-3.50, 3.50]`, framed by 4 opaque `#FFFFFF` paper-folder margin masks (`z=18`). Cards sit above (`z=20`). |
| **Final Decluttered Frame** | End of `B7` / `End Slide C` | Keep `a'`, `b'`, `a`, `b`, `FV`, `TV`, **`TL`**, `α`, `β`, and locked `Locus of b'`, `Locus of b` at `100%` opacity; fade auxiliary points (`b1'`, `b2'`, `b1`, `b2`) and construction strokes to `25%` opacity (NEVER hide `TL`!). |
| **Result Card** | Bottom-right (`DOWN + RIGHT`, `buff=0.30`) | Vertical multi-line card, `font_size=14`, `corner_radius=0.08`, `stroke=#0F172A`, `fill=#F8FAFC`. Uppercase space-point notation, e.g. `B is 60 mm above HP` / `and 66.57 mm in front of VP`. |
| **Roller Park** | Bottom-left (`DOWN + LEFT`, `buff=0.22`) | Scaled `0.56` between line strokes only; **faded out completely** when protractor/compass is active and before the final frame. |

## 2. 3-Slide White-Backdrop Ending (`STOP_AT` unset)
1. **End Slide A:** Full `#FFFFFF` backdrop (`z_index=20`), 2-column summary of all steps (`corner_radius=0.09`, `fill=#F5F3FF`, `stroke=#7C3AED`), `wait=3.2 s`.
2. **End Slide B:** Expanded full-screen split rectangle (`width ~ 11.4`, `height ~ 5.6`, `corner_radius=0.14`, `stroke=#0F172A`, `fill=#F8FAFC`), Left = `GIVEN`, Right = `RESULT`, `font_size=18` well-spaced rows filling the white backdrop, `wait=2.8 s`.
3. **End Slide C:** Remove `Step` box and any `Roller` scale behind backdrop, fade out backdrop to reveal clean final figure with `Given` + `Result` only, `wait=2.2 s`.

## 3. Optional Sheet Frame (`sheet_frame: true`)
When `problem.json` sets `"sheet_frame": true`:
- Draw a Half Imperial (`390 x 560 mm` landscape/scaled) outer border (`2H` `#1E293B`) with `10 mm` inner margin.
- Draw a `135 x 50 mm` BIS SP-46 title block at the bottom-right corner inside the border (never overlapping `Result` card when `sheet_frame` is active).
