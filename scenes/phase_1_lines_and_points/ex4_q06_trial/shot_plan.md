# Shot Plan — 102ES Ex.4 Q6 (Trial Pilot)

- **Router Match:** `TL + θ + φ` → `B1 → B2 → B3-θ → B3-φ → B4 → B5 → B6 → B7`
- **Problem:** Line `AB`, `TL = 80 mm`, `θ = 30°` to HP, `φ = 45°` to VP, end `A` `20 mm` above HP and `10 mm` in front of VP (First Quadrant).
- **Scale & Sheet:** `SCALE = 0.05` u/mm; `XY` fixed at `y = +0.20 u`, `X0 = -0.80 u` (`0 mm`).
- **Hold Rule:** `wait = max(table_hold, VO_len) + 0.5 s` (static `-s` check uses `min_hold + 0.5 s`).

| Frame | Step | Virtual Instrument / Action | Line Class & Hex | New Labels (`<=6`) | Wait (s) |
|---|---|---|---|---|---|
| B1 | Givens & `XY` | Pin `Given` top-left; scale draws `XY` | `2H` `2.0` `#1E293B` | `Given`, `X`, `Y` | 2.0 |
| B2 | End-A Projector | Vertical scale draws `x=0` projector; plot `a'`, `a` + aligned `20`, `10` dims | `2H` `1.5` `#64748B`, dots `4.0` | `a'`, `a`, `20`, `10` | 1.7 |
| B3-θ | FV TL at `θ` | Horizontal ref at `a'`; protractor sets `θ=30°`; scale draws `a'b1'` (`TL=80`) | `2H` `1.5` `#64748B` | `θ`, `b1'`, `80` | 1.7 |
| B3-φ | TV TL at `φ` | Horizontal ref at `a`; protractor sets `φ=45°`; scale draws `ab2` (`TL=80`) | `2H` `1.5` `#64748B` | `φ`, `b2` | 1.7 |
| B4 | Locus Lines | Horizontal scale draws `Locus of b'` and `Locus of b` | **Dash-dot** `1.5` `#B91C1C` | `Locus of b'`, `Locus of b` | 1.5 |
| B5 | Arc & Projector | Vertical projectors `b1'→b1`, `b2→b2'`; unlabelled compass arcs `a'(FV)` & `a(TV)` | `2H` `1.5` `#64748B` (no dash-dot) | `b1`, `b2'` | 1.7 |
| B6 | Locate `b'`, `b` | Mark arc-locus intersections `b'`, `b`; faint `a'b'`, `ab`, end projector `b'-b` | `2H` `1.5` `#64748B`, dots `4.0` | `b'`, `b` | 1.5 |
| B7 | Final Darkening | Re-stroke **only** `a'b'` (FV) & `ab` (TV) to **HB**; add `α`, `β`, `RESULT` box | **HB** `4.0` `#0F172A` | `α`, `β`, `RESULT` | 2.5 |
