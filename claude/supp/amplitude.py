"""How BIG is the nonmonotonic dip/bump? (depth of the reversal in FS(t))"""
from fast import *
import numpy as np, random

TOPO = (['x','d','b','a','c','t'],
        [('x','d'),('x','b'),('x','a'),('d','c'),('b','t'),('a','t'),('c','t')], [])
ev = make_eval(*TOPO); XG=np.linspace(0,1,601); free=['d','b','a','c','t']

def amplitude(y):
    """size of the smaller of the two monotone excursions = depth of reversal"""
    if not nm(y,1e-13): return 0.0
    i = np.argmax(y); j = np.argmin(y)
    return float(min(y[i]-y[0], y[i]-y[-1], key=abs)) if i not in (0,len(y)-1) else \
           float(min(y[0]-y[j], y[-1]-y[j], key=abs))

print("Largest nonmonotonic reversal found in the attack-only topology (25k samples):\n")
for sem in VSEM:
    rng=random.Random(4); best=(0.0,None)
    for _ in range(25000):
        tau={k:rng.random() for k in free}
        y=ev(tau,XG,sem)['t']; a=abs(amplitude(y))
        if a>best[0]: best=(a,{k:round(v,3) for k,v in tau.items()},y.min(),y.max())
    if best[1]:
        print(f"  {sem:<18} max reversal depth = {best[0]:.5f}   FS(t)∈[{best[2]:.4f},{best[3]:.4f}]")
        print(f"{'':21}at IS {best[1]}")
    else:
        print(f"  {sem:<18} none")
