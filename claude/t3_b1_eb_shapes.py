"""T3/B1: EB strong PNM in attack-only multitrees, all branch-length pairs (m1, m2) with
m1, m2 >= 1, m1 = m2 mod 2, (m1, m2) != (1, 1), m1 >= m2, m1 + m2 <= 8.  [Claude, T3, B1]

Proposition E (findings Sec. 3.6): with V_i = branch i without its topic (identity if m_i = 1),
sign D = sign F,  F(u) = (K_t' - K_t) + K_t' b_t exp(-V1(u)) - K_t b_t' exp(-V2(u)),
K = 1 - w^2, b = w exp(-A).  A strong PNM exists (for these inner parameters) iff
E_rho = exp(-V1) - rho exp(-V2) is not monotone on [0,1] for some rho > 0; the topic parameters
are then obtained by a small common scale lam.  Search: inner parameters, rho, offset, lam, kappa.
Usage: python t3_b1_eb_shapes.py OUT.json
"""
import json
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

import t3_b1_helpers as H

SEM = "EulerBased"
U = np.linspace(0, 1, 2001)


def decode(z, m1, m2):
    z = list(z)
    inner1 = [(z.pop(0), z.pop(0)) for _ in range(m1 - 1)]
    inner2 = [(z.pop(0), z.pop(0)) for _ in range(m2 - 1)]
    rpos, gpos, loglam, kappa = z
    V1 = H.chain_eval(SEM, "att", inner1, U)
    V2 = H.chain_eval(SEM, "att", inner2, U)
    e1, e2 = np.exp(-V1), np.exp(-V2)
    d1, d2 = np.gradient(e1, U), np.gradient(e2, U)
    if np.any(d2 == 0):
        return None
    R = d1 / d2
    if R.max() <= 0:
        return None
    lo = max(R.min(), 0.0)
    rho = lo + rpos * (R.max() - lo)
    if rho <= 0:
        return None
    Et = e1 - rho * e2
    best = None
    for sg in (1, -1):
        d = sg * Et
        j = int(np.argmin(d))
        if 0 < j < len(d) - 1:
            top = min(d[:j].max(), d[j + 1:].max())
            if best is None or top - d[j] > best[0]:
                best = (top - d[j], -sg * (d[j] + gpos * (top - d[j])))
    if best is None:
        return None
    c0 = best[1]
    lam = np.exp(loglam)
    Kt2, Kt = kappa, kappa - lam * c0
    if not 0 < Kt < 1:
        return None
    bt, bt2 = lam / Kt2, lam * rho / Kt
    wt, wt2 = np.sqrt(1 - Kt), np.sqrt(1 - Kt2)
    if not (0 < bt <= wt and 0 < bt2 <= wt2):
        return None
    return inner1 + [(float(wt), float(np.log(wt / bt)))], inner2 + [(float(wt2), float(np.log(wt2 / bt2)))]


class Obj:
    def __init__(self, m1, m2):
        self.m1, self.m2 = m1, m2

    def __call__(self, z):
        d = decode(z, self.m1, self.m2)
        if d is None:
            return 1.0
        Uc = U[::4]
        D = H.chain_eval(SEM, "att", d[0], Uc) - H.chain_eval(SEM, "att", d[1], Uc)
        return -H.strong_margin(D)[0]


if __name__ == "__main__":
    shapes = [(2, 2), (3, 1), (3, 3), (4, 2), (5, 1), (4, 4), (5, 3), (6, 2), (7, 1)]
    out = []
    for m1, m2 in shapes:
        b = [(0, 1), (0, 2)] * (m1 + m2 - 2) + [(0, 1), (0, 1), (-14, 0), (0.01, 0.99)]
        t0 = time.time()
        r = differential_evolution(Obj(m1, m2), b, seed=0, maxiter=200, popsize=15, tol=1e-15,
                                   polish=False, workers=1)
        d = decode(r.x, m1, m2)
        rec = {"m1": m1, "m2": m2, "margin_grid": float(-r.fun),
               "p1": None if d is None else [list(map(float, q)) for q in d[0]],
               "p2": None if d is None else [list(map(float, q)) for q in d[1]],
               "secs": round(time.time() - t0, 1)}
        out.append(rec)
        print(m1, m2, "%.3e" % rec["margin_grid"], rec["secs"], flush=True)
        json.dump(out, open(sys.argv[1], "w"), indent=1)
