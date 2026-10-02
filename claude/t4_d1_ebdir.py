"""T4 / D1: NM under EB with a direct edge x -> t (class DIR).  [Written by Claude, task T4, agent D1]

Corollary S1 (findings): with a direct edge, EB has no NM on n <= 5 arguments. This script
  (1) screens every signed 6-argument reduced DIR shape (all signings of all unsigned shapes with an edge x->t)
      with Lemma S at L = 1/4 and with the refined node bounds L_v = Lambda(alpha_max(v)) (see refined_L);
  (2) searches the survivors (random + DE) under EB;
  (3) searches the 7-argument candidate x -> t (attack), x + m1..m5, m_i + t (and its sign variants).
Writes t4_data/d1/ebdir_n6.json, ebdir_n7.json (search format) and ebdir_screen.json.
Two worker processes at most.
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t4_d1_helpers as D  # noqa: E402
import t4_d1_search as SR  # noqa: E402


def Lambda(amax):
    """sup over w in [0,1], alpha <= amax of (1 - w^2) w e^alpha / (1 + w e^alpha)^2 (EB influence slope).
    For fixed w the slope is unimodal in y = w e^alpha with peak at y = 1; the sup is attained at alpha = amax
    (y <= 1 there for the maximising w) -- computed numerically on a fine w grid plus a safety factor."""
    w = np.linspace(1e-6, 1, 200001)
    y = w * math.exp(amax)
    v = (1 - w * w) * y / (1 + y) ** 2
    return float(min(0.25, v.max() * (1 + 1e-6)))


def refined_bounds(n, edges):
    """Node bounds L_v = Lambda(#supporters of v) (FS in [0,1] => alpha_v <= #supporters)."""
    nsup = [0] * n
    for u, v, p in edges:
        if p == 0:
            nsup[v] += 1
    return {v: Lambda(nsup[v]) for v in range(n)}


def secant_range_nodes(n, edges, Lv):
    R0 = D._reach_from(n, edges, 0)
    order = D.H3.topo_order(n, edges)
    var = [v for v in order if v in R0 and v not in (0, 1)]
    V = np.array(list(itertools.product((0.0, 1.0), repeat=len(var)))) if var else np.zeros((1, 0))
    lam = {v: V[:, i] * Lv[v] for i, v in enumerate(var)}
    Q = {0: np.ones(len(V))}
    for v in order:
        if v == 0 or v not in R0:
            continue
        a = sum(((-1) ** p) * Q[u] for u, w, p in edges if w == v and u in R0)
        if v == 1:
            return float(a.min()), float(a.max())
        Q[v] = lam[v] * a


def screen_n6():
    t0 = time.time()
    us = D.unsigned_shapes(6)
    dirs = [ue for ue in us if (0, 1) in ue]
    print(f"n=6: {len(us)} unsigned reduced shapes, {len(dirs)} with x->t, {time.time()-t0:.0f}s", flush=True)
    n_signed = n_mixed = n_s = n_ref = 0
    surv, seen = [], set()
    for ue in dirs:
        for sg in itertools.product((0, 1), repeat=len(ue)):
            e = [(u, v, p) for (u, v), p in zip(ue, sg)]
            n_signed += 1
            paths = D.xt_paths(6, e)
            if len({p for _, p in paths}) < 2:
                continue
            n_mixed += 1
            mn, mx = D.secant_range(6, e, 0.25)
            if mn >= 0 or mx <= 0:
                continue
            n_s += 1
            mn, mx = secant_range_nodes(6, e, refined_bounds(6, e))
            if mn >= 0 or mx <= 0:
                continue
            n_ref += 1
            cf = D.canon(6, e, signed=True)
            if cf not in seen:
                seen.add(cf)
                surv.append(cf)
    stats = {"unsigned": len(us), "unsigned_dir": len(dirs), "signed_dir": n_signed, "mixed": n_mixed,
             "survive_lemmaS_L025": n_s, "survive_refined": n_ref, "survivors_up_to_iso": len(surv),
             "seconds": round(time.time() - t0, 1)}
    print(stats, flush=True)
    return surv, stats


def n7_candidates():
    """x->t with polarity eps; x -> m_i (polarity s), m_i -> t (polarity e), 5 intermediates, all paths via m_i
    of parity opposite to eps (n = 7)."""
    out = []
    for eps in (0, 1):
        for s in (0, 1):
            e_m = s ^ (1 - eps)      # parity of x->m->t (= s ^ e_m) differs from eps
            assert (s ^ e_m) != eps
            E = [(0, 1, eps)] + [(0, m, s) for m in range(2, 7)] + [(m, 1, e_m) for m in range(2, 7)]
            out.append((7, tuple(sorted(E))))
    return out


def main():
    os.makedirs(D.DATA, exist_ok=True)
    surv, stats = screen_n6()
    json.dump({"stats": stats, "survivors": [list(map(list, e)) for e in surv]},
              open(os.path.join(D.DATA, "ebdir_screen.json"), "w"))
    sems = ["EulerBased"]
    for n, shapes, fn in ((6, [(e, D.classes_of(6, e)) for e in surv], "ebdir_n6.json"),
                          (7, [(e, D.classes_of(7, e)) for _, e in n7_candidates()], "ebdir_n7.json")):
        t0 = time.time()
        jobs = [(n, shapes[i:i + 4], sems, 4000, 3, 200, None, 777 + i) for i in range(0, len(shapes), 4)]
        res = []
        if jobs:
            with Pool(2) as P:
                for part in P.imap_unordered(SR._work, jobs):
                    res += part
        meta = {"n": n, "sems": sems, "n_shapes": len(shapes), "n_random": 4000, "de_runs": 3, "de_maxiter": 200,
                "de_pop": 15, "grid": 101, "seconds": round(time.time() - t0, 1),
                "note": "EB, class DIR; n=6: Lemma-S survivors; n=7: fan + direct edge candidates"}
        json.dump({"meta": meta, "results": res}, open(os.path.join(D.DATA, fn), "w"))
        print(fn, len(shapes), "shapes;", sum(r["margin"] > 1e-9 for r in res), "positive; best",
              max([r["margin"] for r in res] + [-1]), flush=True)


if __name__ == "__main__":
    main()
