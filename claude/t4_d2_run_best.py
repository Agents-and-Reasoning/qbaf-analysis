"""T4/D2: nice positive examples with large margins (cached to t4_data/d2/best.json).  [Claude]

* Prop 12 topology (QE NM): 0.05-grid over (A=tau_a+tau_b, tau_c, tau_d), tau_t = 1 (the depth is proportional
  to tau_t), then exact depth (Lemma M) for the best candidates.
* Fig 6 topology, all five semantics: 0.05-grid over (w, w2, p, q), numeric weak/strong depths on 501 points,
  then exact depths (Lemma M, f6_exact) for the 25 best candidates per effect; the witness points of the exact
  optimum are rounded to 2 decimals and the margin recomputed in mpmath.
"""
import json
import sys
import time

import mpmath as mp
import numpy as np

sys.path.insert(0, ".")
import t4_d2_helpers as H

t0 = time.time()
out = {}
# ---------------- Prop 12
g = np.round(np.arange(0, 1.0001, 0.05), 2)
gA = np.round(np.arange(0, 2.0001, 0.05), 2)
rows = np.array([(min(A, 1.0), round(A - min(A, 1.0), 2), c, d, 1.0) for A in gA for c in g for d in g])
dep = H.p12_sweep(rows, n=501)
top = np.argsort(-dep)[:25]
cands = []
for i in top:
    r = rows[i]
    ex = H.p12_exact_depth(*[repr(float(v)) for v in r])
    cands.append({"tau": [float(v) for v in r], "num_depth": float(dep[i]), "exact_depth": ex[0], "crit_pts": ex[1]})
cands.sort(key=lambda c: -c["exact_depth"])
out["p12"] = cands
print("p12 best", cands[0], f"{time.time()-t0:.0f}s", flush=True)

# ---------------- Fig 6
grid = np.array([(a, b, c, d) for a in g for b in g for c in g for d in g])


def round_triple(sem, T, tri, effect):
    """exact (mp) margin of the triple rounded to 2 decimals."""
    pts = sorted(set(round(v, 2) for v in tri))
    if len(pts) < 3:
        return None, None
    with mp.workdps(40):
        w, w2, p, q = (mp.mpf(str(v)) for v in T)
        d = [H.f6_delta_mp(sem, w, w2, p, q, mp.mpf(str(s))) for s in pts]
    if effect == "weak":
        m = min(d[1] - d[0], d[1] - d[2]) if d[1] > d[0] else min(d[0] - d[1], d[2] - d[1])
    else:
        sg = 1 if d[0] > 0 else -1
        m = min(sg * d[0], -sg * d[1], sg * d[2])
    return pts, float(m)


for sem in H.SEMS:
    wd = np.empty(len(grid)); sd = np.empty(len(grid))
    for i in range(0, len(grid), 2000):
        _, A, B = H.f6_batch_curves(sem, grid[i:i + 2000], n=501)
        wd[i:i + 2000], sd[i:i + 2000] = H.turn_depth(A - B), H.alt_depth(A - B)
    res = {"n_grid": len(grid), "n_weak": int((wd > 1e-12).sum()), "n_strong": int((sd > 1e-12).sum())}
    for eff, arr in (("weak", wd), ("strong", sd)):
        if arr.max() <= 1e-12:
            res[eff] = None
            continue
        best = []
        for i in np.argsort(-arr)[:25]:
            T = [float(v) for v in grid[i]]
            ex = H.f6_exact(sem, *T)
            tri = ex["weak_triple" if eff == "weak" else "strong_triple"]
            dep_ex = ex["weak_depth" if eff == "weak" else "strong_depth"]
            rp, rm = round_triple(sem, T, tri, eff) if tri else (None, None)
            best.append({"tau": T, "num_depth": float(arr[i]), "exact_depth": dep_ex, "exact_triple": tri,
                         "pts2": rp, "margin2": rm})
        best.sort(key=lambda c: -(c["margin2"] or -1))
        res[eff] = best
    out[H.SHORT[sem]] = res
    print(sem, res["n_weak"], res["n_strong"], (res["weak"] or [None])[0], (res["strong"] or [None])[0],
          f"{time.time()-t0:.0f}s", flush=True)
json.dump(out, open("t4_data/d2/best.json", "w"), indent=1)
