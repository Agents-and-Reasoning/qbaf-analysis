"""T3/B1: constructive search for EB strong PNM in attack-only multitrees, shapes (2,2) and (3,1).
[Claude, T3, B1]

Idea (Sec. 3 of findings): with the last level of both branches written out, D(u)=0 becomes
  (2,2):  e(K2-K4) + K2*b4*exp(psi3(u)) - K4*b2*exp(psi1(u)) = 0,   psi_i = 1 - phi_i,
  (3,1):  (K4-K3) + K4*b3*exp(-v2(u)) - K3*b4*exp(-u) = 0,          v2 = phi2(phi1(u)),
(K = 1-w^2, b = w*exp(-A)), whose three coefficients can be prescribed freely up to a small common
scale. So D has two sign changes as soon as the u-dependent part has an interior strict extremum.
The search parametrises (first levels, ratio, offset position, scale) and evaluates the true D.
Usage: python t3_b1_eb_constructive.py OUT.json
"""
import json
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

import t3_b1_helpers as H

U = np.linspace(0, 1, 2001)
SEM = "EulerBased"


def _offset(Ft, gpos):
    best = None
    for sg in (1, -1):
        d = sg * Ft
        j = int(np.argmin(d))
        if 0 < j < len(d) - 1:
            top = min(d[:j].max(), d[j + 1:].max())
            if best is None or top - d[j] > best[0]:
                best = (top - d[j], -sg * (d[j] + gpos * (top - d[j])))
    return None if best is None else best[1]


def decode31(z):
    w1, A1, w2, A2, rpos, gpos, loglam, K4 = z
    v2 = H.chain_eval(SEM, "att", [(w1, A1), (w2, A2)], U)
    E1, E2 = np.exp(-v2), np.exp(-U)
    R = np.gradient(v2, U) * E1 / E2
    rho = R.min() + rpos * (R.max() - R.min())
    c0 = _offset(E1 - rho * E2, gpos)
    if c0 is None:
        return None
    lam = np.exp(loglam)
    K3 = K4 - lam * c0
    if not 0 < K3 < 1:
        return None
    b3, b4 = lam / K4, lam * rho / K3
    w3, w4 = np.sqrt(1 - K3), np.sqrt(1 - K4)
    if not (0 < b3 <= w3 and 0 < b4 <= w4):
        return None
    return [(w1, A1), (w2, A2), (w3, float(np.log(w3 / b3)))], [(w4, float(np.log(w4 / b4)))]


def decode22(z):
    w1, A1, w3, A3, rpos, gpos, loglam, K4 = z
    K1, K3 = 1 - w1 ** 2, 1 - w3 ** 2
    b1, b3 = w1 * np.exp(-A1), w3 * np.exp(-A3)
    p1, p3 = K1 / (1 + b1 * np.exp(-U)), K3 / (1 + b3 * np.exp(-U))
    dp1 = K1 * b1 * np.exp(-U) / (1 + b1 * np.exp(-U)) ** 2
    dp3 = K3 * b3 * np.exp(-U) / (1 + b3 * np.exp(-U)) ** 2
    R = dp3 * np.exp(p3) / (dp1 * np.exp(p1))
    rho = R.min() + rpos * (R.max() - R.min())
    c0 = _offset(np.exp(p3) - rho * np.exp(p1), gpos)
    if c0 is None:
        return None
    lam = np.exp(loglam)
    K2 = K4 + lam * c0 / np.e
    if not 0 < K2 < 1:
        return None
    w2, w4 = np.sqrt(1 - K2), np.sqrt(1 - K4)
    b4, b2 = lam / K2, lam * rho / K4
    if not (0 < b4 <= w4 and 0 < b2 <= w2):
        return None
    return [(w1, A1), (w2, float(np.log(w2 / b2)))], [(w3, A3), (w4, float(np.log(w4 / b4)))]


class Obj:
    def __init__(self, dec):
        self.dec = dec

    def __call__(self, z):
        d = self.dec(z)
        if d is None:
            return 1.0
        Uc = U[::4]
        D = H.chain_eval(SEM, "att", d[0], Uc) - H.chain_eval(SEM, "att", d[1], Uc)
        return -H.strong_margin(D)[0]


if __name__ == "__main__":
    out = []
    for name, dec, Amax in (("(3,1)", decode31, 3.0), ("(2,2)", decode22, 3.0)):
        for seed in (0, 1):
            b = [(0, 1), (0, Amax), (0, 1), (0, Amax), (0, 1), (0, 1), (-14, 0), (0, 1)]
            t0 = time.time()
            r = differential_evolution(Obj(dec), b, seed=seed, maxiter=250, popsize=20, tol=1e-15,
                                       polish=False, workers=1)
            p1, p2 = dec(r.x)
            rec = {"shape": name, "seed": seed, "margin_grid": float(-r.fun),
                   "p1": [list(map(float, q)) for q in p1], "p2": [list(map(float, q)) for q in p2],
                   "secs": round(time.time() - t0, 1)}
            out.append(rec)
            print(rec, flush=True)
            json.dump(out, open(sys.argv[1], "w"), indent=1)
