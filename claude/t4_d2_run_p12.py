"""T4/D2: Prop 12 criterion vs numerical sweeps (cached to t4_data/d2/p12_sweep.json).  [Claude]"""
import json, time, sys
import numpy as np
sys.path.insert(0, ".")
import t4_d2_helpers as H

t0 = time.time()
sets = dict(zip(["grid", "random", "nearboundary"], H.p12_grids()))
res = {}
for name, T in sets.items():
    num = H.p12_sweep(T, n=2001)
    rows = []
    for i, row in enumerate(T):
        st, info = H.p12_criterion_exact(*[repr(float(v)) for v in row])
        crit = st == "NM"
        numnm = bool(num[i] > 1e-12)
        if crit != numnm or info["boundary"]:
            dep, spts, nr = H.p12_exact_depth(*[repr(float(v)) for v in row])
            rows.append({"i": i, "tau": [float(v) for v in row], "crit": crit, "num": numnm,
                         "num_depth": float(num[i]), "exact_depth": dep, "crit_pts": spts,
                         "boundary": info["boundary"], "theta": info.get("theta"), "m": info.get("m"),
                         "reason": info["reason"]})
    crit_all = np.array([H.p12_criterion_exact(*[repr(float(v)) for v in r])[0] == "NM" for r in T])
    res[name] = {"n": len(T), "n_crit_NM": int(crit_all.sum()), "n_num_NM": int((num > 1e-12).sum()),
                 "disagreements_or_boundary": rows}
    print(name, len(T), int(crit_all.sum()), int((num > 1e-12).sum()), len(rows), f"{time.time()-t0:.1f}s")
json.dump(res, open("t4_data/d2/p12_sweep.json", "w"), indent=1)
