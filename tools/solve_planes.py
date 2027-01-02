#!/usr/bin/env python3
"""Ex.5 projection-of-planes pack generator. Pack-owned: do not edit in Antigravity.

First Angle, mm, XY-relative (+y above XY). Writes verified.json, spec.md, ref.png,
_index.json and tools/step_text/ex5_steps.json. Routes: PLANE_SIDE_HP, PLANE_BASE_PARALLEL_VP.
"""
import argparse, json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
SCALE, ORIGIN = 0.056, [-6.25, 0.10]
COL = {"a": "#16A34A", "b": "#0284C7", "c": "#D81B60", "d": "#D97706", "e": "#7C3AED", "O": "#D97706"}
CH_W, PRIME_W, LBL_H, DOT_R = 2.35, 0.95, 3.3, 1.05   # mm at SCALE, measured with Manim 0.22.1

K = 1.0   # label-size factor: 0.056 / layout scale

def R2(p): return [round(p[0], 2) + 0.0, round(p[1], 2) + 0.0]
def polar(c, r, deg): return [c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg))]
def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def ang(a, b): return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

def line(name, a, b, cls="two_h", tool="roller"):
    return {"op": "line", "name": name, "from": R2(a), "to": R2(b), "class": cls, "tool": tool}
def dot(name, at): return {"op": "dot", "name": name, "label": name, "at": R2(at), "color": COL[name[0]]}
def arc(name, c, r, mid, half=7, measure=None, keep_open=False):
    assert measure is None or abs(dist(*measure) - r) < 1e-6, f"{name}: measured length differs from radius"
    extra = {} if measure is None else {"measure": {"from": R2(measure[0]), "to": R2(measure[1])}, "keep_open": keep_open}
    return {**extra, "op": "arc", "name": name, "centre": R2(c), "radius": round(r, 2),
            "start_deg": round(mid - half, 2), "end_deg": round(mid + half, 2), "class": "two_h", "tool": "compass"}
def protractor(name, v, s, e): return {"op": "protractor", "name": name, "vertex": R2(v), "start_deg": s, "end_deg": e}
def angle(key, v, s, e, r, text):
    return {"op": "angle", "name": key, "vertex": R2(v), "start_deg": s, "end_deg": e, "radius": r, "text": text}
def darken(name, pts, closed=True): return {"op": "darken", "name": name, "points": [R2(p) for p in pts], "closed": closed}

def build(g, qtext):
    s, th, ph, n = g["side"], g["theta"], g["phi"], g["sides"]
    assert n == 5, "PLANE_SIDE_HP is verified for the pentagon only"
    x1, x2, x3 = g["stage_x"]
    # Stage 1: true shape flat on HP, side ae perpendicular to VP
    a = [x1, -g["stage1_a_y"]]; e = [x1, a[1] - s]
    b = polar(a, s, 18); d = polar(e, s, -18); c = polar(b, s, -54)
    T1 = dict(a=a, b=b, c=c, d=d, e=e)
    # Stage 2: tilt about ae by theta
    ct, st = math.cos(math.radians(th)), math.sin(math.radians(th))
    F2 = {k: [x2 + (p[0] - x1) * ct, (p[0] - x1) * st] for k, p in T1.items()}
    T2 = {k: [F2[k][0], T1[k][1]] for k in T1}
    # Stage 3: turn the stage 2 TV so ae makes phi with XY
    rot = math.radians(90 - ph)
    rel = {}
    for k, p in T2.items():
        u, v = p[0] - T2["a"][0], p[1] - T2["a"][1]
        rel[k] = [u * math.cos(rot) - v * math.sin(rot), u * math.sin(rot) + v * math.cos(rot)]
    ay = -g["stage3_min_front"] - max(p[1] for p in rel.values())
    T3 = {k: [x3 + p[0], ay + p[1]] for k, p in rel.items()}
    F3 = {k: [T3[k][0], F2[k][1]] for k in T3}
    O = [x3 + ay / math.tan(math.radians(ph)), 0]

    A1, B1, C1 = F2["a"], F2["b"], F2["c"]
    xyl, xyr = [-9.5, 0], [173.5, 0]
    steps = []
    steps.append(("B1", "Draw the reference line XY and mark X and Y.",
        [line("XY", xyl, xyr, "xy"), {"op": "text", "name": "X", "text": "X", "at": [-13, 0]},
         {"op": "text", "name": "Y", "text": "Y", "at": [177, 0]}]))
    steps.append(("P1", "Assume the plane flat on HP with ae perpendicular to VP. Below XY, draw ae = 30 mm.",
        [line("s1_ae", a, e), dot("a", a), dot("e", e),
         line("ext_a", a, [x1 - 9, a[1]]), line("ext_e", e, [x1 - 9, e[1]]),
         {"op": "dim", "name": "dim_ae", "from": [x1 - 7, a[1]], "to": [x1 - 7, e[1]], "text": str(s), "align": "aligned"}]))
    steps.append(("P2", "At a and e, set 108° with the protractor. Mark b and d, 30 mm away.",
        [protractor("p_a", a, -90, 18), line("s1_ab", a, b), dot("b", b),
         protractor("p_e", e, 90, -18), line("s1_ed", e, d), dot("d", d)]))
    steps.append(("P3", "From b and d, cut 30 mm arcs to locate c. Join and darken the true shape abcde.",
        [arc("s1_arc_b", b, s, -54, measure=(a, e), keep_open=True), arc("s1_arc_d", d, s, 54, measure=(a, e)), dot("c", c),
         line("s1_bc", b, c), line("s1_dc", d, c), darken("s1_tv", [a, b, c, d, e])]))
    steps.append(("P4", "Project up to XY to get a'e', b'd' and c'. This front view lies on XY; darken it.",
        [line("p1_ae", e, [x1, 7]), line("p1_bd", d, [b[0], 7]), line("p1_c", c, [c[0], 7]),
         dot("a'e'", [a[0], 0]), dot("b'd'", [b[0], 0]), dot("c'", [c[0], 0]),
         darken("s1_fv", [[x1, 0], [c[0], 0]], False)]))
    ab, ac = dist(A1, B1), dist(A1, C1)
    steps.append(("P5", "Stage 2: mark a1'e1' on XY and draw a 45° line. Cut a'b' and a'c' from stage 1 to get b1'd1', c1'. Darken.",
        [dot("a1'e1'", A1), protractor("p_theta", A1, 0, th), line("s2_tilt", A1, polar(A1, ac + 5, th)),
         arc("s2_arc_b", A1, ab, th, measure=([a[0], 0], [b[0], 0])),
         arc("s2_arc_c", A1, ac, th, measure=([a[0], 0], [c[0], 0])),
         dot("b1'd1'", B1), dot("c1'", C1), darken("s2_fv", [A1, C1], False),
         angle("theta", A1, 0, th, 6, f"θ={th}°")]))
    steps.append(("P6", "Drop projectors from stage 2 and draw horizontals from stage 1. Join and darken a1b1c1d1e1.",
        [line("p2_ae", A1, T2["e"]), line("p2_bd", B1, T2["d"]), line("p2_c", C1, T2["c"])] +
        [line(f"h12_{k}", T1[k], T2[k]) for k in "abcde"] +
        [dot(k + "1", T2[k]) for k in "abcde"] + [darken("s2_tv", [T2[k] for k in "abcde"])]))
    steps.append(("P7", "Stage 3: from point O on XY, draw a line at 60° to XY. Mark a2 and e2 on it, 30 mm apart.",
        [dot("O", O), protractor("p_phi", O, 0, -ph), line("s3_ref", O, polar(O, dist(O, T3["e"]) + 6, -ph)),
         dot("a2", T3["a"]), arc("s3_arc_e", T3["a"], s, -ph, measure=(T2["a"], T2["e"])), dot("e2", T3["e"]),
         angle("phi", O, -ph, 0, 6, f"φ={ph}°")]))
    acts, radii = [], {k + "2": {b + "2": round(dist(T2[b], T2[k]), 2) for b in "ae"} for k in "bcd"}
    def cut(k, base, src, keep):   # arc for k2 from base2, opening measured on stage 2 TV a1-src
        return arc(f"s3_arc_{k}_{base}", T3[base], dist(T2[base], T2[k]), ang(T3[base], T3[k]),
                   measure=(T2["a"], T2[src]), keep_open=keep)
    acts = [cut("b", "a", "b", True), cut("d", "e", "b", False),        # opening a1b1
            cut("d", "a", "d", True), cut("b", "e", "d", False),        # opening a1d1
            dot("b2", T3["b"]), dot("d2", T3["d"]),
            cut("c", "a", "c", True), cut("c", "e", "c", False),        # opening a1c1
            dot("c2", T3["c"])]
    acts.append(darken("s3_tv", [T3[k] for k in "abcde"]))
    steps.append(("P8", "From a2 and e2, cut arcs equal to the stage 2 top view distances. Join and darken a2b2c2d2e2.", acts))
    steps.append(("P9", "Project up from stage 3 and across from stage 2 to mark a2' to e2'.",
        [line(f"p3_{k}", T3[k], [T3[k][0], F3[k][1] + 6]) for k in "abcde"] +
        [line("h23_bd", B1, [F3["d"][0] + 4, B1[1]]), line("h23_c", C1, [F3["c"][0] + 4, C1[1]])] +
        [dot(k + "2'", F3[k]) for k in "abcde"]))
    steps.append(("B7", "Join and darken a2'b2'c2'd2'e2'. Edge a2'e2' lies on XY because side ae is in HP.",
        [darken("s3_fv", [F3[k] for k in "abcde"])]))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    place_labels(steps)

    # independent checks: 3D true shape and both inclinations
    P = {k: (T3[k][0], -T3[k][1], F3[k][1]) for k in T3}
    sides = [math.dist(P[p], P[q]) for p, q in ("ab", "bc", "cd", "de", "ea")]
    u = [P["b"][i] - P["a"][i] for i in range(3)]; v = [P["e"][i] - P["a"][i] for i in range(3)]
    nz = u[0] * v[1] - u[1] * v[0]
    nrm = math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], nz)
    checks = {"sides_30": all(abs(x - s) < 1e-6 for x in sides),
              "plane_to_HP": abs(math.degrees(math.acos(abs(nz) / nrm)) - th) < 1e-6,
              "ae_to_VP": abs(abs(ang(T3["a"], T3["e"])) - ph) < 1e-6,
              "ae_in_HP": abs(P["a"][2]) < 1e-9 and abs(P["e"][2]) < 1e-9,
              "all_in_first_quadrant": all(p[1] > 0 and p[2] > -1e-9 for p in P.values())}
    checks["pass"] = all(checks.values())
    q = g["q"]
    v = {"schema_version": "1.0", "id": f"ex5_q{q:02d}", "exercise": "Ex.5", "question": q, "kind": "planes",
         "route": g["route"], "title": f"Projections of planes, Q{q}", "title_suffix": "Projection of Planes",
         "status": "AWAITING_FACULTY_CONFIRM", "projection": "first_angle", "units": "mm", "problem_text": qtext,
         "given": {"side": s, "theta": th, "phi": ph},
         "given_lines": [f"Pentagon, side = {s} mm", "Side AE in HP", f"AE at {ph}° to VP", f"Plane at {th}° to HP"],
         "derived": {"theta": th, "phi": ph}, "stage3_arc_radii": radii,
         "coordinates_mm_xy_relative": coords,
         "result_lines": [f"FV: a2'b2'c2'd2'e2'", "TV: a2b2c2d2e2", f"AE in HP, {ph}° to VP", f"Plane {th}° to HP"],
         "frame_path": [i for i, _, _ in steps], "steps": [{"id": i, "actions": al} for i, _, al in steps],
         "layout": {"scale_units_per_mm_max": SCALE, "origin_units": ORIGIN,
                    "extent_mm": {"xmin": -15, "xmax": 179, "ymin": -70, "ymax": 42}},
         "faculty_sheet": {"status": "MATCH", "note": g["sheet_note"]},
         "tolerance": {"mm": 0.1, "deg": 0.1}, "checks": checks}
    return v, {i: t for i, t, _ in steps}

def build_base_vp(g, qtext):
    """Q2: isosceles plate, base AB parallel to VP, front view equilateral, AB at theta to HP."""
    s, alt, fr, th, h0 = g["base"], g["altitude"], g["front"], g["theta"], g["rest_height"]
    x1, x2, x3 = g["stage_x"]
    eq = s * math.sqrt(3) / 2                       # hidden check values only
    depth = math.sqrt(alt ** 2 - eq ** 2)
    phi = math.degrees(math.acos(eq / alt))
    ym = h0 + s / 2
    A, B, M, C = [x1, h0 + s], [x1, h0], [x1, ym], [x1 + alt, ym]
    A1, B1, C1 = [x2, h0 + s], [x2, h0], [x2 + eq, ym]
    P1, Q1 = [x2, -fr], [x2 + eq, -fr - depth]      # a1b1, c1
    u = (math.cos(math.radians(th)), math.sin(math.radians(th)))
    B2 = [x3, h0]
    O3 = [x3 - h0 * u[0] / u[1], 0]                 # where the 70° line meets XY
    A2 = [x3 + s * u[0], h0 + s * u[1]]
    C2 = [(A2[0] + B2[0]) / 2 + eq * u[1], (A2[1] + B2[1]) / 2 - eq * u[0]]
    a2, b2, c2 = [A2[0], -fr], [B2[0], -fr], [C2[0], -fr - depth]
    ybot = -fr - depth - 5
    xl, xr = -9.5, c2[0] + 7
    top = A[1] + 6

    steps = []
    steps.append(("B1", "Draw the reference line XY and mark X and Y.",
        [line("XY", [xl, 0], [xr + 1, 0], "xy"), {"op": "text", "name": "X", "text": "X", "at": [xl - 4.3, 0]},
         {"op": "text", "name": "Y", "text": "Y", "at": [round(xr + 5.3, 2), 0]}]))
    steps.append(("P1", "Assume the plate parallel to VP with AB vertical. Above XY, draw a'b' = 40 mm.",
        [line("s1_ab", B, A), dot("a'", A), dot("b'", B),
         line("ext_a40", A, [x1 - 9, A[1]]), line("ext_b40", B, [x1 - 9, B[1]]),
         {"op": "dim", "name": "dim_base", "from": [x1 - 7, B[1]], "to": [x1 - 7, A[1]], "text": str(s), "align": "aligned"}]))
    steps.append(("P2", "From the midpoint of a'b', draw the 55 mm altitude to c'. Join and darken a'b'c'.",
        [line("s1_alt", M, C), dot("c'", C), line("s1_ac", A, C), line("s1_bc", B, C),
         darken("s1_fv", [A, B, C]), line("ext_m55", A, [x1, top + 2]), line("ext_c55", C, [C[0], top + 2]),
         {"op": "dim", "name": "dim_alt", "from": [x1, top], "to": [C[0], top], "text": str(alt), "align": "aligned"}]))
    steps.append(("P3", "Project down to a line 20 mm below XY to get ab and c. Darken this top view.",
        [line("locus_20", [x1 - 9, -fr], [xr, -fr]), line("p3_ab", B, [x1, -fr - 4]), line("p3_c", C, [C[0], -fr - 4]),
         dot("ab", [x1, -fr]), dot("c", [C[0], -fr]), darken("s1_tv", [[x1, -fr], [C[0], -fr]], False),
         {"op": "dim", "name": "dim_front", "from": [x1 - 7, -fr], "to": [x1 - 7, 0], "text": str(fr), "align": "aligned"}]))
    steps.append(("P4", "Stage 2: redraw a1'b1'. Cut 40 mm arcs from both ends to get c1'. Darken the triangle.",
        [line("h12_a", A, A1), line("h12_b", B, B1), line("s2_ab", B1, A1), dot("a1'", A1), dot("b1'", B1),
         arc("s2_arc_a", A1, s, ang(A1, C1), measure=(A1, B1), keep_open=True),
         arc("s2_arc_b", B1, s, ang(B1, C1), measure=(A1, B1)), dot("c1'", C1),
         line("s2_ac", A1, C1), line("s2_bc", B1, C1), darken("s2_fv", [A1, B1, C1])]))
    steps.append(("P5", "Project a1'b1' and c1' down. From a1b1, cut an arc of 55 mm (the altitude) to get c1.",
        [line("p5_ab", B1, [x2, -fr - 4]), dot("a1b1", P1), line("p5_c", C1, [C1[0], ybot]),
         arc("s2_arc_alt", P1, alt, -phi, measure=(C, M)), dot("c1", Q1)]))
    steps.append(("P6", "Join and darken a1b1c1. Measure its angle with XY: about 51°.",
        [line("s2_tv_line", P1, Q1), darken("s2_tv", [P1, Q1], False),
         protractor("p_phi", P1, 0, round(-phi, 2)), angle("phi", P1, round(-phi, 2), 0, 7, "φ")]))
    steps.append(("P7", "Stage 3: draw a line at 70° to XY. Mark b2' and a2' on it, 40 mm apart.",
        [protractor("p_theta", O3, 0, th), line("s3_line", O3, polar(O3, h0 / u[1] + s + 6, th)),
         line("h23_b", B1, B2), dot("b2'", B2),
         arc("s3_arc_len", B2, s, th, measure=(A1, B1)), dot("a2'", A2),
         angle("theta", O3, 0, th, 21, f"θ={th}°")]))
    steps.append(("P8", "From a2' and b2', cut 40 mm arcs to get c2'. Join and darken a2'b2'c2'.",
        [arc("s3_arc_a", A2, s, ang(A2, C2), measure=(A2, B2), keep_open=True),
         arc("s3_arc_b", B2, s, ang(B2, C2), measure=(A2, B2)), dot("c2'", C2),
         line("s3_ac", A2, C2), line("s3_bc", B2, C2), darken("s3_fv", [A2, B2, C2])]))
    steps.append(("P9", "Project down from stage 3 and across from stage 2 to get a2, b2 and c2.",
        [line("p3_b", B2, [x3, -fr - 4]), line("p3_a", A2, [A2[0], -fr - 4]), line("p3_c2", C2, [C2[0], ybot]),
         line("h23_c", Q1, [xr, Q1[1]]), dot("b2", b2), dot("a2", a2), dot("c2", c2)]))
    steps.append(("B7", "Join and darken a2b2c2. This is the required top view.",
        [darken("s3_tv", [b2, a2, c2])]))

    coords = {o["name"]: o["at"] for _, _, al in steps for o in al if o["op"] == "dot"}
    place_labels(steps)

    P = {"a": (a2[0], -a2[1], A2[1]), "b": (b2[0], -b2[1], B2[1]), "c": (c2[0], -c2[1], C2[1])}
    u3 = [P["b"][i] - P["a"][i] for i in range(3)]; v3 = [P["c"][i] - P["a"][i] for i in range(3)]
    n = [u3[1] * v3[2] - u3[2] * v3[1], u3[2] * v3[0] - u3[0] * v3[2], u3[0] * v3[1] - u3[1] * v3[0]]
    mid = [(P["a"][i] + P["b"][i]) / 2 for i in range(3)]
    checks = {"base_40": abs(math.dist(P["a"], P["b"]) - s) < 1e-6,
              "altitude_55": abs(math.dist(mid, P["c"]) - alt) < 1e-6,
              "equal_legs": abs(math.dist(P["a"], P["c"]) - math.dist(P["b"], P["c"])) < 1e-6,
              "fv_equilateral": abs(dist(A2, C2) - s) < 1e-6 and abs(dist(B2, C2) - s) < 1e-6,
              "ab_to_HP": abs(ang(B2, A2) - th) < 1e-6,
              "ab_20_from_VP": abs(P["a"][1] - fr) < 1e-9 and abs(P["b"][1] - fr) < 1e-9,
              "plane_to_VP": abs(math.degrees(math.acos(abs(n[1]) / math.hypot(*n))) - phi) < 1e-6,
              "all_in_first_quadrant": all(p[1] > 0 and p[2] > 0 for p in P.values())}
    checks["pass"] = all(checks.values())
    q = g["q"]
    v = {"schema_version": "1.0", "id": f"ex5_q{q:02d}", "exercise": "Ex.5", "question": q, "kind": "planes",
         "route": g["route"], "title": f"Projections of planes, Q{q}", "title_suffix": "Projection of Planes",
         "status": "AWAITING_FACULTY_CONFIRM", "projection": "first_angle", "units": "mm", "problem_text": qtext,
         "given": {"base": s, "altitude": alt, "theta": th},
         "given_lines": [f"Base AB {s}, altitude {alt} mm", f"AB || VP, {fr} mm in front", "Front view equilateral", f"AB at {th}° to HP"],
         "derived": {"theta": th, "phi": round(phi, 2)},
         "coordinates_mm_xy_relative": coords,
         "result_lines": ["FV: a2'b2'c2'", "TV: a2b2c2", f"φ ≈ {phi:.0f}° (measured)", f"AB at {th}° to HP"],
         "frame_path": [i for i, _, _ in steps], "steps": [{"id": i, "actions": al} for i, _, al in steps],
         "layout": {"scale_units_per_mm_max": g["scale"], "origin_units": g["origin"],
                    "extent_mm": {"xmin": -17, "xmax": round(xr + 8, 2), "ymin": round(ybot - 4, 2), "ymax": 63}},
         "faculty_sheet": {"status": "MATCH", "note": g["sheet_note"]},
         "tolerance": {"mm": 0.1, "deg": 0.1}, "checks": checks}
    return v, {i: t for i, t, _ in steps}

# ---------- label placement ----------
def segments(o):
    k = o["op"]
    if k in ("line", "dim"): return [(o["from"], o["to"])]
    if k == "darken":
        p = o["points"] + ([o["points"][0]] if o["closed"] else [])
        return list(zip(p, p[1:]))
    if k in ("arc", "angle"):
        c = o.get("centre", o.get("vertex"))
        pts = [polar(c, o["radius"], o["start_deg"] + (o["end_deg"] - o["start_deg"]) * i / 16) for i in range(17)]
        return list(zip(pts, pts[1:]))
    return []

def box(c, w, h): return (c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2)
def p_box(p, bx): return math.hypot(max(bx[0] - p[0], 0, p[0] - bx[2]), max(bx[1] - p[1], 0, p[1] - bx[3]))
def box_box(a, b): return math.hypot(max(a[0] - b[2], 0, b[0] - a[2]), max(a[1] - b[3], 0, b[1] - a[3]))
def p_seg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return dist(p, (a[0] + t * dx, a[1] + t * dy))
def cross(p1, p2, p3, p4):
    o = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < -1e-9 and o(p3, p4, p1) * o(p3, p4, p2) < -1e-9
def seg_box(a, b, bx):
    cs = [(bx[0], bx[1]), (bx[2], bx[1]), (bx[2], bx[3]), (bx[0], bx[3])]
    edges = list(zip(cs, cs[1:] + cs[:1]))
    if p_box(a, bx) == 0 or p_box(b, bx) == 0 or any(cross(a, b, c, d) for c, d in edges): return 0.0
    return min(min(p_box(a, bx), p_box(b, bx)), min(p_seg(c, a, b) for c in cs))

def place_labels(steps):
    acts = [o for _, _, al in steps for o in al]
    segs = [sg for o in acts for sg in segments(o)]
    dots = [o["at"] for o in acts if o["op"] == "dot"]
    placed = []
    def ok(bx, c, anchor):
        if any(seg_box(p, q, bx) < 2.1 for p, q in segs): return False
        if any(p_box(d, bx) - DOT_R * K < 2.1 for d in dots): return False
        if any(box_box(bx, o) < 2.1 for o in placed): return False
        if anchor is not None:   # no non-incident stroke between dot and label
            for p, q in segs:
                if p_seg(anchor, p, q) > 0.3 and cross(anchor, c, p, q): return False
        return True
    def search(origin, w, h, anchor, label):
        cands = [polar(origin, r / 2, t) for r in range(6, 41) for t in range(0, 360, 5)]
        for c in cands:
            bx = box(c, w, h)
            if anchor is not None and p_box(anchor, bx) > 9.5: continue
            if ok(bx, c, anchor): placed.append(bx); return R2(c)
        raise SystemExit(f"no clear label position for {label}")
    # fixed-position texts must clear every stroke too (X, Y)
    for o in acts:
        if o["op"] == "text":
            bx = box(o["at"], 2.8 * K, 3.1 * K)
            gap = min(seg_box(p, q, bx) for p, q in segs)
            if gap < 2.05: raise SystemExit(f"text {o['name']} is {gap:.3f} mm from a stroke")
    # fixed-position texts first
    for o in acts:
        if o["op"] == "text": placed.append(box(o["at"], CH_W * K, LBL_H * K))
        if o["op"] == "dim":
            if abs(o["to"][0] - o["from"][0]) < 1e-9:   # vertical: label left of the line
                o["label_at"] = R2([o["from"][0] - 4.0 * K, (o["from"][1] + o["to"][1]) / 2])
                placed.append(box(o["label_at"], 2.7 * K, 3.9 * K))
            else:                                       # horizontal: label above the line
                o["label_at"] = R2([(o["from"][0] + o["to"][0]) / 2, o["from"][1] + 3.6 * K])
                placed.append(box(o["label_at"], 4.7 * K, 3.3 * K))
    for o in acts:
        if o["op"] == "angle":
            w, h = (2.6, 3.4) if len(o["text"]) == 1 else ((8.9, 2.7) if o["name"] == "theta" else (9.3, 3.2))
            w, h = w * K, h * K
            v, r0 = o["vertex"], o["radius"]
            grid = []
            for i in range(-120, 121):
                for j in range(-120, 121):
                    c = [v[0] + i / 4, v[1] + j / 4]
                    rr = dist(v, c)
                    if r0 + 2 <= rr <= r0 + 12 and o["start_deg"] < ang(v, c) < o["end_deg"]:
                        grid.append((abs(rr - r0 - 4) + abs(ang(v, c) - (o["start_deg"] + o["end_deg"]) / 2) / 20, c))
            for _, c in sorted(grid):
                bx = box(c, w, h)
                if ok(bx, c, None): o["label_at"] = R2(c); placed.append(bx); break
            assert "label_at" in o, o["name"]
    # most crowded dots first
    crowd = lambda o: -sum(1 for p, q in segs if p_seg(o["at"], p, q) < 8)
    for o in sorted((o for o in acts if o["op"] == "dot"), key=crowd):
        t = o["label"]; w = CH_W * sum(ch.isalnum() for ch in t) + PRIME_W * t.count("'")
        o["label_at"] = search(o["at"], w * K, LBL_H * K, o["at"], t)

def plot(v, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc
    fig, ax = plt.subplots(figsize=(19, 11), dpi=100)
    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line": ax.plot(*zip(o["from"], o["to"]), color="#1E293B" if o["class"] == "xy" else "#94A3B8", lw=1.6 if o["class"] == "xy" else .8)
            elif k == "darken":
                p = o["points"] + ([o["points"][0]] if o["closed"] else []); ax.plot(*zip(*p), color="#0F172A", lw=2.2)
            elif k in ("arc", "angle"):
                c = o.get("centre", o.get("vertex")); r = o["radius"]
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=o["start_deg"], theta2=o["end_deg"], color="#7C3AED" if k == "angle" else "#D97706"))
            elif k == "dim":
                ax.annotate("", o["to"], o["from"], arrowprops=dict(arrowstyle="<->", lw=.8, shrinkA=0, shrinkB=0))
                ax.text(*o["label_at"], o["text"], rotation=90 if o["from"][0] == o["to"][0] else 0, ha="center", va="center", fontsize=12)
            elif k == "dot":
                ax.plot(*o["at"], "o", ms=7, color=o["color"], mec="#0F172A", zorder=5)
            if k in ("dot", "angle"):
                ax.text(*o["label_at"], o.get("label", o.get("text")), ha="center", va="center", fontsize=12)
            if k == "text": ax.text(*o["at"], o["text"], ha="center", va="center", fontsize=13)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(v["title"])
    e = v["layout"]["extent_mm"]; ax.set_xlim(e["xmin"] - 3, e["xmax"] + 3); ax.set_ylim(e["ymin"] - 3, e["ymax"] + 3)
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)

def spec(v, st):
    def names(al): return ", ".join(o["name"] for o in al)
    rows = "\n".join(f"| {s['id']} | {st[s['id']]} | {names(s['actions'])} |" for s in v["steps"])
    pts = "\n".join(f"| {k} | {p[0]} | {p[1]} |" for k, p in v["coordinates_mm_xy_relative"].items())
    rad = "; ".join(f"{k}: " + ", ".join(f"R{r} from {c}" for c, r in d.items()) for k, d in v.get("stage3_arc_radii", {}).items())
    rad = f"Stage 3 compass radii: {rad}." if rad else "Compass radii are in verified.json."
    return f"""# Ex.5 Q{v['question']:02d} — Projections of planes

STATUS: {v['status']} | route: {v['route']} | First Angle, mm, +y above XY

## 1. Given & Required
{v['problem_text']}

""" + "\n".join("- " + l for l in v["given_lines"]) + f"""

Required: front view and top view. Distance from VP is not given; it is assumed.

## 2. Verified Coordinates & Step Order
| Point | x | y |
|---|---|---|
{pts}

{rad}

## 3. Antigravity Scene Spec
| Frame | STEP text | Actions, in drawing order |
|---|---|---|
{rows}

RESULT: {"; ".join(v['result_lines'])}

### Action schema (draw in list order; compute no geometry)
- `line` from, to, class (`xy` | `two_h`), tool `roller`.
- `dot` at, label, color (hex), label_at (label centre, mm). Do not move labels.
- `dim` from, to, text, label_at: aligned, vertical number rotated, left of the line.
- `protractor` vertex, start_deg, end_deg: show protractor, mark end_deg, fade it out.
- `arc` compass arc: centre, radius, start_deg, end_deg. If it has `measure` {{from, to}}: open the compass
  on those two points (highlight that edge briefly), carry it to `centre` without changing the opening, then cut.
  `keep_open: true`: the next arc uses the same opening, so carry it straight there and do not measure again.
- `darken` HB over the listed points (closed or open), at the end of its stage.
- `angle` vertex, start_deg, end_deg, radius, text, label_at: angle colour, no leader.
- `text` at.

Colours: one per vertex. Projectors are 2H continuous with no locus labels. No hidden edges.
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--givens", default=str(ROOT / "tools/givens/ex5_planes_q01.json"))
    ap.add_argument("--out", default=str(ROOT / "problems/ex5"))
    ap.add_argument("--syllabus", default=str(ROOT / "docs/102es_syllabus_rules.txt"))
    ap.add_argument("--no-png", action="store_true")
    g = ap.parse_args()
    syl = pathlib.Path(g.syllabus).read_text(encoding="utf-8").split("--- EXERCISE 5")[1].split("--- EXERCISE 6")[0].splitlines()
    def dump(p, o, ind=2):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes((json.dumps(o, indent=ind, ensure_ascii=False) + "\n").encode("utf-8"))
    out, sp = pathlib.Path(g.out), ROOT / "tools/step_text/ex5_steps.json"
    db = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
    ip = out / "_index.json"
    idx = {e["id"]: e for e in (json.loads(ip.read_text(encoding="utf-8")) if ip.exists() else [])}
    bad = 0
    for p in json.loads(pathlib.Path(g.givens).read_text(encoding="utf-8"))["problems"]:
        qt = next(l for l in syl if l.startswith(f"{p['q']}. ")).split(". ", 1)[1]
        global K
        K = SCALE / p.get("scale", SCALE)
        builder = {"PLANE_SIDE_HP": build, "PLANE_BASE_PARALLEL_VP": build_base_vp}[p["route"]]
        v, st = builder(p, qt); d = out / f"q{p['q']:02d}"
        dump(d / "verified.json", v); db[f"q{p['q']:02d}"] = st
        (d / "spec.md").write_bytes(spec(v, st).encode("utf-8"))
        if not g.no_png: plot(v, d / "ref.png")
        idx[v["id"]] = {"id": v["id"], "question": p["q"], "route": p["route"], "status": v["status"],
                        "qc_pass": v["checks"]["pass"], "faculty_sheet": v["faculty_sheet"]["status"]}
        bad += not v["checks"]["pass"]
        print(v["id"], v["checks"])
    def _idx_sort_key(e):
        q = str(e.get("question", ""))
        import re as _re
        m_q = _re.match(r"^(\d+)([ab]?|\([ab]\))?$", q)
        if m_q:
            return (0, int(m_q.group(1)), m_q.group(2) or "", e.get("id", ""))
        m_e = _re.match(r"^(?:extra\s*|e)0*(\d+)$", q, _re.IGNORECASE)
        if m_e:
            return (1, int(m_e.group(1)), "", e.get("id", ""))
        return (2, 0, q, e.get("id", ""))
    dump(ip, sorted(idx.values(), key=_idx_sort_key)); dump(sp, db, 1)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
