# OrthoFlow Studio — Future Roadmap (STATUS: FUTURE)

> **FUTURE ONLY:** Audio synchronization and post-production video editing are **NOT** implemented today. Only the minimal hooks below exist in the current codebase.

## 1. Current Ready Infrastructure (v1.2)
1. **Folder convention (`voiceovers/<problem_id>/`):** Holds `script.md`, an audio file (`.wav`/`.mp3`), and an optional `.srt` subtitle track.
2. **Beat timeline export (`beat_timestamps.json`):** Every render exports `beat_timestamps.json` with `schema_version`, and per-beat `{id, start, end, hold}` across `INTRO_QUESTION`, `INTRO_GIVEN`, `B1`..`B7`, and `SLIDE_A`/`SLIDE_B`/`SLIDE_C`.
3. **Optional pack `voiceover` field (currently ignored):**
   `verified.json` schema reserves `"voiceover": {"file": str, "segments": [{"beat": str, "start": float, "end": float}]}`.
4. **Engine timing hook (`orthoflow_engine.tokens.beat_hold(beat_id)`):** Today returns fixed token holds from `style_tokens.json`; in the future, will compute `max(min_hold, segment_length + 0.5)`.
5. **Plain mux flag (`tools/render.py --audio <file>`):** Performs a plain `ffmpeg` stream-copy audio mux (`-c:v copy -c:a aac -shortest`) with no beat synchronization.

## 2. Planned Future Features (Not Yet Implemented)
- **Voiceover-synced beat timing:** Drive `beat_hold(beat_id)` dynamically from `voiceover.segments` or `.srt` durations (`max(min_hold, segment_length + 0.5 s)`).
- **Automated captions from step text:** Burn or mux `.srt`/`.vtt` subtitles generated from `StepCardManager.records` and `beat_timestamps.json`.
- **Channel intro / outro bumpers:** Prepend/append standardized OrthoFlow title and subscribe/recap bumpers during final assembly.
- **MP4 chapter markers:** Embed `ffmpeg` chapter metadata from `beat_timestamps.json` (`B1`..`B7`, `SLIDE_A`..`SLIDE_C`).
