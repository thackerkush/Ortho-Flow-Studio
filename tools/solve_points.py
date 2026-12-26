"""Ex.4 Q1-Q5 projections of points (first angle). Pack file: do not edit outside the pack author.
x = mm along XY from the first projector; y = XY-relative (FV = +z, TV = -distance in front of VP)."""
import argparse, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
QUAD = {(1, 1): "I", (1, -1): "II", (-1, -1): "III", (-1, 1): "IV"}
ORD = {"I": "first", "II": "second", "III": "third", "IV": "fourth"}
DIM_X, DIM_OUT = -12, -20
S_XY = "Draw reference line XY (2H) and label X, Y."
S_PROJ = "Draw a projector perpendicular to XY."
CASE_TEXT = ["(1) FV below XY, TV above XY: below HP, behind VP. Third quadrant.",
             "(2) Both below XY: below HP, in front of VP. Fourth quadrant.",
             "(3) Both above XY: above HP, behind VP. Second quadrant.",
             "(4) FV above XY, TV below XY: above HP, in front of VP. First quadrant."]

def sgn(v): return (v > 0) - (v < 0)
def line(n, a, b, cls="two_h", tool="roller"): return {"op": "line", "name": n, "from": a, "to": b, "class": cls, "tool": tool}
def dot(label, at, color): return {"op": "dot", "name": label, "label": label, "at": at, "color": color}
def dim(n, a, b, v): return {"op": "dim", "name": n, "from": a, "to": b, "text": str(v), "align": "aligned"}
def text(n, t, at): return {"op": "text", "name": n, "text": t, "at": at}
def inset(z, y, quads): return {"op": "inset", "dot": [sgn(y), sgn(z)], "highlight": quads}

def quadrant(z, y):
    if y == 0: return None
    return QUAD[(sgn(z), sgn(y))]

def where(z, y):
    hp = f"{abs(z)} mm {'above' if z > 0 else 'below'} HP"
    vp = "in VP" if y == 0 else f"{abs(y)} mm {'in front of' if y > 0 else 'behind'} VP"
    return hp, vp

def projections(n, x, z, y, dx=DIM_X, stacked=False):
    """FV and TV actions for one point, with aligned dimensions."""
    fv, tv = [x, z], [x, -y]
    out_fv = stacked and abs(z) > abs(y)
    out_tv = stacked and abs(y) > abs(z)
    xf, xt = x + (DIM_OUT if out_fv else dx), x + (DIM_OUT if out_tv else dx)
    f = [dot(n + "'", fv, "b_solved"), line(f"ext_{n}_z", fv, [xf - 2, z]), dim(f"dim_{n}_z", [xf, 0], [xf, z], abs(z))]
    t = [dot(n, tv, "a_final")]
    if y != 0:
        t += [line(f"ext_{n}_y", tv, [xt - 2, -y]), dim(f"dim_{n}_y", [xt, 0], [xt, -y], abs(y))]
    return f, t

def build(p, qtext):
    q, pts = p["q"], p["points"]
    steps, result, given, out_pts, coords, checks = [], [], [], [], {}, []
    prof = p.get("profile")
    if p.get("assumed"):
        xs = [i * p["spacing"] for i in range(len(pts))]
        given = ["Four cases by position of views", "Distances assumed"]
    else:
        xs = [0]
    x1 = None
    if prof:
        x1 = prof["d"] if prof["plane"] == "RPP" else -prof["d"]
    xmin, xmax = min(xs + ([x1] if prof else [])), max(xs + ([x1] if prof else []))
    if prof:
        side = x1 + (pts[0]["y"] if prof["plane"] == "RPP" else -pts[0]["y"])
        xmin, xmax = min(xmin, side), max(xmax, side)
    xy = line("XY", [xmin - 22, 0], [xmax + 16, 0], "xy")
    steps.append(["B1", S_XY, [xy, text("X", "X", [xmin - 25, 0]), text("Y", "Y", [xmax + 19, 0])]])
    for i, pt in enumerate(pts):
        n, z, y, x = pt["name"], pt["z"], pt["y"], xs[i]
        qd = quadrant(z, y)
        hp, vp = where(z, y)
        coords[n + "'"], coords[n] = [x, z], [x, -y]
        out_pts.append({"name": n, "z": z, "y": y, "x": x, "quadrant": qd})
        checks.append(sgn(coords[n + "'"][1]) == sgn(z) and sgn(coords[n][1]) == -sgn(y))
        projector = line(f"proj_{n}", [x, max(z, -y, 0) + 8], [x, min(z, -y, 0) - 8])
        fv, tv = projections(n, x, z, y, stacked=sgn(z) == sgn(-y) and y != 0)
        if p.get("assumed"):
            steps.append([f"C{i+1}" if i < len(pts) - 1 else "B7", CASE_TEXT[i],
                          [projector] + fv + tv + [text(f"case_{i+1}", f"({i+1})", [x, -52]), inset(z, y, [qd])]])
            result.append(f"({i+1}) Quadrant {qd}")
            result.append(f"    {n}': {abs(z)} {'above' if z > 0 else 'below'} XY, {n}: {abs(y)} {'below' if y > 0 else 'above'} XY")
            continue
        N = n.upper()
        given = [f"{N}: {hp}", vp if y == 0 else f"   {vp}"]
        if prof: given.append(f"   {prof['d']} mm from {prof['plane']}")
        steps.append(["P2", S_PROJ, [projector]])
        steps.append(["P3", f"{N} is {hp}: mark {n}' {abs(z)} mm above XY." if q in (1, 3) else f"Mark {n}' {abs(z)} mm above XY.", fv])
        if y == 0:
            t4 = f"{N} is in the VP: mark {n} on XY."
        elif q == 1:
            t4 = f"{N} is {vp}: mark {n} {y} mm below XY."
        else:
            t4 = f"Mark {n} {y} mm below XY."
        steps.append(["P4", t4, tv])
        result += [f"{n}': {abs(z)} mm above XY", f"{n}: on XY" if y == 0 else f"{n}: {abs(y)} mm below XY"]
        if prof:
            rpp = prof["plane"] == "RPP"
            word = "right" if rpp else "left"
            end = 270 + (90 if rpp else -90)
            sx = x1 + (y if rpp else -y)
            coords[n + "''"] = [sx, z]; coords["O"] = [x1, 0]
            checks += [abs(sx - x1) == y, (sx > x1) == rpp]
            steps.append(["S1", f"Draw X1Y1 perpendicular to XY, {prof['d']} mm {word} of the projector, to represent {prof['plane']}.",
                          [line("X1Y1", [x1, z + 10], [x1, -y - 15], "xy"), text("X1", "X1", [x1, z + 14]), text("Y1", "Y1", [x1, -y - 19]),
                           text("O", "O", [x1 + (-4 if rpp else 4), 4]),
                           line("ext_profile", [x, min(z, -y, 0) - 8], [x, -y - 14]),
                           dim("dim_profile", [min(x, x1), -y - 12], [max(x, x1), -y - 12], prof["d"])]])
            steps.append(["S2", f"Draw a horizontal from {n} to X1Y1. With centre O, turn it up to XY.",
                          [line("h_tv", [x, -y], [x1, -y]),
                           {"op": "arc", "name": "arc_side", "centre": [x1, 0], "radius": y, "start_deg": 270, "end_deg": end, "class": "two_h", "tool": "compass"}]])
            steps.append(["S3" if p.get("quadrant_step") else "B7",
                          f"Draw a vertical from there and a horizontal from {n}'. They meet at {n}''.",
                          [line("v_side", [sx, 0], [sx, z]), line("h_fv", [x, z], [sx, z]), dot(n + "''", [sx, z], "tl_endpoints")]])
            result.append(f"{n}'': {abs(sx - x1)} mm from X1Y1, {z} mm above XY")
        if q in (1, 4):
            steps.append(["B7", f"{N} is above HP and in front of VP: {ORD[qd]} quadrant.", [inset(z, y, [qd])]])
            result.append(f"{N} is in the {ORD[qd]} quadrant")
        if q == 3:
            steps.append(["B7", "B lies on the VP, between the first and second quadrants.", [inset(z, y, ["I", "II"])]])
            result.append("B: on VP, between quadrants I and II")

    ax = [c for s in steps for a in s[2] for c in ([a.get("from"), a.get("to"), a.get("at")]) if c]
    ex = {"xmin": min(c[0] for c in ax), "xmax": max(c[0] for c in ax), "ymin": min(c[1] for c in ax), "ymax": max(c[1] for c in ax)}
    w, h = ex["xmax"] - ex["xmin"] + 12, ex["ymax"] - ex["ymin"] + 8
    scale = round(min(0.07, 7.4 / w, 6.8 / h), 4)
    origin = [round(-0.1 - scale * (ex["xmin"] + ex["xmax"]) / 2, 4), round(-scale * (ex["ymin"] + ex["ymax"]) / 2, 4)]
    return {"schema_version": "1.0", "id": f"ex4_q{q:02d}", "exercise": "Ex.4", "question": q, "kind": "points", "route": "POINTS",
            "title": f"Projections of points, Q{q}", "title_suffix": "Projection of Points", "status": "AWAITING_FACULTY_CONFIRM",
            "projection": "first_angle", "units": "mm", "problem_text": qtext, "points": out_pts, "profile": prof,
            "given_lines": given, "coordinates_mm_xy_relative": coords, "result_lines": result,
            "frame_path": [s[0] for s in steps], "steps": [{"id": i, "actions": a} for i, _, a in steps],
            "layout": {"scale_units_per_mm_max": scale, "origin_units": origin, "extent_mm": ex},
            "tolerance": {"mm": 0.1, "deg": 0.1}, "checks": {"pass": all(checks)}}, {i: t for i, t, _ in steps}

def plot(v, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Arc
    fig, a = plt.subplots(figsize=(8, 6), dpi=100)
    for s in v["steps"]:
        for o in s["actions"]:
            k = o["op"]
            if k == "line": a.plot(*zip(o["from"], o["to"]), color="#1E293B" if o["class"] == "xy" else "#94A3B8", lw=1.6 if o["class"] == "xy" else 1)
            elif k == "dot": a.plot(*o["at"], "o", ms=5, color="#0284C7"); a.annotate(o["label"], o["at"], xytext=(5, 3), textcoords="offset points", fontsize=11)
            elif k == "dim":
                (x0, y0), (x1, y1) = o["from"], o["to"]
                a.annotate("", o["to"], o["from"], arrowprops=dict(arrowstyle="<->", lw=0.8, shrinkA=0, shrinkB=0))
                a.text((x0 + x1) / 2 - (1.5 if x0 == x1 else 0), (y0 + y1) / 2 + (1.5 if y0 == y1 else 0), o["text"], rotation=90 if x0 == x1 else 0, ha="right" if x0 == x1 else "center", va="center" if x0 == x1 else "bottom", fontsize=9)
            elif k == "arc":
                lo, hi = sorted([o["start_deg"], o["end_deg"]]); r = o["radius"]
                a.add_patch(Arc(o["centre"], 2 * r, 2 * r, theta1=lo, theta2=hi, color="#94A3B8"))
            elif k == "text": a.text(*o["at"], o["text"], ha="center", va="center", fontsize=11)
    a.set_aspect("equal"); a.axis("off"); a.set_title(v["title"]); a.autoscale_view()
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--givens", required=True); ap.add_argument("--out", default="problems/ex4")
    ap.add_argument("--steps", default=str(ROOT / "tools" / "step_text" / "ex4_steps.json")); ap.add_argument("--no-png", action="store_true")
    ap.add_argument("--syllabus", default=str(ROOT / "docs" / "102es_syllabus_rules.txt")); g = ap.parse_args()
    syl = pathlib.Path(g.syllabus).read_text(encoding="utf-8").split("--- EXERCISE 4")[1].split("--- EXERCISE 5")[0].splitlines()
    def qtext(q):
        i = next(i for i, l in enumerate(syl) if l.startswith(f"{q}. "))
        block = [syl[i].split(". ", 1)[1]]
        for l in syl[i + 1:]:
            if not l.startswith("   ("): break
            block.append(l.strip())
        return " ".join(block)
    def dump(path, obj, ind=2): path.write_bytes((json.dumps(obj, indent=ind, ensure_ascii=False) + "\n").encode("utf-8"))
    out = pathlib.Path(g.out); sp = pathlib.Path(g.steps); ip = out / "_index.json"
    steps_db = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
    idx = {e["id"]: e for e in (json.loads(ip.read_text(encoding="utf-8")) if ip.exists() else [])}
    bad = 0
    for p in json.loads(pathlib.Path(g.givens).read_text(encoding="utf-8"))["problems"]:
        v, st = build(p, qtext(p["q"])); d = out / f"q{p['q']:02d}"; d.mkdir(parents=True, exist_ok=True)
        dump(d / "verified.json", v); steps_db[f"q{p['q']:02d}"] = st
        rows = "\n".join(f"| {s['id']} | {st[s['id']]} | {', '.join(o['name'] for o in s['actions'] if 'name' in o) or 'quadrant inset'} |" for s in v["steps"])
        md = (f"# Ex.4 Q{p['q']:02d} — Projection of points\n\nSTATUS: AWAITING_FACULTY_CONFIRM | route: POINTS | First Angle, mm\n\n"
              f"## 1. Given & Required\n{v['problem_text']}\n\n" + "\n".join(f"- {l.strip()}" for l in v["given_lines"]) +
              "\n\n## 2. Verified Coordinates & Step Order\n| Point | x | y |\n|---|---|---|\n" +
              "\n".join(f"| {k} | {c[0]} | {c[1]} |" for k, c in v["coordinates_mm_xy_relative"].items()) +
              f"\n\n## 3. Antigravity Scene Spec\n| Frame | STEP text | Draw |\n|---|---|---|\n{rows}\n\nRESULT: " + "; ".join(l.strip() for l in v["result_lines"]) + "\n")
        (d / "spec.md").write_bytes(md.encode("utf-8"))
        if not g.no_png: plot(v, d / "ref.png")
        idx[v["id"]] = {"id": v["id"], "question": p["q"], "route": "POINTS", "status": v["status"], "qc_pass": v["checks"]["pass"]}
        bad += not v["checks"]["pass"]
        print(v["id"], v["checks"]["pass"], v["frame_path"], v["layout"]["scale_units_per_mm_max"])
    dump(ip, sorted(idx.values(), key=lambda e: e["question"])); dump(sp, steps_db, 1)
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
