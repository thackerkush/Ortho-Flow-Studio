---
name: orthoflow
description: "BIS SP-46 / ADTW Study Manim CE video pipeline for 102ES Engineering Graphics (Ex.4). Default entrypoint; delegates geometry to verified.json and rendering to orthoflow_engine + tools/render.py."
---

# OrthoFlow Skill

This file is the **only** skill file loaded by default. Load additional files strictly on demand:
- **Routing / directory map / adding a route:** read `.agent/skills/orthoflow/README.md`.
- **Editing `orthoflow_engine/` or debugging QC failures:** read `.agent/skills/orthoflow/CONSTRAINTS.md` and `docs/STANDARDS.md`.
- **Voiceover / future timeline plans:** read `docs/ROADMAP.md` (marked `FUTURE`).

## Role Split & Read-Only Files
- `tools/solve_lines.py`, `tools/diff_actual.py`, geometry/derived fields in `problems/ex4/*/verified.json`, `docs/archive/STANDARDS_v0.md`, and `.agent/skills/edg-adtw-core/` are **READ-ONLY**.
- Scene code (`scenes/phase_1_lines_and_points/ex4_line_scene.py`) NEVER computes or modifies geometry; it reads `verified.json` and imports `orthoflow_engine`.
- `faculty_sheet` in `verified.json` is informational (`MATCH` / `CONFLICT`). Always follow `problem_text` and analytical values.

## Standard 5-Step Workflow
1. **Environment self-check:**
   ```powershell
   python tools/doctor.py
   ```
2. **Pre-render constraint gate (`< 5 s`, no Manim):**
   ```powershell
   python tools/verify_constraints.py --pack problems/ex4/q06/verified.json
   ```
3. **Render static keyframes (`360p15` = `640x360 @ 15 fps`) & optional contact sheet:**
   ```powershell
   python tools/render.py --pack q06 --keyframes --stop-at B5 B7 SLIDE_A SLIDE_B SLIDE_C --contact-sheet
   ```
4. **Verify coordinates & zero QC violations:**
   ```powershell
   python tools/diff_actual.py problems/ex4/q06/verified.json scenes/phase_1_lines_and_points/ex4_q06/actual.json
   ```
   Confirm `DIFF PASS` and `violations == []` in `qc_report_*.json` before video rendering.
5. **Render draft (`360p15`, default) or final (`1080p30`, sequential):**
   ```powershell
   python tools/render.py --pack q06 --draft
   python tools/render.py --pack q06 --final
   ```

## Core Non-Negotiables (Summary)
- **Renderer & Typography:** Cairo only (`#FFFFFF` background), upright bundled `Liberation Sans` (`assets/fonts/`, registered via `manimpango` at startup, no fallback; `MathTex`/LaTeX/italics forbidden). Goldens come **only** from Linux VPS renders (pulled & approved after review); Windows renders are drafts.
- **Render profiles:** Draft `360p15` (`640x360`, 15 fps); Final `1080p30` (`1920x1080`, 30 fps). Legacy flags (`-ql`, `-qm`, `-qh`, `480p`, `720p`, `1080p60`, `240p10`) are forbidden.
- **Animation Limits:** `<= 2` simultaneous animations, `run_time <= 1.5 s`, sequential video renders (`one_parallel_render_max=1`).
- **Drafting:** First Angle projection; `HB` (`a'b'`, `ab`) **only at `B7`**; staggered angle arcs (`θ`/`φ` inner, `α`/`β` outer) with **no leader pointers**; full angle label (`θ=30°`) default with `>= 2.0 mm` clearance fallback to symbol (`θ`) logged in QC.
- **Cards & Ending:** `Given` top-left, `Step` top-right (1 step at a time), `Result` bottom-right **only at `B7`** (`B: <z>,\n   <y>`), followed by `SLIDE_A` -> `SLIDE_B` -> `SLIDE_C`.

## Supported Routes Today
- **All Ex.4 Q6–Q17 straight-line routes (11/11) implemented in `Ex4LineScene`:** `TL_THETA_PHI` (`q06`, `q12`), `TL_TV_FV` (`q07`), `TL_FV_BZ` (`q08`), `ENDPROJ_POS` (`q09`), `TL_THETA_BETA` (`q10`), `ENDPROJ_PHI` (`q11`), `ALPHA_BETA_FV` (`q13`), `TV_THETA_PHI` (`q14`), `ENDPROJ_FV_THETA` (`q15`), `TL_FV_ALPHA` (`q16`), `PHI_TV_BY` (`q17`).
- **Point route (`POINTS`, `q01`–`q05`) implemented in `Ex4PointScene`:** action-driven (`line`, `dot`, `dim`, `arc`, `text`, `inset`; no HB strokes); kept in `POINT_ROUTES` (not `SUPPORTED_ROUTES`).
- Unknown routes raise `ValueError` listing all 11 supported routes.

## Tests & Review
```powershell
python tools/test_all.py          # fast suite (default, no Manim, < 10 s)
python tools/test_all.py --full   # full suite incl. live Manim golden drift (ORTHOFLOW_INTEGRATION=1)
```
Review: `python tools/push_review.py --name <slug> --pack <ids>` | Remote VPS: `python tools/remote.py render --pack <ids>` (see `docs/README_REMOTE.md`).
