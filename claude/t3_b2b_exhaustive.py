"""T3/B2b: exhaustive 2-decimal search for two-branch multitree shapes without co-parents.  [Added by Claude]

Shape: x (source) -> chain A of length P ending in t, x -> chain B of length Q ending in t'. Edge
polarities given per chain ('a' attack, 's' support), e.g. A="aa", B="aa" (attack-only, n = 1+P+Q).
Every IS of a chain argument ranges over {0, 0.01, ..., 1}; tau(x) over the same grid.
sigma(t) depends only on chain A's IS values, sigma(t') only on chain B's, so we compute both curve
families once and test all pairs (strong-PNM margin on the 0.01 grid of tau(x)).
Keeps the top K pairs. Writes t3_data/b2b/exh_<sem>_<A>_<B>.json.

usage: python t3_b2b_exhaustive.py SEM A B [K]
"""
import itertools
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nmelib as L  # noqa: E402
import t3_b2b_helpers as H  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t3_data", "b2b")
GRID = np.linspace(0, 1, 101)
VALS = np.round(np.arange(101) / 100, 2)


def family(sem, pols, prefix):
    """All curves sigma(end of chain)(s) for IS in VALS^len(pols). Returns (params (N,P), curves (N,101))."""
    P = len(pols)
    names = [f"{prefix}{i + 1}" for i in range(P)]
    att, sup = [], []
    prev = "x"
    for nm, p in zip(names, pols):
        (att if p == "a" else sup).append((prev, nm))
        prev = nm
    G = L.QBAG({"x": 0.5, **{n: 0.5 for n in names}}, att=att, sup=sup)
    params = np.array(list(itertools.product(range(101), repeat=P)), dtype=np.int16)
    tau = {n: (params[:, i] / 100.0)[:, None] for i, n in enumerate(names)}
    sig = G.sweep(sem, "x", GRID, tau=tau)
    return params, sig[names[-1]], G, names


def main(sem, A, B, K=40):
    t0 = time.time()
    pa, Fa, Ga, na = family(sem, A, "a")
    if A == B:
        pb, Fb = pa, Fa
    else:
        pb, Fb, Gb, nb = family(sem, B, "b")
    same = A == B
    top = []  # (margin, i, j)
    thr = -np.inf
    chunk = max(1, 2_000_000 // 101)
    npairs = 0
    pos_pairs = 0
    for i in range(len(Fa)):
        j0 = i + 1 if same else 0
        for c0 in range(j0, len(Fb), chunk):
            D = Fa[i][None, :] - Fb[c0:c0 + chunk]
            m = H.strong_margin(D)
            npairs += len(m)
            pos_pairs += int((m > 0).sum())
            if len(top) < K:
                idx = np.argsort(-m)[:K]
            else:
                idx = np.where(m > thr)[0]
            for j in idx:
                top.append((float(m[j]), i, c0 + int(j)))
            if len(top) > 4 * K:
                top.sort(reverse=True)
                top = top[:K]
                thr = top[-1][0]
        if i % 2000 == 0:
            print(f"[{time.time() - t0:6.0f}s] i={i}/{len(Fa)} best={max(top)[0] if top else None:.4g} "
                  f"pos={pos_pairs}", flush=True)
    top.sort(reverse=True)
    top = top[:K]
    res = []
    for m, i, j in top:
        D = Fa[i] - Fb[j]
        mm, pts = H.strong_points(D, GRID)
        res.append({"margin_grid": m, "tauA": [int(v) / 100 for v in pa[i]],
                    "tauB": [int(v) / 100 for v in pb[j]], "points": [round(p, 2) for p in pts]})
    out = {"sem": sem, "A": A, "B": B, "n_args": 1 + len(A) + len(B), "pairs_tested": npairs,
           "pairs_positive": pos_pairs, "top": res, "seconds": time.time() - t0}
    H.save_json(out, os.path.join(OUT, f"exh_{H.SEM_SHORT[sem]}_{A}_{B}.json"))
    print("done", sem, A, B, npairs, "pairs", pos_pairs, "positive; best",
          res[0] if res else None, f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 40)
