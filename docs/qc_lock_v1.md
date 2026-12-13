# QC Lock v1.0 for edg-adtw-core
1. P3: write "in front of / behind"; remove "IFO".
2. Add P1b (profile-plane reference line; plot point at given x-distance from RPP/LPP) and P2b (side view a''; First Angle: RHSV left of FV, LHSV right of FV). Add a'' to the notation list.
3. Q5 inverse mode: run P3 (quadrant from view positions) BEFORE P2 (assume suitable distances).
4. Room/Road: add R0 (floor=HP, one wall=VP, adjacent wall=profile plane for Q18, Q20, Q21; compass/bearing step so "30° east of south" = TV angle to the N-S line for Q19, E5). R5 must also report slope and direction when asked.
5. Locus rule: any line/arc labelled "Locus of ..." is dash-dot 1.5 #B91C1C. Unlabelled compass arcs stay 2H continuous 1.5 #64748B. Fix B5 accordingly.
6. RESULT box: bottom-right default; bottom-left only on overlap.
## Given-Set Router (ONLY in edg-projections-points-lines)
| Given set | Problems | Frame path |
| TL + θ + φ | Q6, Q12 | B1,B2,B3-θ,B3-φ,B4,B5,B6,B7 |
| One angle + one length + end positions (derive TL in QC) | Q11,Q14,Q15,Q17 | B1,B2,derive-TL note, B3 variant for the given angle, B4-B7 |
| Apparent angle α or β given | Q10,Q13,Q16 | Draw given-angle view first, project other view, TL by rotation |
| Lengths and positions only | Q7,Q8,Q9 | Trapezoid/end-projector method, then TL by rotation |
(Re-confirm each assignment against faculty-verified values per problem.)
