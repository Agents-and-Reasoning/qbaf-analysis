"""Adversarial test of Corollary 5: search random multitree-like and support-only
QBAGs for ANY nonmonotonic effect, under all five semantics."""
from fast import *
import numpy as np, random, itertools, sys

def count_paths(n, edges, src, dst, memo=None):
    if memo is None: memo = {}
    if src == dst: return 1
    if src in memo: return memo[src]
    memo[src] = sum(count_paths(n, edges, v, dst, memo) for (u,v) in edges if u == src)
    return memo[src]

def is_multitree(nodes, edges):
    for a in nodes:
        for b in nodes:
            if a != b and count_paths(len(nodes), edges, a, b, {}) > 1:
                return False
    return True

def rand_dag(nodes, p, rng):
    """random DAG respecting the node order (guarantees acyclicity)"""
    return [(nodes[i], nodes[j]) for i in range(len(nodes))
            for j in range(i+1, len(nodes)) if rng.random() < p]

if __name__ == "__main__":
    XG = np.linspace(0, 1, 401)
    rng = random.Random(20260920)

    for label, support_only in [("MULTITREE-LIKE (bipolar)", False), ("SUPPORT-ONLY", True)]:
        print("="*78); print(label); print("="*78); sys.stdout.flush()
        tested = 0; violations = {s: 0 for s in VSEM}
        trials = 0
        while tested < 4000 and trials < 200000:
            trials += 1
            n = rng.randint(3, 7)
            nodes = ['x'] + [f'n{i}' for i in range(n-1)]
            rng.shuffle(nodes)
            edges = rand_dag(nodes, rng.uniform(0.2, 0.6), rng)
            if not edges or not any(u=='x' for u,_ in edges): continue
            if not is_multitree(nodes, edges): continue
            if support_only:
                att, sup = [], edges
            else:
                att = [e for e in edges if rng.random() < 0.5]
                sup = [e for e in edges if e not in att]
            # need at least one node reachable from x
            targets = [t for t in nodes if t != 'x' and count_paths(len(nodes), edges, 'x', t, {}) > 0]
            if not targets: continue
            tested += 1
            ev = make_eval(nodes, att, sup)
            tau = {k: rng.random() for k in nodes}
            for sem in VSEM:
                s = ev(tau, XG, sem)
                for t in targets:
                    if nm(s[t], 1e-13):
                        violations[sem] += 1
                        if violations[sem] == 1:
                            print(f"  !! COUNTEREXAMPLE {sem}: att={att} sup={sup}")
                            print(f"     tau={ {k:round(v,3) for k,v in tau.items()} } target={t}")
        print(f"  {tested} random multitree-like QBAGs tested ({trials} candidates generated)")
        for sem in VSEM:
            print(f"    {sem:<18} nonmonotonic effects found: {violations[sem]}")
        print()
