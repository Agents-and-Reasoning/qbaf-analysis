"""Vectorised: evaluate whole tau(x) sweep at once with numpy."""
import numpy as np

def vagg_product(A, S):
    pa = np.ones_like(A[0]) if A else None
    pa = np.prod([1.0-a for a in A], axis=0) if A else 1.0
    ps = np.prod([1.0-s for s in S], axis=0) if S else 1.0
    return pa - ps
def vagg_sum(A, S):
    return (np.sum(S, axis=0) if S else 0.0) - (np.sum(A, axis=0) if A else 0.0)
def vagg_top(A, S):
    return (np.max(S, axis=0) if S else 0.0) - (np.max(A, axis=0) if A else 0.0)

def vinf_linear(w, a):
    return w - w*np.maximum(0.0,-a) + (1.0-w)*np.maximum(0.0,a)
def _vhp(x,p):
    m = np.maximum(0.0,x)**p; return m/(1.0+m)
def vinf_pmax(p):
    return lambda w,a: w - w*_vhp(-a,p) + (1.0-w)*_vhp(a,p)
def vinf_euler(w, a):
    return 1.0 - (1.0-w*w)/(1.0+w*np.exp(a))

VSEM = {
 "DF-QuAD":          (vagg_product, vinf_linear),
 "SquaredDFQuAD":    (vagg_product, vinf_pmax(1)),
 "QE (quad.energy)": (vagg_sum,     vinf_pmax(2)),
 "Euler-based":      (vagg_sum,     vinf_euler),
 "Euler-based top":  (vagg_top,     vinf_euler),
}

def make_eval(nodes, att, sup):
    """returns fn(tau_dict, xgrid) -> dict of FS arrays; 'x' varies over xgrid"""
    indeg = {n:0 for n in nodes}
    for s,t in att+sup: indeg[t]+=1
    q=[n for n in nodes if indeg[n]==0]; order=[]
    while q:
        n=q.pop(0); order.append(n)
        for s,t in att+sup:
            if s==n:
                indeg[t]-=1
                if indeg[t]==0: q.append(t)
    assert len(order)==len(nodes)
    parA = {n:[s for s,t in att if t==n] for n in nodes}
    parS = {n:[s for s,t in sup if t==n] for n in nodes}
    def ev(tau, xgrid, sem):
        agg, inf = VSEM[sem]
        sig={}
        for n in order:
            w = xgrid if n=='x' else np.full_like(xgrid, tau[n])
            sig[n] = inf(w, agg([sig[p] for p in parA[n]], [sig[p] for p in parS[n]]))
        return sig
    return ev

def nm(y, tol=1e-12):
    d=np.diff(y); return d.max()>tol and d.min()<-tol
def pnm(y1,y2,tol=1e-12):
    d=np.diff(y1)-np.diff(y2); return d.max()>tol and d.min()<-tol
