# Frame extension (v2 status): NOT YET IMPLEMENTED in Ex4LineScene. Needed for routes TL_TV_FV (Q7), TL_FV_BZ (Q8), ENDPROJ_POS (Q9), TL_THETA_BETA (Q10), ENDPROJ_PHI (Q11), ALPHA_BETA_FV (Q13), TV_THETA_PHI (Q14), ENDPROJ_FV_THETA (Q15), TL_FV_ALPHA (Q16), PHI_TV_BY (Q17). Frame B8 (optional quadrants/traces) is also pending.
# When implemented, merge these into docs/STANDARDS.md section 5 and delete this file.
New frame IDs used by problems/ex4 packs. Line classes and holds: see docs/STANDARDS.md.
- B3-T1 (trapezoid, TV leg): mark b1 on TV baseline (ab1 = TV), perpendicular at b1, compass centre a' r = TL cuts it at b1' ; protractor reads theta. 2H 1.5 faint.
- B3-T2 (trapezoid, FV leg): mark b2' on FV baseline (a'b2' = FV), perpendicular at b2', compass centre a r = TL cuts it at b2 ; protractor reads phi. 2H 1.5 faint.
- B3-beta: protractor at a sets beta to XY; compass centre a r = ab1 cuts it at b. (Q10)
- "(derived)" B3-theta / B3-phi: after b' and b exist, rotate TV/FV to the baseline and read the true angle. May appear AFTER B6.
- Locus rule: only lines labelled "Locus of ..." are dash-dot; every other compass arc is 2H continuous.
- Points on a plane (z=0 or y=0): a' or a sits ON XY; draw no dimension for 0.
- Behind VP => TV plots ABOVE XY; below HP => FV plots BELOW XY.
- Scale: use scale_units_per_mm_max from each verified.json (Q8 needs ~0.045, not 0.05).
- B3-α (Q13, Q16): protractor at a' sets alpha to the FV baseline; scale marks FV to b'. 2H faint.
- B3-β (Q13): vertical projector from b'; protractor at a sets beta to the TV baseline; the ray meets the projector at b. 2H faint.
- B3-TV (Q14): mark b1 on the TV baseline (ab1 = TV), raise the projector, protractor at a' sets theta, the ray cuts it at b1' (a'b1' = TL).
- Q15 B2 variant: plot a', a, the end projector, and cut it with a compass centre a' r = FV to get b'.
- Q16 reuses B3-T2 (FV leg trapezoid) after B3-α; Q17 reuses B3-φ/B4/B5/B6/derived B3-θ of the ENDPROJ_PHI path with TV as the compass radius.
