"""T4/D2: Theorem L (layered attack-only QE class) vs numerical sweeps. Cached to t4_data/d2/layered.json. [Claude]"""
import json, sys, time
import numpy as np
sys.path.insert(0, ".")
import t4_d2_helpers as H

rng = np.random.default_rng(2026)
out = {"equal": [], "summary": {}}
t0 = time.time()
specs = [H.random_layered(rng, True, small_A=(i % 2 == 1)) for i in range(4000)]
agree = dis = pos = npos = 0
for sp in specs:
    crit, margin, (lo, hi, A) = H.layered_criterion(sp)
    dep = H.layered_numeric(sp)[0]
    num = dep > 1e-12
    pos += crit; npos += num
    rec = {"spec": sp, "crit": crit, "crit_margin": margin, "Gmin": lo, "Gmax": hi, "A": A, "num_depth": dep}
    if crit != num:
        dis += 1
        rec["fine_depth"] = H.turn_depth(H.layered_graph(sp).sweep("QuadraticEnergy", "x", np.linspace(0, 1, 200001))["t"][None])[0]
        out["equal"].append(rec)
    elif crit:
        out["equal"].append(rec)
out["summary"]["equal"] = {"n": len(specs), "crit_NM": int(pos), "num_NM": int(npos), "disagreements": dis}
print(out["summary"], f"{time.time()-t0:.0f}s", flush=True)
json.dump(out, open("t4_data/d2/layered.json", "w"), indent=1)
