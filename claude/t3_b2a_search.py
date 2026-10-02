"""T3 / B2a: systematic search for weak PNM over reduced shapes.  [Written by Claude]

Usage (from nme-nb/claude):
  python t3_b2a_search.py --n 4 --rows gen --sems all --mode full --out t3_data/b2a/n4_full.json
  python t3_b2a_search.py --n 6 --rows AOMT,SOMT --mode full ...
  python t3_b2a_search.py --n 6 --rows SO --sems QuadraticEnergy --mode screen --top 150 ...

mode=full   : every (shape, sem): n_random random IS assignments + de_runs DE runs (vectorised).
mode=screen : every (shape, sem): n_random random samples only; then DE on the `top` shapes per sem
              (ranked by the search objective), separately for incomparable / any topics.
A shape is kept if its class set meets --rows. Output: JSON with one record per (shape, sem) searched with
DE, plus counts for all screened shapes. Two worker processes at most.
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3_b2a_helpers as H  # noqa: E402


def incomparable(n, edges):
    R = H._reach(n, edges)
    return (2 not in R[1]) and (1 not in R[2])


def get_shapes(n, rows):
    rows = set(rows)
    kinds = ("bipolar",)
    if rows <= {"AO", "AOMT"}:
        kinds = ("attack",)
    elif rows <= {"SO", "SOMT"}:
        kinds = ("support",)
    elif rows <= {"AO", "SO", "AOMT", "SOMT"}:
        kinds = ("attack", "support")
    only_mt = rows <= {"MT", "AOMT", "SOMT"}
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t3_data", "b2a",
                         f"_shapes_n{n}_{'-'.join(kinds)}_{int(only_mt)}.pkl")
    if os.path.exists(cache):
        ss = pickle.load(open(cache, "rb"))
    else:
        ss = H.signed_shapes(n, kinds=kinds, only_multitree=only_mt)
        if len(ss) < 200000:
            pickle.dump(ss, open(cache, "wb"))
    return [(e, cl) for e, cl in ss if cl & rows]


def _work(args):
    (n, chunk, sems, mode, n_random, de_runs, de_maxiter, seed) = args
    rng = np.random.default_rng(seed)
    out = []
    for e, cl in chunk:
        S = H.Shape(n, e)
        inc = incomparable(n, e)
        for sem in sems:
            r = H.search_shape(S, sem, rng, n_random=n_random, de_runs=de_runs, de_maxiter=de_maxiter,
                               run_de=(mode == "full"))
            out.append({"edges": [list(x) for x in e], "classes": sorted(cl), "incomp": inc, "sem": sem,
                        "obj": r["obj"], "margin": r["margin"], "tau": r["tau"], "stage": r["stage"],
                        "n_random": r["n_random"], "n_de": r["n_de"], "de_evals": r["de_evals"]})
    return out


def _load_part(path):
    out = []
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass          # truncated last line after a kill
    return out


def _run_jobs(shapes_sems, n, mode, a, part_path, seed0, t0):
    """Run (shape, sems) jobs with a 2-process pool; append each finished job's records to part_path
    (one JSON per line) and skip (shape, sem) pairs already there. Returns all records."""
    done = _load_part(part_path)
    have = {(tuple(map(tuple, r["edges"])), r["sem"]) for r in done}
    todo = []
    for e, cl, sems in shapes_sems:
        rest = [s for s in sems if (tuple(map(tuple, e)), s) not in have]
        if rest:
            todo.append((e, cl, rest))
    print(f"  {len(done)} records already in {os.path.basename(part_path)}, {len(todo)} shapes to do", flush=True)
    size = max(1, min(25, len(todo) // (a.workers * 6) or 1))
    jobs = []
    for i in range(0, len(todo), size):
        grp = todo[i:i + size]
        # group by identical sem lists
        jobs.append((n, [(e, cl) for e, cl, _ in grp], grp[0][2] if all(g[2] == grp[0][2] for g in grp) else None,
                     mode, a.n_random, a.de_runs, a.de_maxiter, seed0 + i, [g[2] for g in grp]))
    with Pool(a.workers) as P, open(part_path, "a") as fh:
        for k, part in enumerate(P.imap_unordered(_work2, jobs)):
            for r in part:
                fh.write(json.dumps(r) + chr(10))
            fh.flush()
            done += part
            if (k + 1) % max(1, len(jobs) // 20) == 0 or k + 1 == len(jobs):
                print(f"  job {k+1}/{len(jobs)} done, {time.time()-t0:.0f}s", flush=True)
    return done


def _work2(args):
    (n, chunk, _, mode, n_random, de_runs, de_maxiter, seed, sem_lists) = args
    out = []
    for (e, cl), sems in zip(chunk, sem_lists):
        out += _work((n, [(e, cl)], sems, mode, n_random, de_runs, de_maxiter, seed + len(out)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--rows", default="gen")
    ap.add_argument("--sems", default="all")
    ap.add_argument("--mode", default="full", choices=["full", "screen"])
    ap.add_argument("--n-random", type=int, default=4000)
    ap.add_argument("--de-runs", type=int, default=1)
    ap.add_argument("--de-maxiter", type=int, default=150)
    ap.add_argument("--top", type=int, default=100)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--out", required=True)
    ap.add_argument("--keep-screen", type=int, default=0, help="keep screen records with margin > 0 (cap)")
    ap.add_argument("--incomp-only", action="store_true",
                    help="only shapes where neither topic reaches the other (multitrees: Lemma C)")
    a = ap.parse_args()
    sems = H.SEMS if a.sems == "all" else a.sems.split(",")
    rows = a.rows.split(",")
    t0 = time.time()
    shapes = get_shapes(a.n, rows)
    if a.incomp_only:
        shapes = [(e, cl) for e, cl in shapes if incomparable(a.n, e)]
    print(f"n={a.n} rows={rows} shapes={len(shapes)} sems={sems} mode={a.mode} ({time.time()-t0:.1f}s)", flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    meta = {"n": a.n, "rows": rows, "sems": sems, "mode": a.mode, "n_random": a.n_random,
            "de_runs": a.de_runs, "de_maxiter": a.de_maxiter, "n_shapes": len(shapes), "seed": a.seed,
            "grid": 101, "time_s": None, "incomp_only": a.incomp_only}
    res = _run_jobs([(e, cl, sems) for e, cl in shapes], a.n, a.mode, a, a.out + ".part.jsonl", a.seed, t0)
    if a.mode == "screen":
        chosen = {}
        for sem in sems:
            for inc in (False, True):
                cand = [r for r in res if r["sem"] == sem and (r["incomp"] or not inc)]
                cand.sort(key=lambda r: -r["obj"])
                for r in cand[:a.top]:
                    e = tuple(map(tuple, r["edges"]))
                    chosen.setdefault(e, [set(r["classes"]), []])
                    if sem not in chosen[e][1]:
                        chosen[e][1].append(sem)
        print(f"DE stage on {sum(len(v[1]) for v in chosen.values())} (shape, sem) pairs", flush=True)
        de_res = _run_jobs([(e, v[0], v[1]) for e, v in chosen.items()], a.n, "full", a,
                           a.out + ".de.part.jsonl", a.seed + 100000, t0)
        summ = {}
        for r in res:
            for row in r["classes"]:
                for inc in ([False, True] if r["incomp"] else [False]):
                    k = f"{row}|{r['sem']}|{'incomp' if inc else 'any'}"
                    s_ = summ.setdefault(k, {"shapes": 0, "samples": 0, "positive": 0, "best": -9})
                    s_["shapes"] += 1
                    s_["samples"] += r["n_random"]
                    s_["positive"] += int(r["margin"] > 1e-7)
                    s_["best"] = max(s_["best"], r["margin"])
        meta["screen_summary"] = summ
        kept = sorted([r for r in res if r["margin"] > 1e-7], key=lambda r: -r["margin"])[:a.keep_screen]
        res = de_res + [dict(r, stage="screen") for r in kept]
    meta["time_s"] = time.time() - t0
    json.dump({"meta": meta, "results": res}, open(a.out, "w"))
    print(f"wrote {a.out}: {len(res)} records, {meta['time_s']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
