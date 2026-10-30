"""Differential test: my numpy reimplementation vs. the real QBAF-Py C library."""
from qbaf import QBAFramework
from fast import *
import numpy as np, random

NAME = {"DF-QuAD":"DFQuAD_model", "SquaredDFQuAD":"SquaredDFQuAD_model",
        "QE (quad.energy)":"QuadraticEnergy_model", "Euler-based":"EulerBased_model",
        "Euler-based top":"EulerBasedTop_model"}

TOPOS = {
 "Fig1": (['x','a','b','c','t',"t'"], [('c',"t'"),('a','t'),('b','t')],
          [('x','a'),('x','b'),('x','c'),('a',"t'"),('b',"t'"),('c','t')]),
 "Fig2": (['x','d','b','a','c','t'],
          [('x','d'),('x','b'),('x','a'),('d','c'),('b','t'),('a','t'),('c','t')], []),
 "Fig3": (['x','a','t',"t'"], [], [('x','a'),('x','t'),('x',"t'"),('a',"t'")]),
 "Fig4": (['a','x','b','t',"t'"], [('a','t'),('b',"t'")], [('x','t'),('x',"t'")]),
}

def lib_fs(nodes, att, sup, tau, sem):
    f = QBAFramework(nodes, [tau[n] for n in nodes],
                     list(att), list(sup), semantics=NAME[sem])
    return {n: f.final_strengths[n] for n in nodes}

rng = random.Random(2024); worst = {}
for tname,(nodes,att,sup) in TOPOS.items():
    ev = make_eval(nodes,att,sup)
    for sem in NAME:
        m = 0.0
        for _ in range(300):
            tau = {n: round(rng.random(),4) for n in nodes}
            mine = ev(tau, np.array([tau['x']]), sem)
            theirs = lib_fs(nodes, att, sup, tau, sem)
            m = max(m, max(abs(float(mine[n][0]) - theirs[n]) for n in nodes))
        worst[(tname,sem)] = m

print("Max |mine - QBAF-Py| over 300 random initial-strength assignments per cell:\n")
print(f"{'':20}" + "".join(f"{t:>12}" for t in TOPOS))
for sem in NAME:
    print(f"{sem:<20}" + "".join(f"{worst[(t,sem)]:12.2e}" for t in TOPOS))
mx = max(worst.values())
print(f"\nGlobal max discrepancy: {mx:.3e}  ->  {'MATCH (float noise only)' if mx < 1e-12 else 'MISMATCH'}")
