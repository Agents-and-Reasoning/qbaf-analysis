"""T3/B2b: 2-chain model for EB attack-only multitrees, version 2 (replaces t3_b2b_eb_chain.py, whose
DE did not converge with offsets in [0,3]).  [Added by Claude]

Model (T3 brief section 2): x is a source with FS s; branch A: x -> a1 -> ... -> t (P arguments),
branch B: x -> b1 -> ... -> t' (Q arguments); optional prefix x -> p1 -> b (r = 1). Every chain
argument has IS w in [0,1] and a constant co-attacker offset c in [0, CMAX] (offsets=True) or c = 0.
EB closed form u -> 1-(1-w^2)/(1+w e^{-c-u}); Delta on a 201-point grid of s.

For each configuration: DE on the ratio margin/max|Delta| (3 seeds), then DE on the absolute margin
(2 seeds + a run started around the best ratio point + for offsets=True a run started around the
best offsets=False point with c = 0), then Nelder-Mead polish of the margin on a 2001-point grid.
Parity-mismatched (P,Q) (impossible by Lemma P) get 1 seed each, as a sanity check.
Writes t3_data/b2b/eb_chain_model_v2.json.
"""
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution, minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3_b2b_helpers as H  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t3_data", "b2b")
CMAX = 2.0


class ChainObj:
    def __init__(self, r, P, Q, mode, offsets, grid):
        self.r, self.P, self.Q, self.mode, self.offsets, self.grid = r, P, Q, mode, offsets, grid
        self.nev = 0

    def delta(self, X):
        X = np.atleast_2d(X)
        k = 2 if self.offsets else 1
        nodes = self.r + self.P + self.Q
        ws = X[0:nodes * k:k]
        cs = X[1:nodes * k:k] if self.offsets else np.zeros_like(ws)
        u = np.broadcast_to(self.grid[None, :], (X.shape[1], len(self.grid)))
        for i in range(self.r):
            u = H.eb_phi(u, ws[i][:, None], cs[i][:, None])
        ua, ub = u, u
        for i in range(self.r, self.r + self.P):
            ua = H.eb_phi(ua, ws[i][:, None], cs[i][:, None])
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


def cloud(x0, hi, npop, rng, scale=0.02):
    init = np.clip(x0[None, :] + scale * hi * rng.standard_normal((npop, len(x0))), 0, hi)
    init[0] = x0
    return init


def main(maxiter=800, popsize=20):
    t0 = time.time()
    rng = np.random.default_rng(11)
    g201, g2001 = np.linspace(0, 1, 201), np.linspace(0, 1, 2001)
    configs = [(0, P, Q) for P in range(1, 6) for Q in range(1, P + 1)] + [(1, 1, 1), (1, 2, 2)]
    out = {"CMAX": CMAX, "maxiter": maxiter, "popsize": popsize, "runs": []}
    best_nooff = {}
    tot = 0
    for offsets in (False, True):
        for r, P, Q in configs:
            nodes = r + P + Q
            bounds = ([(0.0, 1.0), (0.0, CMAX)] * nodes) if offsets else [(0.0, 1.0)] * nodes
            hi = np.array([b[1] for b in bounds])
            parity_ok = (P - Q) % 2 == 0
            seeds = 3 if parity_ok else 1
            o = ChainObj(r, P, Q, "ratio", offsets, g201)
            br, xr = -9.0, None
            for sd in range(seeds):
                v, x = de(o, bounds, sd, maxiter, popsize)
                if v > br:
                    br, xr = v, x
            om = ChainObj(r, P, Q, "margin", offsets, g201)
            npop = popsize * len(bounds)
            cand = [de(om, bounds, sd, maxiter, popsize) for sd in range(max(1, seeds - 1))]
            cand.append(de(om, bounds, 99, maxiter, popsize, init=cloud(xr, hi, npop, rng)))
            if offsets and (r, P, Q) in best_nooff:
                x0 = np.zeros(len(bounds))
                x0[0::2] = best_nooff[(r, P, Q)]
                cand.append(de(om, bounds, 98, maxiter, popsize, init=cloud(x0, hi, npop, rng)))
            bm, xm = max(cand, key=lambda z: z[0])
            # Nelder-Mead polish on the fine grid
            fine = ChainObj(r, P, Q, "margin", offsets, g2001)
            f = lambda z: float(fine(np.clip(z, 0, hi)[:, None])[0])
            pol = minimize(f, xm, method="Nelder-Mead",
                           options=dict(maxiter=4000, xatol=1e-9, fatol=1e-14))
            xp = np.clip(pol.x, 0, hi)
            mp_ = -f(xp)
            if mp_ < -f(xm):
                xp, mp_ = xm, -f(xm)
            if not offsets:
                best_nooff[(r, P, Q)] = xp
            nev = o.nev + om.nev + fine.nev
            tot += nev
            out["runs"].append({"offsets": offsets, "r": r, "P": P, "Q": Q, "dim": len(bounds),
                                "parity_ok": parity_ok, "ratio_best": br, "margin_de": bm,
                                "margin_polished_2001": mp_, "x": [float(v) for v in xp],
                                "n_evals": int(nev)})
            print(f"[{time.time() - t0:7.1f}s] offsets={offsets} r={r} P={P} Q={Q} ratio={br:.4g} "
                  f"margin_de={bm:.4g} polished={mp_:.4g}", flush=True)
    out["total_evals"] = int(tot)
    out["seconds"] = time.time() - t0
    H.save_json(out, os.path.join(OUT, "eb_chain_model_v2.json"))
    print("done", tot, "evals", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
