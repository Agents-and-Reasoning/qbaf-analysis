"""T3/B1: smallest one-polarity multitrees with strong PNM, per semantics.  [Claude, T3, B1]
For each template (fixed graph; x a source; all other IS free) run differential evolution
(single process) with the topic's IS optimised on an inner grid.  Templates are listed with their
number of arguments; the lower bounds come from Theorem D, Lemma P and Prop. F (findings Sec. 3).
Usage: python t3_b1_minargs.py OUT.json
"""
import json
import sys
import time

from scipy.optimize import differential_evolution

import nmelib as L
import t3_b1_helpers as H

T = "t'"
TEMPLATES = {
    # attack-only, 4 and 5 arguments
    "AO4 (1,1)+k->t": ("att", [("x", "t"), ("x", T), ("k", "t")]),
    "AO5 (2,2)": ("att", [("x", "a"), ("a", "t"), ("x", "c"), ("c", T)]),
    "AO5 (3,1)": ("att", [("x", "a"), ("a", "b"), ("b", "t"), ("x", T)]),
    # support-only, 4 and 5 arguments
    "SO4 (1,1)+k->t": ("sup", [("x", "t"), ("x", T), ("k", "t")]),
    "SO4 (1,2)": ("sup", [("x", "t"), ("x", "a"), ("a", T)]),
    "SO5 (1,2)+k->t": ("sup", [("x", "t"), ("x", "a"), ("a", T), ("k", "t")]),
    "SO5 (1,2)+k->a": ("sup", [("x", "t"), ("x", "a"), ("a", T), ("k", "a")]),
    "SO5 (1,2)+k->t'": ("sup", [("x", "t"), ("x", "a"), ("a", T), ("k", T)]),
    "SO5 (2,2)": ("sup", [("x", "a"), ("a", "t"), ("x", "c"), ("c", T)]),
    "SO5 (1,3)": ("sup", [("x", "t"), ("x", "a"), ("a", "b"), ("b", T)]),
}
TEMPLATES.update({
    # attack-only, 6 arguments (SD-DFQuAD: all 5-argument shapes are impossible, findings Prop. F2)
    "AO6 (2,2)+k->a": ("att", [("x", "a"), ("a", "t"), ("x", "c"), ("c", T), ("k", "a")]),
    "AO6 (2,2)+k->t": ("att", [("x", "a"), ("a", "t"), ("x", "c"), ("c", T), ("k", "t")]),
    "AO6 (3,1)+k->a": ("att", [("x", "a"), ("a", "b"), ("b", "t"), ("x", T), ("k", "a")]),
    "AO6 (3,1)+k->b": ("att", [("x", "a"), ("a", "b"), ("b", "t"), ("x", T), ("k", "b")]),
    "AO6 (3,1)+k->t": ("att", [("x", "a"), ("a", "b"), ("b", "t"), ("x", T), ("k", "t")]),
    "AO6 (3,1)+k->t'": ("att", [("x", "a"), ("a", "b"), ("b", "t"), ("x", T), ("k", T)]),
})
RUNS2 = {"SquaredDFQuAD": ["AO6 (2,2)+k->a", "AO6 (2,2)+k->t", "AO6 (3,1)+k->a", "AO6 (3,1)+k->b",
                           "AO6 (3,1)+k->t", "AO6 (3,1)+k->t'"]}
RUNS = {  # which templates to try per semantics (cells whose lower bound is not yet matched)
    "QuadraticEnergy": ["AO4 (1,1)+k->t", "SO4 (1,1)+k->t", "SO4 (1,2)"],
    "SquaredDFQuAD": ["AO5 (2,2)", "AO5 (3,1)", "SO4 (1,2)", "SO5 (1,2)+k->t", "SO5 (1,2)+k->a", "SO5 (1,2)+k->t'", "SO5 (2,2)", "SO5 (1,3)"],
    "EulerBased": ["AO5 (3,1)", "SO4 (1,2)", "SO5 (1,2)+k->t'", "SO5 (2,2)", "SO5 (1,3)"],   # (1,2), (1,3): Prop. H sanity checks
    "EulerBasedTop": ["AO5 (2,2)", "AO5 (3,1)", "SO4 (1,2)", "SO5 (1,2)+k->t", "SO5 (1,2)+k->a", "SO5 (1,2)+k->t'", "SO5 (2,2)", "SO5 (1,3)"],
}


def build(name):
    pol, edges = TEMPLATES[name]
    args = sorted({a for e in edges for a in e})
    tau = {a: 0.5 for a in args}
    return L.QBAG(tau, edges if pol == "att" else [], edges if pol == "sup" else [])


if __name__ == "__main__":
    out = []
    runs = RUNS2 if "--batch2" in sys.argv else RUNS
    for sem, names in runs.items():
        for name in names:
            G = build(name)
            obj = H.TemplateObjective(G, sem, "x", "t", T, nU=201, nW=101)
            t0 = time.time()
            r = differential_evolution(obj, [(0, 1)] * len(obj.free), seed=0, maxiter=60, popsize=10,
                                       tol=1e-14, polish=False, workers=1)
            m, wt = obj.best(r.x)
            tau = obj.tau_of(r.x, wt)
            mr, taur = H.round_template(obj, tau) if m > 0 else (None, None)
            rec = {"sem": sem, "template": name, "n_args": len(G.args), "margin_grid": m, "tau": tau,
                   "margin_2dec_grid": mr, "tau_2dec": taur, "secs": round(time.time() - t0, 1)}
            out.append(rec)
            print(sem, name, "%.3e" % m, "2dec", mr, rec["secs"], flush=True)
            json.dump(out, open(sys.argv[1], "w"), indent=1)
