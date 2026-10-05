"""T4 / D3: maximise effect depths over reduced shapes (random screen + differential evolution).  [Written by Claude]

Usage (from nme-nb/claude):
  python t4_d3_search.py nm  --n 5 --kind attack  --mode full   --out t4_data/d3/nm_n5_AO.json
  python t4_d3_search.py nm  --n 5 --kind bipolar --mode screen --top 60 --out t4_data/d3/nm_n5_gen.json
  python t4_d3_search.py pnm --effect strongPNM --n 5 --rows gen --mode screen --top 40 --out ...

nm  : one-topic shapes (x = node 0, t = node 1), reduced by (R1)-(R3), x->t paths of both parities.
pnm : two-topic shapes of T3/B2a (t3_b2a_helpers.signed_shapes, reduced by (R1)-(R4); x reaches both topics).
mode=full   : every (shape, sem): random IS + DE.
mode=screen : every (shape, sem): random IS only; then DE on the `top` shapes per (sem, row) by the screen objective.
Objective: the grid depth (101-point grid of tau(x)) when positive, else depth / range (scale-free).
At most 2 worker processes. Output JSON < 5 MB: DE records + per-(sem,row) screen counts and the top screen records.
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t4_d3_helpers as H  # noqa: E402
import t3_b2a_helpers as B  # noqa: E402

ROWS_ALL = ["gen", "AO", "SO", "CP", "MT", "AOMT", "SOMT"]


def nm_shapes(n, kind):
    cache = os.path.join(H.DATA, f"_nmshapes_n{n}_{kind}.pkl")
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    ss = H.nm_signed_shapes(n, kind)
    pickle.dump(ss, open(cache, "wb"))
    return ss


def pnm_shapes(n, rows):
    """Two-topic reduced shapes (uses T3/B2a's caches when present)."""
    rows = set(rows)
    kinds = ("bipolar",)
    if rows <= {"AO", "AOMT"}:
        kinds = ("attack",)
    elif rows <= {"SO", "SOMT"}:
        kinds = ("support",)
    elif rows <= {"AO", "SO", "AOMT", "SOMT"}:
        kinds = ("attack", "support")
    only_mt = rows <= {"MT", "AOMT", "SOMT"}
    cache = os.path.join(HERE, "t3_data", "b2a", f"_shapes_n{n}_{'-'.join(kinds)}_{int(only_mt)}.pkl")
    if os.path.exists(cache):
        ss = pickle.load(open(cache, "rb"))
    else:
        ss = B.signed_shapes(n, kinds=kinds, only_multitree=only_mt)
    return [(tuple(tuple(x) for x in e), set(cl)) for e, cl in ss if set(cl) & rows]


def _rows_nm(n, e):
    S = H.NMShape(n, e)
    return ["gen", "AO"] if S.is_attack_only() else ["gen"]


def _screen(args):
    (task, n, chunk, sems, n_random, seed, n_seeds) = args
    rng = np.random.default_rng(seed)
    out = []
    for e, rows in chunk:
        S = H.NMShape(n, e) if task["kind"] == "nm" else B.Shape(n, e)
        k = n - 1
        T = H.random_taus(rng, n_random, k)
        for sem in sems:
            o, m = H.objective_rows(S, sem, task["effect"], T, H.GRID101)
            j = int(np.argmax(o))
            out.append({"edges": [list(x) for x in e], "rows": sorted(rows), "sem": sem, "obj": float(o[j]),
                        "depth": float(m[j]), "tau": T[j].tolist(),
                        "seeds": T[np.argsort(-o)[:n_seeds]].tolist()})
    return out


def _de(args):
    (task, n, recs, de_runs, maxiter, seed) = args
    rng = np.random.default_rng(seed)
    out = []
    for r in recs:
        e = tuple(tuple(x) for x in r["edges"])
        S = H.NMShape(n, e) if task["kind"] == "nm" else B.Shape(n, e)
        res = H.de_maximise(S, r["sem"], task["effect"], n - 1, rng, n_random=task.get("n_random_de", 500),
                            de_runs=de_runs, maxiter=maxiter, init_points=r.get("seeds"))
        out.append({"edges": r["edges"], "rows": r["rows"], "sem": r["sem"], "obj": res["obj"],
                    "depth": res["depth_grid"], "tau": res["tau"], "stage": res["stage"],
                    "screen_obj": r.get("obj"), "de_runs": res["de_runs"], "de_nfev": res["de_nfev"]})
    return out


def chunks(lst, k):
    return [lst[i::k] for i in range(k)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task", choices=["nm", "pnm"])
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--kind", default="bipolar")
    ap.add_argument("--effect", default="NM")
    ap.add_argument("--rows", default="gen")
    ap.add_argument("--sems", default="all")
    ap.add_argument("--mode", default="full", choices=["full", "screen"])
    ap.add_argument("--n_random", type=int, default=500)
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--de_runs", type=int, default=2)
    ap.add_argument("--maxiter", type=int, default=200)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=20261002)
    ap.add_argument("--n_seeds", type=int, default=20)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sems = H.SEMS if a.sems == "all" else [H.LONG.get(s, s) for s in a.sems.split(",")]
    t0 = time.time()
    if a.task == "nm":
        task = {"kind": "nm", "effect": "NM"}
        ss = nm_shapes(a.n, a.kind)
        items = [(e, _rows_nm(a.n, e)) for e in ss]
        rows_considered = ["gen", "AO"] if a.kind == "bipolar" else ["AO"]
    else:
        task = {"kind": "pnm", "effect": a.effect}
        rows_considered = a.rows.split(",")
        items = [(e, sorted(cl & set(rows_considered))) for e, cl in pnm_shapes(a.n, rows_considered)]
    print(f"[{a.task} n={a.n} {a.kind if a.task == 'nm' else a.effect} rows={rows_considered}] "
          f"{len(items)} shapes, sems={len(sems)}, mode={a.mode}", flush=True)
    rng = np.random.default_rng(a.seed)
    # --- screen (all shapes, random IS)
    n_rand = a.n_random
    with Pool(a.workers) as pool:
        parts = pool.map(_screen, [(task, a.n, ch, sems, n_rand, int(rng.integers(2**31)), a.n_seeds)
                                   for ch in chunks(items, 4 * a.workers)])
    screen = [r for p in parts for r in p]
    t1 = time.time()
    print(f"  screen done: {len(screen)} records, {t1 - t0:.0f}s", flush=True)
    # --- select for DE
    if a.mode == "full":
        sel = screen
    else:
        sel_keys, sel = set(), []
        for sem in sems:
            for row in rows_considered:
                rs = sorted([r for r in screen if r["sem"] == sem and row in r["rows"]], key=lambda r: -r["obj"])
                for r in rs[:a.top]:
                    key = (tuple(map(tuple, r["edges"])), sem)
                    if key not in sel_keys:
                        sel_keys.add(key)
                        sel.append(r)
    print(f"  DE on {len(sel)} (shape, sem) pairs", flush=True)
    with Pool(a.workers) as pool:
        parts = pool.map(_de, [(task, a.n, ch, a.de_runs, a.maxiter, int(rng.integers(2**31)))
                               for ch in chunks(sel, 4 * a.workers)])
    de = [r for p in parts for r in p]
    t2 = time.time()
    print(f"  DE done: {t2 - t1:.0f}s", flush=True)
    # --- summary
    summ = {}
    for sem in sems:
        for row in rows_considered:
            sc = [r for r in screen if r["sem"] == sem and row in r["rows"]]
            dr = [r for r in de if r["sem"] == sem and row in r["rows"]]
            best = max(dr, key=lambda r: r["obj"]) if dr else None
            summ[f"{row}|{sem}"] = {"shapes": len(sc), "screen_positive": sum(r["depth"] > 1e-12 for r in sc),
                                    "de_shapes": len(dr), "de_positive": sum(r["depth"] > 1e-12 for r in dr),
                                    "best_depth": best["depth"] if best else None,
                                    "best_edges": best["edges"] if best else None,
                                    "best_tau": best["tau"] if best else None}
            print(f"   {row:5s} {H.SHORT[sem]:9s} shapes {len(sc):6d} pos(screen) {summ[f'{row}|{sem}']['screen_positive']:6d}"
                  f"  best {summ[f'{row}|{sem}']['best_depth']}", flush=True)
    # keep the screen records only for the top shapes (file size)
    keep = []
    for sem in sems:
        for row in rows_considered:
            rs = sorted([r for r in screen if r["sem"] == sem and row in r["rows"]], key=lambda r: -r["obj"])
            keep += rs[:max(a.top, 20)]
    for r in keep:
        r.pop("seeds", None)
    out = {"task": a.task, "n": a.n, "kind": a.kind, "effect": task["effect"], "rows": rows_considered,
           "mode": a.mode, "n_random": n_rand, "top": a.top, "de_runs": a.de_runs, "maxiter": a.maxiter,
           "grid": 101, "seed": a.seed, "n_shapes": len(items), "seconds": round(t2 - t0, 1),
           "screen_evals": len(screen) * n_rand, "summary": summ, "de": de, "screen_top": keep}
    H.save_json(out, a.out)
    print(f"  saved {a.out} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
