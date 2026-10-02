"""T4 / D1 build: classification of small shapes, nice certified witnesses, min-size table.
[Written by Claude, task T4, agent D1]

Reads the search outputs in t4_data/d1/ and writes t4_data/d1/build.json:
  * n4: every 4-argument reduced mixed-parity shape, for QE and EB: status (NM / no NM) and the reason
        (certified witness, or the theorem that excludes it: Thm A, Lemma S, Lemma C7).
  * n5L2: every 5-argument shape in class L2, QE: NM iff (ii') fails structurally (Theorem B), with witnesses.
  * n5AO_EB: the EB attack-only shapes with NM at n = 5.
  * table: minimal size per (semantics, class) and the best certified witness at that size.
  * extra: sharpness witnesses (custom semantics) and the EB direct-edge witness.
Usage: python t4_d1_build.py   (single process, a few minutes)
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t4_d1_helpers as D  # noqa: E402

DATA = D.DATA
CLASSES = ["gen", "AO", "L2", "L2P", "FAN3", "FAN4", "DIR"]
TOL = 1e-9


def struct_ii(n, e):
    """Structural (ii'): every source q != x with a child among the intermediates is a parent of every
    intermediate m, with the polarity of the edge (x, m). Only meaningful for L2 shapes."""
    R0 = D._reach_from(n, e, 0)
    M = [v for v in range(2, n) if v in R0]
    sx = {v: p for u, v, p in e if u == 0}
    for q in range(2, n):
        if q in R0:
            continue
        ch = {v: p for u, v, p in e if u == q and v in M}
        if ch and (set(ch) != set(M) or any(ch[m] != sx[m] for m in M)):
            return False
    return True


C7_SHAPES = None


def is_c7(n, e):
    """Lemma C7 shapes: x->t, x+a, a->t, a->b, b->t (no other edges), with both a-paths opposite to x->t."""
    if n != 4:
        return False
    nm = D.names_of(n)
    E = {(nm[u], nm[v]): p for u, v, p in e}
    for a, b in (("a", "b"), ("b", "a")):
        if set(E) == {("x", "t"), ("x", a), (a, "t"), (a, b), (b, "t")} and E[("x", a)] == 0:
            eps = E[("x", "t")]
            p1 = (E[("x", a)] + E[(a, "t")]) % 2
            p2 = (E[("x", a)] + E[(a, b)] + E[(b, "t")]) % 2
            return p1 != eps and p2 != eps
    return False


def reason_no_nm(n, e, cl, sem):
    if "mixed" not in cl:
        return "CP (T2_C2)"
    if sem == "QuadraticEnergy" and "L2" in cl and struct_ii(n, e):
        return "Thm A"
    if sem in D.LIP and D.lemma_s_monotone(n, e, D.LIP[sem]):
        return "Lemma S"
    if sem == "QuadraticEnergy" and is_c7(n, e):
        return "Lemma C7"
    return None


def wit(n, e, sem, tau):
    S = D.NMShape(n, e)
    w = D.best_witness(S, sem, tau)
    if w is None:
        return None
    return {"tau": w["tau"], "points": w["points"], "margin_mp": w["cert"]["margin_mp"],
            "margin_qbafpy": w["cert"]["margin_qbafpy"], "certified": w["cert"]["certified"],
            "raw": w.get("raw", False)}


def main():
    t0 = time.time()
    R = D.load_search([os.path.join(DATA, f) for f in
                       ("n3_all.json", "n4_all.json", "n5_AO_L2.json", "n6_FAN3_EQ3.json")])
    out = {"n4": [], "n5L2": [], "n5AO_EB": [], "table": {}, "extra": {}}
    # ---------------------------------------------------------------- n = 4 classification (QE, EB)
    for r in R:
        if r["n"] != 4 or r["sem"] not in ("QuadraticEnergy", "EulerBased"):
            continue
        rec = {"edges": r["edges"], "classes": sorted(r["classes"]), "sem": r["sem"], "search_margin": r["margin"]}
        if r["margin"] > TOL:
            rec["status"] = "NM"
            rec["witness"] = wit(4, r["edges"], r["sem"], r["tau"])
        else:
            rec["status"] = "no NM"
            rec["reason"] = reason_no_nm(4, r["edges"], r["classes"], r["sem"])
        out["n4"].append(rec)
    print("n4 done", round(time.time() - t0), flush=True)
    # ---------------------------------------------------------------- n = 5, L2, QE (Theorem B)
    for r in R:
        if r["n"] != 5 or r["sem"] != "QuadraticEnergy" or "L2" not in r["classes"]:
            continue
        rec = {"edges": r["edges"], "classes": sorted(r["classes"]), "search_margin": r["margin"],
               "struct_ii": struct_ii(5, r["edges"])}
        if r["margin"] > TOL:
            rec["status"] = "NM"
            rec["witness"] = wit(5, r["edges"], "QuadraticEnergy", r["tau"])
        else:
            rec["status"] = "no NM"
        out["n5L2"].append(rec)
    print("n5L2 done", round(time.time() - t0), flush=True)
    # ---------------------------------------------------------------- n = 5, AO, EB
    for r in R:
        if r["n"] == 5 and r["sem"] == "EulerBased" and "AO" in r["classes"] and r["margin"] > TOL:
            out["n5AO_EB"].append({"edges": r["edges"], "search_margin": r["margin"],
                                   "witness": wit(5, r["edges"], "EulerBased", r["tau"])})
    print("n5AO_EB done", round(time.time() - t0), flush=True)
    # ---------------------------------------------------------------- table
    extra_recs = D.load_search([os.path.join(DATA, f) for f in ("ebdir_n6.json", "ebdir_n7.json", "fan4.json")
                                if os.path.exists(os.path.join(DATA, f))])
    for sem in D.SEMS:
        for c in CLASSES:
            cand = [r for r in R + extra_recs if r["sem"] == sem and c in r["classes"] and r["margin"] > TOL]
            if not cand:
                out["table"][f"{sem}|{c}"] = None
                continue
            nmin = min(r["n"] for r in cand)
            top = sorted([r for r in cand if r["n"] == nmin], key=lambda r: -r["margin"])[:6]
            best = None
            for r in top:
                w = wit(r["n"], r["edges"], sem, r["tau"])
                if w is None or not w["certified"]:
                    continue
                key = (not w["raw"], min(w["margin_mp"], w["margin_qbafpy"]))
                if best is None or key > best[0]:
                    best = (key, r, w)
            out["table"][f"{sem}|{c}"] = {"n_min_found": nmin, "n_shapes_positive": len([r for r in cand if r["n"] == nmin]),
                                          "edges": best[1]["edges"] if best else None, "witness": best[2] if best else None,
                                          "classes": sorted(best[1]["classes"]) if best else None}
        print("table", sem, round(time.time() - t0), flush=True)
    # ---------------------------------------------------------------- extra: evenness counterexample (custom)
    rng = np.random.default_rng(5)
    e_asym = ((0, 2, 0), (0, 3, 1), (2, 1, 0), (3, 1, 0))       # x+a, x-b, a+t, b+t  (class L2P)
    S = D.NMShape(4, e_asym)
    r = D.search_nm(S, "SUM-asym", rng, n_random=4000, de_runs=2)
    out["extra"]["SUM-asym"] = {"edges": e_asym, "search_margin": r["margin"], "witness": wit(4, e_asym, "SUM-asym", r["tau"])}
    print("extra done", round(time.time() - t0), flush=True)
    json.dump(out, open(os.path.join(DATA, "build.json"), "w"), default=lambda o: list(o) if isinstance(o, (set, tuple)) else o)
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
