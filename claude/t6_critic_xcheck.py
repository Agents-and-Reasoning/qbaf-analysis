"""T6 critic: my evaluator against QBAF-Py, finite differences and nmelib.  [Claude, T6 critic]"""
import random, math, sys, os

import mpmath as mp
from t6_critic_lib import *
rng = random.Random(6)
worst = {s: 0 for s in SEMS}; worst_np = {s: 0 for s in SEMS}; nfd = {s: [0, 0, 0] for s in SEMS}
for trial in range(300):
    n = rng.randint(3, 9)
    g = random_dag(n, rng, kind=rng.choice(["bipolar", "attack", "support"]))
    s = round(rng.random(), 3)
    for sem in SEMS:
        mine = fs(g, sem, "x", s)
        lib = qbafpy_fs(g, sem, "x", s)
        npv = sweep(g, sem, "x", [s])
        for a in g.args:
            v = mine[a].v
            vf = float(v.mid) if hasattr(v, "mid") else float(v)
            worst[sem] = max(worst[sem], abs(vf - lib[a]))
            worst_np[sem] = max(worst_np[sem], abs(vf - npv[a][0]))
        t = g.args[-1]
        try:
            d = ctrb(g, sem, "x", t, s)
        except Kink:
            nfd[sem][2] += 1
            continue
        df = float(d.mid) if hasattr(d, "mid") else float(d)
        h = 1e-6
        if 0 < s - h and s + h < 1:
            fp = sweep(g, sem, "x", [s - h, s + h])[t]
            fd = (fp[1] - fp[0]) / (2 * h)
            nfd[sem][0] += 1
            if abs(fd - df) > 1e-6: nfd[sem][1] += 1; print("FD mismatch", sem, df, fd)
print("max |mine - QBAF-Py| per semantics:", {SHORT[k]: f"{v:.1e}" for k, v in worst.items()})
print("max |mine exact/iv - mine numpy|:", {SHORT[k]: f"{v:.1e}" for k, v in worst_np.items()})
print("derivative checks (n, mismatches, kinks):", {SHORT[k]: v for k, v in nfd.items()})
import nmelib
w2 = {s: 0 for s in SEMS}
for trial in range(100):
    g = random_dag(rng.randint(3, 8), rng)
    s = round(rng.random(), 3)
    Gn = nmelib.QBAG(dict(g.tau), list(g.att), list(g.sup))
    for sem in SEMS:
        a = Gn.fs_mp(sem, "x", s, dps=30)
        b = qbafpy_fs(g, sem, "x", s)
        w2[sem] = max(w2[sem], max(abs(float(a[k]) - b[k]) for k in g.args))
print("nmelib.fs_mp vs QBAF-Py:", {SHORT[k]: f"{v:.1e}" for k, v in w2.items()})
