"""Independent solver, coordinate-recomputation, and Manim-free import tests for Ex.4."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PROBLEMS_DIR = REPO_ROOT / "problems" / "ex4"
EXPECTED_PATH = REPO_ROOT / "tests" / "expected_ex4.json"


class TestEx4Solvers(unittest.TestCase):
    """Verify all 12 Ex.4 problems against independent values, coordinates, and solver determinism."""

    def test_manim_free_engine_import(self) -> None:
        code = (
            "import sys, orthoflow_engine; "
            "from orthoflow_engine import tokens, validate_route, beat_hold; "
            "assert 'manim' not in sys.modules, 'manim was imported eagerly'"
        )
        res = subprocess.run([sys.executable, "-c", code], cwd=str(REPO_ROOT), capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)

    def test_expected_ex4_derived_values(self) -> None:
        expected = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))
        for q_tag, exp in expected.items():
            with self.subTest(problem=q_tag):
                v = json.loads((PROBLEMS_DIR / q_tag / "verified.json").read_text(encoding="utf-8"))
                self.assertTrue(v["checks"]["pass"])
                for key, exp_val in exp.items():
                    self.assertAlmostEqual(float(v["derived"][key]), float(exp_val), delta=0.05)

    def test_recompute_from_coordinates_and_projector_alignment(self) -> None:
        expected = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))
        for q_tag in expected:
            with self.subTest(problem=q_tag):
                v = json.loads((PROBLEMS_DIR / q_tag / "verified.json").read_text(encoding="utf-8"))
                p1, p2 = v.get("ends", ["a", "b"])
                c = v["coordinates_mm_xy_relative"]
                ap, bp = c[f"{p1}'"], c[f"{p2}'"]
                a, b = c[p1], c[p2]
                b1p, b1 = c[f"{p2}1'"], c[f"{p2}1"]
                b2p, b2 = c[f"{p2}2'"], c[f"{p2}2"]

                # Vertical projector x-alignment
                self.assertAlmostEqual(ap[0], a[0], delta=0.05)
                self.assertAlmostEqual(bp[0], b[0], delta=0.05)
                self.assertAlmostEqual(b1p[0], b1[0], delta=0.05)
                self.assertAlmostEqual(b2p[0], b2[0], delta=0.05)

                dx = bp[0] - ap[0]
                dz = abs(bp[1] - ap[1])
                dy = abs(b[1] - a[1])
                fv = math.hypot(dx, dz)
                tv = math.hypot(dx, dy)
                tl = math.sqrt(dx * dx + dz * dz + dy * dy)
                theta = math.degrees(math.atan2(dz, tv))
                phi = math.degrees(math.atan2(dy, fv))
                alpha = math.degrees(math.atan2(dz, abs(dx)))
                beta = math.degrees(math.atan2(dy, abs(dx)))

                d = v["derived"]
                for name, val in (("TL", tl), ("FV", fv), ("TV", tv), ("theta", theta), ("phi", phi), ("alpha", alpha), ("beta", beta)):
                    self.assertAlmostEqual(val, float(d[name]), delta=0.05, msg=f"{q_tag} {name}")

    def _assert_json_close(self, a: object, b: object, path: str = "") -> None:
        if isinstance(a, dict) and isinstance(b, dict):
            self.assertEqual(set(a.keys()), set(b.keys()), msg=f"Keys differ at {path}")
            for k in a:
                self._assert_json_close(a[k], b[k], f"{path}.{k}")
        elif isinstance(a, list) and isinstance(b, list):
            self.assertEqual(len(a), len(b), msg=f"List len differs at {path}")
            for i, (x, y) in enumerate(zip(a, b)):
                self._assert_json_close(x, y, f"{path}[{i}]")
        elif isinstance(a, float) or isinstance(b, float):
            self.assertFalse(isinstance(a, bool) or isinstance(b, bool), msg=f"Bool/float mismatch at {path}")
            self.assertAlmostEqual(float(a), float(b), delta=2e-6, msg=f"Float mismatch at {path}")
        else:
            self.assertEqual(type(a), type(b), msg=f"Type mismatch at {path}")
            self.assertEqual(a, b, msg=f"Value mismatch at {path}")

    def test_solve_lines_matches_committed_verified_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_out = Path(tmp)
            for givens_name in ("ex4_lines_q06_q12.json", "ex4_lines_q13_q17.json"):
                cmd = [
                    sys.executable,
                    str(REPO_ROOT / "tools" / "solve_lines.py"),
                    "--givens", str(REPO_ROOT / "tools" / "givens" / givens_name),
                    "--out", str(tmp_out),
                    "--no-png",
                ]
                res = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)
            for q_dir in sorted(tmp_out.glob("q*")):
                gen = json.loads((q_dir / "verified.json").read_text(encoding="utf-8"))
                ref = json.loads((PROBLEMS_DIR / q_dir.name / "verified.json").read_text(encoding="utf-8"))
                self._assert_json_close(gen, ref, path=q_dir.name)

    def test_implemented_and_pending_routes(self) -> None:
        from orthoflow_engine.tokens import IMPLEMENTED_ROUTES, validate_route

        self.assertIn("TL_THETA_PHI", IMPLEMENTED_ROUTES)
        self.assertIn("TL_TV_FV", IMPLEMENTED_ROUTES)
        self.assertIn("TL_FV_BZ", IMPLEMENTED_ROUTES)
        self.assertIn("ENDPROJ_POS", IMPLEMENTED_ROUTES)
        self.assertIn("TL_THETA_BETA", IMPLEMENTED_ROUTES)
        self.assertIn("ENDPROJ_PHI", IMPLEMENTED_ROUTES)
        self.assertIn("ALPHA_BETA_FV", IMPLEMENTED_ROUTES)
        self.assertIn("TV_THETA_PHI", IMPLEMENTED_ROUTES)
        self.assertIn("ENDPROJ_FV_THETA", IMPLEMENTED_ROUTES)
        self.assertIn("TL_FV_ALPHA", IMPLEMENTED_ROUTES)
        self.assertIn("PHI_TV_BY", IMPLEMENTED_ROUTES)
        self.assertEqual(len(IMPLEMENTED_ROUTES), 11)
        self.assertEqual(validate_route("TL_TV_FV")["problems"], ["Q7"])
        self.assertEqual(validate_route("TL_FV_BZ")["problems"], ["Q8"])
        self.assertEqual(validate_route("ENDPROJ_POS")["problems"], ["Q9"])
        self.assertEqual(validate_route("TL_THETA_BETA")["problems"], ["Q10"])
        self.assertEqual(validate_route("ENDPROJ_PHI")["problems"], ["Q11"])
        self.assertEqual(validate_route("ALPHA_BETA_FV")["problems"], ["Q13"])
        self.assertEqual(validate_route("TV_THETA_PHI")["problems"], ["Q14"])
        self.assertEqual(validate_route("ENDPROJ_FV_THETA")["problems"], ["Q15"])
        self.assertEqual(validate_route("TL_FV_ALPHA")["problems"], ["Q16"])
        self.assertEqual(validate_route("PHI_TV_BY")["problems"], ["Q17"])
        with self.assertRaises(ValueError) as ctx:
            validate_route("UNKNOWN_ROUTE")
        self.assertIn("TL_THETA_PHI", str(ctx.exception))

    def test_angle_label_text_and_expected_given_angles(self) -> None:
        from orthoflow_engine.tokens import ANGLE_KEY_TO_SYMBOL, angle_label_text, is_angle_given

        expected_given = {
            "q06": {"theta", "phi"},
            "q07": set(),
            "q08": set(),
            "q09": set(),
            "q10": {"theta", "beta"},
            "q11": {"phi"},
            "q12": {"theta", "phi"},
            "q13": {"alpha", "beta"},
            "q14": {"theta", "phi"},
            "q15": {"theta"},
            "q16": {"alpha"},
            "q17": {"phi"},
        }
        for q_tag, exp_keys in expected_given.items():
            with self.subTest(problem=q_tag):
                v = json.loads((PROBLEMS_DIR / q_tag / "verified.json").read_text(encoding="utf-8"))
                actual_given = {k for k in ANGLE_KEY_TO_SYMBOL if is_angle_given(v, k)}
                self.assertEqual(actual_given, exp_keys)
                for key, sym in ANGLE_KEY_TO_SYMBOL.items():
                    txt = angle_label_text(v, key)
                    if key in exp_keys:
                        self.assertEqual(txt, f"{sym}={float(v['derived'][key]):g}°")
                    else:
                        self.assertEqual(txt, sym)
                        self.assertNotIn("=", txt)

    def test_precomputed_arc_radii_constraints(self) -> None:
        from orthoflow_engine.tokens import IMPLEMENTED_ROUTES, load_arc_radii, load_tokens
        from tools.solve_arcs import build_arc_points_np, build_problem_geometry_mm, segs_min_dist_np, segments_from_points_np

        tok = load_tokens()
        arc_data = load_arc_radii()
        for req_pid in ("ex4_q07", "ex4_q08", "ex4_q09", "ex4_q10", "ex4_q11", "ex4_q13", "ex4_q15", "ex4_q16", "ex4_q17"):
            self.assertIn(req_pid, arc_data, f"Missing arc_radii.json entry for {req_pid}")
        role_map = {"theta": "θ", "phi": "φ", "alpha": "α", "beta": "β"}
        for vp in sorted(PROBLEMS_DIR.glob("q*/verified.json")):
            v = json.loads(vp.read_text(encoding="utf-8"))
            if v.get("route") not in IMPLEMENTED_ROUTES:
                continue
            pid = str(v["id"])
            self.assertIn(pid, arc_data, f"Missing arc_radii.json entry for {pid}")
            rec = arc_data[pid]
            r_th, r_ph, r_al, r_be = float(rec["theta"]), float(rec["phi"]), float(rec["alpha"]), float(rec["beta"])
            for val in (r_th, r_ph, r_al, r_be):
                self.assertGreaterEqual(val, 14.0)
                self.assertLessEqual(val, 50.0)
            self.assertGreaterEqual(r_al, r_th + 8.0)
            self.assertGreaterEqual(r_be, r_ph + 8.0)
            self.assertGreaterEqual(r_al, 30.0)
            self.assertEqual(rec["score"]["violations"], 0)
            geom = build_problem_geometry_mm(v, tok)
            segs = {
                k: segments_from_points_np(build_arc_points_np(*geom["vertices"][sym], float(rec[k]), geom["sweeps"][sym], n=64))
                for k, sym in role_map.items()
            }
            keys = list(segs.keys())
            for i in range(4):
                for j in range(i + 1, 4):
                    g = segs_min_dist_np(*segs[keys[i]], *segs[keys[j]])
                    self.assertGreaterEqual(g, 4.0 - 1e-6, f"{pid} {keys[i]}-{keys[j]} gap={g:.3f}")

    def test_q13_uses_m_n_end_letters(self) -> None:
        import re
        from orthoflow_engine.geometry import format_given_summary, format_result_lines

        v = json.loads((PROBLEMS_DIR / "q13" / "verified.json").read_text(encoding="utf-8"))
        self.assertEqual(v["ends"], ["m", "n"])
        given_txt = format_given_summary(v)
        self.assertIn("M:", given_txt)
        self.assertNotIn("A:", given_txt)
        self.assertNotIn("B:", given_txt)
        res_txt = "\n".join(format_result_lines(v))
        self.assertNotIn("A:", res_txt)
        self.assertNotIn("B:", res_txt)
        q13_dir = REPO_ROOT / "scenes" / "phase_1_lines_and_points" / "ex4_q13"
        reports = sorted(q13_dir.glob("qc_report_*.json"))
        if reports:
            forbidden_re = re.compile(r"\b(a'|b'|a1'|b1'|a2'|b2'|a1|b1|a2|b2|a|b)\b|Locus of b|A:|B:")
            for rp in reports:
                if rp.name == "qc_report_pacing.json":
                    continue
                rep = json.loads(rp.read_text(encoding="utf-8"))
                self.assertIn("label_texts", rep, f"{rp.name} missing label_texts")
                for name, txt in rep["label_texts"].items():
                    if name in ("Given", "STEPS", "RESULT"):
                        self.assertNotRegex(txt, r"\b(a'|b'|a'b'|ab|a1'|b1'|a2'|b2')\b|Locus of b|\bA:|\bB:", f"{rp.name} {name}: {txt!r}")
                    elif name.startswith("Locus of "):
                        self.assertIn("Locus of n", name, f"{rp.name} locus name: {name!r}")
                        self.assertIn("Locusofn", txt.replace(" ", ""), f"{rp.name} locus text: {txt!r}")
                        self.assertNotIn("Locusofb", txt.replace(" ", ""), f"{rp.name} locus text: {txt!r}")
                    elif name in ("m'", "m", "n'", "n", "n1'", "n1", "n2'", "n2"):
                        self.assertEqual(txt, name)
                    else:
                        self.assertNotRegex(name, forbidden_re, f"{rp.name} label key: {name!r}")

    def test_masked_label_tier3_rules(self) -> None:
        from orthoflow_engine.qc import clipped_length_in_aabb, is_maskable_faint_stroke, validate_tight_cell_masks

        # Allowed faint 2H construction strokes
        for ok_key in ("proj_b1", "ref_ap", "compass_arc_0", "tl_cut_arc_tl_tv"):
            self.assertTrue(is_maskable_faint_stroke(ok_key), ok_key)
        # Forbidden strokes: thick/HB, XY, loci, dims, final views
        for bad_key in ("fv_hb", "tv_hb", "xy_line", "locus_bp", "locus_b", "FV_dim", "TL_tv_dim"):
            self.assertFalse(is_maskable_faint_stroke(bad_key), bad_key)
        # Pure Liang-Barsky clipped length inside [0,10] x [0,10]
        self.assertAlmostEqual(clipped_length_in_aabb(-5.0, 5.0, 15.0, 5.0, 0.0, 0.0, 10.0, 10.0), 10.0, places=6)
        self.assertAlmostEqual(clipped_length_in_aabb(0.0, 20.0, 10.0, 20.0, 0.0, 0.0, 10.0, 10.0), 0.0, places=6)
        # Mask validator rejects missing mask and forbidden stroke
        self.assertEqual(validate_tight_cell_masks([{"label": "n2'", "tier": 3, "has_mask": True, "masked_strokes": ["compass_arc_0"]}]), [])
        self.assertTrue(validate_tight_cell_masks([{"label": "n2'", "tier": 3, "has_mask": False, "masked_strokes": ["compass_arc_0"]}]))
        self.assertTrue(validate_tight_cell_masks([{"label": "n2'", "tier": 3, "has_mask": True, "masked_strokes": ["locus_bp"]}]))

    def test_given_card_q11_and_q17(self) -> None:
        from orthoflow_engine.geometry import format_given_summary

        v11 = json.loads((PROBLEMS_DIR / "q11" / "verified.json").read_text(encoding="utf-8"))
        g11 = format_given_summary(v11)
        self.assertIn("End proj = 60 mm", g11)
        self.assertIn("A: 10 mm below HP,", g11)
        self.assertIn("20 mm in front of VP", g11)
        self.assertIn("B: 60 mm behind VP", g11)
        self.assertNotIn("above HP", g11)
        v17 = json.loads((PROBLEMS_DIR / "q17" / "verified.json").read_text(encoding="utf-8"))
        g17 = format_given_summary(v17)
        self.assertIn("φ = 30° to VP", g17)
        self.assertIn("TV = 60 mm", g17)
        self.assertIn("B: 20 mm in front of VP", g17)

    def test_given_and_result_q09_and_q15(self) -> None:
        import re
        from orthoflow_engine.geometry import format_given_summary, format_result_lines

        v9 = json.loads((PROBLEMS_DIR / "q09" / "verified.json").read_text(encoding="utf-8"))
        self.assertEqual(v9["ends"], ["p", "q"])
        g9 = format_given_summary(v9)
        self.assertIn("End proj = 60 mm", g9)
        self.assertIn("P:", g9)
        self.assertIn("Q:", g9)
        self.assertNotIn("A:", g9)
        self.assertNotIn("B:", g9)
        r9 = "\n".join(format_result_lines(v9))
        self.assertNotIn("quadrant", r9)
        q9_dir = REPO_ROOT / "scenes" / "phase_1_lines_and_points" / "ex4_q09"
        for rp in sorted(q9_dir.glob("qc_report_*.json")):
            rep = json.loads(rp.read_text(encoding="utf-8"))
            for name, txt in rep.get("label_texts", {}).items():
                if name in ("Given", "STEPS", "RESULT"):
                    self.assertNotRegex(txt, r"\b(a'|b'|a'b'|ab|a1'|b1'|a2'|b2')\b|Locus of b|\bA:|\bB:", f"{rp.name} {name}: {txt!r}")
                elif name.startswith("Locus of "):
                    self.assertIn("Locus of q", name, f"{rp.name} locus name: {name!r}")
                else:
                    self.assertNotRegex(name, re.compile(r"\b(a'|b'|a1'|b1'|a2'|b2'|a1|b1|a2|b2|a|b)\b|Locus of b|A:|B:"), f"{rp.name} label key: {name!r}")

        v11 = json.loads((PROBLEMS_DIR / "q11" / "verified.json").read_text(encoding="utf-8"))
        self.assertIn("A in quadrant IV; B in quadrant III", format_result_lines(v11))

        v15 = json.loads((PROBLEMS_DIR / "q15" / "verified.json").read_text(encoding="utf-8"))
        g15 = format_given_summary(v15)
        self.assertIn("End proj = 70 mm", g15)
        self.assertIn("FV = 90 mm", g15)
        self.assertIn("θ = 30° to HP", g15)
        self.assertEqual(v15["quadrants"]["B"], "IV")

    def test_segment_tag_partner_margin_rule(self) -> None:
        from types import SimpleNamespace
        from orthoflow_engine.qc import check_segment_tag_association

        # Scale = 1.0 unit/mm for clean exact arithmetic
        # Own segment tl_tv at y=0, other segment tv_hb at y=6
        stroke_segments = {
            "tl_tv": ([(0.0, 0.0, 50.0, 0.0)], None),
            "tv_hb": ([(0.0, 6.0, 50.0, 6.0)], None),
        }
        # Tag at y=1.5 -> own=1.5, other=4.5, margin=3.0 >= 2.0 (PASS)
        mob_ok = SimpleNamespace(get_center=lambda: (25.0, 1.5, 0.0))
        self.assertEqual(
            check_segment_tag_association({}, [("TL_tv", mob_ok)], stroke_segments, lambda p: (p[0], p[1]), 1.0),
            [],
        )
        # Tag at y=2.5 -> own=2.5, other=3.5, margin=1.0 < 2.0 (FAIL)
        mob_bad = SimpleNamespace(get_center=lambda: (25.0, 2.5, 0.0))
        viol = check_segment_tag_association({}, [("TL_tv", mob_bad)], stroke_segments, lambda p: (p[0], p[1]), 1.0)
        self.assertEqual(len(viol), 1)
        self.assertEqual(viol[0]["reason"], "too_close_to_other_tagged_segment")
        self.assertAlmostEqual(float(viol[0]["margin_mm"]), 1.0, places=3)

    def test_slide_a_layout_formula(self) -> None:
        # Step 2 formula: rows=ceil(n/2), pitch=min(1.5, 6.88/rows), card_h=pitch-0.16, centre_y(i)=2.92-card_h/2-i*pitch
        for n, exp_pitch, exp_h, exp_y0 in (
            (8, 1.5, 1.34, 2.25),
            (10, 6.88 / 5, 6.88 / 5 - 0.16, 2.92 - (6.88 / 5 - 0.16) / 2),
        ):
            rows = (n + 1) // 2
            pitch = min(1.5, 6.88 / rows)
            card_h = pitch - 0.16
            y0 = 2.92 - card_h / 2
            y_last = y0 - (rows - 1) * pitch - card_h / 2
            self.assertAlmostEqual(pitch, exp_pitch, places=6)
            self.assertAlmostEqual(card_h, exp_h, places=6)
            self.assertAlmostEqual(y0, exp_y0, places=6)
            self.assertGreaterEqual(y_last, -4.0)

    def test_ex4_steps_json_covers_all_frames(self) -> None:
        steps_path = REPO_ROOT / "tools" / "step_text" / "ex4_steps.json"
        self.assertTrue(steps_path.is_file(), f"Missing {steps_path}")
        steps_all = json.loads(steps_path.read_text(encoding="utf-8"))
        for q_num in range(6, 18):
            q_key = f"q{q_num:02d}"
            verified = json.loads((PROBLEMS_DIR / q_key / "verified.json").read_text(encoding="utf-8"))
            self.assertIn(q_key, steps_all, f"{q_key} missing from ex4_steps.json")
            for fid in verified["frame_path"]:
                if fid == "B8":
                    continue
                self.assertIn(fid, steps_all[q_key], f"{q_key}[{fid}] missing from ex4_steps.json")
                txt = steps_all[q_key][fid]
                self.assertIsInstance(txt, str, f"{q_key}[{fid}] must be str")
                self.assertTrue(txt.strip(), f"{q_key}[{fid}] must be non-empty")

    def test_no_hardcoded_arial_in_engine_or_scenes(self) -> None:
        import ast

        hits = []
        for root in (REPO_ROOT / "orthoflow_engine", REPO_ROOT / "scenes"):
            for py_path in sorted(root.rglob("*.py")):
                tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
                for node in ast.walk(tree):
                    if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.strip().lower() == "arial":
                        hits.append(f"{py_path.relative_to(REPO_ROOT)}:{node.lineno}")
        self.assertEqual(hits, [], f"Hardcoded 'Arial' found: {hits}")

    def test_adtw_instruments_loads_svg_from_temp_copy(self) -> None:
        src = (REPO_ROOT / "scenes" / "assets" / "adtw_instruments.py").read_text(encoding="utf-8")
        self.assertIn("def _load_svg(", src)
        self.assertIn("tempfile.TemporaryDirectory(", src)
        self.assertNotIn('SVGMobject(str(ASSETS_DIR', src)

    def test_points_q03_result_lines_not_merged_and_dim_qc(self) -> None:
        from types import SimpleNamespace
        from orthoflow_engine.geometry import format_result_lines
        from orthoflow_engine.qc import check_aligned_dim_labels

        v3 = json.loads((PROBLEMS_DIR / "q03" / "verified.json").read_text(encoding="utf-8"))
        lines = format_result_lines(v3)
        self.assertEqual(lines, ["b': 25 mm above XY", "b: on XY", "B: on VP, between quadrants I and II"])
        # Valid vertical dim (90 deg, left of line, no crossing)
        ok_lbl = SimpleNamespace(
            get_center=lambda: (-4.0, 10.0, 0.0),
            _orthoflow_dim_is_vert=True,
            _orthoflow_dim_angle_deg=90.0,
            _orthoflow_dim_anchor=(0.0, 10.0),
            _orthoflow_dim_name="dim_a",
        )
        self.assertEqual(check_aligned_dim_labels([("dim_a", ok_lbl)], {"dim_a": ([(0.0, 0.0, 0.0, 20.0)], None)}), [])
        # Wrong rotation + wrong side + crossing stroke
        bad_lbl = SimpleNamespace(
            get_center=lambda: (4.0, 10.0, 0.0),
            _orthoflow_dim_is_vert=True,
            _orthoflow_dim_angle_deg=0.0,
            _orthoflow_dim_anchor=(0.0, 10.0),
            _orthoflow_dim_name="dim_a",
        )
        viols = check_aligned_dim_labels(
            [("dim_a", bad_lbl)],
            {"dim_a": ([(0.0, 0.0, 0.0, 20.0)], None), "blocker": ([(2.0, 0.0, 2.0, 20.0)], None)},
        )
        reasons = {v["reason"] for v in viols}
        self.assertIn("dim_rotation_mismatch", reasons)
        self.assertIn("vertical_dim_not_left_of_line", reasons)
        self.assertIn("stroke_between_dim_and_label", reasons)

    def test_pacing_tokens_and_beat_holds(self) -> None:
        from orthoflow_engine.tokens import beat_hold, load_tokens

        tok = load_tokens()
        sz = tok["layout"]["scene_z_order"]
        self.assertGreater(int(sz["cards"]), max(int(sz["protractor"]), int(sz["rim_compass"]), int(sz["roller"])))
        self.assertLess(int(sz["cards"]) + 1, int(sz["backdrop"]))
        self.assertEqual(beat_hold("INTRO_QUESTION", text="one two three"), 4.0)
        self.assertAlmostEqual(beat_hold("INTRO_QUESTION", text=" ".join(["w"] * 25)), 10.0)
        self.assertEqual(beat_hold("INTRO_QUESTION", text=" ".join(["w"] * 80)), 12.0)
        self.assertEqual(beat_hold("INTRO_GIVEN", text="short text"), 4.0)
        self.assertAlmostEqual(beat_hold("INTRO_GIVEN", text=" ".join(["w"] * 12)), 4.8)
        self.assertEqual(beat_hold("INTRO_GIVEN", text=" ".join(["w"] * 30)), 5.0)
        self.assertEqual(beat_hold("B1", text="one two"), 2.0)
        self.assertAlmostEqual(beat_hold("B1", text=" ".join(["w"] * 12)), 4.0)
        self.assertAlmostEqual(beat_hold("B1", text=" ".join(["w"] * 45)), 15.0)
        self.assertEqual(beat_hold("SLIDE_A", text="short summary"), 8.0)
        self.assertAlmostEqual(beat_hold("SLIDE_A", text=" ".join(["w"] * 48)), 12.0)
        self.assertEqual(beat_hold("SLIDE_A", text=" ".join(["w"] * 160)), 15.0)
        self.assertGreaterEqual(beat_hold("SLIDE_B"), 6.0)
        self.assertGreaterEqual(beat_hold("SLIDE_C"), 5.0)

    def test_ex5_q01_routing_and_pack(self) -> None:
        from orthoflow_engine.tokens import PLANE_ROUTES, validate_route
        from tools.push_review import resolve_pack_id
        from tools.render import resolve_pack
        from tools.verify_constraints import check_pack

        self.assertIn("PLANE_SIDE_HP", PLANE_ROUTES)
        info = validate_route("PLANE_SIDE_HP")
        self.assertEqual(info["kind"], "planes")
        self.assertTrue(info["implemented"])

        # ex5_q01 resolves to Ex.5; q01 alone stays Ex.4
        p_ex5 = resolve_pack("ex5_q01")
        p_ex4 = resolve_pack("q01")
        self.assertEqual(p_ex5, (REPO_ROOT / "problems" / "ex5" / "q01" / "verified.json").resolve())
        self.assertEqual(p_ex4, (REPO_ROOT / "problems" / "ex4" / "q01" / "verified.json").resolve())

        id5, tag5, vp5 = resolve_pack_id(REPO_ROOT, "ex5_q01")
        id4, tag4, vp4 = resolve_pack_id(REPO_ROOT, "q01")
        self.assertEqual((id5, tag5, vp5), ("ex5_q01", "q01", p_ex5))
        self.assertEqual((id4, tag4, vp4), ("ex4_q01", "q01", p_ex4))

        errs: list[str] = []
        check_pack(p_ex5, errs)
        self.assertEqual(errs, [])

        v5 = json.loads(p_ex5.read_text(encoding="utf-8"))
        steps5 = json.loads((REPO_ROOT / "tools" / "step_text" / "ex5_steps.json").read_text(encoding="utf-8"))
        self.assertEqual(len(v5["coordinates_mm_xy_relative"]), 27)
        for fid in v5["frame_path"]:
            self.assertIn(fid, steps5["q01"])
            self.assertTrue(steps5["q01"][fid].strip())

    def test_summary_pagination_and_stops(self) -> None:
        from orthoflow_engine.tokens import (
            load_tokens,
            paginate_summary_records,
            summary_page_max_for_exercise,
            summary_page_stop_name,
        )

        tok = load_tokens()
        self.assertEqual(int(tok["card_presets"]["summary_card"]["summary_page_max"]), 12)
        self.assertEqual(summary_page_max_for_exercise(None), 12)
        self.assertEqual(summary_page_max_for_exercise("Ex.4"), 12)
        self.assertEqual(summary_page_max_for_exercise("Ex.5"), 8)

        expected = {
            8: [8],
            12: [12],
            13: [7, 6],
            14: [7, 7],
            24: [12, 12],
            25: [9, 8, 8],
        }
        for n, exp_sizes in expected.items():
            recs = [(i + 1, f"Step {i + 1} description.") for i in range(n)]
            pages = paginate_summary_records(recs, exercise="Ex.4")
            self.assertEqual([len(p) for p in pages], exp_sizes, msg=f"n={n}")
            # Step numbers continue cleanly with no gaps or duplicates
            flat_nums = [num for p in pages for num, _ in p]
            self.assertEqual(flat_nums, list(range(1, n + 1)), msg=f"n={n}")
            stops = [summary_page_stop_name(i) for i in range(len(pages))]
            self.assertEqual(stops[0], "SLIDE_A")
            for idx in range(1, len(pages)):
                self.assertEqual(stops[idx], f"SLIDE_A{idx + 1}")

        # Ex.5 Q1 (11 steps) -> SLIDE_A (1-6), SLIDE_A2 (7-11)
        v5 = json.loads((REPO_ROOT / "problems" / "ex5" / "q01" / "verified.json").read_text(encoding="utf-8"))
        st5 = json.loads((REPO_ROOT / "tools" / "step_text" / "ex5_steps.json").read_text(encoding="utf-8"))["q01"]
        ex5_recs = [(i + 1, st5[str(s["id"])]) for i, s in enumerate(v5["steps"])]
        ex5_pages = paginate_summary_records(ex5_recs, exercise=v5.get("exercise"))
        self.assertEqual([len(p) for p in ex5_pages], [6, 5])
        self.assertEqual([num for num, _ in ex5_pages[0]], [1, 2, 3, 4, 5, 6])
        self.assertEqual([num for num, _ in ex5_pages[1]], [7, 8, 9, 10, 11])
        self.assertEqual([summary_page_stop_name(i) for i in range(len(ex5_pages))], ["SLIDE_A", "SLIDE_A2"])

    def test_paged_summary_cards_never_scale_below_one(self) -> None:
        from unittest.mock import patch

        from orthoflow_engine.geometry import register_bundled_fonts
        from orthoflow_engine.slides import play_ending_slides

        register_bundled_fonts()

        class _StubScene:
            def __init__(self) -> None:
                self.beats: list[str] = []

            def play(self, *args, **kwargs) -> None:
                pass

            def wait(self, *args, **kwargs) -> None:
                pass

            def remove(self, *args, **kwargs) -> None:
                pass

        class _StubMgr:
            def __init__(self, records: list[tuple[int, str]]) -> None:
                self.records = records
                self.total_steps = len(records)
                self.box = None
                self.content_mob = None

        v5 = json.loads((REPO_ROOT / "problems" / "ex5" / "q01" / "verified.json").read_text(encoding="utf-8"))
        st5 = json.loads((REPO_ROOT / "tools" / "step_text" / "ex5_steps.json").read_text(encoding="utf-8"))["q01"]
        ex5_recs = [(i + 1, st5[str(s["id"])]) for i, s in enumerate(v5["steps"])]
        sc = _StubScene()
        mgr = _StubMgr(ex5_recs)
        beats: list[str] = []
        # Verify real Ex.5 Q1 paged slides succeed without any text scaling below 1.0
        with patch("orthoflow_engine.slides.make_text", wraps=__import__("orthoflow_engine.geometry", fromlist=["make_text"]).make_text):
            play_ending_slides(sc, v5, mgr, "SLIDE_A2", lambda name, *a: beats.append(name))
        self.assertEqual(beats, ["SLIDE_A", "SLIDE_A2"])

        # Verify overflowing text on a paged slide raises instead of silently scaling below 1.0
        bad_recs = [(1, " ".join(["overflow"] * 40)), *ex5_recs[1:]]
        with self.assertRaisesRegex(ValueError, "overflowed without scaling"):
            play_ending_slides(_StubScene(), v5, _StubMgr(bad_recs), "SLIDE_A2", lambda *a: None)

    def test_fitted_roller_length_and_compass_transfer_pack(self) -> None:
        import math
        from orthoflow_engine.tokens import fitted_roller_length_mm

        self.assertEqual(fitted_roller_length_mm(9.0), 60.0)
        self.assertEqual(fitted_roller_length_mm(30.0), 60.0)
        self.assertEqual(fitted_roller_length_mm(46.0), 60.0)
        self.assertEqual(fitted_roller_length_mm(46.17), 70.0)
        self.assertEqual(fitted_roller_length_mm(70.0), 90.0)
        self.assertEqual(fitted_roller_length_mm(183.0), 200.0)

        v5 = json.loads((REPO_ROOT / "problems" / "ex5" / "q01" / "verified.json").read_text(encoding="utf-8"))
        prev_keep_radius = None
        measured_count = 0
        kept_reuse_count = 0
        for s in v5["steps"]:
            for a in s["actions"]:
                if a["op"] != "arc":
                    prev_keep_radius = None
                    continue
                r = float(a["radius"])
                m = a.get("measure")
                if m is not None:
                    opening = math.hypot(float(m["to"][0]) - float(m["from"][0]), float(m["to"][1]) - float(m["from"][1]))
                    self.assertLessEqual(abs(opening - r), 0.05, msg=f"{s['id']} {a['name']}")
                    measured_count += 1
                if prev_keep_radius is not None:
                    self.assertLessEqual(abs(prev_keep_radius - r), 0.05, msg=f"{s['id']} {a['name']} keep_open mismatch")
                    kept_reuse_count += 1
                prev_keep_radius = r if a.get("keep_open") else None
        self.assertGreater(measured_count, 0)
        self.assertGreater(kept_reuse_count, 0)

    def test_ex5_q02_routing_and_pack(self) -> None:
        import math
        from orthoflow_engine.tokens import PLANE_ROUTES, paginate_summary_records, summary_page_stop_name, validate_route
        from tools.push_review import resolve_pack_id
        from tools.render import resolve_pack
        from tools.verify_constraints import check_pack

        self.assertIn("PLANE_BASE_PARALLEL_VP", PLANE_ROUTES)
        info = validate_route("PLANE_BASE_PARALLEL_VP")
        self.assertEqual(info["kind"], "planes")
        self.assertTrue(info["implemented"])

        p_ex5 = resolve_pack("ex5_q02")
        p_ex4 = resolve_pack("q02")
        self.assertEqual(p_ex5, (REPO_ROOT / "problems" / "ex5" / "q02" / "verified.json").resolve())
        self.assertEqual(p_ex4, (REPO_ROOT / "problems" / "ex4" / "q02" / "verified.json").resolve())
        self.assertEqual(resolve_pack_id(REPO_ROOT, "ex5_q02"), ("ex5_q02", "q02", p_ex5))
        self.assertEqual(resolve_pack_id(REPO_ROOT, "q02"), ("ex4_q02", "q02", p_ex4))

        errs: list[str] = []
        check_pack(p_ex5, errs)
        self.assertEqual(errs, [])

        v = json.loads(p_ex5.read_text(encoding="utf-8"))
        steps_all = json.loads((REPO_ROOT / "tools" / "step_text" / "ex5_steps.json").read_text(encoding="utf-8"))
        self.assertEqual(len(v["coordinates_mm_xy_relative"]), 16)
        for fid in v["frame_path"]:
            self.assertIn(fid, steps_all["q02"])
            self.assertTrue(steps_all["q02"][fid].strip())

        # Verify 11 steps paginate into SLIDE_A (1-6) and SLIDE_A2 (7-11)
        recs = [(i + 1, steps_all["q02"][str(s["id"])]) for i, s in enumerate(v["steps"])]
        pages = paginate_summary_records(recs, exercise=v.get("exercise"))
        self.assertEqual([len(p) for p in pages], [6, 5])
        self.assertEqual([summary_page_stop_name(i) for i in range(len(pages))], ["SLIDE_A", "SLIDE_A2"])

        # Verify all compass transfer arcs match opening == radius (<= 0.05 mm)
        prev_keep_radius = None
        for s in v["steps"]:
            for a in s["actions"]:
                if a["op"] != "arc":
                    prev_keep_radius = None
                    continue
                r = float(a["radius"])
                m = a.get("measure")
                if m is not None:
                    opening = math.hypot(float(m["to"][0]) - float(m["from"][0]), float(m["to"][1]) - float(m["from"][1]))
                    self.assertLessEqual(abs(opening - r), 0.05, msg=f"{s['id']} {a['name']}")
                if prev_keep_radius is not None:
                    self.assertLessEqual(abs(prev_keep_radius - r), 0.05, msg=f"{s['id']} {a['name']}")
                prev_keep_radius = r if a.get("keep_open") else None


if __name__ == "__main__":
    unittest.main()
