"""Regression tests for Ex.5 batch review fixes (symbols, titles, masks, behind-card, solver regen)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orthoflow_engine.qc import is_maskable_faint_stroke, validate_tight_cell_masks
from orthoflow_engine.tokens import format_question_label


class TestEx5BatchReview(unittest.TestCase):
    def test_format_question_label(self) -> None:
        self.assertEqual(format_question_label(1), "Q1")
        self.assertEqual(format_question_label("3(a)"), "Q3(a)")
        self.assertEqual(format_question_label("12(b)"), "Q12(b)")
        self.assertEqual(format_question_label("Extra 1"), "Extra 1")
        self.assertEqual(format_question_label("Extra 4"), "Extra 4")
        self.assertEqual(format_question_label("E2"), "Extra 2")
        self.assertEqual(format_question_label("e03"), "Extra 3")
        self.assertEqual(format_question_label("E5"), "Extra 5")

    def test_ex5_mask_rules_only_allow_faint_2h(self) -> None:
        self.assertTrue(is_maskable_faint_stroke("p3_a"))
        self.assertTrue(is_maskable_faint_stroke("p3_f"))
        self.assertTrue(is_maskable_faint_stroke("h23_ce"))
        self.assertTrue(is_maskable_faint_stroke("h23_d"))
        for bad in ("s3_fv", "s3_tv", "XY", "xy_line", "dim_cd", "ext_a1", "fv_hb", "tv_hb", "dot_a"):
            self.assertFalse(is_maskable_faint_stroke(bad), f"Should forbid masking {bad!r}")
        viols = validate_tight_cell_masks([
            {"label": "a2'", "tier": 3, "has_mask": True, "masked_strokes": ["p3_a", "p3_f"]},
            {"label": "bad", "tier": 3, "has_mask": True, "masked_strokes": ["XY"]},
        ])
        self.assertEqual(len(viols), 1)
        self.assertEqual(viols[0]["reason"], "masked_forbidden_stroke")

    def test_ex5_apparent_angle_symbols(self) -> None:
        cases = {
            "q03a": ("alpha", "θ"),
            "q05a": ("alpha", "θ"),
            "q11": ("beta", "φ"),
            "q12a": ("beta", "φ"),
        }
        for qid, (expected_key, forbidden_sym) in cases.items():
            vp = REPO_ROOT / "problems" / "ex5" / qid / "verified.json"
            v = json.loads(vp.read_text(encoding="utf-8"))
            ang_names = [a["name"] for s in v["steps"] for a in s.get("actions", []) if a.get("op") == "angle"]
            ang_texts = [a["text"] for s in v["steps"] for a in s.get("actions", []) if a.get("op") == "angle"]
            self.assertIn(expected_key, ang_names, f"{qid} missing angle {expected_key}")
            for txt in ang_texts:
                self.assertNotIn(forbidden_sym, txt, f"{qid} still uses forbidden symbol {forbidden_sym} in {txt!r}")

    def test_solve_planes_q01_q02_sorted_index_and_identical(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td)
            # Seed mixed str/int _index.json to verify sort fix never crashes
            (out_dir / "_index.json").write_text(
                json.dumps([
                    {"id": "ex5_e01", "question": "Extra 1", "route": "PLANE_EXTRA_TRUE_SHAPE"},
                    {"id": "ex5_q03a", "question": "3(a)", "route": "PLANE_CORNER_VP"},
                ]),
                encoding="utf-8",
            )
            for givens in ("ex5_planes_q01.json", "ex5_planes_q02.json"):
                res = subprocess.run(
                    [sys.executable, str(REPO_ROOT / "tools" / "solve_planes.py"),
                     "--givens", str(REPO_ROOT / "tools" / "givens" / givens),
                     "--out", str(out_dir), "--no-png"],
                    cwd=str(REPO_ROOT), capture_output=True, text=True,
                )
                self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)
            for qid in ("q01", "q02"):
                gen = json.loads((out_dir / qid / "verified.json").read_text(encoding="utf-8"))
                cur = json.loads((REPO_ROOT / "problems" / "ex5" / qid / "verified.json").read_text(encoding="utf-8"))
                self.assertEqual(gen, cur, f"ex5_{qid}/verified.json differs from solve_planes.py output")

    def test_all_ex5_solvers_regenerate_verified_json_identically(self) -> None:
        solver_outputs = {
            "solve_planes_q03.py": ["q03a", "q03b"],
            "solve_planes_q04.py": ["q04"],
            "solve_planes_q05.py": ["q05a", "q05b"],
            "solve_planes_q06.py": ["q06"],
            "solve_planes_q07.py": ["q07"],
            "solve_planes_q08.py": ["q08"],
            "solve_planes_q09.py": ["q09"],
            "solve_planes_q10.py": ["q10"],
            "solve_planes_q11.py": ["q11"],
            "solve_planes_q12.py": ["q12a", "q12b"],
            "solve_planes_e01.py": ["e01"],
            "solve_planes_e02.py": ["e02"],
            "solve_planes_e03.py": ["e03"],
            "solve_planes_e04.py": ["e04"],
            "solve_planes_e05.py": ["e05"],
        }
        mismatches: list[str] = []
        for script, qids in solver_outputs.items():
            originals = {}
            for qid in qids:
                vp = REPO_ROOT / "problems" / "ex5" / qid / "verified.json"
                originals[qid] = vp.read_bytes()
            res = subprocess.run(
                [sys.executable, str(REPO_ROOT / "tools" / script)],
                cwd=str(REPO_ROOT), capture_output=True, text=True,
            )
            self.assertEqual(res.returncode, 0, msg=f"{script} failed:\n{res.stderr or res.stdout}")
            for qid in qids:
                vp = REPO_ROOT / "problems" / "ex5" / qid / "verified.json"
                gen_obj = json.loads(vp.read_text(encoding="utf-8"))
                cur_obj = json.loads(originals[qid].decode("utf-8"))
                if gen_obj != cur_obj:
                    mismatches.append(f"{qid} ({script})")
                    vp.write_bytes(originals[qid])
        self.assertEqual(mismatches, [], f"Solvers diverged from committed verified.json: {mismatches}")


if __name__ == "__main__":
    unittest.main()
