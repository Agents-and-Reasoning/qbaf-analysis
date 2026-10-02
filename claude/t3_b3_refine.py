"""T3/B3: small bounded re-optimisation runs for nicer figure witnesses.  [Added by Claude]

Exhaustive search over IS values on a decimal grid for ONE fixed small shape, with witness
points on the 0.01 grid of tau(x). Vectorised with nmelib's batched `QBAG.sweep`.
Writes t3_data/b3/refine_<name>.json. Usage: python t3_b3_refine.py <name>
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402

DATA = os.path.join(HERE, "t3_data", "b3")
os.makedirs(DATA, exist_ok=True)
XS = np.round(np.arange(0, 1.0001, 0.01), 10)


def strong_margins(d):
    """d: (B, G). Best alternating-triple margin per row (any points), and the (0, s, 1) version."""
    best = np.full(d.shape[0], -np.inf)
    bend = np.full(d.shape[0], -np.inf)
    for sgn in (1, -1):
        e = sgn * d
        pre = np.maximum.accumulate(e, axis=1)
        suf = np.maximum.accumulate(e[:, ::-1], axis=1)[:, ::-1]
        m = np.minimum(np.minimum(pre[:, :-2], -e[:, 1:-1]), suf[:, 2:])
        best = np.maximum(best, m.max(axis=1))
        mend = np.minimum(np.minimum(e[:, 0], e[:, -1]), (-e[:, 1:-1]).max(axis=1))
        bend = np.maximum(bend, mend)
    return best, bend


def weak_margins(d):
    best = np.full(d.shape[0], -np.inf)
    for sgn in (1, -1):
        e = sgn * d
        pmin = np.minimum.accumulate(e, axis=1)
        smin = np.minimum.accumulate(e[:, ::-1], axis=1)[:, ::-1]
        m = np.minimum(e[:, 1:-1] - pmin[:, :-2], e[:, 1:-1] - smin[:, 2:])
        best = np.maximum(best, m.max(axis=1))
    return best


def run(name, sem, att, sup, free, vals, fixed=None, chunk_arg=None, keep=30):
    """free: list of args whose IS ranges over `vals`; fixed: dict of other IS (x is swept)."""
    fixed = fixed or {}
    args = ["x"] + [a for a in free] + [a for a in fixed]
    G = L.QBAG(tau={a: 0.5 for a in args}, att=att, sup=sup)
    t0 = time.time()
    vals = np.asarray(vals, float)
    inner = free[-2:]
    outer = free[:-2]
    grid_inner = np.array(list(itertools.product(vals, repeat=len(inner))))
    top = []
    nev = 0
    for combo in itertools.product(vals, repeat=len(outer)):
        tau = dict(fixed)
        tau.update({a: v for a, v in zip(outer, combo)})
        for k, a in enumerate(inner):
            tau[a] = grid_inner[:, k:k + 1]
        sig = G.sweep(sem, "x", XS, tau=tau)
        d = sig["t"] - sig["t'"]
        best, bend = strong_margins(d)
        rng = np.maximum(sig["t"].max(axis=1), sig["t'"].max(axis=1)) - np.minimum(sig["t"].min(axis=1), sig["t'"].min(axis=1))
        rel = bend / np.maximum(rng, 1e-12)
        nev += d.shape[0]
        for key, score in (("abs", bend), ("rel", rel)):
            idx = np.argsort(-score)[:keep]
            for i in idx:
                if bend[i] > 0:
                    rec = {a: float(v) for a, v in zip(outer, combo)}
                    rec.update({a: float(grid_inner[i, k]) for k, a in enumerate(inner)})
                    top.append((float(bend[i]), float(best[i]), float(rel[i]), key, rec))
        tabs = sorted([z for z in top if z[3] == "abs"], key=lambda z: -z[0])[:keep]
        trel = sorted([z for z in top if z[3] == "rel"], key=lambda z: -z[2])[:keep]
        top = tabs + trel
    out = {"name": name, "semantics": sem, "att": att, "sup": sup, "free": free, "fixed": fixed,
           "vals": [float(v) for v in vals], "assignments": nev, "seconds": round(time.time() - t0, 1),
           "top": [{"margin_endpoints": a, "margin_any": b, "rel_margin": r, "ranked_by": k, "tau": c} for a, b, r, k, c in top]}
    json.dump(out, open(os.path.join(DATA, f"refine_{name}.json"), "w"), indent=1)
    return out


JOBS = {
    # QE attack-only multitree, (1,1) branches plus one co-attacker of t (4 arguments): all 2-decimal IS
    "QE_AOMT_4": dict(sem="QuadraticEnergy", att=[("x", "t"), ("x", "t'"), ("k", "t")], sup=[],
                      free=["k", "t", "t'"], vals=np.round(np.arange(0, 1.0001, 0.01), 2)),
    # QE attack-only multitree, (1,1) plus one co-attacker on each topic (5 arguments): 0.05 grid
    "QE_AOMT_5": dict(sem="QuadraticEnergy", att=[("x", "t"), ("x", "t'"), ("k", "t"), ("j", "t'")], sup=[],
                      free=["k", "j", "t", "t'"], vals=np.round(np.arange(0, 1.0001, 0.05), 2)),
    # QE attack-only multitree, (2,2) chains plus a co-attacker of t (6 arguments): 0.05 grid
    "QE_AOMT_6a": dict(sem="QuadraticEnergy", att=[("x", "a"), ("a", "t"), ("x", "b"), ("b", "t'"), ("k", "t")], sup=[],
                       free=["a", "b", "k", "t", "t'"], vals=np.round(np.arange(0, 1.0001, 0.05), 2)),
    # QE attack-only multitree, (2,2) chains plus a co-attacker of a (6 arguments): 0.05 grid
    "QE_AOMT_6b": dict(sem="QuadraticEnergy", att=[("x", "a"), ("a", "t"), ("x", "b"), ("b", "t'"), ("k", "a")], sup=[],
                       free=["a", "b", "k", "t", "t'"], vals=np.round(np.arange(0, 1.0001, 0.05), 2)),
    # SD-DFQuAD and EBT on the same 6-argument attack-only multitree shape: 0.05 grid
    "SD_AOMT_6b": dict(sem="SquaredDFQuAD", att=[("x", "a"), ("a", "t"), ("x", "b"), ("b", "t'"), ("k", "a")], sup=[],
                       free=["a", "b", "k", "t", "t'"], vals=np.round(np.arange(0, 1.0001, 0.05), 2)),
    "EBT_AOMT_6b": dict(sem="EulerBasedTop", att=[("x", "a"), ("a", "t"), ("x", "b"), ("b", "t'"), ("k", "a")], sup=[],
                        free=["a", "b", "k", "t", "t'"], vals=np.round(np.arange(0, 1.0001, 0.05), 2)),
}

if __name__ == "__main__":
    name = sys.argv[1]
    o = run(name, **JOBS[name])
    print(name, o["assignments"], o["seconds"])
    for z in [z for z in o["top"] if z["ranked_by"] == "abs"][:3] + [z for z in o["top"] if z["ranked_by"] == "rel"][:3]:
        print(z)
