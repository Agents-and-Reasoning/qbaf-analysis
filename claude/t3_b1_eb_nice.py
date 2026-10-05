"""T3/B1: 2-decimal search for EB strong PNM on the attack-only multitree
x -> a -> t, x -> c -> t' (all attacks), x a source.  [Claude, T3, B1]
G_(wa,wt)(u) = phi_wt(phi_wa(u)) with phi_w(u) = 1 - (1-w^2)/(1+w e^{-u});
D = G_(wa,wt) - G_(wc,wt').  Exhaustive over a box of 2-decimal values; writes the top hits.
Usage: python t3_b1_eb_nice.py OUT.json"""
import json, sys, time
import numpy as np
import t3_b1_helpers as H

U = np.linspace(0, 1, 101)
vals = np.round(np.arange(1, 100) / 100, 2)
def fam(W1, W2):
    P = [(a, b) for a in W1 for b in W2]
    g = np.array([H.chain_eval("EulerBased", "att", [(a, 0.0), (b, 0.0)], U) for a, b in P])
    return P, g
t0 = time.time()
P1, g1 = fam(vals[(vals >= 0.02) & (vals <= 0.60)], vals[(vals >= 0.20) & (vals <= 0.70)])
P2, g2 = fam(vals[(vals >= 0.40) & (vals <= 0.99)], vals[(vals >= 0.25) & (vals <= 0.75)])
print(len(P1), len(P2), flush=True)
hits = []
for i in range(0, len(P1), 50):
    D = g1[i:i + 50, None, :] - g2[None, :, :]          # (50, n2, U)
    D = D.reshape(-1, len(U))
    m = H.strong_margin_rows(D)
    idx = np.where(m > 5e-5)[0]
    for k in idx:
        a, b = divmod(int(k), len(P2))
        hits.append((float(m[k]), P1[i + a], P2[b]))
hits.sort(reverse=True)
print("hits", len(hits), "time %.0fs" % (time.time() - t0))
for h in hits[:15]:
    print(h)
json.dump([{"margin_grid101": h[0], "wa_wt": h[1], "wc_wt2": h[2]} for h in hits[:500]], open(sys.argv[1], "w"), indent=0)
