"""Solver verification tests across all 11 Ex.4 route families (read-only against verified.json)."""

from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PROBLEMS_DIR = REPO_ROOT / "problems" / "ex4"

ROUTE_PROBLEMS = {
    "TL_THETA_PHI": ["q06", "q12"],
    "TL_TV_FV": ["q07"],
    "TL_FV_BZ": ["q08"],
    "ENDPROJ_POS": ["q09"],
    "TL_THETA_BETA": ["q10"],
    "ENDPROJ_PHI": ["q11"],
    "ALPHA_BETA_FV": ["q13"],
    "TV_THETA_PHI": ["q14"],
    "ENDPROJ_FV_THETA": ["q15"],
    "TL_FV_ALPHA": ["q16"],
    "PHI_TV_BY": ["q17"],
}


class TestEx4RouteFamilies(unittest.TestCase):
    """Verify analytical identities and faculty-verified values for all 11 routes."""

    def test_q06_faculty_verified_values(self) -> None:
        v = json.loads((PROBLEMS_DIR / "q06" / "verified.json").read_text(encoding="utf-8"))
        d = v["derived"]
        self.assertAlmostEqual(d["FV"], 56.57, places=2)
        self.assertAlmostEqual(d["TV"], 69.28, places=2)
        self.assertAlmostEqual(d["alpha"], 45.00, places=2)
        self.assertAlmostEqual(d["beta"], 54.74, places=2)
        self.assertIn("b: 60 mm above HP", v["result_lines"])
        self.assertIn("b: 66.57 mm in front of VP", v["result_lines"])

    def test_all_11_routes_analytical_identities(self) -> None:
        for route, q_list in ROUTE_PROBLEMS.items():
            for q in q_list:
                with self.subTest(route=route, problem=q):
                    v = json.loads((PROBLEMS_DIR / q / "verified.json").read_text(encoding="utf-8"))
                    self.assertEqual(v["route"], route)
                    self.assertTrue(v["checks"]["pass"])
                    d = v["derived"]
                    tl = float(d["TL"])
                    th = math.radians(float(d["theta"]))
                    ph = math.radians(float(d["phi"]))
                    self.assertLessEqual(math.sin(th) ** 2 + math.sin(ph) ** 2, 1.0 + 1e-6)
                    self.assertAlmostEqual(float(d["TV"]), tl * math.cos(th), delta=0.1)
                    self.assertAlmostEqual(float(d["FV"]), tl * math.cos(ph), delta=0.1)
                    self.assertAlmostEqual(tl ** 2, float(d["TV"]) ** 2 + float(d["dz"]) ** 2, delta=2.0)
                    self.assertAlmostEqual(tl ** 2, float(d["FV"]) ** 2 + float(d["dy"]) ** 2, delta=2.0)

    def test_unknown_route_rejected(self) -> None:
        from orthoflow_engine.tokens import validate_route

        with self.assertRaises(ValueError) as ctx:
            validate_route("UNKNOWN_ROUTE")
        self.assertIn("TL_THETA_PHI", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
