"""T4 / D1: NM search over reduced single-topic shapes.  [Written by Claude, task T4, agent D1]

Usage (from nme-nb/claude):
  python t4_d1_search.py --n 4 --kinds bipolar --sems all --out t4_data/d1/n4_all.json
  python t4_d1_search.py --n 5 --kinds attack --sems all --out t4_data/d1/n5_AO.json
  python t4_d1_search.py --n 6 --classes FAN3 --sems all --out t4_data/d1/n6_FAN3.json
  python t4_d1_search.py --n 0 --fan 4 --stop 1e-6 --out t4_data/d1/fan4.json   (pure fans of depth 4, n = 8)

Every (shape, sem): n_random random IS assignments (half uniform, half with coordinates in {0,1} w.p. 0.2)
+ de_runs runs of vectorised differential evolution on the signed NM margin (101-point grid of tau(x)),
unless the random stage already found a margin > --stop (then DE is skipped for that pair: existence is settled;
the margin reported is then only a lower bound). At most 2 worker processes.
Output: JSON {meta, results: [{edges, classes, sem, margin, tau, stage, ...}]}.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t4_d1_helpers as D  # noqa: E402


def shapes_for(n, kinds, classes):
    """Signed shapes; for n >= 6 with a class filter, sign only unsigned shapes whose class can match."""
    if n <= 5 or classes is None:
        ss = D.signed_shapes(n, kinds=kinds)
    else:
        path = os.path.join(D.DATA, f"_nmshapes_n{n}_{'-'.join(kinds)}_{'-'.join(sorted(classes))}.json")
        if os.path.exists(path):
            ss = [(tuple(tuple(e) for e in E), set(cl)) for E, cl in json.load(open(path))]
        else:
            ss, seen = [], set()
            for ue in D.unsigned_shapes(n):
                ucl = D.classes_of(n, [(u, v, 0) for u, v in ue])
                if not (ucl & set(classes)) and kinds != ("attack",):
                    continue
                E = len(ue)
                sigs = itertools.product((0, 1), repeat=E) if "bipolar" in kinds else [(1,) * E]
                for sg in sigs:
                    e = [(u, v, p) for (u, v), p in zip(ue, sg)]
                    cl = D.classes_of(n, e)
                    if "mixed" not in cl:
                        continue
                    cf = D.canon(n, e, signed=True)
                    if cf in seen:
                        continue
                    seen.add(cf)
                    ss.append((cf, D.classes_of(n, cf)))
            json.dump([[list(map(list, e)), sorted(cl)] for e, cl in ss], open(path, "w"))
    if classes is not None:
        ss = [(e, cl) for e, cl in ss if cl & set(classes)]
    return ss


def _work(args):
    n, chunk, sems, n_random, de_runs, de_maxiter, stop, seed = args
    rng = np.random.default_rng(seed)
    out = []
    for e, cl in chunk:
        S = D.NMShape(n, e)
        for sem in sems:
            r = D.search_nm(S, sem, rng, n_random=n_random, de_runs=de_runs, de_maxiter=de_maxiter, stop_at=stop)
            out.append({"edges": [list(x) for x in e], "classes": sorted(cl), "sem": sem, "obj": r["obj"],
                        "margin": r["margin"], "tau": r["tau"], "stage": r["stage"], "n_random": r["n_random"],
                        "n_de": r["n_de"], "de_evals": r["de_evals"]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--kinds", default="bipolar")
    ap.add_argument("--classes", default=None)
    ap.add_argument("--sems", default="all")
    ap.add_argument("--n_random", type=int, default=3000)
    ap.add_argument("--de_runs", type=int, default=2)
    ap.add_argument("--de_maxiter", type=int, default=150)
    ap.add_argument("--stop", type=float, default=None)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=20261002)
    ap.add_argument("--fan", type=int, default=None, help="search the pure fans of depth k (2 branches) instead")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    kinds = tuple(a.kinds.split(","))
    classes = None if a.classes is None else a.classes.split(",")
    sems = D.SEMS if a.sems == "all" else a.sems.split(",")
    t0 = time.time()
    if a.fan:
        fs = D.fan_shapes(a.fan)
        a.n = fs[0][0]
        ss = [(e, D.classes_of(n, e)) for n, e in fs]
    else:
        ss = shapes_for(a.n, kinds, classes)
    print(f"n={a.n} kinds={kinds} classes={classes}: {len(ss)} shapes, sems={sems}", flush=True)
    size = max(1, min(20, len(ss) // (a.workers * 8) or 1))
    jobs = [(a.n, ss[i:i + size], sems, a.n_random, a.de_runs, a.de_maxiter, a.stop, a.seed + i)
            for i in range(0, len(ss), size)]
    res = []
    with Pool(a.workers) as P:
        for k, part in enumerate(P.imap_unordered(_work, jobs)):
            res += part
            if (k + 1) % max(1, len(jobs) // 10) == 0:
                print(f"  {k+1}/{len(jobs)} jobs, {time.time()-t0:.0f}s", flush=True)
    meta = {"n": a.n, "kinds": kinds, "classes": classes, "sems": sems, "n_shapes": len(ss),
            "n_random": a.n_random, "de_runs": a.de_runs, "de_maxiter": a.de_maxiter, "de_pop": 15,
            "grid": 101, "stop": a.stop, "seed": a.seed, "seconds": round(time.time() - t0, 1)}
    json.dump({"meta": meta, "results": res}, open(a.out, "w"))
    pos = {}
    for r in res:
        pos.setdefault(r["sem"], [0, 0])
        pos[r["sem"]][0] += 1
        pos[r["sem"]][1] += int(r["margin"] > 1e-9)
    print("done", round(time.time() - t0, 1), "s; (searched, positive) per sem:", pos, flush=True)


if __name__ == "__main__":
    main()
