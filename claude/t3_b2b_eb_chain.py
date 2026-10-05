"""T3/B2b: the 2-chain model of the T3 brief, section 2, for EB attack-only multitrees.  [Added by Claude]

x (source, FS = tau(x) = s) -> prefix p1..pr -> branch point b; branch A: b -> a1 -> ... -> t (length P),
branch B: b -> b1 -> ... -> t' (length Q). Every chain argument n has IS w_n in [0,1] and a constant
co-attacker offset c_n in [0, CMAX] (c_n = total FS of its constant attackers). Final strengths
via the closed-form EB map u -> 1-(1-w^2)/(1+w e^{-c-u}).

For each (r, P, Q) with r in {0,1}, 1 <= Q <= P <= 5 (P,Q and Q,P are symmetric):
  * DE maximising the ratio margin/max|Delta| (`seeds` seeds),
  * DE maximising the absolute margin (`seeds` seeds + one run around the best ratio point),
both on the 201-point grid of s. Also, for comparison, the same with all offsets c fixed to 0.
Writes t3_data/b2b/eb_chain_model.json.
"""
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3_b2b_helpers as H  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t3_data", "b2b")
CMAX = 3.0
GRID = np.linspace(0, 1, 201)


class ChainObj:
    def __init__(self, r, P, Q, mode, offsets=True):
        self.r, self.P, self.Q, self.mode, self.offsets = r, P, Q, mode, offsets
        self.nev = 0

    def unpack(self, X):
        # X: (D, S); layout: per node (w, c) for prefix, A, B; or only w if no offsets
        k = 2 if self.offsets else 1
        nodes = self.r + self.P + self.Q
        ws = X[0:nodes * k:k]
        cs = X[1:nodes * k:k] if self.offsets else np.zeros_like(ws)
        return ws, cs

    def delta(self, X):
        X = np.atleast_2d(X)
        ws, cs = self.unpack(X)
        u = np.broadcast_to(GRID[None, :], (X.shape[1], len(GRID)))
        for i in range(self.r):
            u = H.eb_phi(u, ws[i][:, None], cs[i][:, None])
        ua = u
        for i in range(self.r, self.r + self.P):
            ua = H.eb_phi(ua, ws[i][:, None], cs[i][:, None])
        ub = u
        for i in range(self.r + self.P, self.r + self.P + self.Q):
            ub = H.eb_phi(ub, ws[i][:, None], cs[i][:, None])
        return ua - ub

    def __call__(self, X):
        D = self.delta(X)
        self.nev += D.shape[0]
        m = H.strong_margin(D)
        if self.mode == "ratio":
            sc = np.abs(D).max(-1)
            return -np.where(sc > 1e-11, m / np.maximum(sc, 1e-300), -1.0)
        return -m


def de(obj, bounds, seed, maxiter, popsize, init=None):
    kw = dict(bounds=bounds, seed=seed, maxiter=maxiter, popsize=popsize, polish=False, tol=0,
              vectorized=True, updating="deferred", mutation=(0.5, 1.0), recombination=0.7)
    if init is not None:
        kw["init"] = init
    res = differential_evolution(obj, **kw)
    return -float(res.fun), res.x


def main(seeds=4, maxiter=400, popsize=15):
    t0 = time.time()
    rng = np.random.default_rng(7)
    out = {"CMAX": CMAX, "grid": len(GRID), "seeds": seeds, "maxiter": maxiter,
           "popsize": popsize, "runs": []}
    tot = 0
    for offsets in (True, False):
        for r in (0, 1):
            for P in range(1, 6):
                for Q in range(1, P + 1):
                    nodes = r + P + Q
                    bounds = ([(0.0, 1.0), (0.0, CMAX)] * nodes) if offsets else [(0.0, 1.0)] * nodes
                    rec = {"offsets": offsets, "r": r, "P": P, "Q": Q, "dim": len(bounds)}
                    o = ChainObj(r, P, Q, "ratio", offsets)
                    br, xr = -9, None
                    for sd in range(seeds):
                        v, x = de(o, bounds, sd, maxiter, popsize)
                        if v > br:
                            br, xr = v, x
                    om = ChainObj(r, P, Q, "margin", offsets)
                    bm, xm = -9, None
                    npop = popsize * len(bounds)
                    hi = np.array([b[1] for b in bounds])
                    init = np.clip(xr[None, :] + 0.02 * hi * rng.standard_normal((npop, len(bounds))),
                                   0, hi)
                    init[0] = xr
                    for sd in list(range(seeds)) + ["init"]:
                        if sd == "init":
                            v, x = de(om, bounds, 99, maxiter, popsize, init=init)
                        else:
                            v, x = de(om, bounds, sd, maxiter, popsize)
                        if v > bm:
                            bm, xm = v, x
                    rec.update(ratio_best=br, ratio_x=[float(v) for v in xr], margin_best=bm,
                               margin_x=[float(v) for v in xm], n_evals=o.nev + om.nev)
                    tot += o.nev + om.nev
                    out["runs"].append(rec)
                    print(f"[{time.time() - t0:7.1f}s] offsets={offsets} r={r} P={P} Q={Q} "
                          f"ratio={br:.4g} margin={bm:.4g}", flush=True)
    out["total_evals"] = tot
    out["seconds"] = time.time() - t0
    H.save_json(out, os.path.join(OUT, "eb_chain_model.json"))
    print("done", tot, "evals", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
