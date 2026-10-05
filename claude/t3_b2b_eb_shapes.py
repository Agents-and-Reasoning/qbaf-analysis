"""T3/B2b: strong PNM search over all reduced shapes of a class (default: EB, attack-only multitrees).
[Added by Claude]

For every reduced shape (x a source, core of x-dependent ancestors of t/t', constant source
co-parents; see T3_B2b.md Lemma R) with n_min <= n <= n_max arguments:
  1. `n_rand` random IS assignments (uniform [0,1]), margin on the 0.01 grid of tau(x);
  2. DE (vectorised, 1 process) maximising the scale-free ratio margin/max|Delta|, `seeds` seeds;
  3. DE maximising the absolute margin, `seeds` seeds, plus one run started around the best ratio point;
  4. DE on the 2-decimal grid (integrality), `seeds` seeds.
Writes nme-nb/claude/t3_data/b2b/<tag>.json.

usage: python t3_b2b_eb_shapes.py SEM POL MT N_MIN N_MAX TAG [seeds] [maxiter]
       e.g. python t3_b2b_eb_shapes.py EulerBased a 1 3 7 eb_aomt_shapes
"""
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3_b2b_helpers as H  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t3_data", "b2b")


def run(sem, pol, mt, n_min, n_max, tag, seeds=3, maxiter=300, popsize=15, n_rand=2000,
        max_sources=None):
    t0 = time.time()
    shapes = H.reduced_shapes(n_max, pol, mt, n_min=n_min, max_sources=max_sources)
    grid = np.linspace(0, 1, 101)
    rng = np.random.default_rng(12345)
    out = {"sem": sem, "pol": pol, "multitree": mt, "n_min": n_min, "n_max": n_max,
           "seeds": seeds, "maxiter": maxiter, "popsize": popsize, "n_rand": n_rand,
           "grid": "0.01", "shapes": []}
    tot_ev = 0
    for si, s in enumerate(shapes):
        G = s.qbag()
        free = s.free()
        rec = {"key": s.key(), "n": s.n, "k": s.k, "desc": s.describe(), "free": free}
        # 1. random sampling
        obj = H.Objective(G, sem, "x", "t", "t'", free, grid, "margin")
        X = rng.random((len(free), n_rand))
        m = -obj(X)
        i = int(np.argmax(m))
        rec["rand_best"] = float(m[i])
        rec["rand_tau"] = [float(v) for v in X[:, i]]
        nev = n_rand
        # 2. ratio DE
        best_ratio, xr = -9.0, None
        for sd in range(seeds):
            r = H.de_run(G, sem, "x", "t", "t'", free, grid, mode="ratio", seed=sd,
                         maxiter=maxiter, popsize=popsize)
            nev += r["nev"]
            if r["val"] > best_ratio:
                best_ratio, xr = r["val"], r["x"]
        rec["ratio_best"] = best_ratio
        rec["ratio_tau"] = [float(v) for v in xr]
        # 3. margin DE (+ one run seeded around the best ratio point)
        best_m, xm = rec["rand_best"], X[:, i]
        runs = [dict(seed=sd) for sd in range(seeds)]
        npop = popsize * len(free)
        init = np.clip(xr[None, :] + 0.02 * rng.standard_normal((npop, len(free))), 0, 1)
        init[0] = xr
        runs.append(dict(seed=99, init=init))
        for kw in runs:
            r = H.de_run(G, sem, "x", "t", "t'", free, grid, mode="margin", maxiter=maxiter,
                         popsize=popsize, **kw)
            nev += r["nev"]
            if r["val"] > best_m:
                best_m, xm = r["val"], r["x"]
        rec["margin_best"] = float(best_m)
        rec["margin_tau"] = [float(v) for v in xm]
        # 4. nice DE
        best_n, xn = -9.0, None
        for sd in range(seeds):
            r = H.de_run(G, sem, "x", "t", "t'", free, grid, mode="margin", nice=True, seed=sd,
                         maxiter=maxiter, popsize=popsize)
            nev += r["nev"]
            if r["val"] > best_n:
                best_n, xn = r["val"], r["x"]
        rec["nice_best"] = float(best_n)
        rec["nice_tau"] = [round(float(v), 2) for v in xn]
        rec["n_evals"] = int(nev)
        tot_ev += nev
        out["shapes"].append(rec)
        if si % 10 == 0 or rec["margin_best"] > 0:
            print(f"[{time.time() - t0:7.1f}s] {si + 1}/{len(shapes)} n={s.n} ratio={best_ratio:.3g} "
                  f"margin={best_m:.3g} nice={best_n:.3g} {rec['desc']}", flush=True)
    out["total_evals"] = int(tot_ev)
    out["seconds"] = time.time() - t0
    H.save_json(out, os.path.join(OUT, f"{tag}.json"))
    print("done", tag, len(shapes), "shapes", tot_ev, "evals", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    a = sys.argv[1:]
    run(a[0], a[1], bool(int(a[2])), int(a[3]), int(a[4]), a[5],
        seeds=int(a[6]) if len(a) > 6 else 3, maxiter=int(a[7]) if len(a) > 7 else 300,
        max_sources=int(a[8]) if len(a) > 8 else None)
