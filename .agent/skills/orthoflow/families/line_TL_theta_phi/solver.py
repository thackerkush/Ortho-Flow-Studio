#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pure-math solver for the `line_TL_theta_phi` family (First Angle, mm)."""

from __future__ import annotations

import json
from math import asin, atan2, cos, degrees, hypot, radians, sin, sqrt
from pathlib import Path
from typing import Any

EPS = 1e-9


def _rnd(value: float, digits: int = 2) -> float:
    return round(float(value), digits) + 0.0


def _fmt_num(value: float) -> str:
    rounded = _rnd(value, 2)
    if abs(rounded - round(rounded)) < 1e-6:
        return str(int(round(rounded)))
    return f"{rounded:.2f}"


def _load_problem(problem: dict[str, Any] | str | Path) -> dict[str, Any]:
    if isinstance(problem, dict):
        return problem
    path = Path(problem)
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def solve(problem: dict[str, Any] | str | Path) -> dict[str, Any]:
    """Solve a `line_TL_theta_phi` problem dict or JSON file path.

    Raises ValueError if `sin^2(theta) + sin^2(phi) > 1` or geometry is infeasible.
    """
    data = _load_problem(problem)
    given = data["given"]

    tl = float(given["TL_mm"])
    theta_deg = float(given["theta_deg"])
    phi_deg = float(given["phi_deg"])
    z_a = float(given["A_above_HP_mm"])
    y_a = float(given["A_in_front_VP_mm"])

    if tl <= 0:
        raise ValueError(f"TL_mm must be positive, got {tl}")

    th_rad = radians(theta_deg)
    ph_rad = radians(phi_deg)
    sin_sum = sin(th_rad) ** 2 + sin(ph_rad) ** 2
    if sin_sum > 1.0 + EPS:
        raise ValueError(
            f"Infeasible angles: sin^2({theta_deg}) + sin^2({phi_deg}) = {sin_sum:.6f} > 1"
        )

    dz = tl * sin(th_rad)
    dy = tl * sin(ph_rad)
    tv_len = tl * cos(th_rad)
    fv_len = tl * cos(ph_rad)

    x_span_sq = fv_len ** 2 - dz ** 2
    if x_span_sq < -EPS:
        raise ValueError(f"Infeasible geometry: negative x_span^2 = {x_span_sq:.6f}")
    x_span = sqrt(max(x_span_sq, 0.0))

    z_b = z_a + dz
    y_b = y_a + dy

    alpha_deg = degrees(atan2(abs(dz), x_span))
    beta_deg = degrees(atan2(abs(dy), x_span))

    # XY-relative coordinates (mm): FV above XY = +z, TV below XY = -y
    coords_mm = {
        "a'": [0.0, _rnd(z_a, 4)],
        "b'": [_rnd(x_span, 4), _rnd(z_b, 4)],
        "a": [0.0, _rnd(-y_a, 4)],
        "b": [_rnd(x_span, 4), _rnd(-y_b, 4)],
        "b1'": [_rnd(tv_len, 4), _rnd(z_b, 4)],
        "b1": [_rnd(tv_len, 4), _rnd(-y_a, 4)],
        "b2'": [_rnd(fv_len, 4), _rnd(z_a, 4)],
        "b2": [_rnd(fv_len, 4), _rnd(-y_b, 4)],
    }

    notation = data.get("notation", {})
    space_ends = notation.get("space_ends", ["A", "B"])
    b_space = space_ends[1] if len(space_ends) > 1 else "B"
    loci_names = notation.get("loci", ["Locus of b'", "Locus of b"])
    locus_fv_name = loci_names[0] if len(loci_names) > 0 else "Locus of b'"
    locus_tv_name = loci_names[1] if len(loci_names) > 1 else "Locus of b"

    loci = {
        locus_fv_name: {
            "y_mm": _rnd(z_b, 4),
            "x_min_mm": 0.0,
            "x_max_mm": _rnd(tv_len, 4),
            "through": "b1'",
        },
        locus_tv_name: {
            "y_mm": _rnd(-y_b, 4),
            "x_min_mm": 0.0,
            "x_max_mm": _rnd(fv_len, 4),
            "through": "b2",
        },
    }

    hp_phrase = f"{_fmt_num(abs(z_b))} mm {'above' if z_b >= 0 else 'below'} HP"
    vp_phrase = f"{_fmt_num(abs(y_b))} mm {'in front of' if y_b >= 0 else 'behind'} VP"
    b_position_text = f"{b_space}: {hp_phrase},\n   {vp_phrase}"

    # Recompute verification from coordinates
    dist = lambda p1, p2: hypot(
        coords_mm[p1][0] - coords_mm[p2][0], coords_mm[p1][1] - coords_mm[p2][1]
    )
    ang = lambda p0, p1: degrees(
        atan2(abs(coords_mm[p1][1] - coords_mm[p0][1]), coords_mm[p1][0] - coords_mm[p0][0])
    )
    max_diff = max(
        abs(dist("a'", "b'") - fv_len),
        abs(dist("a", "b") - tv_len),
        abs(dist("a'", "b1'") - tl),
        abs(dist("a", "b2") - tl),
        abs(ang("a'", "b1'") - theta_deg),
        abs(ang("a", "b2") - phi_deg),
        abs(ang("a'", "b'") - alpha_deg),
        abs(ang("a", "b") - beta_deg),
    )

    params = {
        "TL_mm": _rnd(tl, 2),
        "theta_deg": _rnd(theta_deg, 2),
        "phi_deg": _rnd(phi_deg, 2),
        "FV_length": _rnd(fv_len, 2),
        "TV_length": _rnd(tv_len, 2),
        "x_span": _rnd(x_span, 2),
        "alpha_deg": _rnd(alpha_deg, 2),
        "beta_deg": _rnd(beta_deg, 2),
        "dz": _rnd(dz, 2),
        "dy": _rnd(dy, 2),
        "z_A": _rnd(z_a, 2),
        "y_A": _rnd(y_a, 2),
        "z_B": _rnd(z_b, 2),
        "y_B": _rnd(y_b, 2),
    }

    checks = {
        "sin2_theta_plus_sin2_phi": round(sin_sum, 6),
        "recompute_max_abs_diff": round(max_diff, 9),
        "theta_recomputed": round(degrees(asin(abs(dz) / tl)), 6),
        "phi_recomputed": round(degrees(asin(abs(dy) / tl)), 6),
        "pass": bool(sin_sum <= 1.0 + EPS and max_diff < 1e-3),
    }

    return {
        "id": data.get("id", "unknown"),
        "family": data.get("family", "line_TL_theta_phi"),
        "params": params,
        "raw": {
            "TL": tl,
            "theta_deg": theta_deg,
            "phi_deg": phi_deg,
            "FV": fv_len,
            "TV": tv_len,
            "x_span": x_span,
            "alpha_deg": alpha_deg,
            "beta_deg": beta_deg,
            "dz": dz,
            "dy": dy,
            "z_A": z_a,
            "y_A": y_a,
            "z_B": z_b,
            "y_B": y_b,
        },
        "coords_mm": coords_mm,
        "loci": loci,
        "b_position_text": b_position_text,
        "checks": checks,
    }


if __name__ == "__main__":
    default_json = Path(__file__).resolve().parents[2] / "problems" / "ex4_q06.json"
    print(json.dumps(solve(default_json), indent=2))
