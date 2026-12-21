# Remote VPS Offload (`tools/remote.py`)

Offload heavy CPU jobs (videos, review keyframes, `solve_arcs.py`, tests) to a Linux VPS (4 cores, 8 GB RAM) via key-based SSH/SCP.

## Setup (once)
1. Copy `remote.example.json` to `remote.local.json` (git-ignored) and set `host`, `port`, `user` (non-root), `key_path`, `remote_dir`.
2. Run: `python tools/remote.py setup` (installs apt deps, creates venv, installs pinned `requirements.txt`, verifies `fc-match Arial` -> Liberation Sans/Arial, runs `doctor.py`).
3. Verify: `python tools/remote.py doctor` (`--dry-run` prints ssh/scp commands without executing).

## Workflow (`render -> pull -> push_review`)
```powershell
python tools/remote.py render --pack q09 q15 --stops B7 --profile draft
python tools/remote.py status <job_id>
python tools/remote.py tail <job_id>
python tools/remote.py pull <job_id>
python tools/push_review.py --name q09-q15 --pack q09 q15 --remote-results
```
- Other jobs: `solve-arcs`, `test` (skips golden-drift renders on Linux), `sync [--ref <sha> | --upload]`, `clean [--older-than-days N]`.
- Videos run with `--video` at up to `video_workers` (2) concurrently; keyframes use `keyframe_workers` (3), respecting `min_free_ram_gb` (1.5 GiB).

## Security & Golden Rules
- Key-based SSH only (`-o BatchMode=yes -o StrictHostKeyChecking=accept-new`); never commit `remote.local.json`, passwords, or private keys (`verify_constraints.py` enforces this).
- **VPS renders are NEVER used to approve goldens or compare against goldens** (font file differs: Liberation Sans vs Windows `arial.ttf`; metrics match, so QC numbers match).
- `pull` verifies SHA-256, rejects `..`/absolute paths, and refuses to overwrite `goldens/` or git-tracked files without `--force`.
