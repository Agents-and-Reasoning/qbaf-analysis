"""T4 / D3: NM depth at n = 6 in general (bipolar) QBAGs by one-node extensions of the best 5-argument shapes.
[Written by Claude]

The full bipolar n = 6 shape space is too large for DE (3,631 unsigned shapes, up to 2^15 signings each). Heuristic:
for each semantics take the `--bases` best distinct 5-argument shapes of the n = 5 search (nm_n5_gen.json), add a sixth
argument v in every admissible way with at most `--max_in` incoming and `--max_out` outgoing edges (each edge attack
or support), keep reduced NM shapes (R1-R3, both parities), screen with random IS (seeded with the base optimum,
v's IS random), then DE on the `--top` best. Same output format as t4_d3_search.py. At most 2 worker processes.

Usage: python t4_d3_extend.py --out t4_data/d3/nm_n6_gen_ext.json
"""
from __future__ import annotations

import argparse
import itertools
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t4_d3_helpers as H  # noqa: E402
import t4_d3_search as S  # noqa: E402
from t3_b2a_helpers import is_acyclic, path_parities  # noqa: E402


def extensions(n, edges, max_in=2, max_out=2):
    """Signed one-node extensions (new node = n) of a reduced NM shape, canonicalised, reduced, mixed parity."""
    v = n
    nodes = list(range(n))
    out = set()
    for kin in range(0, max_in + 1):
        for ins in itertools.combinations(nodes, kin):
            for kout in range(1, max_out + 1):
                outs_pool = [u for u in nodes if u != 0]          # x stays a source (R1)
                for outs in itertools.combinations(outs_pool, kout):
                    if set(ins) & set(outs):
                        continue
                    for sg in itertools.product((0, 1), repeat=kin + kout):
                        e = list(edges) + [(u, v, sg[i]) for i, u in enumerate(ins)] + \
                            [(v, w, sg[kin + j]) for j, w in enumerate(outs)]
                        if not is_acyclic(n + 1, e):
                            continue
                        if not H._nm_reduced_ok(n + 1, [w for w in range(1, n + 1) if w in H._reach(n + 1, e)[0]], e):
                            continue
                        R = H._reach(n + 1, e)
                        # every node is reachable from x or is a source; every node is t or an ancestor of t
                        ok = True
                        for w in range(1, n + 1):
                            src = not any(b == w for _, b, _ in e)
                            if w not in R[0] and not src:
                                ok = False
                            if w != 1 and 1 not in R[w]:
                                ok = False
                            if src and w not in R[0] and any(b == 0 for a, b, _ in e if a == w):
                                ok = False
                        if not ok:
                            continue
                        c = path_parities(n + 1, e)[0][1]
                        if c[0] == 0 or c[1] == 0:
                            continue
                        out.add(H.nm_canon(n + 1, e, signed=True))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.path.join(H.DATA, "nm_n5_gen.json"))
    ap.add_argument("--bases", type=int, default=12)
    ap.add_argument("--max_in", type=int, default=2)
    ap.add_argument("--max_out", type=int, default=2)
    ap.add_argument("--n_random", type=int, default=300)
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=6)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    d = H.load_json(a.base)
    n = d["n"]
    task = {"kind": "nm", "effect": "NM", "n_random_de": 300}
    rng = np.random.default_rng(a.seed)
    screen_all, de_all, summ = [], [], {}
    for sem in H.SEMS:
        base = sorted([r for r in d["de"] if r["sem"] == sem and r["depth"] > 1e-12], key=lambda r: -r["depth"])
        seen, bases = set(), []
        for r in base:
            k = tuple(map(tuple, r["edges"]))
            if k not in seen:
                seen.add(k)
                bases.append(r)
            if len(bases) >= a.bases:
                break
        shapes = {}
        for r in bases:
            for e in extensions(n, [tuple(x) for x in r["edges"]], a.max_in, a.max_out):
                shapes.setdefault(e, r)
        items = [(e, S._rows_nm(n + 1, e)) for e in shapes]
        with Pool(a.workers) as pool:
            parts = pool.map(S._screen, [(task, n + 1, ch, [sem], a.n_random, int(rng.integers(2**31)), 6)
                                         for ch in S.chunks(items, 4 * a.workers)])
        sc = [r for p in parts for r in p]
        # seed each extension with its base optimum (+ random IS for the new node)
        for r in sc:
            b = shapes[tuple(map(tuple, r["edges"]))]
            r["seeds"] = r["seeds"] + [list(b["tau"]) + [float(u)] for u in (0.0, 0.5, 1.0)]
        sel = []
        for row in ("gen", "AO"):
            rs = sorted([r for r in sc if row in r["rows"]], key=lambda r: -r["obj"])[:a.top]
            for r in rs:
                if r not in sel:
                    sel.append(r)
        with Pool(a.workers) as pool:
            parts = pool.map(S._de, [(task, n + 1, ch, 2, 200, int(rng.integers(2**31)))
                                     for ch in S.chunks(sel, 4 * a.workers)])
        de = [r for p in parts for r in p]
        best = max(de, key=lambda r: r["obj"]) if de else None
        summ[f"gen|{sem}"] = {"bases": len(bases), "shapes": len(items), "de_shapes": len(de),
                              "best_depth": best["depth"] if best else None,
                              "best_edges": best["edges"] if best else None, "best_tau": best["tau"] if best else None}
        print(f"  {H.SHORT[sem]:9s} bases {len(bases)} extensions {len(items)} DE {len(de)} best "
              f"{summ[f'gen|{sem}']['best_depth']} [{time.time() - t0:.0f}s]", flush=True)
        for r in sc:
            r.pop("seeds", None)
        screen_all += sorted(sc, key=lambda r: -r["obj"])[:40]
        de_all += de
    out = {"task": "nm", "n": n + 1, "kind": "bipolar-extension", "effect": "NM", "rows": ["gen", "AO"],
           "mode": "extension", "bases": a.bases, "max_in": a.max_in, "max_out": a.max_out, "n_random": a.n_random,
           "top": a.top, "grid": 101, "seconds": round(time.time() - t0, 1), "summary": summ, "de": de_all,
           "screen_top": screen_all}
    H.save_json(out, a.out)
    print("saved", a.out, f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
