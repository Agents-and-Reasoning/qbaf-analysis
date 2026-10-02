"""T3/B2b: exhaustive 1-decimal search for a given shape (all IS in {0,0.1,...,1}); margins on the 0.01 and
0.1 grids of tau(x). [Added by Claude]  usage: from t3_b2b_onedec import onedec"""
import itertools
import numpy as np
import t3_b2b_helpers as H


def onedec(G, sem, free, x="x", t="t", t2="t'", chunk=20000, top=5):
    vals = np.arange(11) / 10
    combos = np.array(list(itertools.product(range(11), repeat=len(free))), dtype=float) / 10
    out = {}
    for name, grid in (("g01", np.linspace(0, 1, 101)), ("g1", np.linspace(0, 1, 11))):
        obj = H.Objective(G, sem, x, t, t2, free, grid, "margin")
        best = []
        for c0 in range(0, len(combos), chunk):
            X = combos[c0:c0 + chunk].T
            m = -obj(X)
            for j in np.argsort(-m)[:top]:
                best.append((float(m[j]), [float(v) for v in combos[c0 + j]]))
        best.sort(key=lambda z: -z[0])
        out[name] = best[:top]
    out["n_assignments"] = len(combos)
    return out
