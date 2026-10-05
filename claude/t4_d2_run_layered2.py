"""T4/D2: Theorem L, part 2 (cached to t4_data/d2/layered2.json).  [Claude]

(a) near-boundary instances of the equal-offset class (A within +-1e-3 relative of min G or max G);
(b) unequal offsets: the exact s-domain criterion (F takes both strict signs on [0, s1]) vs the numerical sweep;
(c) Prop L-fail: random instances of x->a->t, x->d->c->t with alpha_a = 0 < alpha_d and tau_a > 27/32 tau_c tau_d.
"""
import json
import sys
import time

import numpy as np

sys.path.insert(0, ".")
import t4_d2_helpers as H

rng = np.random.default_rng(77)
t0 = time.time()
out = {}

# (a) near-boundary
rows = []
while len(rows) < 1500:
    sp = H.random_layered(rng, True)
    sp["At"] = [y for y in sp["At"] if all(y not in D for _, D in sp["C"].values())]
    sp["Y"]["ya"] = 0.5
    sp["At"].append("ya")
    others = sum(sp["Y"][y] for y in sp["At"] if y != "ya")
    _, _, (lo, hi, _) = H.layered_criterion(sp)
    target = (lo if rng.random() < 0.5 else hi) * (1 + rng.uniform(-1e-3, 1e-3))
    if not (0 < target - others <= 1):
        continue
    sp["Y"]["ya"] = float(target - others)
    crit, margin, (lo, hi, A) = H.layered_criterion(sp)
    dep = H.layered_numeric(sp)[0]
    rec = {"spec": sp, "crit": crit, "crit_margin": margin, "num_depth": dep}
    if crit != (dep > 1e-12):
        G = H.layered_graph(sp)
        rec["fine_depth"] = float(H.turn_depth(G.sweep("QuadraticEnergy", "x", np.linspace(0, 1, 200001))["t"][None])[0])
    rows.append(rec)
dis = [r for r in rows if r["crit"] != (r["num_depth"] > 1e-12)]
out["nearboundary"] = {"n": len(rows), "crit_NM": sum(r["crit"] for r in rows),
                       "num_NM": sum(r["num_depth"] > 1e-12 for r in rows), "disagreements": dis}
print("near-boundary", out["nearboundary"]["n"], out["nearboundary"]["crit_NM"], out["nearboundary"]["num_NM"],
      len(dis), f"{time.time()-t0:.0f}s", flush=True)


# (b) unequal offsets: exact s-domain criterion
def F_of_s(sp, s):
    al = sp["alpha"]
    sig = {y: ty * (1 - H.h2(s + al.get(y, 0.0))) for y, ty in sp["Y"].items()}
    F = np.zeros_like(s)
    for c, (tc, D) in sp["C"].items():
        agg = sum(sig[y] for y in D) + sp.get("gamma", {}).get(c, 0.0)
        F += tc * H.h2p(agg) * sum(sp["Y"][y] * H.h2p(s + al.get(y, 0.0)) for y in D)
    for y in sp["At"]:
        F -= sp["Y"][y] * H.h2p(s + al.get(y, 0.0))
    return F


rows = []
for i in range(3000):
    sp = H.random_layered(rng, False, small_A=(i % 2 == 1))
    s1 = 1 / (1 + sp.get("P", 0) ** 2)
    s = np.linspace(0, s1, 20001)
    F = F_of_s(sp, s)
    crit = bool(sp["tt"] > 0 and F.max() > 1e-12 and F.min() < -1e-12)
    dep = H.layered_numeric(sp)[0]
    rec = {"spec": sp, "crit": crit, "Fmax": float(F.max()), "Fmin": float(F.min()), "num_depth": dep}
    rows.append(rec)
dis = [r for r in rows if r["crit"] != (r["num_depth"] > 1e-12)]
out["unequal"] = {"n": len(rows), "crit_NM": sum(r["crit"] for r in rows),
                  "num_NM": sum(r["num_depth"] > 1e-12 for r in rows), "disagreements": dis}
print("unequal", out["unequal"]["n"], out["unequal"]["crit_NM"], out["unequal"]["num_NM"], len(dis),
      f"{time.time()-t0:.0f}s", flush=True)

# (c) Prop L-fail sufficient condition
rows = []
while len(rows) < 2000:
    tc, td, ad, tt = rng.uniform(0.01, 1, 4)
    ta = rng.uniform(27 / 32 * tc * td, 1)
    if ta > 1:
        continue
    sp = {"tt": float(tt), "Y": {"a": float(ta), "d": float(td)}, "At": ["a"], "C": {"c": (float(tc), ["d"])},
          "alpha": {"a": 0.0, "d": float(ad)}}
    rows.append({"spec": sp, "num_depth": H.layered_numeric(sp, n=20001)[0]})
fails = [r for r in rows if r["num_depth"] <= 1e-12]
out["lfail"] = {"n": len(rows), "num_NM": len(rows) - len(fails), "min_depth": min(r["num_depth"] for r in rows),
                "not_detected": fails}
print("L-fail", out["lfail"]["n"], out["lfail"]["num_NM"], out["lfail"]["min_depth"], f"{time.time()-t0:.0f}s",
      flush=True)
json.dump(out, open("t4_data/d2/layered2.json", "w"), indent=1)
