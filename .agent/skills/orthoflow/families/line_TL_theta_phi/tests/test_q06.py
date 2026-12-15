#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit tests for line_TL_theta_phi solver against Ex.4 Q6 reference values."""

import sys
import unittest
from pathlib import Path

FAMILY_DIR = Path(__file__).resolve().parents[1]
ORTHOFLOW_DIR = FAMILY_DIR.parents[1]
Q06_JSON = ORTHOFLOW_DIR / "problems" / "ex4_q06.json"

if str(FAMILY_DIR) not in sys.path:
    sys.path.insert(0, str(FAMILY_DIR))

from solver import solve  # noqa: E402


class TestQ06Solver(unittest.TestCase):
    def setUp(self) -> None:
        self.result = solve(Q06_JSON)
        self.p = self.result["params"]
        self.c = self.result["coords_mm"]

    def test_q06_parameters(self) -> None:
        self.assertAlmostEqual(self.p["TL_mm"], 80.0, delta=0.01)
        self.assertAlmostEqual(self.p["theta_deg"], 30.0, delta=0.01)
        self.assertAlmostEqual(self.p["phi_deg"], 45.0, delta=0.01)
        self.assertAlmostEqual(self.p["FV_length"], 56.57, delta=0.01)
        self.assertAlmostEqual(self.p["TV_length"], 69.28, delta=0.01)
        self.assertAlmostEqual(self.p["x_span"], 40.0, delta=0.01)
        self.assertAlmostEqual(self.p["alpha_deg"], 45.00, delta=0.01)
        self.assertAlmostEqual(self.p["beta_deg"], 54.74, delta=0.01)
        self.assertAlmostEqual(self.p["z_B"], 60.0, delta=0.01)
        self.assertAlmostEqual(self.p["y_B"], 66.57, delta=0.01)

    def test_q06_b_position_text(self) -> None:
        self.assertEqual(
            self.result["b_position_text"],
            "B: 60 mm above HP,\n   66.57 mm in front of VP",
        )

    def test_q06_coordinates(self) -> None:
        expected = {
            "a'": (0.0, 20.0),
            "b'": (40.0, 60.0),
            "a": (0.0, -10.0),
            "b": (40.0, -66.57),
            "b1'": (69.28, 60.0),
            "b1": (69.28, -10.0),
            "b2'": (56.57, 20.0),
            "b2": (56.57, -66.57),
        }
        for key, (ex, ey) in expected.items():
            self.assertAlmostEqual(self.c[key][0], ex, delta=0.01, msg=f"{key} x")
            self.assertAlmostEqual(self.c[key][1], ey, delta=0.01, msg=f"{key} y")

    def test_q06_loci_and_checks(self) -> None:
        loci = self.result["loci"]
        self.assertIn("Locus of b'", loci)
        self.assertIn("Locus of b", loci)
        self.assertAlmostEqual(loci["Locus of b'"]["y_mm"], 60.0, delta=0.01)
        self.assertAlmostEqual(loci["Locus of b"]["y_mm"], -66.57, delta=0.01)
        self.assertTrue(self.result["checks"]["pass"])
        self.assertLessEqual(self.result["checks"]["sin2_theta_plus_sin2_phi"], 1.0)

    def test_infeasible_angles_rejected(self) -> None:
        bad = {
            "id": "bad_angles",
            "family": "line_TL_theta_phi",
            "given": {
                "TL_mm": 80,
                "theta_deg": 60,
                "phi_deg": 45,
                "A_above_HP_mm": 20,
                "A_in_front_VP_mm": 10,
            },
        }
        with self.assertRaises(ValueError):
            solve(bad)


if __name__ == "__main__":
    unittest.main()
