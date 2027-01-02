#!/usr/bin/env python3
"""Collect review artifacts and publish them to an orphan `review` branch via a git worktree."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BRANCH = "review"
FORBIDDEN_BRANCHES = {"main", "master"}
MAX_TOTAL_BYTES = 25 * 1024 * 1024
MAX_PATCH_BYTES = 500 * 1024
MAX_VIDEO_BYTES = 20 * 1024 * 1024
MAX_KEPT_REVIEWS = 5

PROFILE_SPECS = {
    "draft": ("360p15", (640, 360), "--draft"),
    "final": ("1080p30", (1920, 1080), "--final"),
}
AUDIO_EXTS = {".wav", ".mp3", ".aac", ".ogg", ".flac", ".m4a"}
VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
BINARY_EXCLUDES = ("*.png", "*.jpg", "*.jpeg", "*.gif", "*.mp4", "*.mov", "*.wav", "*.mp3", "*.pyc")


def run_git(args: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
    res = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)
    if check and res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed (exit {res.returncode}):\n{res.stderr or res.stdout}")
    return res


def resolve_pack_id(repo_root: Path, pack_arg: str) -> tuple[str, str, Path]:
    """Return `(prob_id, q_tag, verified_path)` for e.g. `q06`, `ex4_q06`, `ex5_q03a`, or `ex5_e01`."""
    import re as _re
    script_repo = Path(__file__).resolve().parents[1]
    if str(script_repo) not in sys.path:
        sys.path.insert(0, str(script_repo))
    from orthoflow_engine.tokens import problem_tag

    if Path(pack_arg).is_file():
        vp = Path(pack_arg).resolve()
        data = json.loads(vp.read_text(encoding="utf-8"))
        return data["id"], problem_tag(data), vp
    m_ex = _re.match(r"^(ex\d+)_((?:q\d+[ab]?)|(?:e\d+))$", pack_arg.strip().lower())
    if m_ex:
        vp = repo_root / "problems" / m_ex.group(1) / m_ex.group(2) / "verified.json"
    else:
        norm = pack_arg.lower().replace("ex4_", "")
        vp = repo_root / "problems" / "ex4" / norm / "verified.json"
    if not vp.exists():
        raise FileNotFoundError(f"Pack not found for {pack_arg!r}: {vp}")
    data = json.loads(vp.read_text(encoding="utf-8"))
    return data["id"], problem_tag(data), vp


def newest_source_mtime(repo_root: Path, verified_path: Path) -> float:
    """Return latest mtime among verified.json, scene code, engine, tokens, and SVG assets."""
    candidates = [
        verified_path,
        repo_root / "scenes" / "phase_1_lines_and_points" / "ex4_line_scene.py",
        repo_root / "scenes" / "phase_1_lines_and_points" / "ex4_point_scene.py",
        repo_root / "scenes" / "phase_3_planes" / "ex5_plane_scene.py",
        repo_root / ".agent" / "skills" / "orthoflow" / "core" / "style_tokens.json",
    ]
    for folder in (repo_root / "orthoflow_engine", repo_root / "scenes" / "assets"):
        if folder.exists():
            candidates.extend(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    return max((p.stat().st_mtime for p in candidates if p.exists()), default=0.0)


def keyframe_needs_render(png_path: Path, expected_size: tuple[int, int], src_mtime: float) -> bool:
    if not png_path.exists():
        return True
    if png_path.stat().st_mtime < src_mtime:
        return True
    try:
        with Image.open(png_path) as im:
            return im.size != expected_size
    except Exception:
        return True


def is_forbidden_include(rel_path: Path, include_video: bool) -> str | None:
    """Return reason string if path is disallowed, else None."""
    parts = [p.lower() for p in rel_path.parts]
    if "partial_movie_files" in parts or "renders" in parts or "review_worktree" in parts:
        return f"forbidden path component in {rel_path}"
    if len(parts) >= 2 and parts[0] == "media" and parts[1] != "diff_masks":
        return f"media cache excluded: {rel_path}"
    ext = rel_path.suffix.lower()
    if ext in AUDIO_EXTS:
        return f"audio excluded: {rel_path}"
    if ext in VIDEO_EXTS and not include_video:
        return f"video excluded without --include-video: {rel_path}"
    return None


def copy_include_path(repo_root: Path, raw_path: str, stage_root: Path, include_video: bool) -> list[Path]:
    src = Path(raw_path)
    if not src.is_absolute():
        src = (repo_root / src).resolve()
    else:
        src = src.resolve()
    if not src.exists():
        raise FileNotFoundError(f"--include path not found: {raw_path}")

    files = [src] if src.is_file() else sorted(p for p in src.rglob("*") if p.is_file())
    copied: list[Path] = []
    for f in files:
        try:
            rel = f.relative_to(repo_root.resolve())
        except ValueError:
            rel = Path("external") / f.name
        reason = is_forbidden_include(rel, include_video)
        if reason:
            print(f"WARNING: --include skipped {rel}: {reason}", file=sys.stderr)
            continue
        if f.suffix.lower() in VIDEO_EXTS and f.stat().st_size > MAX_VIDEO_BYTES:
            raise RuntimeError(f"Included video exceeds 20 MB limit ({f.stat().st_size} bytes): {rel}")
        dst = stage_root / "included" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
        copied.append(dst)
    return copied


def build_branch_url(remote_url: str, branch: str) -> str:
    url = remote_url.strip()
    if url.endswith(".git"):
        url = url[:-4]
    if url.startswith("https://") or url.startswith("http://"):
        return f"{url}/tree/{branch}"
    return f"{remote_url} (branch {branch})"


def parse_qc_summary(qc_targets: list[tuple[str, str, Path]]) -> tuple[list[str], list[dict[str, str]]]:
    by_pack: dict[str, list[tuple[str, Path]]] = {}
    for prob_id, prof_tag, s_dir in qc_targets:
        by_pack.setdefault(prob_id, []).append((prof_tag, s_dir))
    summary_lines: list[str] = []
    fallbacks: list[dict[str, str]] = []
    seen_fb: set[tuple[str, str, str, str]] = set()
    for prob_id, prof_entries in by_pack.items():
        summary_lines.append(f"- `{prob_id}`:")
        for prof_tag, s_dir in prof_entries:
            reports = sorted(s_dir.glob("qc_report_*.json")) if s_dir.exists() else []
            if not reports:
                summary_lines.append(f"  - `{prof_tag}`: no QC reports found")
                continue
            viol_total = 0
            min_clr = float("inf")
            for rp in reports:
                rep = json.loads(rp.read_text(encoding="utf-8"))
                viol_total += len(rep.get("violations") or [])
                mc = rep.get("min_clearance_mm")
                if isinstance(mc, (int, float)) and mc > 0:
                    min_clr = min(min_clr, float(mc))
                for fb in rep.get("angle_label_fallbacks") or []:
                    key = (str(fb.get("problem_id", rep.get("problem_id"))), str(fb.get("label")), str(rep.get("stop_at")), prof_tag)
                    if key not in seen_fb:
                        seen_fb.add(key)
                        fallbacks.append({"problem_id": key[0], "label": key[1], "stop_at": key[2], "profile": key[3]})
            status = "PASS" if viol_total == 0 else f"FAIL ({viol_total} violations)"
            clr_str = f"{min_clr:.3f} mm" if min_clr != float("inf") else "n/a"
            summary_lines.append(f"  - `{prof_tag}`: {status} ({len(reports)} reports, min clearance {clr_str})")
    return summary_lines, fallbacks


def collect_review_bundle(
    repo_root: Path,
    stage_dir: Path,
    packs: list[str],
    stops: list[str],
    profile: str,
    no_render: bool,
    includes: list[str],
    with_diff: bool,
    notes: str,
    include_video: bool,
    invoked_cmd: str,
) -> tuple[list[Path], list[str], int]:
    """Collect artifacts into `stage_dir`; return `(files, commands_run, total_bytes)`."""
    commands_run: list[str] = [invoked_cmd]
    profiles = ["draft", "final"] if profile == "both" else [profile]
    qc_targets: list[tuple[str, str, Path]] = []

    for pack_arg in packs:
        prob_id, q_tag, verified_path = resolve_pack_id(repo_root, pack_arg)
        src_mtime = newest_source_mtime(repo_root, verified_path)
        v_data = json.loads(verified_path.read_text(encoding="utf-8"))
        phase_folder = "phase_3_planes" if v_data.get("kind") == "planes" else "phase_1_lines_and_points"
        scene_out_dir = repo_root / "scenes" / phase_folder / prob_id
        pack_stage = stage_dir / prob_id
        pack_stage.mkdir(parents=True, exist_ok=True)

        for prof_name in profiles:
            prof_tag, exp_size, prof_flag = PROFILE_SPECS[prof_name]
            if prof_name == "draft":
                prof_src_dir = scene_out_dir
                out_flag_args: list[str] = []
            else:
                prof_src_dir = repo_root / "media" / "_review_cache" / prob_id / prof_tag
                out_flag_args = ["--out", str(prof_src_dir)]

            missing_or_stale = any(
                keyframe_needs_render(prof_src_dir / f"{q_tag}_{s}.png", exp_size, src_mtime)
                for s in stops
            ) or not (prof_src_dir / f"{q_tag}_contact_sheet.png").exists()

            if missing_or_stale and not no_render:
                cmd = [
                    sys.executable,
                    str(repo_root / "tools" / "render.py"),
                    "--pack", q_tag,
                    prof_flag,
                    "--keyframes",
                    "--stop-at", *stops,
                    "--contact-sheet",
                    "--parallel", "1",
                    *out_flag_args,
                ]
                commands_run.append(" ".join(cmd))
                proc = subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=True)
                if proc.returncode != 0:
                    raise RuntimeError(f"render.py failed for {q_tag} ({prof_tag}):\n{proc.stdout}\n{proc.stderr}")

            prof_stage = pack_stage / prof_tag
            prof_stage.mkdir(parents=True, exist_ok=True)
            for s in stops:
                kf = prof_src_dir / f"{q_tag}_{s}.png"
                if kf.exists():
                    shutil.copy2(kf, prof_stage / kf.name)
            for cs_name in (f"{q_tag}_contact_sheet.png", f"{q_tag}_pacing_contact_sheet.png"):
                cs = prof_src_dir / cs_name
                if cs.exists():
                    shutil.copy2(cs, prof_stage / cs.name)
            for extra_pat in ("qc_report_*.json", "actual.json", "beat_timestamps.json"):
                for fp in sorted(prof_src_dir.glob(extra_pat)):
                    shutil.copy2(fp, prof_stage / fp.name)
            qc_targets.append((prob_id, prof_tag, prof_src_dir))

    for inc in includes:
        copy_include_path(repo_root, inc, stage_dir, include_video)

    vc_script = repo_root / "tools" / "verify_constraints.py"
    if vc_script.exists():
        vc_cmd = [sys.executable, str(vc_script)]
        commands_run.append(" ".join(vc_cmd))
        vc_res = subprocess.run(vc_cmd, cwd=str(repo_root), capture_output=True, text=True)
        (stage_dir / "verify_constraints.txt").write_text(
            f"exit_code={vc_res.returncode}\n{vc_res.stdout}\n{vc_res.stderr}".strip() + "\n",
            encoding="utf-8",
        )

    src_commit = run_git(["rev-parse", "--short", "HEAD"], cwd=repo_root).stdout.strip()
    src_branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo_root).stdout.strip()
    dirty = bool(run_git(["status", "--porcelain"], cwd=repo_root).stdout.strip())

    if with_diff:
        diff_base = "HEAD"
        if src_branch != "main":
            for main_ref in ("main", "origin/main"):
                mb = run_git(["merge-base", main_ref, "HEAD"], cwd=repo_root, check=False)
                if mb.returncode == 0 and mb.stdout.strip():
                    diff_base = mb.stdout.strip()
                    break
        diff_args = ["diff", diff_base, "--no-color", "--", "."] + [f":(exclude){pat}" for pat in BINARY_EXCLUDES]
        diff_res = run_git(diff_args, cwd=repo_root, check=True)
        patch_bytes = diff_res.stdout.encode("utf-8")
        if len(patch_bytes) > MAX_PATCH_BYTES:
            raise RuntimeError(f"working_tree.patch exceeds 500 KB ({len(patch_bytes)} bytes)")
        (stage_dir / "working_tree.patch").write_bytes(patch_bytes)
    qc_summary, fallbacks = parse_qc_summary(qc_targets)

    # Temporarily write REVIEW.md, then update with final file list & sizes
    prof_desc = ", ".join(f"{PROFILE_SPECS[p][0]} ({PROFILE_SPECS[p][1][0]}x{PROFILE_SPECS[p][1][1]})" for p in profiles)
    staged_files = sorted(p for p in stage_dir.rglob("*") if p.is_file())
    file_list_lines = [f"- `{p.relative_to(stage_dir).as_posix()}` ({p.stat().st_size} bytes)" for p in staged_files]
    fb_lines = [f"- `{f['problem_id']}` `{f['label']}` (`{f['stop_at']}`)" for f in fallbacks] or ["- None"]

    review_md = "\n".join([
        f"# Review Bundle: `{stage_dir.name}`",
        "",
        f"- **Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Source commit:** `{src_commit}` ({'dirty' if dirty else 'clean'})",
        f"- **Source branch:** `{src_branch}`",
        f"- **Profiles & resolutions:** {prof_desc}",
        "",
        "## Notes",
        notes or "(none)",
        "",
        "## QC Summary",
        *(qc_summary or ["- (no packs scanned)"]),
        "",
        "## Angle-Label Fallbacks",
        *fb_lines,
        "",
        "## Commands Run",
        *[f"- `{c}`" for c in commands_run],
        "",
        "## Files",
        *file_list_lines,
        "",
    ])
    (stage_dir / "REVIEW.md").write_text(review_md, encoding="utf-8")

    all_files = sorted(p for p in stage_dir.rglob("*") if p.is_file())
    # Refuse to publish secrets (private keys or InstaBox ibssh_ tokens) inside review bundles
    import re as _re
    _key_re = _re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
    _ib_re = _re.compile(r"ibssh_(?!REPLACE|YOUR|\*)[a-z0-9]+")
    for fp in all_files:
        if fp.suffix.lower() in {".md", ".json", ".txt", ".patch", ".py", ".sh"}:
            body = fp.read_text(encoding="utf-8", errors="ignore")
            if _key_re.search(body) or _ib_re.search(body):
                raise RuntimeError(f"Refusing to publish review bundle: secret detected in {fp.relative_to(stage_dir)}")
    total_bytes = sum(p.stat().st_size for p in all_files)
    if total_bytes > MAX_TOTAL_BYTES:
        raise RuntimeError(f"Review bundle exceeds 25 MB limit ({total_bytes / (1024 ** 2):.2f} MB)")
    return all_files, commands_run, total_bytes


def publish_to_review_branch(
    repo_root: Path,
    stage_dir: Path,
    folder_name: str,
    branch: str,
    remote: str,
) -> str:
    """Publish `stage_dir` to orphan `branch` via `media/review_worktree/`, prune >5, push."""
    if branch in FORBIDDEN_BRANCHES:
        raise RuntimeError(f"Refusing to publish to protected branch {branch!r}")
    wt = repo_root / "media" / "review_worktree"
    if wt.exists():
        run_git(["worktree", "remove", "--force", str(wt)], cwd=repo_root, check=False)
        shutil.rmtree(wt, ignore_errors=True)
    run_git(["worktree", "prune"], cwd=repo_root, check=False)
    wt.parent.mkdir(parents=True, exist_ok=True)

    remote_has = bool(run_git(["ls-remote", "--heads", remote, branch], cwd=repo_root, check=False).stdout.strip())
    if remote_has:
        run_git(["fetch", remote, branch], cwd=repo_root, check=True)
        run_git(["worktree", "add", "-B", branch, str(wt), "FETCH_HEAD"], cwd=repo_root, check=True)
    elif run_git(["show-ref", "--verify", f"refs/heads/{branch}"], cwd=repo_root, check=False).returncode == 0:
        run_git(["worktree", "add", str(wt), branch], cwd=repo_root, check=True)
    else:
        res_orphan = run_git(["worktree", "add", "--orphan", "-b", branch, str(wt)], cwd=repo_root, check=False)
        if res_orphan.returncode != 0:
            run_git(["worktree", "add", "--detach", str(wt)], cwd=repo_root, check=True)
            run_git(["checkout", "--orphan", branch], cwd=wt, check=True)
            run_git(["rm", "-rf", "--ignore-unmatch", "."], cwd=wt, check=False)
            for item in list(wt.iterdir()):
                if item.name != ".git":
                    if item.is_dir():
                        shutil.rmtree(item, ignore_errors=True)
                    else:
                        item.unlink()

    try:
        review_root = wt / "review"
        review_root.mkdir(parents=True, exist_ok=True)
        # Ensure unique folder name if multiple runs happen in the same minute
        final_name = folder_name
        suffix = 2
        while (review_root / final_name).exists():
            final_name = f"{folder_name}-{suffix}"
            suffix += 1
        dst_folder = review_root / final_name
        shutil.copytree(stage_dir, dst_folder)

        # Prune beyond newest MAX_KEPT_REVIEWS folders using previous LATEST.md order + mtime
        latest_md = review_root / "LATEST.md"
        prev_order: list[str] = []
        if latest_md.exists():
            for line in latest_md.read_text(encoding="utf-8").splitlines():
                if line.startswith("- `"):
                    prev_order.append(line.split("`")[1])
        existing_dirs = [d for d in review_root.iterdir() if d.is_dir()]
        rank = {name: idx for idx, name in enumerate(prev_order)}
        ordered = sorted(
            existing_dirs,
            key=lambda d: (0 if d.name == final_name else 1, rank.get(d.name, 9999), -d.stat().st_mtime, d.name),
        )
        for old_dir in ordered[MAX_KEPT_REVIEWS:]:
            shutil.rmtree(old_dir, ignore_errors=True)
        kept = ordered[:MAX_KEPT_REVIEWS]

        latest_lines = [
            "# Latest Review Bundles",
            "",
            f"Latest: `{final_name}`",
            "",
            "## Active Bundles (max 5)",
            *[f"- `{d.name}`" for d in kept],
            "",
        ]
        latest_md.write_text("\n".join(latest_lines), encoding="utf-8")

        run_git(["add", "-A"], cwd=wt, check=True)
        run_git(["commit", "-m", f"review: {final_name}"], cwd=wt, check=True)
        run_git(["-c", "http.sslBackend=openssl", "push", remote, branch], cwd=wt, check=True)
        return final_name
    finally:
        run_git(["worktree", "remove", "--force", str(wt)], cwd=repo_root, check=False)
        shutil.rmtree(wt, ignore_errors=True)
        run_git(["worktree", "prune"], cwd=repo_root, check=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish OrthoFlow review artifacts to orphan `review` branch")
    parser.add_argument("--name", required=True, help="Review slug")
    parser.add_argument("--pack", nargs="+", default=["q06", "q12", "q14"], help="Pack ids (e.g. q06 q12 q14)")
    parser.add_argument("--stops", nargs="+", default=["B7"], help="STOP_AT frames to collect/render")
    parser.add_argument("--profile", choices=("draft", "final", "both"), default="draft", help="Keyframe profile(s)")
    parser.add_argument("--no-render", action="store_true", help="Do not invoke render.py for missing/stale PNGs")
    parser.add_argument("--remote-results", action="store_true", help="Use already pulled VPS results (implies --no-render)")
    parser.add_argument("--include", nargs="+", default=[], help="Extra files/folders to include (e.g. media/diff_masks)")
    parser.add_argument("--with-diff", action="store_true", help="Include text-only working_tree.patch (<= 500 KB)")
    parser.add_argument("--notes", default="", help="Review notes placed in REVIEW.md")
    parser.add_argument("--include-video", action="store_true", help="Allow video files <= 20 MB in --include")
    parser.add_argument("--dry-run", action="store_true", help="List bundle contents without committing or pushing")
    parser.add_argument("--branch", default=DEFAULT_BRANCH, help="Target review branch (never main/master)")
    parser.add_argument("--remote", default="origin", help="Target git remote")
    parser.add_argument("--repo", default=str(REPO_ROOT), help="Repo root path (for testing)")
    args = parser.parse_args()

    repo_root = Path(args.repo).resolve()
    if getattr(args, "remote_results", False):
        args.no_render = True
    if args.branch in FORBIDDEN_BRANCHES or args.branch == run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=repo_root, check=False).stdout.strip() and args.branch in FORBIDDEN_BRANCHES:
        print(f"ERROR: refusing to target protected branch {args.branch!r}", file=sys.stderr)
        return 1
    main_sha = run_git(["rev-parse", "--verify", "refs/heads/main"], cwd=repo_root, check=False).stdout.strip()
    target_sha = run_git(["rev-parse", "--verify", f"refs/heads/{args.branch}"], cwd=repo_root, check=False).stdout.strip()
    if args.branch in FORBIDDEN_BRANCHES or (main_sha and target_sha and main_sha == target_sha):
        print(f"ERROR: target branch {args.branch!r} resolves to main", file=sys.stderr)
        return 1

    slug = "".join(ch if (ch.isalnum() or ch in "-_") else "-" for ch in args.name.strip()).strip("-") or "review"
    folder_name = f"{datetime.now().strftime('%Y%m%d-%H%M')}-{slug}"
    remote_url = run_git(["remote", "get-url", args.remote], cwd=repo_root, check=False).stdout.strip() or args.remote
    branch_url = build_branch_url(remote_url, args.branch)
    clone_cmd = f"git clone --branch {args.branch} --depth 1 {remote_url}"

    with tempfile.TemporaryDirectory() as tmp:
        stage_dir = Path(tmp) / folder_name
        stage_dir.mkdir(parents=True, exist_ok=True)
        files, _, total_bytes = collect_review_bundle(
            repo_root=repo_root,
            stage_dir=stage_dir,
            packs=args.pack,
            stops=args.stops,
            profile=args.profile,
            no_render=args.no_render,
            includes=args.include,
            with_diff=args.with_diff,
            notes=args.notes,
            include_video=args.include_video,
            invoked_cmd=" ".join(sys.argv),
        )

        if args.dry_run:
            print(f"DRY-RUN review/{folder_name} ({len(files)} files, {total_bytes} bytes)")
            for f in files:
                print(f"  {f.relative_to(stage_dir).as_posix()} ({f.stat().st_size} bytes)")
            print(f"Branch URL: {branch_url}")
            print(f"Clone: {clone_cmd}")
            return 0

        published_name = publish_to_review_branch(repo_root, stage_dir, folder_name, args.branch, args.remote)

    print(f"Review folder: review/{published_name}/")
    print(f"Files: {len(files)} | Total size: {total_bytes} bytes ({total_bytes / (1024 ** 2):.2f} MB)")
    print(f"Branch URL: {branch_url}")
    print(f"Clone: {clone_cmd}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
