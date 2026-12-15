# OrthoFlow Studio — 102ES Pipeline Directory Map

- `.agent/skills/` -> Reusable Antigravity `SKILL.md` modules (`edg-projections-points-lines`, etc.)
- `adtw_references/` -> Local legacy 480p ADTW Study reference MP4s, `.srt` captions, and `.info.json`
- `style_bible/` -> Extracted visual rules (`edg-adtw-core.md` + per-video JSONs)
- `docs/` -> `102es_syllabus_rules.txt` (shared curriculum & problem bank)
- `scenes/` -> Deterministic Manim CE scripts & `verified.json` per problem
- `voiceovers/` -> Recorded human `.wav`/`.mp3` narration tracks per video
- `renders/` -> Separated `draft/` (`360p15`) and `final/` (`1080p30`) exports (legacy: `drafts_ql/` `480p15`, `final_qm/` `720p30`)
- `media/` -> Single Manim working directory (clean `partial_movie_files` after renders)
