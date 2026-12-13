OrthoFlow pack: Ex.4 straight lines Q6-Q12 (STATUS: awaiting faculty confirmation of answers)
Install: put install_pack.py next to this zip, run:  python install_pack.py --target "F:\Projects\OrthoFlow Studio"
Regenerate (needs matplotlib):  python tools/solve_lines.py --givens tools/givens/ex4_lines_q06_q12.json --out problems/ex4
New problem: add an entry to a givens JSON (route + given values), run the solver. Routes: TL_THETA_PHI, TL_TV_FV, TL_FV_BZ, ENDPROJ_POS, TL_THETA_BETA, ENDPROJ_PHI.
