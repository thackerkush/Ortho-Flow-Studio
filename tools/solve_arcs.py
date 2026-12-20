#!/usr/bin/env python3
"""Pure-NumPy precomputed arc-radii solver for OrthoFlow (no Manim, < 10 s/problem).

Writes `.agent/skills/orthoflow/core/arc_radii.json` keyed by `problem_id`.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orthoflow_engine.tokens import (  # noqa: E402
    ANGLE_KEY_TO_SYMBOL,
    IMPLEMENTED_ROUTES,
    angle_label_text,
    is_angle_given,
    load_tokens,
)

CORE_DIR = REPO_ROOT / ".agent" / "skills" / "orthoflow" / "core"
OUTPUT_PATH = CORE_DIR / "arc_radii.json"
PROBLEMS_DIR = REPO_ROOT / "problems" / "ex4"

R_MIN = 14
R_MAX = 50
ALPHA_MIN = 30
CONCENTRIC_MIN_DELTA = 8
MIN_ARC_GAP_MM = 4.0
DEFAULT_RADII = (20, 26, 36, 42)  # (theta, phi, alpha, beta)

# Empirical Manim Cairo DejaVu Sans font_size=14 dimensions in scene units (+0.008 units = +0.16 mm guard)
_TEXT_BOX_UNITS: dict[str, tuple[float, float]] = {
    "θ": (0.0908, 0.1439),
    "φ": (0.1125, 0.1418),
    "α": (0.0982, 0.1055),
    "β": (0.0896, 0.1803),
}


def compute_sheet_scale(verified: dict[str, Any]) -> float:
    """Pure-Python equivalent of geometry.compute_sheet_transform scale (incl. auto-fit)."""
    layout_tok = load_tokens()["layout"]
    scale = float(verified["layout"]["scale_units_per_mm_max"])
    extent = verified["layout"]["extent_mm"]
    thresh = float(layout_tok["xmax_wide_threshold_mm"])
    xmax = float(extent["xmax"])
    locus_right_est_mm = (
        max(float(layout_tok["ref_max_x_min_mm"]), xmax + float(layout_tok["ref_max_x_extra_mm"]))
        + float(layout_tok["locus_label_width_est_mm"])
    )
    if xmax <= thresh:
        x0 = float(layout_tok["x0_compact"])
    else:
        x0 = max(
            float(layout_tok["x0_wide_min"]),
            min(float(layout_tok["x0_wide"]), float(layout_tok["drawing_zone_right_safe"]) - locus_right_est_mm * scale),
        )
    step_left = float(layout_tok["canvas_x_max"]) - float(layout_tok["card_corner_buff"]) - float(layout_tok["step_box_width"])
    max_fit_scale = (step_left - x0) / locus_right_est_mm
    if scale > max_fit_scale:
        scale = round(max_fit_scale, 4)
    return scale


def estimate_label_size_mm(text: str, scale: float) -> tuple[float, float]:
    """Return conservative `(width_mm, height_mm)` for DejaVu Sans `font_size=14` without Manim."""
    guard_mm = 0.18
    if text in _TEXT_BOX_UNITS:
        wu, hu = _TEXT_BOX_UNITS[text]
        return wu / scale + guard_mm, hu / scale + guard_mm
    if text.startswith("θ="):
        return 0.4940 / scale + guard_mm, 0.1441 / scale + guard_mm
    if text.startswith("φ="):
        return 0.5139 / scale + guard_mm, 0.1803 / scale + guard_mm
    if text.startswith("α="):
        return 0.5020 / scale + guard_mm, 0.1450 / scale + guard_mm
    if text.startswith("β="):
        return 0.4980 / scale + guard_mm, 0.1803 / scale + guard_mm
    extra = max(0, len(text) - 1)
    return (0.105 + 0.096 * extra) / scale + guard_mm, 0.1803 / scale + guard_mm


def build_arc_points_np(cx: float, cy: float, r_mm: float, sweep_deg: float, n: int = 64) -> np.ndarray:
    """Return `(n+1, 2)` NumPy array of sampled points along an arc from 0 to `sweep_deg`."""
    angs = np.linspace(0.0, math.radians(sweep_deg), n + 1)
    pts = np.empty((n + 1, 2), dtype=np.float64)
    pts[:, 0] = cx + r_mm * np.cos(angs)
    pts[:, 1] = cy + r_mm * np.sin(angs)
    return pts


def segments_from_points_np(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return `(P0, P1)` segment endpoint arrays of shape `(N, 2)`."""
    return pts[:-1], pts[1:]


def segs_min_dist_np(p0: np.ndarray, p1: np.ndarray, q0: np.ndarray, q1: np.ndarray) -> float:
    """Exact minimum 2D distance between two segment sets `P` `(M,2)` and `Q` `(N,2)` in NumPy."""
    px_min = min(float(np.min(p0[:, 0])), float(np.min(p1[:, 0])))
    px_max = max(float(np.max(p0[:, 0])), float(np.max(p1[:, 0])))
    py_min = min(float(np.min(p0[:, 1])), float(np.min(p1[:, 1])))
    py_max = max(float(np.max(p0[:, 1])), float(np.max(p1[:, 1])))
    qx_min = min(float(np.min(q0[:, 0])), float(np.min(q1[:, 0])))
    qx_max = max(float(np.max(q0[:, 0])), float(np.max(q1[:, 0])))
    qy_min = min(float(np.min(q0[:, 1])), float(np.min(q1[:, 1])))
    qy_max = max(float(np.max(q0[:, 1])), float(np.max(q1[:, 1])))
    box_gap = math.hypot(max(0.0, px_min - qx_max, qx_min - px_max), max(0.0, py_min - qy_max, qy_min - py_max))
    if box_gap >= 6.0:
        return box_gap

    # Fast point-to-point lower bound before full segment-segment intersection
    d2_pts = np.sum((p0[:, None, :] - q0[None, :, :]) ** 2, axis=2)
    if float(np.sqrt(np.min(d2_pts))) >= 5.0:
        return float(np.sqrt(np.min(d2_pts))) - 0.5

    # Check segment-segment intersections vectorized
    u = p1 - p0  # (M, 2)
    v = q1 - q0  # (N, 2)
    # Cross products for orientation test
    # p0[:,None] - q0[None,:] -> (M, N, 2)
    w = p0[:, None, :] - q0[None, :, :]
    denom = u[:, None, 0] * v[None, :, 1] - u[:, None, 1] * v[None, :, 0]
    abs_den = np.abs(denom)
    non_par = abs_den > 1e-10
    t = np.zeros_like(denom)
    s = np.zeros_like(denom)
    num_t = v[None, :, 0] * w[:, :, 1] - v[None, :, 1] * w[:, :, 0]
    num_s = u[:, None, 0] * w[:, :, 1] - u[:, None, 1] * w[:, :, 0]
    t[non_par] = num_t[non_par] / denom[non_par]
    s[non_par] = num_s[non_par] / denom[non_par]
    if np.any(non_par & (t >= 0.0) & (t <= 1.0) & (s >= 0.0) & (s <= 1.0)):
        return 0.0

    # Point-to-segment distances: 4 families (p0->Q, p1->Q, q0->P, q1->P)
    def pts_to_segs(pts: np.ndarray, s0: np.ndarray, s1: np.ndarray) -> float:
        sv = s1 - s0  # (K, 2)
        slen2 = np.sum(sv * sv, axis=1)  # (K,)
        slen2_safe = np.where(slen2 > 1e-12, slen2, 1.0)
        diff = pts[:, None, :] - s0[None, :, :]  # (P, K, 2)
        proj = np.sum(diff * sv[None, :, :], axis=2) / slen2_safe[None, :]
        proj = np.clip(proj, 0.0, 1.0)
        closest = s0[None, :, :] + proj[:, :, None] * sv[None, :, :]
        d2 = np.sum((pts[:, None, :] - closest) ** 2, axis=2)
        return float(np.sqrt(np.min(d2)))

    return min(
        pts_to_segs(p0, q0, q1),
        pts_to_segs(p1, q0, q1),
        pts_to_segs(q0, p0, p1),
        pts_to_segs(q1, p0, p1),
    )


def point_to_segs_min_dist_np(px: float, py: float, s0: np.ndarray, s1: np.ndarray) -> float:
    """Minimum distance from a point `(px, py)` to segment arrays `(s0, s1)`."""
    sv = s1 - s0
    slen2 = np.sum(sv * sv, axis=1)
    slen2_safe = np.where(slen2 > 1e-12, slen2, 1.0)
    p = np.array([px, py], dtype=np.float64)
    proj = np.clip(np.sum((p[None, :] - s0) * sv, axis=1) / slen2_safe, 0.0, 1.0)
    closest = s0 + proj[:, None] * sv
    return float(np.sqrt(np.min(np.sum((p[None, :] - closest) ** 2, axis=1))))


def aabb_to_segs_min_dist_np(
    ax0: float, ay0: float, ax1: float, ay1: float, s0: np.ndarray, s1: np.ndarray
) -> float:
    """Exact minimum 2D distance from axis-aligned box `[ax0,ax1]x[ay0,ay1]` to segments `(s0, s1)`."""
    if len(s0) == 0:
        return float("inf")
    # Quick intersection with segment endpoints inside AABB
    in0 = (s0[:, 0] >= ax0) & (s0[:, 0] <= ax1) & (s0[:, 1] >= ay0) & (s0[:, 1] <= ay1)
    in1 = (s1[:, 0] >= ax0) & (s1[:, 0] <= ax1) & (s1[:, 1] >= ay0) & (s1[:, 1] <= ay1)
    if np.any(in0) or np.any(in1):
        return 0.0

    # Liang-Barsky / parametric slab intersection for segment vs AABB
    d = s1 - s0
    t0 = np.zeros(len(s0), dtype=np.float64)
    t1 = np.ones(len(s0), dtype=np.float64)
    for p_arr, q_arr in (
        (-d[:, 0], s0[:, 0] - ax0),
        (d[:, 0], ax1 - s0[:, 0]),
        (-d[:, 1], s0[:, 1] - ay0),
        (d[:, 1], ay1 - s0[:, 1]),
    ):
        zero = np.abs(p_arr) < 1e-12
        par_out = zero & (q_arr < 0.0)
        neg = (~zero) & (p_arr < 0.0)
        pos = (~zero) & (p_arr > 0.0)
        r = np.zeros_like(t0)
        r[neg | pos] = q_arr[neg | pos] / p_arr[neg | pos]
        t0 = np.where(neg, np.maximum(t0, r), t0)
        t1 = np.where(pos, np.minimum(t1, r), t1)
        valid_mask = (~par_out) & (t0 <= t1)
        if not np.any(valid_mask):
            break
    else:
        if np.any((t0 <= t1)):
            # Need explicit par_out exclusion across all 4 slabs
            pass
    # Safer explicit check: box edges (4 segments) via segs_min_dist_np? Even faster: pure vectorized slab:
    t0 = np.zeros(len(s0), dtype=np.float64)
    t1 = np.ones(len(s0), dtype=np.float64)
    alive = np.ones(len(s0), dtype=bool)
    for p_arr, q_arr in (
        (-d[:, 0], s0[:, 0] - ax0),
        (d[:, 0], ax1 - s0[:, 0]),
        (-d[:, 1], s0[:, 1] - ay0),
        (d[:, 1], ay1 - s0[:, 1]),
    ):
        zero = np.abs(p_arr) < 1e-12
        alive &= ~(zero & (q_arr < 0.0))
        neg = (~zero) & (p_arr < 0.0)
        pos = (~zero) & (p_arr > 0.0)
        t0 = np.where(neg, np.maximum(t0, q_arr / np.where(neg, p_arr, 1.0)), t0)
        t1 = np.where(pos, np.minimum(t1, q_arr / np.where(pos, p_arr, 1.0)), t1)
        alive &= t0 <= t1
    if np.any(alive):
        return 0.0

    # Min of: segment endpoints -> AABB, and AABB 4 corners -> segments
    all_pts = np.vstack([s0, s1])
    dx = np.maximum(0.0, np.maximum(ax0 - all_pts[:, 0], all_pts[:, 0] - ax1))
    dy = np.maximum(0.0, np.maximum(ay0 - all_pts[:, 1], all_pts[:, 1] - ay1))
    d_pts = float(np.sqrt(np.min(dx * dx + dy * dy)))

    corners = np.array([[ax0, ay0], [ax1, ay0], [ax1, ay1], [ax0, ay1]], dtype=np.float64)
    sv = s1 - s0
    slen2 = np.sum(sv * sv, axis=1)
    slen2_safe = np.where(slen2 > 1e-12, slen2, 1.0)
    diff = corners[:, None, :] - s0[None, :, :]
    proj = np.clip(np.sum(diff * sv[None, :, :], axis=2) / slen2_safe[None, :], 0.0, 1.0)
    closest = s0[None, :, :] + proj[:, :, None] * sv[None, :, :]
    d_corners = float(np.sqrt(np.min(np.sum((corners[:, None, :] - closest) ** 2, axis=2))))
    return min(d_pts, d_corners)


def build_problem_geometry_mm(verified: dict[str, Any], tok: dict[str, Any]) -> dict[str, Any]:
    """Extract all static strokes, compass arcs, vertices, and angle sweeps in mm (no Manim)."""
    lay = tok["layout"]
    p1, p2 = verified.get("ends", ["a", "b"])
    k_ap, k_bp, k_a, k_b = f"{p1}'", f"{p2}'", p1, p2
    k_b1p, k_b1, k_b2p, k_b2 = f"{p2}1'", f"{p2}1", f"{p2}2'", f"{p2}2"
    coords, derived, loci = verified["coordinates_mm_xy_relative"], verified["derived"], verified["loci"]
    c_ap, c_bp, c_a, c_b = tuple(coords[k_ap]), tuple(coords[k_bp]), tuple(coords[k_a]), tuple(coords[k_b])
    c_b1p, c_b1, c_b2p, c_b2 = tuple(coords[k_b1p]), tuple(coords[k_b1]), tuple(coords[k_b2p]), tuple(coords[k_b2])

    extent = verified["layout"]["extent_mm"]
    xmax_mm, ymax_mm, ymin_mm = float(extent["xmax"]), float(extent["ymax"]), float(extent["ymin"])
    xy_max_x = max(float(lay["xy_max_x_min_mm"]), xmax_mm + float(lay["xy_max_x_extra_mm"]))
    ref_max_x = max(float(lay["ref_max_x_min_mm"]), xmax_mm + float(lay["ref_max_x_extra_mm"]))
    locus_max_x = ref_max_x
    has_ref_ap, has_ref_a = abs(c_ap[1]) > 0.1, abs(c_a[1]) > 0.1

    lines: dict[str, tuple[float, float, float, float]] = {
        "xy": (float(lay["xy_min_x_mm"]), 0.0, xy_max_x, 0.0),
        "proj_a": (c_ap[0], max(ymax_mm + 10.0, 45.0), c_a[0], min(ymin_mm - 10.0, -45.0)),
        "tl_fv": (*c_ap, *c_b1p),
        "tl_tv": (*c_a, *c_b2),
        "locus_bp": (float(tok["locus"]["left_extent_mm"]), float(loci[f"Locus of {k_bp}"]["y"]), locus_max_x, float(loci[f"Locus of {k_bp}"]["y"])),
        "locus_b": (float(tok["locus"]["left_extent_mm"]), float(loci[f"Locus of {k_b}"]["y"]), locus_max_x, float(loci[f"Locus of {k_b}"]["y"])),
        "proj_b1": (*c_b1p, *c_b1),
        "proj_b2": (*c_b2, *c_b2p),
        "fv_faint": (*c_ap, *c_bp),
        "tv_faint": (*c_a, *c_b),
        "proj_b_end": (*c_bp, *c_b),
    }
    if has_ref_ap:
        lines["ref_ap"] = (*c_ap, ref_max_x, c_ap[1])
    if has_ref_a:
        lines["ref_a"] = (*c_a, ref_max_x, c_a[1])

    static_segs: list[tuple[float, float, float, float]] = list(lines.values())
    # Include compass arcs as static strokes too
    for spec in verified.get("arcs", []):
        cx, cy = coords[spec["centre"]]
        fx, fy = coords[spec["from"]]
        tx, ty = coords[spec["to"]]
        rad = math.hypot(fx - cx, fy - cy)
        a0 = math.atan2(fy - cy, fx - cx)
        a1 = math.atan2(ty - cy, tx - cx)
        sw = (a1 - a0 + math.pi) % (2.0 * math.pi) - math.pi
        angs = np.linspace(a0, a0 + sw, 49)
        pts = np.column_stack([cx + rad * np.cos(angs), cy + rad * np.sin(angs)])
        for i in range(48):
            static_segs.append((float(pts[i, 0]), float(pts[i, 1]), float(pts[i + 1, 0]), float(pts[i + 1, 1])))

    s_arr = np.array(static_segs, dtype=np.float64)
    static_s0, static_s1 = s_arr[:, :2], s_arr[:, 2:]

    sign_fv = 1.0 if (c_bp[1] - c_ap[1]) >= 0 else -1.0
    sign_tv = -1.0 if (c_b[1] - c_a[1]) <= 0 else 1.0
    sweeps = {
        "θ": sign_fv * float(derived["theta"]),
        "φ": sign_tv * float(derived["phi"]),
        "α": sign_fv * float(derived["alpha"]),
        "β": sign_tv * float(derived["beta"]),
    }
    vertices = {"θ": c_ap, "φ": c_a, "α": c_ap, "β": c_a}
    own_lines = {
        "θ": {"tl_fv", "proj_a", "ref_ap" if has_ref_ap else "xy"},
        "φ": {"tl_tv", "proj_a", "ref_a" if has_ref_a else "xy"},
        "α": {"fv_faint", "proj_a", "ref_ap" if has_ref_ap else "xy"},
        "β": {"tv_faint", "proj_a", "ref_a" if has_ref_a else "xy"},
    }
    return {
        "vertices": vertices,
        "sweeps": sweeps,
        "lines": lines,
        "own_lines": own_lines,
        "static_s0": static_s0,
        "static_s1": static_s1,
    }


def _sector_contains(
    ax: float, ay: float, vx: float, vy: float, sweep_deg: float, tol_deg: float
) -> bool:
    """SECTOR CONTAINMENT (`label_side`): angle from vertex in `[0, sweep]` extended by `±tol_deg`."""
    dx, dy = ax - vx, ay - vy
    if math.hypot(dx, dy) < 1e-9:
        return False
    sign = 1.0 if sweep_deg >= 0 else -1.0
    signed_ang = sign * math.degrees(math.atan2(dy, dx))
    return (-tol_deg - 1e-6) <= signed_ang <= (abs(sweep_deg) + tol_deg + 1e-6)


def _semantic_ok(
    angle_name: str,
    ax: float,
    ay: float,
    specs: dict[str, tuple[float, float, float, float]],  # name -> (vx, vy, r_mm, sweep_deg)
) -> bool:
    ovx, ovy, own_r, _ = specs[angle_name]
    for ok, (vx, vy, r_mm, sw) in specs.items():
        if ok == angle_name:
            continue
        dx, dy = ax - vx, ay - vy
        dist = math.hypot(dx, dy)
        if math.hypot(vx - ovx, vy - ovy) < 1e-3 and r_mm > own_r + 1e-6:
            if dist < 0.5 * (own_r + r_mm):
                continue
        ang = math.degrees(math.atan2(dy, dx))
        lo, hi = min(0.0, sw), max(0.0, sw)
        if dist <= r_mm + 1e-6 and (lo - 1e-6) <= ang <= (hi + 1e-6):
            return False
    return True


def _foreign_line_warnings(
    vertices: dict[str, tuple[float, float]],
    sweeps: dict[str, float],
    radii: dict[str, float],
    lines: dict[str, tuple[float, float, float, float]],
    own_lines: dict[str, set[str]],
    warn_dist_mm: float,
) -> list[dict[str, Any]]:
    warns: list[dict[str, Any]] = []
    for k, r in radii.items():
        vx, vy = vertices[k]
        sw = sweeps[k]
        own = own_lines[k]
        for end_name, (px, py) in (
            ("start", (vx + r, vy)),
            ("end", (vx + r * math.cos(math.radians(sw)), vy + r * math.sin(math.radians(sw)))),
        ):
            for lk, (x1, y1, x2, y2) in lines.items():
                if lk in own:
                    continue
                v = np.array([x2 - x1, y2 - y1], dtype=np.float64)
                l2 = float(np.dot(v, v))
                t = 0.0 if l2 < 1e-12 else max(0.0, min(1.0, float(np.dot(np.array([px - x1, py - y1]), v) / l2)))
                dist = math.hypot(px - (x1 + t * v[0]), py - (y1 + t * v[1]))
                if dist < warn_dist_mm:
                    warns.append({"arc": k, "end": end_name, "line": lk, "dist_mm": round(dist, 3)})
    return warns


def solve_problem_arcs(verified: dict[str, Any], tok: dict[str, Any]) -> dict[str, Any]:
    """Solve optimal valid `(theta, phi, alpha, beta)` radii in `[14, 50]` mm in pure NumPy."""
    t0 = time.perf_counter()
    pid = str(verified["id"])
    scale = compute_sheet_scale(verified)
    geom = build_problem_geometry_mm(verified, tok)
    vertices = geom["vertices"]
    sweeps = geom["sweeps"]
    lines = geom["lines"]
    own_lines = geom["own_lines"]
    static_s0 = geom["static_s0"]
    static_s1 = geom["static_s1"]

    ang_tok = tok["angles"]
    min_clr = float(tok["layout"]["label_clearance_min_mm"])
    max_arc_dist = float(ang_tok["max_label_arc_dist_mm"])
    side_tol = float(ang_tok["label_side_tolerance_deg"])
    bisector_off = float(ang_tok["label_bisector_offset_mm"])
    warn_thresh = float(ang_tok.get("arc_end_foreign_warn_mm", 1.5))

    # 1. Precompute arc polylines and 37x37 pairwise gap tables across R in [14..50]
    role_keys = ("θ", "φ", "α", "β")
    frame_path = list(verified.get("frame_path") or [])
    eval_order = tuple(
        sorted(
            role_keys,
            key=lambda sym: (
                frame_path.index(f"B3-{sym}") if f"B3-{sym}" in frame_path else len(frame_path),
                role_keys.index(sym),
            ),
        )
    )
    arc_seg_cache: dict[str, dict[int, tuple[np.ndarray, np.ndarray]]] = {k: {} for k in role_keys}
    for k in role_keys:
        vx, vy = vertices[k]
        sw = sweeps[k]
        for r in range(R_MIN, R_MAX + 1):
            pts = build_arc_points_np(vx, vy, float(r), sw, n=64)
            arc_seg_cache[k][r] = segments_from_points_np(pts)

    gap_ok: dict[tuple[str, str], np.ndarray] = {}
    gap_vals: dict[tuple[str, str], np.ndarray] = {}
    n_r = R_MAX - R_MIN + 1
    for i in range(4):
        for j in range(i + 1, 4):
            ki, kj = role_keys[i], role_keys[j]
            mat = np.zeros((n_r, n_r), dtype=np.float64)
            vxi, vyi = vertices[ki]
            vxj, vyj = vertices[kj]
            same_vertex = math.hypot(vxi - vxj, vyi - vyj) < 1e-6
            for ri in range(R_MIN, R_MAX + 1):
                p0, p1 = arc_seg_cache[ki][ri]
                for rj in range(R_MIN, R_MAX + 1):
                    if same_vertex and abs(ri - rj) < MIN_ARC_GAP_MM - 1e-6:
                        mat[ri - R_MIN, rj - R_MIN] = float(abs(ri - rj))
                    else:
                        q0, q1 = arc_seg_cache[kj][rj]
                        mat[ri - R_MIN, rj - R_MIN] = segs_min_dist_np(p0, p1, q0, q1)
            gap_vals[(ki, kj)] = mat
            gap_ok[(ki, kj)] = mat >= MIN_ARC_GAP_MM - 1e-6

    # 2. Enumerate valid tuples under hard geometry constraints
    candidates: list[tuple[int, int, int, int, float, int]] = []
    for r_th in range(R_MIN, R_MAX - CONCENTRIC_MIN_DELTA + 1):
        i_th = r_th - R_MIN
        al_start = max(ALPHA_MIN, r_th + CONCENTRIC_MIN_DELTA)
        for r_al in range(al_start, R_MAX + 1):
            i_al = r_al - R_MIN
            if not gap_ok[("θ", "α")][i_th, i_al]:
                continue
            for r_ph in range(R_MIN, R_MAX - CONCENTRIC_MIN_DELTA + 1):
                i_ph = r_ph - R_MIN
                if not (gap_ok[("θ", "φ")][i_th, i_ph] and gap_ok[("φ", "α")][i_ph, i_al]):
                    continue
                for r_be in range(r_ph + CONCENTRIC_MIN_DELTA, R_MAX + 1):
                    i_be = r_be - R_MIN
                    if not (gap_ok[("θ", "β")][i_th, i_be] and gap_ok[("φ", "β")][i_ph, i_be] and gap_ok[("α", "β")][i_al, i_be]):
                        continue
                    min_g = min(
                        gap_vals[("θ", "φ")][i_th, i_ph],
                        gap_vals[("θ", "α")][i_th, i_al],
                        gap_vals[("θ", "β")][i_th, i_be],
                        gap_vals[("φ", "α")][i_ph, i_al],
                        gap_vals[("φ", "β")][i_ph, i_be],
                        gap_vals[("α", "β")][i_al, i_be],
                    )
                    d_def = abs(r_th - DEFAULT_RADII[0]) + abs(r_ph - DEFAULT_RADII[1]) + abs(r_al - DEFAULT_RADII[2]) + abs(r_be - DEFAULT_RADII[3])
                    candidates.append((r_th, r_ph, r_al, r_be, float(min_g), int(d_def)))

    if not candidates:
        raise RuntimeError(
            f"{pid}: NO radii tuple in [{R_MIN},{R_MAX}] satisfies alpha>=max({ALPHA_MIN},theta+{CONCENTRIC_MIN_DELTA}), "
            f"beta>=phi+{CONCENTRIC_MIN_DELTA}, and arc_arc_gap>={MIN_ARC_GAP_MM} mm"
        )

    # Sort closest to default first; sample exact search cleanly
    candidates.sort(key=lambda t: (t[5], -t[4]))

    # Pre-cache static line distances keyed by (text, rounded_cx, rounded_cy)
    static_dist_cache: dict[tuple[str, float, float], float] = {}

    arc_dist_cache: dict[tuple[str, float, float, str, int], float] = {}

    def get_arc_dist(ax0: float, ay0: float, ax1: float, ay1: float, txt: str, cx: float, cy: float, ok: str, or_int: int) -> float:
        key = (txt, round(cx, 3), round(cy, 3), ok, or_int)
        val = arc_dist_cache.get(key)
        if val is None:
            os0, os1 = arc_seg_cache[ok][or_int]
            val = aabb_to_segs_min_dist_np(ax0, ay0, ax1, ay1, os0, os1)
            arc_dist_cache[key] = val
        return val

    def eval_tuple(r_th: int, r_ph: int, r_al: int, r_be: int) -> dict[str, Any]:
        rmap = {"θ": float(r_th), "φ": float(r_ph), "α": float(r_al), "β": float(r_be)}
        rint = {"θ": r_th, "φ": r_ph, "α": r_al, "β": r_be}
        specs = {k: (*vertices[k], rmap[k], sweeps[k]) for k in role_keys}
        placed_boxes: list[tuple[float, float, float, float]] = []
        min_lbl_clr = 99.0
        full_given = 0
        fallbacks: list[str] = []
        stages_used: dict[str, str] = {}

        for k in eval_order:
            vx, vy = vertices[k]
            r = rmap[k]
            sw = sweeps[k]
            given = is_angle_given(verified, k)
            full_txt = angle_label_text(verified, k)
            other_outer = [
                rmap[ok] for ok in role_keys
                if ok != k and math.hypot(vertices[ok][0] - vx, vertices[ok][1] - vy) < 1e-3
                and sweeps[ok] * sw > 0 and rmap[ok] > r + 1e-6
            ]
            band_max = min(other_outer) if other_outer else r + 12.0

            fracs = (0.50, 0.42, 0.58, 0.34, 0.66, 0.25, 0.75)
            target_a = min(r + bisector_off, 0.5 * (r + band_max))
            rs_a = sorted((r + 0.5 * s for s in range(4, max(5, int((band_max - r) * 2)), 2) if r + 0.5 * s < band_max), key=lambda x: abs(x - target_a))
            if abs(target_a - r) >= 2.0 and target_a not in rs_a and target_a < band_max - 1.0:
                rs_a.insert(0, round(target_a * 2.0) / 2.0)
            rs_b = sorted((r - 1.0 * s for s in range(2, max(3, int(r - 6))) if r - s >= 6.0), key=lambda x: abs((r - x) - bisector_off))

            def try_pool(txt: str, rs: list[float]) -> tuple[tuple[float, float, float, float], float] | None:
                w_mm, h_mm = estimate_label_size_mm(txt, scale)
                hw, hh = 0.5 * w_mm, 0.5 * h_mm
                best_hit = None
                best_key = None
                for rr in rs:
                    for fr in fracs:
                        ang = math.radians(fr * sw)
                        cx, cy = vx + rr * math.cos(ang), vy + rr * math.sin(ang)
                        if not _sector_contains(cx, cy, vx, vy, sw, side_tol):
                            continue
                        if not _semantic_ok(k, cx, cy, specs):
                            continue
                        ax0, ay0, ax1, ay1 = cx - hw, cy - hh, cx + hw, cy + hh
                        lbl_clr = 99.0
                        too_close = False
                        for bx0, by0, bx1, by1 in placed_boxes:
                            c = math.hypot(max(0.0, ax0 - bx1, bx0 - ax1), max(0.0, ay0 - by1, by0 - ay1))
                            lbl_clr = min(lbl_clr, c)
                            if c < min_clr:
                                too_close = True
                                break
                        if too_close:
                            continue
                        ck = (txt, round(cx, 3), round(cy, 3))
                        d_stat = static_dist_cache.get(ck)
                        if d_stat is None:
                            d_stat = aabb_to_segs_min_dist_np(ax0, ay0, ax1, ay1, static_s0, static_s1)
                            static_dist_cache[ck] = d_stat
                        if d_stat < min_clr:
                            continue
                        d_own = get_arc_dist(ax0, ay0, ax1, ay1, txt, cx, cy, k, rint[k])
                        if d_own < min_clr or d_own > max_arc_dist:
                            continue
                        d_oth = min(get_arc_dist(ax0, ay0, ax1, ay1, txt, cx, cy, ok, rint[ok]) for ok in role_keys if ok != k)
                        if d_oth < min_clr or d_own >= d_oth:
                            continue
                        d_all = min(d_stat, d_own, d_oth, lbl_clr)
                        key = (round(abs(fr - 0.50), 3), round(d_own, 3), -round(d_all, 3))
                        if best_key is None or key < best_key:
                            best_key = key
                            best_hit = ((ax0, ay0, ax1, ay1), d_all)
                return best_hit

            hit = try_pool(full_txt, rs_a)
            if hit is not None:
                placed_boxes.append(hit[0])
                min_lbl_clr = min(min_lbl_clr, hit[1])
                if given:
                    full_given += 1
                stages_used[k] = "a"
                continue
            hit = try_pool(full_txt, rs_b)
            if hit is not None:
                placed_boxes.append(hit[0])
                min_lbl_clr = min(min_lbl_clr, hit[1])
                if given:
                    full_given += 1
                stages_used[k] = "b"
                continue
            if given:
                hit = try_pool(k, rs_a + rs_b)
                if hit is not None:
                    placed_boxes.append(hit[0])
                    min_lbl_clr = min(min_lbl_clr, hit[1])
                    fallbacks.append(k)
                    stages_used[k] = "c"
                    continue
            return {
                "radii": (r_th, r_ph, r_al, r_be),
                "violations": 1,
                "failed_label": k,
                "full_given": full_given,
                "min_clearance_mm": 0.0,
                "default_dist": abs(r_th - 20) + abs(r_ph - 26) + abs(r_al - 36) + abs(r_be - 42),
            }

        warns = _foreign_line_warnings(vertices, sweeps, rmap, lines, own_lines, warn_thresh)
        d_def = abs(r_th - DEFAULT_RADII[0]) + abs(r_ph - DEFAULT_RADII[1]) + abs(r_al - DEFAULT_RADII[2]) + abs(r_be - DEFAULT_RADII[3])
        return {
            "radii": (r_th, r_ph, r_al, r_be),
            "violations": 0,
            "full_given": full_given,
            "fallbacks": fallbacks,
            "stages": stages_used,
            "min_clearance_mm": round(min_lbl_clr, 3),
            "default_dist": d_def,
            "warnings": warns,
        }

    # Evaluate default, outer-spread samples (to avoid inner-label crowding), then near-default candidates
    prioritized: list[tuple[int, int, int, int]] = []
    seen_t: set[tuple[int, int, int, int]] = set()
    cand_set = {(r_th, r_ph, r_al, r_be) for r_th, r_ph, r_al, r_be, _, _ in candidates}
    seed_list = [DEFAULT_RADII] + [
        (DEFAULT_RADII[0] + dt, DEFAULT_RADII[1] + dp, DEFAULT_RADII[2] + da, DEFAULT_RADII[3] + db)
        for da in (0, 2, 4, 6, 8, 10, 12, 14, -2, -4)
        for db in (0, 2, 4, 6, 8, -2, -4, -6, -8)
        for dt in (0, -2, 2, -4, 4, 6, 8, 10, 12, 14)
        for dp in (0, -2, 2, -4, 4, -6, 6)
        if abs(dt) + abs(dp) <= 16
    ]
    for t4 in seed_list:
        if t4 in cand_set and t4 not in seen_t:
            seen_t.add(t4)
            prioritized.append(t4)
    for r_th, r_ph, r_al, r_be, _, d_def in candidates:
        t4 = (r_th, r_ph, r_al, r_be)
        is_even = (r_th % 2 == 0 and r_ph % 2 == 0 and r_al % 2 == 0 and r_be % 2 == 0)
        if (is_even or d_def <= 6) and t4 not in seen_t:
            seen_t.add(t4)
            prioritized.append(t4)
        if len(prioritized) >= 600:
            break
    for r_th, r_ph, r_al, r_be, _, _ in candidates:
        t4 = (r_th, r_ph, r_al, r_be)
        if t4 not in seen_t:
            seen_t.add(t4)
            prioritized.append(t4)
        if len(prioritized) >= 900:
            break

    best_res: dict[str, Any] | None = None
    best_rank: tuple[Any, ...] | None = None
    n_given = sum(1 for k in role_keys if is_angle_given(verified, k))
    for t4 in prioritized:
        res = eval_tuple(*t4)
        if res["violations"] > 0:
            continue
        rk = (0, -res["full_given"], -round(res["min_clearance_mm"], 2), res["default_dist"])
        if best_rank is None or rk < best_rank:
            best_rank = rk
            best_res = res
        if t4 == DEFAULT_RADII and res["full_given"] == n_given:
            break
        budget_s = 6.5 if (best_res is not None and best_res["full_given"] == n_given) else 9.0
        if (time.perf_counter() - t0) > budget_s and best_res is not None:
            break

    if best_res is None:
        raise RuntimeError(
            f"{pid}: NO candidate in [{R_MIN},{R_MAX}] satisfied all label sector/clearance/arc_arc_gap rules"
        )

    # Try 1 mm shifts if any arc ends within 1.5 mm of a foreign line crossing, preserving (1)-(3)
    if best_res["warnings"]:
        r_th, r_ph, r_al, r_be = best_res["radii"]
        cand_set = {c[:4] for c in candidates}
        best_w = best_res
        for idx_r in range(4):
            for delta in (1, -1):
                t_arr = [r_th, r_ph, r_al, r_be]
                t_arr[idx_r] += delta
                t_new = tuple(t_arr)
                if t_new not in cand_set:
                    continue
                alt = eval_tuple(*t_new)
                if alt["violations"] == 0 and alt["full_given"] >= best_w["full_given"] and len(alt["warnings"]) < len(best_w["warnings"]):
                    best_w = alt
        best_res = best_w

    r_th, r_ph, r_al, r_be = best_res["radii"]
    i_th, i_ph, i_al, i_be = r_th - R_MIN, r_ph - R_MIN, r_al - R_MIN, r_be - R_MIN
    final_gap = min(
        gap_vals[("θ", "φ")][i_th, i_ph],
        gap_vals[("θ", "α")][i_th, i_al],
        gap_vals[("θ", "β")][i_th, i_be],
        gap_vals[("φ", "α")][i_ph, i_al],
        gap_vals[("φ", "β")][i_ph, i_be],
        gap_vals[("α", "β")][i_al, i_be],
    )
    elapsed = round(time.perf_counter() - t0, 3)
    n_given = sum(1 for k in role_keys if is_angle_given(verified, k))
    return {
        "problem_id": pid,
        "theta": r_th,
        "phi": r_ph,
        "alpha": r_al,
        "beta": r_be,
        "score": {
            "violations": 0,
            "full_given": best_res["full_given"],
            "total_given": n_given,
            "min_clearance_mm": best_res["min_clearance_mm"],
            "default_dist_mm": best_res["default_dist"],
            "min_arc_gap_mm": round(float(final_gap), 3),
        },
        "stages": best_res["stages"],
        "fallbacks": best_res["fallbacks"],
        "warnings": best_res["warnings"],
        "solve_seconds": elapsed,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Precompute per-problem arc radii (pure NumPy, no Manim).")
    parser.add_argument("--pack", nargs="*", help="Problem IDs or folders (default: all implemented Ex.4 problems)")
    args = parser.parse_args()

    tok = load_tokens()
    targets: list[Path] = []
    if args.pack:
        for p_arg in args.pack:
            norm = p_arg.lower().replace("ex4_", "")
            vp = Path(p_arg) if Path(p_arg).is_file() else (PROBLEMS_DIR / norm / "verified.json")
            if not vp.exists():
                raise FileNotFoundError(f"Pack not found: {vp}")
            targets.append(vp)
    else:
        for vp in sorted(PROBLEMS_DIR.glob("q*/verified.json")):
            data = json.loads(vp.read_text(encoding="utf-8"))
            if data.get("route") in IMPLEMENTED_ROUTES:
                targets.append(vp)

    out_data: dict[str, Any] = {}
    if OUTPUT_PATH.exists():
        try:
            out_data = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
        except Exception:
            out_data = {}

    for vp in targets:
        verified = json.loads(vp.read_text(encoding="utf-8"))
        entry = solve_problem_arcs(verified, tok)
        out_data[entry["problem_id"]] = entry
        print(
            f"{entry['problem_id']}: radii=({entry['theta']}, {entry['phi']}, {entry['alpha']}, {entry['beta']}) "
            f"score={entry['score']} fb={entry['fallbacks']} warn={len(entry['warnings'])} in {entry['solve_seconds']}s",
            flush=True,
        )

    OUTPUT_PATH.write_text(json.dumps(dict(sorted(out_data.items())), indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
