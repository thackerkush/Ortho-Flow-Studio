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
from orthoflow_engine.tokens import ex5_index_sort_key, format_question_label


def _extract_json_after(text: str, marker: str):
    pos = text.find(marker)
    if pos < 0:
        return None
    rest = text[pos + len(marker) :]
    start_obj = rest.find("{")
    start_arr = rest.find("[")
    starts = [i for i in (start_obj, start_arr) if i >= 0]
    if not starts:
        return None
    start = min(starts)
    obj, _ = json.JSONDecoder().raw_decode(rest[start:])
    return obj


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
        idx_path = REPO_ROOT / "problems" / "ex5" / "_index.json"
        committed_idx = json.loads(idx_path.read_text(encoding="utf-8"))
        # Canonical order must be invariant regardless of input order
        self.assertEqual(committed_idx, sorted(committed_idx, key=ex5_index_sort_key))
        self.assertEqual(committed_idx, sorted(list(reversed(committed_idx)), key=ex5_index_sort_key))
        expected_ids = [
            "ex5_q01", "ex5_q02", "ex5_q03a", "ex5_q03b", "ex5_q04",
            "ex5_q05a", "ex5_q05b", "ex5_q06", "ex5_q07", "ex5_q08",
            "ex5_q09", "ex5_q10", "ex5_q11", "ex5_q12a", "ex5_q12b",
            "ex5_e01", "ex5_e02", "ex5_e03", "ex5_e04", "ex5_e05",
        ]
        self.assertEqual([e["id"] for e in committed_idx], expected_ids)

        steps_path = REPO_ROOT / "tools" / "step_text" / "ex5_steps.json"
        orig_steps_bytes = steps_path.read_bytes()
        committed_steps = json.loads(orig_steps_bytes.decode("utf-8"))
        try:
            with tempfile.TemporaryDirectory() as td:
                out_dir = Path(td)
                # Seed reversed non-Q1/Q2 entries (mixed int/str questions) to verify order invariance
                seeded = [e for e in reversed(committed_idx) if e["id"] not in ("ex5_q01", "ex5_q02")]
                (out_dir / "_index.json").write_text(json.dumps(seeded), encoding="utf-8")
                for givens in ("ex5_planes_q01.json", "ex5_planes_q02.json"):
                    res = subprocess.run(
                        [sys.executable, str(REPO_ROOT / "tools" / "solve_planes.py"),
                         "--givens", str(REPO_ROOT / "tools" / "givens" / givens),
                         "--out", str(out_dir), "--no-png"],
                        cwd=str(REPO_ROOT), capture_output=True, text=True,
                    )
                    self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)
                regen_idx = json.loads((out_dir / "_index.json").read_text(encoding="utf-8"))
                self.assertEqual(regen_idx, committed_idx, "_index.json order/content diverged")
                for qid in ("q01", "q02"):
                    gen = json.loads((out_dir / qid / "verified.json").read_text(encoding="utf-8"))
                    cur = json.loads((REPO_ROOT / "problems" / "ex5" / qid / "verified.json").read_text(encoding="utf-8"))
                    self.assertEqual(gen, cur, f"ex5_{qid}/verified.json differs from solve_planes.py output")
                regen_steps = json.loads(steps_path.read_text(encoding="utf-8"))
                for qid in ("q01", "q02"):
                    self.assertEqual(regen_steps[qid], committed_steps[qid], f"ex5_steps[{qid}] diverged")
        finally:
            steps_path.write_bytes(orig_steps_bytes)

    def test_all_ex5_solvers_regenerate_verified_json_identically(self) -> None:
        solver_outputs = {
            "solve_planes_q03.py": (["q03a", "q03b"], "PROPOSED tools/step_text/ex5_steps.json ENTRIES ---", True),
            "solve_planes_q04.py": (["q04"], "STEPS_ENTRY:", True),
            "solve_planes_q05.py": (["q05a", "q05b"], "=== EX5_STEPS_ENTRIES ===", True),
            "solve_planes_q06.py": (["q06"], "STEPS_ENTRY:", False),
            "solve_planes_q07.py": (["q07"], "STEPS_ENTRY_Q07:", True),
            "solve_planes_q08.py": (["q08"], "EX5_STEPS_ENTRY:", True),
            "solve_planes_q09.py": (["q09"], "EX5_STEPS_ENTRY:", True),
            "solve_planes_q10.py": (["q10"], "EX5_STEPS_ENTRY:", True),
            "solve_planes_q11.py": (["q11"], "ex5_steps.json entry q11:", True),
            "solve_planes_q12.py": (["q12a", "q12b"], "PROPOSED ex5_steps.json entries ---", True),
            "solve_planes_e01.py": (["e01"], "EX5_STEPS_ENTRY:", True),
            "solve_planes_e02.py": (["e02"], "PROPOSED tools/step_text/ex5_steps.json['e02'] ---", False),
            "solve_planes_e03.py": (["e03"], "STEPS_ENTRY:", False),
            "solve_planes_e04.py": (["e04"], 'ex5_steps.json["e04"]:', False),
            "solve_planes_e05.py": (["e05"], "EX5_STEPS_ENTRY:", True),
        }
        committed_steps = json.loads((REPO_ROOT / "tools" / "step_text" / "ex5_steps.json").read_text(encoding="utf-8"))
        mismatches: list[str] = []
        step_mismatches: list[str] = []
        for script, (qids, step_marker, is_wrapped) in solver_outputs.items():
            orig_v: dict[str, bytes] = {}
            orig_s: dict[str, bytes] = {}
            for qid in qids:
                vp = REPO_ROOT / "problems" / "ex5" / qid / "verified.json"
                sp = REPO_ROOT / "problems" / "ex5" / qid / "spec.md"
                orig_v[qid] = vp.read_bytes()
                if sp.exists():
                    orig_s[qid] = sp.read_bytes()
            try:
                res = subprocess.run(
                    [sys.executable, str(REPO_ROOT / "tools" / script), "--no-png"],
                    cwd=str(REPO_ROOT), capture_output=True, text=True,
                )
                self.assertEqual(res.returncode, 0, msg=f"{script} failed:\n{res.stderr or res.stdout}")
                for qid in qids:
                    vp = REPO_ROOT / "problems" / "ex5" / qid / "verified.json"
                    gen_obj = json.loads(vp.read_text(encoding="utf-8"))
                    cur_obj = json.loads(orig_v[qid].decode("utf-8"))
                    if gen_obj != cur_obj:
                        mismatches.append(f"{qid} ({script})")
                parsed = _extract_json_after(res.stdout, step_marker)
                self.assertIsNotNone(parsed, msg=f"{script}: missing step marker {step_marker!r}")
                for qid in qids:
                    got_steps = parsed[qid] if is_wrapped else parsed
                    if got_steps != committed_steps[qid]:
                        step_mismatches.append(f"{qid} ({script})")
            finally:
                for qid, raw in orig_v.items():
                    (REPO_ROOT / "problems" / "ex5" / qid / "verified.json").write_bytes(raw)
                for qid, raw in orig_s.items():
                    (REPO_ROOT / "problems" / "ex5" / qid / "spec.md").write_bytes(raw)
        self.assertEqual(mismatches, [], f"Solvers diverged from committed verified.json: {mismatches}")
        self.assertEqual(step_mismatches, [], f"Solvers diverged from committed ex5_steps.json: {step_mismatches}")


if __name__ == "__main__":
    unittest.main()
