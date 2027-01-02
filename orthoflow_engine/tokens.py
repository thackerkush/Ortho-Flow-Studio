"""Token, render profile, route registry, and beat-hold loader for OrthoFlow."""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
CORE_DIR = REPO_ROOT / ".agent" / "skills" / "orthoflow" / "core"
TOKENS_PATH = CORE_DIR / "style_tokens.json"
PROFILES_PATH = CORE_DIR / "render_profiles.json"
ARC_RADII_PATH = CORE_DIR / "arc_radii.json"

SUPPORTED_ROUTES: dict[str, dict[str, Any]] = {
    "TL_THETA_PHI": {"implemented": True, "problems": ["Q6", "Q12"]},
    "TL_TV_FV": {"implemented": True, "problems": ["Q7"]},
    "TL_FV_BZ": {"implemented": True, "problems": ["Q8"]},
    "ENDPROJ_POS": {"implemented": True, "problems": ["Q9"]},
    "TL_THETA_BETA": {"implemented": True, "problems": ["Q10"]},
    "ENDPROJ_PHI": {"implemented": True, "problems": ["Q11"]},
    "ALPHA_BETA_FV": {"implemented": True, "problems": ["Q13"]},
    "TV_THETA_PHI": {"implemented": True, "problems": ["Q14"]},
    "ENDPROJ_FV_THETA": {"implemented": True, "problems": ["Q15"]},
    "TL_FV_ALPHA": {"implemented": True, "problems": ["Q16"]},
    "PHI_TV_BY": {"implemented": True, "problems": ["Q17"]},
}
POINT_ROUTES: tuple[str, ...] = ("POINTS",)
PLANE_ROUTES: tuple[str, ...] = (
    "PLANE_SIDE_HP",
    "PLANE_BASE_PARALLEL_VP",
    "PLANE_CORNER_VP",
    "PLANE_EDGE_VP",
    "PLANE_RHOMBUS_VP",
    "PLANE_RECT_HP",
    "PLANE_SIDE_HP_Z",
    "PLANE_CORNER_HP_DIAG",
    "PLANE_CIRCLE_ELLIPSE",
    "PLANE_SETSQUARE_VP",
    "PLANE_CORNER_HP_ANGLE",
    "PLANE_SETSQUARE_HP",
    "PLANE_EXTRA_TRUE_SHAPE",
    "PLANE_EXTRA_HEX_DIAG",
    "PLANE_EXTRA_PENT_CORNER",
    "PLANE_EXTRA_CIRCLE_AB",
    "LINE_ACTION",
)
IMPLEMENTED_ROUTES = tuple(k for k, v in SUPPORTED_ROUTES.items() if v["implemented"])


def format_question_label(question: Any) -> str:
    """Format problem question label cleanly for cards: 'Q3(a)', 'Q1', 'Extra 1' (never 'Qe03'/'QExtra 1')."""
    import re as _re
    s = str(question).strip()
    if _re.fullmatch(r"extra\s+\d+", s, _re.IGNORECASE):
        return f"Extra {int(_re.findall(r'\d+', s)[0])}"
    m = _re.fullmatch(r"[Ee]0*(\d+)", s)
    if m:
        return f"Extra {int(m.group(1))}"
    return f"Q{s}"


def problem_tag(verified: dict[str, Any]) -> str:
    """Return short file/step tag for any pack: q01, q03a, q05b, e01, etc."""
    if verified.get("tag"):
        return str(verified["tag"])
    q = verified.get("question")
    if isinstance(q, int) or (isinstance(q, str) and q.isdigit()):
        return f"q{int(q):02d}"
    pid = str(verified.get("id", ""))
    return pid.split("_", 1)[1] if "_" in pid else pid


@lru_cache(maxsize=1)
def load_tokens() -> dict[str, Any]:
    """Load and cache `.agent/skills/orthoflow/core/style_tokens.json`."""
    return json.loads(TOKENS_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_profiles() -> dict[str, Any]:
    """Load and cache `.agent/skills/orthoflow/core/render_profiles.json`."""
    return json.loads(PROFILES_PATH.read_text(encoding="utf-8"))


def load_arc_radii() -> dict[str, Any]:
    """Load precomputed per-problem arc radii from `.agent/skills/orthoflow/core/arc_radii.json`."""
    if not ARC_RADII_PATH.exists():
        raise FileNotFoundError(f"Missing {ARC_RADII_PATH}; run tools/solve_arcs.py first.")
    return json.loads(ARC_RADII_PATH.read_text(encoding="utf-8"))


def validate_route(route: str) -> dict[str, Any]:
    """Validate a problem route against supported routes; raise with supported list if unknown."""
    if route in POINT_ROUTES:
        return {"implemented": True, "kind": "points", "problems": ["Q1", "Q2", "Q3", "Q4", "Q5"]}
    if route in PLANE_ROUTES:
        return {"implemented": True, "kind": "planes", "problems": ["Ex.5 Q1"]}
    if route not in SUPPORTED_ROUTES:
        supported = ", ".join(SUPPORTED_ROUTES.keys())
        raise ValueError(f"Unknown route {route!r}. Supported routes: {supported}")
    info = SUPPORTED_ROUTES[route]
    if not info["implemented"]:
        impl = ", ".join(IMPLEMENTED_ROUTES)
        raise NotImplementedError(
            f"Route {route!r} is PENDING in Ex4LineScene (see docs/frames_extension.md). "
            f"Implemented routes: {impl}"
        )
    return info


def count_words(text: str | None) -> int:
    """Count whitespace-separated words for reading-hold pacing calculations."""
    return len((text or "").split())


def beat_hold(beat_id: str, segment_length: float | None = None, text: str | None = None) -> float:
    """Return the reading wait hold (seconds) for a beat from `style_tokens.json`.

    Formulae (tokens -> `timings.reading_holds`, no per-question hardcodes):
      - Question intro card: `min(intro_question_max_s, max(intro_min_s, words / intro_wps))`
      - GIVEN intro card: `min(intro_given_max_s, max(intro_min_s, words / intro_wps))`
      - Each step frame: `max(step_min_s, step_words / step_wps)`
      - Step summary slide (`SLIDE_A`): `min(slide_a_max_s, max(slide_a_min_s, total_words / slide_a_wps))`
      - GIVEN & RESULT slide (`SLIDE_B`): at least `slide_b_min_s`
      - Final figure (`SLIDE_C`): at least `slide_c_min_s`

    Future (voiceover): `max(min_hold, segment_length + 0.5)` when audio sync is enabled.
    """
    rh = load_tokens()["timings"]["reading_holds"]
    words = count_words(text)
    if beat_id == "INTRO_QUESTION":
        min_hold = min(float(rh["intro_question_max_s"]), max(float(rh["intro_min_s"]), words / float(rh["intro_wps"])))
    elif beat_id == "INTRO_GIVEN":
        min_hold = min(float(rh["intro_given_max_s"]), max(float(rh["intro_min_s"]), words / float(rh["intro_wps"])))
    elif beat_id == "SLIDE_A":
        min_hold = min(float(rh["slide_a_max_s"]), max(float(rh["slide_a_min_s"]), words / float(rh["slide_a_wps"])))
    elif beat_id == "SLIDE_B":
        min_hold = float(rh["slide_b_min_s"])
    elif beat_id == "SLIDE_C":
        min_hold = float(rh["slide_c_min_s"])
    else:
        min_hold = max(float(rh["step_min_s"]), words / float(rh["step_wps"]))
    _ = segment_length  # Reserved for future voiceover sync in docs/ROADMAP.md
    return round(min_hold, 3)


ANGLE_KEY_TO_SYMBOL: dict[str, str] = {"theta": "θ", "phi": "φ", "alpha": "α", "beta": "β"}
ANGLE_SYMBOL_TO_KEY: dict[str, str] = {sym: key for key, sym in ANGLE_KEY_TO_SYMBOL.items()}


def is_angle_given(verified: dict[str, Any], angle: str) -> bool:
    """Return True iff `angle` (key or symbol) is explicitly given in `verified['given']`."""
    key = ANGLE_SYMBOL_TO_KEY.get(angle, angle)
    return key in (verified.get("given") or {})


def angle_label_text(verified: dict[str, Any], angle: str) -> str:
    """Return '=value' form iff the angle is given in `verified['given']`, else symbol only."""
    key = ANGLE_SYMBOL_TO_KEY.get(angle, angle)
    sym = ANGLE_KEY_TO_SYMBOL[key]
    if is_angle_given(verified, key):
        val = float(verified["derived"][key])
        return f"{sym}={val:g}°"
    return sym


def summary_page_max_for_exercise(exercise: str | None = None) -> int:
    """Return configured summary_page_max for an exercise (default 12, Ex.5 = 8)."""
    sc = load_tokens()["card_presets"]["summary_card"]
    by_ex = sc.get("summary_page_max_by_exercise") or {}
    if exercise and exercise in by_ex:
        return int(by_ex[exercise])
    return int(sc.get("summary_page_max", 12))


def paginate_summary_records(
    records: list[tuple[int, str]],
    page_max: int | None = None,
    exercise: str | None = None,
) -> list[list[tuple[int, str]]]:
    """Split summary step records into `ceil(n / page_max)` pages as evenly as possible."""
    if page_max is None:
        page_max = summary_page_max_for_exercise(exercise)
    n = len(records)
    if n <= page_max:
        return [list(records)]
    n_pages = math.ceil(n / page_max)
    base, rem = divmod(n, n_pages)
    pages: list[list[tuple[int, str]]] = []
    idx = 0
    for p_i in range(n_pages):
        sz = base + (1 if p_i < rem else 0)
        pages.append(list(records[idx : idx + sz]))
        idx += sz
    return pages


def summary_page_stop_name(page_index: int) -> str:
    """Return stop id for 0-indexed summary page: SLIDE_A, SLIDE_A2, SLIDE_A3, ..."""
    return "SLIDE_A" if page_index == 0 else f"SLIDE_A{page_index + 1}"


def fitted_roller_length_mm(line_len_mm: float) -> float:
    """Fitted roller length: max(60, ceil((line_len + 14) / 10) * 10) mm."""
    raw = math.ceil((float(line_len_mm) + 14.0 - 1e-9) / 10.0) * 10
    return float(max(60, int(raw)))


def ex5_index_sort_key(entry: dict[str, Any]) -> tuple[int, int, str, str]:
    """Canonical sort key for problems/ex5/_index.json regardless of solver run order."""
    import re as _re

    q = str(entry.get("question", "")).strip()
    eid = str(entry.get("id", ""))
    m_q = _re.match(r"^(\d+)([ab]?|\([ab]\))?$", q)
    if m_q:
        part = (m_q.group(2) or "").strip("()").lower()
        return (0, int(m_q.group(1)), part, eid)
    m_e = _re.match(r"^(?:extra\s*|e)0*(\d+)$", q, _re.IGNORECASE)
    if m_e:
        return (1, int(m_e.group(1)), "", eid)
    return (2, 0, q, eid)
