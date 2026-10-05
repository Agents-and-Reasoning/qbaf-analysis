"""T4/D2: Fig 6 / Prop 14 topology, all five semantics: criteria vs numerical sweeps.
Cached to t4_data/d2/f6_sweep_<sem>.json.  [Claude]"""
import json, sys, time
import numpy as np
sys.path.insert(0, ".")
import t4_d2_helpers as H

sems = sys.argv[1:] or H.SEMS
g = np.round(np.linspace(0, 1, 11), 10)
grid = np.array([(a, b, c, d) for a in g for b in g for c in g for d in g])
rng = np.random.default_rng(6)
rnd = np.round(rng.random((3000, 4)), 3)
for sem in sems:
    t0 = time.time()
    res = {}
    for name, T in (("grid", grid), ("random", rnd)):
        wd, sd = H.f6_sweep(sem, T, n=2001)
        rows, cw, cs = [], 0, 0
        for i, r in enumerate(T):
            args = [repr(float(v)) for v in r]
            weak, strong = H.f6_criterion(sem, *args)
            cw += weak; cs += strong
            nw, ns = bool(wd[i] > 1e-12), bool(sd[i] > 1e-12)
            if weak != nw or strong != ns:
                ex = H.f6_exact(sem, *args)
                rows.append({"tau": [float(v) for v in r], "crit_weak": weak, "num_weak": nw, "crit_strong": strong,
                             "num_strong": ns, "num_wdepth": float(wd[i]), "num_sdepth": float(sd[i]),
                             "exact_wdepth": ex["weak_depth"], "exact_sdepth": ex["strong_depth"],
                             "pts": ex["pts"]})
        res[name] = {"n": len(T), "crit_weak": int(cw), "crit_strong": int(cs), "num_weak": int((wd > 1e-12).sum()),
                     "num_strong": int((sd > 1e-12).sum()), "max_num_wdepth": float(wd.max()),
                     "max_num_sdepth": float(sd.max()), "disagreements": rows}
        print(sem, name, res[name]["n"], cw, res[name]["num_weak"], cs, res[name]["num_strong"], len(rows),
              f"{time.time()-t0:.0f}s", flush=True)
    json.dump(res, open(f"t4_data/d2/f6_sweep_{H.SHORT[sem]}.json", "w"), indent=1)
