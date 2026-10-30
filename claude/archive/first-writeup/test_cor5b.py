"""(a) support-only WITHOUT the multitree filter (the actual Cor. 5 claim)
   (b) general bipolar DAGs where all x->t paths share polarity (Prop. 4)"""
from fast import *
from test_cor5 import count_paths, rand_dag
import numpy as np, random, sys

XG = np.linspace(0,1,401); rng = random.Random(7)

def paths(nodes, edges, s, d, cur=()):
    if s == d: yield cur; return
    for (u,v) in edges:
        if u == s: yield from paths(nodes, edges, v, d, cur+((u,v),))

print("="*78); print("(a) SUPPORT-ONLY, arbitrary topology (no multitree restriction)"); print("="*78)
viol = {s:0 for s in VSEM}; n_tested=0
for _ in range(4000):
    n = rng.randint(3,7); nodes = ['x']+[f'n{i}' for i in range(n-1)]; rng.shuffle(nodes)
    edges = rand_dag(nodes, rng.uniform(0.3,0.8), rng)
    tg = [t for t in nodes if t!='x' and count_paths(len(nodes),edges,'x',t,{})>0]
    if not tg: continue
    n_tested += 1
    ev = make_eval(nodes, [], edges); tau={k:rng.random() for k in nodes}
    for sem in VSEM:
        s = ev(tau,XG,sem)
        for t in tg:
            if nm(s[t],1e-13): viol[sem]+=1
print(f"  {n_tested} support-only QBAGs tested (multi-path topologies included)")
for sem in VSEM: print(f"    {sem:<18} nonmonotonic effects found: {viol[sem]}")

print()
print("="*78); print("(b) BIPOLAR, multiple x->t paths, ALL SAME POLARITY (Prop. 4)"); print("="*78)
viol = {s:0 for s in VSEM}; n_tested=0; multi=0
for _ in range(60000):
    n = rng.randint(4,7); nodes = ['x']+[f'n{i}' for i in range(n-1)]; rng.shuffle(nodes)
    edges = rand_dag(nodes, rng.uniform(0.35,0.8), rng)
    if not edges: continue
    att = [e for e in edges if rng.random()<0.5]; sup=[e for e in edges if e not in att]
    aset = set(att)
    for t in nodes:
        if t=='x': continue
        P = list(paths(nodes, edges, 'x', t))
        if len(P) < 2: continue                     # require genuine multi-path
        pol = {sum(1 for e in p if e in aset) % 2 for p in P}
        if len(pol) != 1: continue                  # require uniform polarity
        multi += 1
        ev = make_eval(nodes, att, sup); tau={k:rng.random() for k in nodes}
        n_tested += 1
        for sem in VSEM:
            if nm(ev(tau,XG,sem)[t],1e-13): viol[sem]+=1
        break
print(f"  {n_tested} (graph,target) pairs with >=2 paths, all of the same polarity")
for sem in VSEM: print(f"    {sem:<18} nonmonotonic effects found: {viol[sem]}")
