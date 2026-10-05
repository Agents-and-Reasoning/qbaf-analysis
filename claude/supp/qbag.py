"""Modular QBAG semantics + (pseudo-)nonmonotonic effect detection."""
import math, itertools
import numpy as np

# ---------- aggregation functions: return net aggregate, >0 = net support ----------
def agg_product(att, sup):
    # DF-QuAD style: prod(1-att) - prod(1-sup)  ... paper's g, in [-1,1]
    pa = math.prod([1.0 - s for s in att]) if att else 1.0
    ps = math.prod([1.0 - s for s in sup]) if sup else 1.0
    return pa - ps

def agg_sum(att, sup):
    return sum(sup) - sum(att)

def agg_top(att, sup):
    return (max(sup) if sup else 0.0) - (max(att) if att else 0.0)

# ---------- influence functions ----------
def inf_linear(w, a, k=1.0):
    return w - w * max(0.0, -a) / k + (1.0 - w) * max(0.0, a) / k

def _hp(x, p):
    m = max(0.0, x) ** p
    return m / (1.0 + m)

def inf_pmax(p):
    def f(w, a):
        return w - w * _hp(-a, p) + (1.0 - w) * _hp(a, p)
    return f

def inf_euler(w, a):
    return 1.0 - (1.0 - w * w) / (1.0 + w * math.exp(a))

SEMANTICS = {
    "DF-QuAD":        (agg_product, inf_linear),
    "SquaredDFQuAD":  (agg_product, inf_pmax(1)),   # product + 1-Max(1), per QBAF-Py
    "QE (quad.energy)": (agg_sum,   inf_pmax(2)),   # quadratic energy model (Potyka'18)
    "Euler-based":    (agg_sum,     inf_euler),
    "Euler-based top":(agg_top,     inf_euler),
}

# ---------- graph evaluation (acyclic, single topological pass) ----------
class QBAG:
    def __init__(self, tau, att, sup):
        self.tau = dict(tau)          # name -> initial strength
        self.att = list(att)          # list of (src, tgt)
        self.sup = list(sup)
        self.args = list(tau.keys())

    def topo(self):
        indeg = {a: 0 for a in self.args}
        for s, t in self.att + self.sup:
            indeg[t] += 1
        q = [a for a in self.args if indeg[a] == 0]
        order = []
        while q:
            n = q.pop(0); order.append(n)
            for s, t in self.att + self.sup:
                if s == n:
                    indeg[t] -= 1
                    if indeg[t] == 0:
                        q.append(t)
        assert len(order) == len(self.args), "graph is cyclic"
        return order

    def evaluate(self, agg, inf, tau_override=None):
        tau = dict(self.tau)
        if tau_override:
            tau.update(tau_override)
        sig = {}
        for n in self.topo():
            A = [sig[s] for s, t in self.att if t == n]
            S = [sig[s] for s, t in self.sup if t == n]
            sig[n] = inf(tau[n], agg(A, S))
        return sig

# ---------- effect detection ----------
def fs_curve(G, sem, x, t, n=2001):
    agg, inf = SEMANTICS[sem]
    xs = np.linspace(0.0, 1.0, n)
    return xs, np.array([G.evaluate(agg, inf, {x: v})[t] for v in xs])

def nonmonotonic(ys, tol=1e-9):
    """derivative changes sign  <=>  curve strictly increases somewhere and strictly decreases somewhere"""
    d = np.diff(ys)
    return (d.max() > tol) and (d.min() < -tol)

def pseudo_nonmonotonic(y_t, y_tp, tol=1e-9):
    """d(FS t)/d(IS x) - d(FS t')/d(IS x) changes sign"""
    d = np.diff(y_t) - np.diff(y_tp)
    return (d.max() > tol) and (d.min() < -tol)
