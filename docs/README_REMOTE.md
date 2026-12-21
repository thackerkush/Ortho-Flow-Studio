# Remote Offload (`tools/remote.py`, InstaBox / Linux VPS)

Offload heavy CPU jobs (videos, review keyframes, `solve_arcs.py`, tests) to a Linux box (`ssh.instabox.sh:2222`, `/data/orthoflow`, 4 CPUs, 8 GB RAM, 16 GB free disk).

## Setup (once, then snapshot)
1. Copy `remote.example.json` to `remote.local.json` (git-ignored) and set `host`, `port`, `user` (your `ibssh_...` token), `key_path`, `remote_dir` (`/data/orthoflow`).
2. Run `python tools/remote.py setup` (installs via passwordless `sudo apt-get`; falls back to user-space `micromamba` if apt/sudo is unavailable; checks `fc-match Arial` -> Liberation Sans/Arial, runs `doctor.py`, writes `.setup_done` hash marker).
3. **Take a snapshot in InstaBox** after a successful setup so resets restore quickly (manual step; never store API keys in the repo).
4. Verify: `python tools/remote.py doctor` (`--dry-run` prints redacted `ssh -T` commands).

## Workflow (`render -> pull -> push_review`)
```powershell
python tools/remote.py render --pack q09 q15 --stops B7 --profile draft
python tools/remote.py status <job_id>
python tools/remote.py tail <job_id>
python tools/remote.py pull <job_id>
python tools/push_review.py --name q09-q15 --pack q09 q15 --remote-results
```
- Default transport: `ssh-stream` (binary `ssh -T` stdin/stdout, SHA-256 verified, 50 MB chunked resumable upload); `transport: "scp"` (`scp -O`) is optional fallback.
- Jobs detach via `tmux` or `nohup setsid` with `nice -n 10` so dropped gateway sessions do not kill them. Every command runs a cheap `ping` checking `.setup_done`; if missing/stale, re-run `remote.py setup`.
- Other commands: `solve-arcs`, `test` (skips golden-drift renders on Linux), `sync [--ref <sha> | --upload]`, `clean [--older-than-days N]`.
- Resource guards: refuses jobs when free RAM `< min_free_ram_gb` (1.5 GiB) or free disk `< min_free_disk_gb` (3.0 GB). Defaults: `keyframe_workers=3`, `video_workers=2`.

## Security & Golden Rules
- `user` (`ibssh_...`) is a secret token: stored ONLY in `remote.local.json`, redacted as `ibssh_***` in output/logs/errors, and blocked by `verify_constraints.py` + `push_review.py`.
- **Remote renders are NEVER used to approve goldens or compare against goldens** (Liberation Sans vs `arial.ttf`; metrics match).
- `pull` verifies SHA-256, rejects `..`/absolute paths, handles missing job dirs gracefully, and never overwrites `goldens/` or git-tracked files without `--force`.
