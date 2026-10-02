"""T3/B1: strong-PNM search on the two-chain model of one-polarity multitrees.  [Claude, T3, B1]

For each semantics, polarity and pair of branch lengths (m1, m2) (m1 >= 1 is the branch whose
last IS is optimised on an inner grid; m2 may be 0, meaning t' = b = x), run differential
evolution (workers=2) on the remaining parameters and store the best strong margin found on the
grid, with parameters.  Certification happens in the notebook.

Usage: python t3_b1_chainsearch.py OUT.json POL(att|sup) [seed]
"""
import json
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

import t3_b1_helpers as H

SEMS = ["QuadraticEnergy", "SquaredDFQuAD", "EulerBased", "EulerBasedTop", "DFQuAD"]
SHAPES = {
    "att": [(1, 1), (2, 0), (2, 2), (3, 1), (4, 0)],
    "sup": [(1, 0), (1, 1), (2, 0), (2, 1), (3, 0), (2, 2), (3, 1)],
}


def run(sem, pol, m1, m2, seed, maxiter=150, popsize=12):
    obj = H.ChainObjective(sem, pol, m1, m2, nU=301, nW=151)
    b = obj.bounds(H.cmax_for(sem, 3))
    t0 = time.time()
    r = differential_evolution(obj, b, seed=seed, maxiter=maxiter, popsize=popsize, tol=1e-14,
                               polish=False, workers=2, updating="deferred")
    m, wt = obj.best(r.x)
    p1, p2 = obj.decode(r.x, wt)
    return {"sem": sem, "pol": pol, "m1": m1, "m2": m2, "seed": seed, "margin_grid": m,
            "p1": [list(map(float, q)) for q in p1], "p2": [list(map(float, q)) for q in p2],
            "nfev": int(r.nfev), "secs": round(time.time() - t0, 1)}


if __name__ == "__main__":
    out = sys.argv[1]
    pols = [sys.argv[2]]
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    res = []
    for pol in pols:
        for sem in SEMS:
            for (m1, m2) in SHAPES[pol]:
                rec = run(sem, pol, m1, m2, seed)
                res.append(rec)
                print(f"{sem:16s} {pol} ({m1},{m2}) margin {rec['margin_grid']:.3e}  {rec['secs']}s", flush=True)
                with open(out, "w") as f:
                    json.dump(res, f, indent=1)
