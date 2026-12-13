#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OrthoFlow Ex.4 straight-line solver (First Angle, mm).
givens JSON -> problems/ex4/qNN/{verified.json, spec.md, ref.png}
Usage: python tools/solve_lines.py --givens tools/givens/<file>.json --out problems/ex4 [--no-png]
"""
import argparse, json, pathlib, sys
from math import sin, cos, radians, degrees, hypot, sqrt, asin, atan2

TOL_MM, TOL_DEG, EPS = 0.1, 0.1, 1e-9
HOLD = {"B1": 1.5, "B2": 1.2, "B3": 1.2, "B4": 1.0, "B5": 1.2, "B6": 1.0, "B7": 2.0, "B8": 1.5}


def rnd(v, n=2):
    return round(float(v), n) + 0.0


def n(v):
    return f"{rnd(v):g}"


def quad(y, z):
    if abs(y) < EPS and abs(z) < EPS: return "in HP and VP (on XY)"
    if abs(z) < EPS: return "in HP, in front of VP (boundary I/IV)" if y > 0 else "in HP, behind VP (boundary II/III)"
    if abs(y) < EPS: return "in VP, above HP (boundary I/II)" if z > 0 else "in VP, below HP (boundary III/IV)"
    if y > 0 and z > 0: return "I"
    if y < 0 and z > 0: return "II"
    if y < 0 and z < 0: return "III"
    return "IV"


def solve(p):
    rt, g = p["route"], p["given"]
    zA, yA = g["A"]["z"], g["A"]["y"]
    sz, sy = g.get("dz_sign", 1), g.get("dy_sign", 1)
    if rt == "TL_THETA_PHI":
        TL, th, ph = g["TL"], radians(g["theta"]), radians(g["phi"])
        dz, dy = sz * TL * sin(th), sy * TL * sin(ph); dx2 = (TL * cos(th)) ** 2 - dy ** 2
    elif rt == "TL_TV_FV":
        TL, TV, FV = g["TL"], g["TV"], g["FV"]
        dz, dy = sz * sqrt(TL ** 2 - TV ** 2), sy * sqrt(TL ** 2 - FV ** 2); dx2 = TV ** 2 - dy ** 2
        if abs(dx2 - (FV ** 2 - dz ** 2)) > 1e-6: raise ValueError("TL/TV/FV inconsistent")
    elif rt == "TL_FV_BZ":
        TL, FV = g["TL"], g["FV"]
        dz = g["B"]["z"] - zA; dy = sy * sqrt(TL ** 2 - FV ** 2); dx2 = FV ** 2 - dz ** 2
    elif rt == "ENDPROJ_POS":
        dz, dy, dx2 = g["B"]["z"] - zA, g["B"]["y"] - yA, g["dx"] ** 2
    elif rt == "TL_THETA_BETA":
        TL, th, be = g["TL"], radians(g["theta"]), radians(g["beta"]); tvl = TL * cos(th)
        dz, dy, dx2 = sz * TL * sin(th), sy * tvl * sin(be), (tvl * cos(be)) ** 2
    elif rt == "ENDPROJ_PHI":
        ph = radians(g["phi"]); dy = g["B"]["y"] - yA; TL = abs(dy) / sin(ph)
        dz = sz * sqrt((TL * cos(ph)) ** 2 - g["dx"] ** 2); dx2 = g["dx"] ** 2
    else:
        raise ValueError("unknown route " + rt)
    if dx2 < -EPS: raise ValueError("infeasible: negative x-span")
    dx = sqrt(max(dx2, 0.0))
    zB, yB = zA + dz, yA + dy
    FV, TV = hypot(dx, dz), hypot(dx, dy)
    TL = sqrt(dx * dx + dy * dy + dz * dz)
    th, ph = degrees(asin(abs(dz) / TL)), degrees(asin(abs(dy) / TL))
    al, be = degrees(atan2(abs(dz), dx)), degrees(atan2(abs(dy), dx))
    raw = {"a'": [0, zA], "b'": [dx, zB], "a": [0, -yA], "b": [dx, -yB],
           "b1'": [TV, zB], "b1": [TV, -yA], "b2'": [FV, zA], "b2": [FV, -yB]}
    return dict(zA=zA, yA=yA, zB=zB, yB=yB, dx=dx, dz=dz, dy=dy, FV=FV, TV=TV, TL=TL,
                theta=th, phi=ph, alpha=al, beta=be, raw=raw)


def rename(k, ends):
    return ends[0] + k[1:] if k[0] == "a" else ends[1] + k[1:]


def trace(S):
    A = (0.0, S["yA"], S["zA"]); out = {}
    if abs(S["dz"]) > EPS:
        t = -S["zA"] / S["dz"]; x, y = t * S["dx"], S["yA"] + t * S["dy"]
        out["HT"] = {"t": rnd(t, 4), "x": rnd(x), "y_front": rnd(y), "h": [rnd(x), rnd(-y)], "h'": [rnd(x), 0.0],
                     "on_segment": -EPS <= t <= 1 + EPS, "is_end_A": abs(t) < EPS}
    else: out["HT"] = None
    if abs(S["dy"]) > EPS:
        t = -S["yA"] / S["dy"]; x, z = t * S["dx"], S["zA"] + t * S["dz"]
        out["VT"] = {"t": rnd(t, 4), "x": rnd(x), "z_above": rnd(z), "v'": [rnd(x), rnd(z)], "v": [rnd(x), 0.0],
                     "on_segment": -EPS <= t <= 1 + EPS, "is_end_A": abs(t) < EPS}
    else: out["VT"] = None
    return out


def checks(p, S):
    g, c = p["given"], {}
    pairs = {"TL": "TL", "TV": "TV", "FV": "FV", "theta": "theta", "phi": "phi", "alpha": "alpha", "beta": "beta", "dx": "dx"}
    for k, v in pairs.items():
        if k in g: c["given_" + k + "_diff"] = rnd(abs(g[k] - S[v]), 6)
    if "B" in g:
        for ax in ("z", "y"):
            if ax in g["B"]: c["given_B_" + ax + "_diff"] = rnd(abs(g["B"][ax] - S[ax + "B"]), 6)
    R = S["raw"]
    d = lambda p1, p2: hypot(R[p1][0] - R[p2][0], R[p1][1] - R[p2][1])
    ang = lambda p0, p1: degrees(atan2(abs(R[p1][1] - R[p0][1]), R[p1][0] - R[p0][0]))
    rec = {"FV": d("a'", "b'"), "TV": d("a", "b"), "TL_fv": d("a'", "b1'"), "TL_tv": d("a", "b2"),
           "theta": ang("a'", "b1'"), "phi": ang("a", "b2"), "alpha": ang("a'", "b'"), "beta": ang("a", "b")}
    ref = {"FV": S["FV"], "TV": S["TV"], "TL_fv": S["TL"], "TL_tv": S["TL"], "theta": S["theta"], "phi": S["phi"],
           "alpha": S["alpha"], "beta": S["beta"]}
    c["recompute_max_abs_diff"] = rnd(max(abs(rec[k] - ref[k]) for k in rec), 9)
    c["sin2_theta_plus_sin2_phi"] = rnd(sin(radians(S["theta"])) ** 2 + sin(radians(S["phi"])) ** 2, 6)
    c["identity_TL2_eq_TV2_plus_dz2"] = rnd(abs(S["TL"] ** 2 - S["TV"] ** 2 - S["dz"] ** 2), 6)
    c["identity_TL2_eq_FV2_plus_dy2"] = rnd(abs(S["TL"] ** 2 - S["FV"] ** 2 - S["dy"] ** 2), 6)
    q = p.get("assume_quadrant")
    c["assumed_quadrant_ok"] = True if q is None else (S["zA"] >= -EPS and S["yA"] >= -EPS and S["zB"] >= -EPS and S["yB"] >= -EPS)
    gd = [v for k, v in c.items() if k.startswith("given_")]
    c["pass"] = bool(c["sin2_theta_plus_sin2_phi"] <= 1 + 1e-9 and c["recompute_max_abs_diff"] < 1e-6
                     and all(x <= 0.01 for x in gd) and c["assumed_quadrant_ok"]
                     and c["identity_TL2_eq_TV2_plus_dz2"] < 1e-6 and c["identity_TL2_eq_FV2_plus_dy2"] < 1e-6)
    return c


# ---------- text helpers ----------
def p_fv(z): return "on XY" if abs(z) < EPS else f"{n(abs(z))} mm {'above' if z > 0 else 'below'} XY"
def p_tv(y): return "on XY" if abs(y) < EPS else (f"{n(abs(y))} mm below XY" if y > 0 else f"{n(abs(y))} mm above XY")
def hp_t(z): return "in HP" if abs(z) < EPS else f"{n(abs(z))} mm {'above' if z > 0 else 'below'} HP"
def vp_t(y): return "in VP" if abs(y) < EPS else f"{n(abs(y))} mm {'in front of' if y > 0 else 'behind'} VP"
def pt(c, k): return f"({c[k][0]:.2f}, {c[k][1]:.2f})"


def frames(p, S, C, ends):
    a, b = ends; rt = p["route"]
    zA, yA, zB, yB = S["zA"], S["yA"], S["zB"], S["yB"]
    TL, TV, FV = n(S["TL"]), n(S["TV"]), n(S["FV"])
    th, ph, al, be = n(S["theta"]), n(S["phi"]), n(S["alpha"]), n(S["beta"])
    dx = n(S["dx"]); c = C
    B1 = ("B1", "Pin Givens top-left; scale draws XY.", "XY 2H 2.0 #1E293B", "Given, X, Y")
    if abs(zA) < EPS and abs(yA) < EPS:
        pa = f"Mark {a}' = {a} on XY (A is in HP and VP)."
    else:
        pa = f"Vertical scale draws projector through A; plot {a}' {p_fv(zA)}, {a} {p_tv(yA)}."
    if rt.startswith("ENDPROJ"):
        pa = (f"Plot {a}' {p_fv(zA)}, {a} {p_tv(yA)}; end projector {dx} mm to the right: plot {b}' {p_fv(zB)}, "
              f"{b} {p_tv(yB)}; draw thin {a}'{b}' and {a}{b}.")
        if rt == "ENDPROJ_PHI":
            pa = (f"Plot {a}' {p_fv(zA)}, {a} {p_tv(yA)}; end projector {dx} mm to the right: plot {b} {p_tv(yB)} (TV only; "
                  f"{b}' is found later); draw thin {a}{b} (= {TV})." )
    B2 = ("B2", pa, "2H 1.5 + dots 4.0", f"{a}', {a}" + (f", {b}', {b}" if rt == "ENDPROJ_POS" else (f", {b}" if rt == "ENDPROJ_PHI" else "")) + ", aligned mm dims")
    th_mark = ("B3-θ", f"Protractor at {a}' sets θ = {th}° to the FV baseline; scale marks TL = {TL} mm to {b}1' {pt(c, b+chr(49)+chr(39))}.", "2H 1.5 faint", f"θ, {b}1'")
    ph_mark = ("B3-φ", f"Protractor at {a} sets φ = {ph}° to the TV baseline; scale marks TL = {TL} mm to {b}2 {pt(c, b+'2')}.", "2H 1.5 faint", f"φ, {b}2")
    loci = ("B4", f"Locus of {b}': horizontal through {b}1' ({p_fv(zB)}); Locus of {b}: horizontal through {b}2 ({p_tv(yB)}).",
            "dash-dot 1.5 #B91C1C", f"Locus of {b}', Locus of {b}")
    arcs = ("B5", f"Projectors {b}1'→{b}1 (TV baseline) and {b}2→{b}2' (FV baseline). Compass: centre {a}', r = {a}'{b}2' = {FV} cuts Locus of {b}' at {b}'; "
            f"centre {a}, r = {a}{b}1 = {TV} cuts Locus of {b} at {b}.", "2H 1.5 continuous arcs (NOT dash-dot)", f"{b}1, {b}2'")
    loc = ("B6", f"Vertical projector through {b}' and {b} (x = {dx} from the {a}'{a} projector, must align); draw thin {a}'{b}' and {a}{b}.",
           "2H 1.5", f"{b}', {b}")
    res_lines = result_lines(p, S, ends)
    fin = ("B7", f"Re-stroke ONLY final {a}'{b}' and {a}{b} to HB; show α = {al}° and β = {be}°; RESULT box bottom-right: " + "; ".join(res_lines) + ".",
           "HB 4.0 #0F172A", "α, β, RESULT")
    out = [B1, B2]
    if rt == "TL_THETA_PHI":
        out += [th_mark, ph_mark, loci, arcs, loc, fin]
    elif rt == "TL_TV_FV":
        t1 = ("B3-T1", f"Mark {b}1 on TV baseline, {a}{b}1 = TV = {TV}; raise perpendicular at {b}1; compass centre {a}', r = TL = {TL} cuts it at {b}1' {pt(c, b+chr(49)+chr(39))}; protractor reads θ = {th}° at {a}'.",
              "2H 1.5 faint", f"{b}1, {b}1', θ")
        t2 = ("B3-T2", f"Mark {b}2' on FV baseline, {a}'{b}2' = FV = {FV}; drop perpendicular at {b}2'; compass centre {a}, r = TL = {TL} cuts it at {b}2 {pt(c, b+'2')}; protractor reads φ = {ph}° at {a}.",
              "2H 1.5 faint", f"{b}2', {b}2, φ")
        out += [t1, t2, loci, arcs, loc, fin]
    elif rt == "TL_FV_BZ":
        t2 = ("B3-T2", f"Mark {b}2' on FV baseline, {a}'{b}2' = FV = {FV}; drop perpendicular at {b}2'; compass centre {a}, r = TL = {TL} cuts it at {b}2 {pt(c, b+'2')} (gives {b} depth {n(yB)} mm).",
              "2H 1.5 faint", f"{b}2', {b}2")
        l8 = ("B4", f"Locus of {b}': horizontal at {p_fv(zB)} (given {b} height); Locus of {b}: horizontal through {b}2 ({p_tv(yB)}).",
              "dash-dot 1.5 #B91C1C", f"Locus of {b}', Locus of {b}")
        a8 = ("B5", f"Compass centre {a}', r = FV = {FV} cuts Locus of {b}' at {b}'; vertical projector from {b}' cuts Locus of {b} at {b}.",
              "2H 1.5 continuous arc", f"{b}'")
        l6 = ("B6", f"Locate {b} {pt(c, b)}; draw thin {a}'{b}' and {a}{b} (TV = {TV} measured).", "2H 1.5", f"{b}")
        dth = ("B3-θ", f"(derived) Compass centre {a}, r = {a}{b} = {TV}, swing {b} to TV baseline = {b}1; project to Locus of {b}' = {b}1'; {a}'{b}1' = TL = {TL}; protractor reads θ = {th}° at {a}'.",
               "2H 1.5 faint", f"{b}1, {b}1', θ")
        out += [t2, l8, a8, l6, dth, fin]
        # φ read in B3-T2
    elif rt == "ENDPROJ_POS":
        lb = ("B4", f"Locus of {b}': horizontal through {b}' ({p_fv(zB)}); Locus of {b}: horizontal through {b} ({p_tv(yB)}).",
              "dash-dot 1.5 #B91C1C", f"Locus of {b}', Locus of {b}")
        ar = ("B5", f"Compass centre {a}, r = {a}{b} = TV = {TV}, swing {b} to TV baseline = {b}1; centre {a}', r = {a}'{b}' = FV = {FV}, swing {b}' to FV baseline = {b}2'.",
              "2H 1.5 continuous arcs", f"{b}1, {b}2'")
        pr = ("B6", f"Vertical projector from {b}1 up to Locus of {b}' = {b}1' {pt(c, b+chr(49)+chr(39))}; vertical projector from {b}2' to Locus of {b} = {b}2 {pt(c, b+'2')}.",
              "2H 1.5", f"{b}1', {b}2")
        dth = ("B3-θ", f"(derived) Join {a}'{b}1' = TL = {TL}; protractor reads θ = {th}° at {a}'.", "2H 1.5 faint", "θ, TL")
        dph = ("B3-φ", f"(derived) Join {a}{b}2 = TL = {TL}; protractor reads φ = {ph}° at {a}.", "2H 1.5 faint", "φ, TL")
        fin2 = ("B7", f"Re-stroke ONLY final {a}'{b}' and {a}{b} to HB; RESULT box bottom-right: " + "; ".join(res_lines) + ".", "HB 4.0 #0F172A", "RESULT")
        out += [lb, ar, pr, dth, dph, fin2]
    elif rt == "TL_THETA_BETA":
        lb = ("B4", f"Locus of {b}': horizontal through {b}1' ({p_fv(zB)}); projector {b}1'→{b}1 on TV baseline gives TV = {a}{b}1 = {TV}.",
              "dash-dot 1.5 #B91C1C", f"Locus of {b}', {b}1")
        bt = ("B3-β", f"Protractor at {a} sets β = {be}° to XY (TV direction toward the front); compass centre {a}, r = {a}{b}1 = {TV} cuts it at {b} {pt(c, b)}.",
              "2H 1.5 faint + arc", f"β, {b}")
        l6 = ("B6", f"Vertical projector from {b} cuts Locus of {b}' at {b}' {pt(c, b+chr(39))}; draw thin {a}'{b}' (FV = {FV}) and {a}{b}.", "2H 1.5", f"{b}', {b}")
        dph = ("B3-φ", f"(derived) Compass centre {a}', r = {a}'{b}' = {FV}, swing {b}' to FV baseline = {b}2'; project to horizontal through {b} = {b}2 {pt(c, b+'2')}; {a}{b}2 = TL = {TL}; protractor reads φ = {ph}° at {a}.",
               "2H 1.5 faint", f"{b}2', {b}2, φ")
        out += [th_mark, lb, bt, l6, dph, fin]
    elif rt == "ENDPROJ_PHI":
        lb = ("B4", f"Locus of {b}: horizontal through {b} ({p_tv(yB)}).", "dash-dot 1.5 #B91C1C", f"Locus of {b}")
        pm = ("B3-φ", f"Protractor at {a} sets φ = {ph}° to the TV baseline (rising toward Locus of {b}); scale runs until it meets Locus of {b} at {b}2 {pt(c, b+'2')}: {a}{b}2 = TL = {TL}.",
              "2H 1.5 faint", f"φ, {b}2")
        ar = ("B5", f"Project {b}2 to FV baseline through {a}' = {b}2' ({a}'{b}2' = FV = {FV}); compass centre {a}', r = {FV} cuts the vertical projector through {b} at {b}' {pt(c, b+chr(39))}.",
              "2H 1.5 continuous arc", f"{b}2', {b}'")
        l6 = ("B6", f"Draw thin {a}'{b}' ; Locus of {b}' through {b}' ({p_fv(zB)}).", "2H 1.5 / dash-dot", f"{b}', Locus of {b}'")
        dth = ("B3-θ", f"(derived) Compass centre {a}, r = {a}{b} = {TV}, swing {b} to TV baseline = {b}1; project to Locus of {b}' = {b}1' {pt(c, b+chr(49)+chr(39))}; {a}'{b}1' = TL = {TL}; protractor reads θ = {th}° at {a}'.",
               "2H 1.5 faint", f"{b}1, {b}1', θ")
        out += [lb, pm, ar, l6, dth, fin]
    if "quadrants" in p["asked"]:
        T = S["traces"]; txt = []
        side = lambda x: f"{n(abs(x))} mm {'left' if x < 0 else 'right'} of the {a}'{a} projector" if abs(x) > EPS else f"on the {a}'{a} projector"
        if T["VT"]:
            vz = T["VT"]["z_above"]
            txt.append(f"VT {side(T['VT']['x'])}, {n(abs(vz))} mm {'above' if vz >= 0 else 'below'} HP")
        if T["HT"]: txt.append(f"HT {side(T['HT']['x'])}, {n(abs(T['HT']['y_front']))} mm {'in front of' if T['HT']['y_front'] >= 0 else 'behind'} VP")
        out.append(("B8", f"(optional) State quadrants: {a} in {quad(yA, zA)}, {b} in {quad(yB, zB)}. Extend views to XY: " + "; ".join(txt) + ".", "2H 1.5 + dots 4.0", "HT, VT, h', v'"))
    return out


def result_lines(p, S, ends):
    a, b = ends; r = []
    m = {"FV": f"FV ({a}'{b}') = {n(S['FV'])} mm", "TV": f"TV ({a}{b}) = {n(S['TV'])} mm", "TL": f"TL = {n(S['TL'])} mm",
         "alpha": f"α = {S['alpha']:.2f}°", "beta": f"β = {S['beta']:.2f}°", "theta": f"θ = {S['theta']:.2f}° (to HP)",
         "phi": f"φ = {S['phi']:.2f}° (to VP)"}
    for k in p["asked"]:
        if k in m: r.append(m[k])
        elif k == "B_pos": r += [f"{b}: {hp_t(S['zB'])}", f"{b}: {vp_t(S['yB'])}"]
        elif k == "quadrants": r.append(f"{a} in quadrant {quad(S['yA'], S['zA'])}; {b} in quadrant {quad(S['yB'], S['zB'])}")
    return r


def build(p, out_dir, png=True):
    S = solve(p); ends = p["ends"]; S["traces"] = trace(S)
    ck = checks(p, S)
    C = {rename(k, ends): [rnd(v[0]), rnd(v[1])] for k, v in S["raw"].items()}
    xs = [v[0] for v in C.values()]; ys = [v[1] for v in C.values()]
    H = max(ys) - min(ys); W = max(xs) - min(xs)
    scale = rnd(min(0.05, 6.4 / H), 4)
    d = {"id": p["id"], "exercise": "Ex.4", "question": p["question"], "title": p["title"], "status": "AWAITING_FACULTY_CONFIRM",
         "projection": "first_angle", "units": "mm", "route": p["route"], "ends": ends,
         "problem_text": p["problem_text"], "given": p["given"], "asked": p["asked"],
         "derived": {k: rnd(S[k]) for k in ("TL", "theta", "phi", "FV", "TV", "alpha", "beta", "dz", "dy")},
         "positions": {"z_A": rnd(S["zA"]), "y_A": rnd(S["yA"]), "z_B": rnd(S["zB"]), "y_B": rnd(S["yB"]), "x_span": rnd(S["dx"])},
         "quadrants": {ends[0].upper(): quad(S["yA"], S["zA"]), ends[1].upper(): quad(S["yB"], S["zB"])},
         "coordinates_mm_xy_relative": C,
         "coordinates_note": "x from the end-A projector (A at x=0, line runs to +x); y: FV above XY = +z (height above HP), TV below XY = -y (y = distance in front of VP; behind VP plots ABOVE XY).",
         "loci": {f"Locus of {ends[1]}'": {"y": rnd(S["zB"]), "through": ends[1] + "1'"},
                  f"Locus of {ends[1]}": {"y": rnd(-S["yB"]), "through": ends[1] + "2"}},
         "arcs": [{"centre": ends[0] + "'", "radius": rnd(S["FV"]), "from": ends[1] + "2'", "to": ends[1] + "'", "class": "2H continuous"},
                  {"centre": ends[0], "radius": rnd(S["TV"]), "from": ends[1] + "1", "to": ends[1], "class": "2H continuous"}],
         "traces": S["traces"], "result_lines": result_lines(p, S, ends),
         "layout": {"extent_mm": {"xmin": min(xs), "xmax": max(xs), "ymin": min(ys), "ymax": max(ys), "width": rnd(W), "height": rnd(H)},
                    "scale_units_per_mm_max": scale, "result_box": "bottom-right", "givens_box": "top-left"},
         "checks": ck, "tolerance": {"mm": TOL_MM, "deg": TOL_DEG},
         "scene_class_suggested": "Ex4LineScene (reads this file; no geometry computed in scene code)"}
    fr = frames(p, S, C, ends)
    d["frame_path"] = [f[0] for f in fr]
    qn = f"q{p['question']:02d}"; folder = pathlib.Path(out_dir) / qn; folder.mkdir(parents=True, exist_ok=True)
    (folder / "verified.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (folder / "spec.md").write_text(spec_md(p, d, fr, ends), encoding="utf-8")
    if png:
        try: ref_png(d, S, folder / "ref.png")
        except ImportError: print("matplotlib missing: skipped ref.png (pip install matplotlib)")
    return d


def spec_md(p, d, fr, ends):
    a, b = ends; D, P, ck = d["derived"], d["positions"], d["checks"]
    L = [f"# Ex.4 Q{p['question']:02d} — {p['title']}", "",
         f"STATUS: {d['status']} (faculty must confirm against the lab-manual answer) | route: {d['route']} | First Angle, mm", "",
         "## 1. Given & Required (Parameters)", f"- Problem: {p['problem_text']}",
         f"- Given: {json.dumps(p['given'], ensure_ascii=False)}",
         f"- Required: {', '.join(p['asked'])}",
         f"- Assumption: {'line in first quadrant' if p.get('assume_quadrant') == 'I' else 'quadrants as stated in the problem'}", "",
         "## 2. Verified Coordinates & Step Order",
         f"Derived: TL {D['TL']} | θ {D['theta']}° | φ {D['phi']}° | FV {D['FV']} | TV {D['TV']} | α {D['alpha']}° | β {D['beta']}° | Δz {D['dz']} | Δy {D['dy']} | x-span {P['x_span']}",
         f"{a.upper()}: {hp_t(P['z_A'])}, {vp_t(P['y_A'])} (quadrant {d['quadrants'][a.upper()]}) | {b.upper()}: {hp_t(P['z_B'])}, {vp_t(P['y_B'])} (quadrant {d['quadrants'][b.upper()]})", "",
         "| Point | x | y (XY-relative) |", "|---|---|---|"]
    for k, v in d["coordinates_mm_xy_relative"].items(): L.append(f"| {k} | {v[0]:.2f} | {v[1]:.2f} |")
    L += ["", f"Arcs: centre {a}' r = {D['FV']} ({b}2'→{b}'); centre {a} r = {D['TV']} ({b}1→{b}). Loci: {b}' at y = {P['z_B']}; {b} at y = {-P['y_B']:.2f}.",
          f"QC: sin²θ+sin²φ = {ck['sin2_theta_plus_sin2_phi']} (≤1) | recompute diff = {ck['recompute_max_abs_diff']} | given-checks pass = {ck['pass']}",
          f"Step order: {' → '.join(d['frame_path'])}", "",
          "## 3. Antigravity Scene Spec", "wait = max(min hold, VO length) + 0.5 s. ≤2 simultaneous animations, run_time ≤1.5.", "",
          "| # | Frame | Instrument action | Line weight | Labels | Min hold (s) |", "|---|---|---|---|---|---|"]
    for i, f in enumerate(fr, 1):
        L.append(f"| {i} | {f[0]} | {f[1]} | {f[2]} | {f[3]} | {HOLD[f[0][:2]]} |")
    return "\n".join(L) + "\n"


def ref_png(d, S, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from math import atan2, degrees
    a, b = d["ends"]; C = d["coordinates_mm_xy_relative"]; g = lambda k: C[k]
    xs = [v[0] for v in C.values()]; ys = [v[1] for v in C.values()]
    x0, x1, y0, y1 = min(xs) - 25, max(xs) + 45, min(ys) - 15, max(ys) + 15
    fig, ax = plt.subplots(figsize=(11, 7), dpi=110); ax.set_aspect("equal"); ax.axis("off")
    thin = dict(color="#64748B", lw=0.8); seg = lambda p, q, **k: ax.plot([g(p)[0], g(q)[0]], [g(p)[1], g(q)[1]], **{**thin, **k})
    ax.plot([x0, x1], [0, 0], color="#1E293B", lw=1.4); ax.text(x0, 3, "X", fontsize=11); ax.text(x1 - 6, 3, "Y", fontsize=11)
    ap, bp, a_, b_, b1p, b1, b2, b2p = (a + "'", b + "'", a, b, b + "1'", b + "1", b + "2", b + "2'")
    seg(ap, a_); seg(bp, b_); seg(b1p, b1); seg(b2p, b2)
    seg(ap, b2p); seg(a_, b1); seg(ap, b1p); seg(a_, b2)
    for yy, name in ((g(b1p)[1], f"Locus of {bp}"), (g(b2)[1], f"Locus of {b_}")):
        ax.plot([x0, x1], [yy, yy], color="#B91C1C", lw=0.9, dashes=(8, 3, 1.5, 3)); ax.text(x0 + 2, yy + 2, name, color="#B91C1C", fontsize=8)
    for cen, r, end in ((ap, d["derived"]["FV"], bp), (a_, d["derived"]["TV"], b_)):
        cx, cy = g(cen); ex, ey = g(end); ang = atan2(ey - cy, ex - cx)
        import numpy as np
        t = np.linspace(0, ang, 60); ax.plot(cx + r * np.cos(t), cy + r * np.sin(t), **thin)
    seg(ap, bp, color="#0F172A", lw=3); seg(a_, b_, color="#0F172A", lw=3)
    for k, v in C.items():
        ax.plot(*v, "o", color="#0F172A" if k in (ap, bp, a_, b_) else "#64748B", ms=4); ax.text(v[0] + 1.5, v[1] + 2, k, fontsize=9)
    D = d["derived"]
    ax.set_title(f"{d['id']}  TL {D['TL']} | θ {D['theta']}° | φ {D['phi']}° | FV {D['FV']} | TV {D['TV']} | α {D['alpha']}° | β {D['beta']}°   [reference, check against Manim PNG]", fontsize=9)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); fig.savefig(path, bbox_inches="tight"); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--givens", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--no-png", action="store_true"); a = ap.parse_args()
    items = json.loads(pathlib.Path(a.givens).read_text(encoding="utf-8")); bad = 0; idx = []
    for p in items:
        d = build(p, a.out, png=not a.no_png); ok = d["checks"]["pass"]; bad += (not ok)
        idx.append({"id": d["id"], "question": d["question"], "route": d["route"], "status": d["status"], "qc_pass": ok})
        print(f"{d['id']}: QC {'PASS' if ok else 'FAIL'}  TL={d['derived']['TL']} theta={d['derived']['theta']} phi={d['derived']['phi']} FV={d['derived']['FV']} TV={d['derived']['TV']}")
    pathlib.Path(a.out, "_index.json").write_text(json.dumps(idx, indent=2) + "\n", encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
