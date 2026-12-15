# LEGACY bootstrap script (v0); retained for historical setup reference only.
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Complete modular folder structure for 102ES (Feasibility Proof -> Full Syllabus)
DIRECTORIES = [
    ".agent/skills/edg-projections-points-lines",
    "adtw_references/phase_1_lines_and_points",
    "adtw_references/phase_2_curves",
    "adtw_references/phase_3_planes",
    "adtw_references/phase_4_ortho_and_iso",
    "style_bible",
    "docs",
    "scenes/phase_1_lines_and_points/ex4_q06_trial",
    "voiceovers/phase_1_lines_and_points",
    "renders/drafts_ql",
    "renders/final_qm",
    "media",
]

SKILL_MD_CONTENT = """---
name: edg-projections-points-lines
description: Manim CE scene specs/builders for 102ES Ex.4 (Points Q1-Q5, Lines Q6-Q21, E1-E5). Use for theory (Branch A) or numerical (Branch B) videos. Enforces BIS SP-46 and low-resource rendering.
depends_on: edg-adtw-core
---

# Modes
- `mode: theory`  -> 3D->2D: quadrants I-IV, HP/VP, projectors, HP rotation into XY.
- `mode: numerical` -> one lab problem, stepwise drafting with virtual instruments.
Input for numerical: problem text + faculty-verified values. Missing value -> STOP and ask.

# Standards (non-negotiable)
- First Angle default (FV above XY, TV below). Third Angle only if stated.
- Units mm; Aligned dimensioning; no dims/projectors inside object outlines; no repeated dims.
- Line weights (draw order = darkening order):
  | Element | Style | Weight |
  |---|---|---|
  | Final FV/TV of line, points | Thick continuous (HB) | stroke_width 4 |
  | Projectors, construction, dims, extension | Thin continuous (2H) | 1.5, faint |
  | Centre/locus (`Locus of b'`, `Locus of b`) | Thin dash-dot | 1.5 |
  | Hidden | Medium dashed | 3 |
- Progressive darkening: construction stays faint; only final FV/TV are re-stroked to HB in the last step.
- Lettering: uppercase, single-stroke look, vertical (no italic). Use `Text`, NOT `MathTex`/LaTeX.
- Notation: a', b' (FV); a, b (TV); b1', b2', b1, b2 (rotation points); theta, phi (true inclinations to HP/VP); alpha, beta (apparent, FV/TV).

# Geometry contract (QC gate, check BEFORE any scene code)
Let TL = true length, TV/FV = projected lengths, dz = difference of heights above HP, dy = difference of distances from VP.
- TV = TL*cos(theta) ; FV = TL*cos(phi) ; dz = TL*sin(theta) ; dy = TL*sin(phi)
- TL^2 = TV^2 + dz^2 = FV^2 + dy^2
- Constraint: sin^2(theta) + sin^2(phi) <= 1 (if >1, the data is infeasible -> flag, do not render)
- Apparent angles: tan(alpha) = dz / (horizontal span in FV) ; tan(beta) = dy / (horizontal span in TV)
- Quadrant by sign: z>0/y>0 -> I ; z>0/y<0 -> II ; z<0/y<0 -> III ; z<0/y>0 -> IV (y>0 = in front of VP)
Emit a `verified.json` per problem (all 7 params TL, theta, phi, FV, TV, alpha, beta + end coordinates in mm + traces H/V). Mismatch >0.1 mm / 0.1 deg -> fail.

# Deliverables per problem (compact, deterministic)
1. Given & Required
2. Verified Coordinates & Step Order (XY-relative mm, angles, compass radii)
3. Scene Spec: numbered frames = {instrument action, objects, line weight, label, `wait(s)` for VO}

# Scene constraints (Manim CE)
- One Scene class per problem; one 2D scene (no ThreeDScene except Branch A quadrant intro, and then <=1 per video).
- Scale: 1 mm = fixed unit constant; sheet fits 16:9 frame; XY at fixed y.
- Max 2 simultaneous animations; no particle/ImageMobject/blur effects; reuse VGroups; `run_time` <= 1.5 s.
- Cairo renderer only (never OpenGL on HD 520).
- Bounding-box overlap check on every label (>=2 mm clearance); fail -> reposition.

# Hardware guardrails (legacy v0 notes)
- Iteration (legacy): `manim -ql scene.py SceneName` (legacy 480p15) only.
- Layout checks (legacy): `manim -ql -s scene.py SceneName` (static PNG of last frame); use `self.wait` markers + `-s` per key frame instead of full video whenever possible.
- `/swarm`: max 2 parallel CODING agents. NEVER parallel renders; render strictly one at a time (sequential queue).
- Final approved render (legacy): `-qm` (legacy 720p30), or `-qh` (legacy 1080p60) only if explicitly approved. Never both.
- Single `media_dir` (e.g. `media/`), delete partial_movie_files after final render; no more than 1 ffmpeg job at a time (`-threads 2`).
- Close browser/IDE previews during render; if RAM >6.5 GB or render >10 min for a <=60 s scene -> abort, split the scene.
- Batch by problem (legacy): finish (spec -> verify -> -ql -> -s check -> approve) before starting the next.

# Workflow per problem (legacy)
1. Verify (QC gate) -> 2. Spec -> 3. Code (Antigravity) -> 4. legacy `-ql -s` check -> 5. legacy `-ql` video -> 6. Faculty/user approval -> 7. Final legacy `-qm` -> 8. `/learn` updates this skill.
"""

GITIGNORE_CONTENT = """# Heavy media & cache
adtw_references/
media/
renders/
voiceovers/*.wav
voiceovers/*.mp3
__pycache__/
*.pyc
.venv/
venv/
"""

README_STRUCTURE = """# OrthoFlow Studio — 102ES Pipeline Directory Map

- `.agent/skills/` -> Reusable Antigravity `SKILL.md` modules (`edg-projections-points-lines`, etc.)
- `adtw_references/` -> Local legacy 480p ADTW Study reference MP4s, `.srt` captions, and `.info.json`
- `style_bible/` -> Extracted visual rules (`edg-adtw-core.md` + per-video JSONs)
- `docs/` -> `102es_syllabus_rules.txt` (shared curriculum & problem bank)
- `scenes/` -> Deterministic Manim CE scripts & `verified.json` per problem
- `voiceovers/` -> Recorded human `.wav`/`.mp3` narration tracks per video
- `renders/` -> Separated legacy `drafts_ql/` (480p15) and legacy `final_qm/` (720p30) exports
- `media/` -> Single Manim working directory (clean `partial_movie_files` after renders)
"""


def setup_workspace() -> None:
    print(f"Initializing OrthoFlow Studio structure in: {BASE_DIR}\n")

    for rel_dir in DIRECTORIES:
        target = BASE_DIR / rel_dir
        target.mkdir(parents=True, exist_ok=True)
        print(f"[DIR]  {rel_dir}")

    files_to_create = {
        ".agent/skills/edg-projections-points-lines/SKILL.md": SKILL_MD_CONTENT.strip() + "\n",
        ".gitignore": GITIGNORE_CONTENT.strip() + "\n",
        "docs/README_STRUCTURE.md": README_STRUCTURE.strip() + "\n",
        "docs/102es_syllabus_rules.txt": "# Paste the verbatim 102es_syllabus_rules.txt content here.\n",
    }

    for rel_file, content in files_to_create.items():
        file_path = BASE_DIR / rel_file
        if not file_path.exists():
            file_path.write_text(content, encoding="utf-8")
            print(f"[FILE] Created {rel_file}")
        else:
            print(f"[SKIP] Already exists: {rel_file}")

    print("\nWorkspace setup complete. Ready for Google Antigravity.")


if __name__ == "__main__":
    setup_workspace()