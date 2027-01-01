#!/usr/bin/env python3
"""Safe Manim CE CLI wrapper for OrthoFlow Studio with pre-render gates and telemetry."""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orthoflow_engine.tokens import load_profiles, problem_tag, validate_route  # noqa: E402
from tools.doctor import get_free_ram_gb  # noqa: E402

RES_RE = re.compile(r"^(\d+)p(\d+)(?:fps)?$")
ASPECT_16_9 = {240: (426, 240), 360: (640, 360), 480: (854, 480), 720: (1280, 720), 1080: (1920, 1080)}


def get_peak_ram_mb(proc_handle: int | None = None) -> float:
    """Return process peak working set in MB (child handle if provided, else current process)."""
    if os.name == "nt":
        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        pmc = PROCESS_MEMORY_COUNTERS()
        pmc.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        h = proc_handle or ctypes.windll.kernel32.GetCurrentProcess()  # type: ignore[attr-defined]
        if ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb):  # type: ignore[attr-defined]
            return pmc.PeakWorkingSetSize / (1024 ** 2)
    else:
        try:
            import resource
            return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
        except Exception:
            pass
    return 0.0


def resolve_pack(pack_arg: str) -> Path:
    """Resolve `--pack` from problem id (q06 / ex4_q06 / ex5_q01), folder, or verified.json path."""
    p = Path(pack_arg)
    if p.is_file():
        return p.resolve()
    if p.is_dir() and (p / "verified.json").exists():
        return (p / "verified.json").resolve()
    m_ex = re.match(r"^(ex\d+)_((?:q\d+[ab]?)|(?:e\d+))$", pack_arg.strip().lower())
    if m_ex:
        candidate_ex = REPO_ROOT / "problems" / m_ex.group(1) / m_ex.group(2) / "verified.json"
        if candidate_ex.exists():
            return candidate_ex.resolve()
    norm = pack_arg.lower().replace("ex4_", "")
    candidate = REPO_ROOT / "problems" / "ex4" / norm / "verified.json"
    if candidate.exists():
        return candidate.resolve()
    candidate2 = REPO_ROOT / pack_arg / "verified.json"
    if candidate2.exists():
        return candidate2.resolve()
    raise FileNotFoundError(f"Could not locate verified.json for --pack {pack_arg!r}")


def parse_resolution(spec: str, allow_60fps: bool) -> tuple[int, int, int, str]:
    """Parse `^(\\d+)p(\\d+)(?:fps)?$` into `(width, height, fps, tag)`."""
    m = RES_RE.match(spec.strip())
    if not m:
        raise ValueError(f"Invalid -resolution {spec!r}; expected e.g. 360p15 or 1080p30")
    h, fps = int(m.group(1)), int(m.group(2))
    if fps == 60 and not allow_60fps:
        raise ValueError("60 fps is disabled by default; pass --allow-60fps explicitly to use 60 fps")
    w, h = ASPECT_16_9.get(h, (int(round(h * 16 / 9 / 2) * 2), h))
    return w, h, fps, f"{h}p{fps}"


def build_contact_sheet(images: list[tuple[str, Path]], out_path: Path) -> Path:
    """Create a labeled grid contact sheet PNG from rendered keyframe PNGs."""
    if not images:
        raise ValueError("No images available for contact sheet")
    cols = min(3, len(images))
    rows = (len(images) + cols - 1) // cols
    thumb_w, thumb_h, pad, hdr_h = 426, 240, 14, 24
    sheet = Image.new("RGB", (cols * (thumb_w + pad) + pad, rows * (thumb_h + hdr_h + pad) + pad), "#FFFFFF")
    draw = ImageDraw.Draw(sheet)
    for idx, (label, img_path) in enumerate(images):
        r, c = divmod(idx, cols)
        x0 = pad + c * (thumb_w + pad)
        y0 = pad + r * (thumb_h + hdr_h + pad)
        draw.text((x0, y0 + 4), label, fill="#0F172A")
        with Image.open(img_path) as im:
            resized = im.convert("RGB").resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            sheet.paste(resized, (x0, y0 + hdr_h))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return out_path


def run_pre_gates(pack_path: Path) -> None:
    """Run doctor.py and verify_constraints.py; abort on failure."""
    for script, extra in ((REPO_ROOT / "tools" / "doctor.py", []), (REPO_ROOT / "tools" / "verify_constraints.py", ["--pack", str(pack_path)])):
        proc = subprocess.run([sys.executable, str(script), *extra], capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"Pre-render gate failed ({script.name}):\n{proc.stdout}\n{proc.stderr}")


def run_proc_with_peak_ram(cmd: list[str], env: dict[str, str], check: bool = True) -> tuple[int, float, bool]:
    """Run subprocess and return `(returncode, peak_ram_mb, includes_children)` via Windows JobObject when available."""
    job_handle = None
    includes_children = False
    if os.name == "nt":
        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [(n, ctypes.c_ulonglong) for n in ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount", "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

        class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
            _fields_ = [
                ("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                ("LimitFlags", ctypes.c_ulong), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", ctypes.c_ulong),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", ctypes.c_ulong), ("SchedulingClass", ctypes.c_ulong),
            ]

        class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
            _fields_ = [
                ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
                ("IoInfo", IO_COUNTERS),
                ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t),
            ]

        job_handle = ctypes.windll.kernel32.CreateJobObjectW(None, None)  # type: ignore[attr-defined]
    proc = subprocess.Popen(cmd, env=env, cwd=str(REPO_ROOT))
    if job_handle and getattr(proc, "_handle", None):
        if ctypes.windll.kernel32.AssignProcessToJobObject(job_handle, int(proc._handle)):  # type: ignore[attr-defined]
            includes_children = True
    ret = proc.wait()
    peak_mb = get_peak_ram_mb(int(proc._handle)) if os.name == "nt" and getattr(proc, "_handle", None) else 0.0
    if job_handle:
        if includes_children:
            info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
            out_len = ctypes.c_ulong()
            if ctypes.windll.kernel32.QueryInformationJobObject(job_handle, 9, ctypes.byref(info), ctypes.sizeof(info), ctypes.byref(out_len)):  # type: ignore[attr-defined]
                peak_mb = max(peak_mb, info.PeakJobMemoryUsed / (1024 ** 2))
        ctypes.windll.kernel32.CloseHandle(job_handle)  # type: ignore[attr-defined]
    elif os.name != "nt":
        try:
            import resource
            child_kb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
            if child_kb > 0:
                peak_mb = max(peak_mb, child_kb / 1024.0)
                includes_children = True
        except Exception:
            pass
    if check and ret != 0:
        raise RuntimeError(f"Command failed (exit {ret}): {' '.join(cmd)}")
    return ret, peak_mb, includes_children


def build_pacing_contact_sheet(mp4_path: Path, beats_path: Path, out_path: Path) -> Path:
    """Extract real video frames (intro, per-step mid-trans & mid-draw, end slides) into a contact sheet."""
    import tempfile

    payload = json.loads(beats_path.read_text(encoding="utf-8"))
    beats = payload.get("beats", [])
    dur = probe_duration(mp4_path) or float(payload.get("total_duration_s", 0.0))
    samples: list[tuple[str, float]] = []
    for b in beats:
        bid = str(b["id"])
        st = float(b["start"])
        en = float(b["end"])
        ho = float(b["hold"])
        if bid in ("INTRO_QUESTION", "INTRO_GIVEN", "SLIDE_B", "SLIDE_C") or bid.startswith("SLIDE_A"):
            samples.append((f"{bid} (h={ho:.1f}s)", min(max(0.0, dur - 0.1), max(st, en - 0.5 * ho))))
        else:
            if "mid_transition_t" in b:
                samples.append((f"{bid} mid-trans", min(max(0.0, dur - 0.1), float(b["mid_transition_t"]))))
            if "mid_draw_t" in b:
                samples.append((f"{bid} mid-draw", min(max(0.0, dur - 0.1), float(b["mid_draw_t"]))))
            samples.append((f"{bid} hold (h={ho:.1f}s)", min(max(0.0, dur - 0.1), max(st, en - 0.5 * ho))))

    extracted: list[tuple[str, Path]] = []
    with tempfile.TemporaryDirectory() as td:
        for i, (lbl, t_s) in enumerate(samples):
            frame_p = Path(td) / f"f_{i:03d}.png"
            cmd = ["ffmpeg", "-y", "-ss", f"{t_s:.3f}", "-i", str(mp4_path), "-frames:v", "1", "-q:v", "2", str(frame_p)]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and frame_p.exists():
                extracted.append((f"{lbl} @{t_s:.1f}s", frame_p))
        return build_contact_sheet(extracted, out_path)


def probe_duration(media_path: Path) -> float | None:
    """Return stream/format duration in seconds via ffprobe, or None on error."""
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(media_path)],
        capture_output=True, text=True,
    )
    if res.returncode == 0 and res.stdout.strip():
        try:
            return float(res.stdout.strip())
        except ValueError:
            return None
    return None


def run_manim(cmd: list[str], env: dict[str, str], dry_run: bool) -> tuple[float, bool]:
    """Run one Manim command and return `(peak_ram_mb, includes_children)`."""
    if dry_run:
        print("DRY-RUN:", " ".join(cmd), f"[PROBLEM_PATH={env.get('PROBLEM_PATH')} STOP_AT={env.get('STOP_AT','')}]")
        return 0.0, False
    _, pk, inc = run_proc_with_peak_ram(cmd, env, check=True)
    return pk, inc


def main() -> int:
    parser = argparse.ArgumentParser(description="OrthoFlow safe Manim CE renderer")
    parser.add_argument("--pack", required=True, help="Problem id (q06/ex4_q06), folder, or verified.json path")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--draft", action="store_true", help="Draft 360p15 profile (default)")
    mode.add_argument("--final", action="store_true", help="Final 1080p30 profile")
    parser.add_argument("--resolution", "-resolution", default="", help="Custom W/H/FPS matching ^(\\d+)p(\\d+)(?:fps)?$")
    parser.add_argument("--allow-60fps", action="store_true", help="Explicitly allow 60 fps in -resolution")
    parser.add_argument("--keyframes", action="store_true", help="Render static PNG keyframes instead of video")
    parser.add_argument("--stop-at", nargs="+", default=["B5", "B7"], help="STOP_AT frame list for --keyframes")
    parser.add_argument("--parallel", "--workers", dest="workers", type=int, default=2, help="Keyframe workers (videos always 1)")
    parser.add_argument("--min-free-ram-gb", type=float, default=2.0, help="Fallback to 1 worker when free RAM is below this GiB threshold")
    parser.add_argument("--contact-sheet", action="store_true", help="Generate labeled keyframe grid PNG")
    parser.add_argument("--dry-run", action="store_true", help="Print commands without executing")
    parser.add_argument(
        "--out",
        default="",
        help="Output directory (stores keyframe PNGs/contact sheet when --keyframes is set, or video MP4 when rendering video)",
    )
    parser.add_argument("--audio", default="", help="Optional audio file for plain ffmpeg mux (-map 0:v:0 -map 1:a:0, no sync)")
    args = parser.parse_args()

    t0 = time.perf_counter()
    pack_path = resolve_pack(args.pack)
    verified = json.loads(pack_path.read_text(encoding="utf-8"))
    validate_route(verified["route"])
    run_pre_gates(pack_path)

    profiles = load_profiles()
    if args.resolution:
        w, h, fps, prof_tag = parse_resolution(args.resolution, args.allow_60fps)
    elif args.final:
        w, h = map(int, profiles["final"]["resolution"].split("x"))
        fps, prof_tag = int(profiles["final"]["fps"]), "1080p30"
    else:
        w, h = map(int, profiles["draft"]["resolution"].split("x"))
        fps, prof_tag = int(profiles["draft"]["fps"]), "360p15"

    free_gb = get_free_ram_gb()
    max_kf_workers = 4 if sys.platform.startswith("linux") else 2
    workers = 1 if (not args.keyframes or free_gb < args.min_free_ram_gb) else max(1, min(args.workers, max_kf_workers))
    kind = verified.get("kind")
    if kind == "planes":
        phase_dir = REPO_ROOT / "scenes" / "phase_3_planes"
        scene_py = phase_dir / "ex5_plane_scene.py"
        scene_cls = "Ex5PlaneScene"
    elif kind == "points":
        phase_dir = REPO_ROOT / "scenes" / "phase_1_lines_and_points"
        scene_py = phase_dir / "ex4_point_scene.py"
        scene_cls = "Ex4PointScene"
    else:
        phase_dir = REPO_ROOT / "scenes" / "phase_1_lines_and_points"
        scene_py = phase_dir / "ex4_line_scene.py"
        scene_cls = "Ex4LineScene"
    out_dir = Path(args.out).resolve() if args.out else (phase_dir / verified["id"])
    out_dir.mkdir(parents=True, exist_ok=True)
    q_tag = problem_tag(verified)

    peak_mb = 0.0
    ram_includes_children = False
    rendered_pngs: list[tuple[str, Path]] = []

    if args.keyframes:
        def render_one_kf(stop_id: str) -> tuple[str, Path, float, bool]:
            m_dir = REPO_ROOT / "media" / f"_kf_{verified['id']}_{prof_tag}_{stop_id}"
            env = {**os.environ, "PROBLEM_PATH": str(pack_path), "STOP_AT": stop_id, "OUT_DIR": str(out_dir)}
            cmd = [sys.executable, "-m", "manim", "-r", f"{w},{h}", "--fps", str(fps), "-s", "--media_dir", str(m_dir), str(scene_py), scene_cls]
            pk, inc = run_manim(cmd, env, args.dry_run)
            dest = out_dir / f"{q_tag}_{stop_id}.png"
            if not args.dry_run:
                pngs = sorted(m_dir.rglob("*.png"))
                if not pngs:
                    raise FileNotFoundError(f"No PNG generated in {m_dir}")
                shutil.copy2(pngs[-1], dest)
                shutil.rmtree(m_dir, ignore_errors=True)
            return stop_id, dest, pk, inc

        if workers == 1:
            for s in args.stop_at:
                sid, dst, pk, inc = render_one_kf(s)
                rendered_pngs.append((sid, dst))
                peak_mb = max(peak_mb, pk)
                ram_includes_children = ram_includes_children or inc
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for sid, dst, pk, inc in pool.map(render_one_kf, args.stop_at):
                    rendered_pngs.append((sid, dst))
                    peak_mb = max(peak_mb, pk)
                    ram_includes_children = ram_includes_children or inc

        if args.contact_sheet and not args.dry_run:
            cs_path = build_contact_sheet(rendered_pngs, out_dir / f"{q_tag}_contact_sheet.png")
            print(f"Contact sheet: {cs_path}")
    else:
        renders_dir = Path(args.out).resolve() if args.out else (REPO_ROOT / "renders" / prof_tag)
        renders_dir.mkdir(parents=True, exist_ok=True)
        media_dir = REPO_ROOT / "media" / "_video" / f"{verified['id']}_{prof_tag}"
        media_dir.mkdir(parents=True, exist_ok=True)
        env = {**os.environ, "PROBLEM_PATH": str(pack_path), "OUT_DIR": str(out_dir)}
        env.pop("STOP_AT", None)
        cmd = [sys.executable, "-m", "manim", "-r", f"{w},{h}", "--fps", str(fps), "--media_dir", str(media_dir), str(scene_py), scene_cls]
        pk, inc = run_manim(cmd, env, args.dry_run)
        peak_mb = max(peak_mb, pk)
        ram_includes_children = ram_includes_children or inc
        if not args.dry_run:
            mp4s = sorted((media_dir / "videos").rglob(f"{scene_cls}.mp4"), key=lambda p: p.stat().st_mtime)
            if not mp4s:
                raise FileNotFoundError("Rendered MP4 not found under media/videos")
            target_mp4 = renders_dir / f"{verified['id']}_{prof_tag}.mp4"
            shutil.copy2(mp4s[-1], target_mp4)
            if args.audio:
                audio_path = Path(args.audio).resolve()
                v_dur = probe_duration(target_mp4)
                a_dur = probe_duration(audio_path)
                print(f"Durations: video={v_dur:.3f}s audio={a_dur:.3f}s" if (v_dur is not None and a_dur is not None) else f"Durations: video={v_dur} audio={a_dur}")
                if v_dur is not None and a_dur is not None and abs(v_dur - a_dur) > 0.1:
                    print(f"WARNING: video ({v_dur:.3f}s) and audio ({a_dur:.3f}s) durations differ by {abs(v_dur - a_dur):.3f}s (> 0.1s)")
                muxed = renders_dir / f"{verified['id']}_{prof_tag}_muxed.mp4"
                mux_cmd = ["ffmpeg", "-y", "-i", str(target_mp4), "-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", str(muxed)]
                _, ff_pk, ff_inc = run_proc_with_peak_ram(mux_cmd, dict(os.environ), check=True)
                peak_mb = max(peak_mb, ff_pk)
                ram_includes_children = ram_includes_children or ff_inc
                target_mp4 = muxed
            for pmf in media_dir.rglob("partial_movie_files"):
                shutil.rmtree(pmf, ignore_errors=True)
            probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size:stream=width,height,r_frame_rate,codec_name", "-of", "json", str(target_mp4)], capture_output=True, text=True)
            print(f"Video: {target_mp4}")
            if probe.returncode == 0:
                print(probe.stdout.strip())
            beats_path = out_dir / "beat_timestamps.json"
            if beats_path.exists():
                bdata = json.loads(beats_path.read_text(encoding="utf-8"))
                holds_str = ", ".join(f"{b['id']}={b['hold']}s" for b in bdata.get("beats", []))
                vd = probe_duration(target_mp4)
                print(f"Pacing {verified['id']}: duration={vd:.2f}s | holds: {holds_str}" if vd is not None else f"Pacing {verified['id']}: holds: {holds_str}")
                if args.contact_sheet:
                    pcs_path = out_dir / f"{q_tag}_pacing_contact_sheet.png"
                    build_pacing_contact_sheet(target_mp4, beats_path, pcs_path)
                    print(f"Pacing contact sheet: {pcs_path}")

    elapsed = time.perf_counter() - t0
    ram_scope = "incl_children(ffmpeg)" if ram_includes_children else "manim_proc_only(child_ffmpeg_excluded)"
    print(f"DONE in {elapsed:.2f}s | peak_ram_mb={max(peak_mb, get_peak_ram_mb()):.1f} ({ram_scope}) | workers={workers}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
