"""Footnote 4 open question: pseudo-nonmonotonic effects for EULER-BASED
semantics in multitree-like QBAGs.

Structure (Fig-4 shape):  a --(-)--> t <--(+)-- x --(+)--> t' <--(-)-- b
Euler influence: i(w,al) = 1 - (1-w^2)/(1+w e^al);  d i/d al = (1-w^2) u/(1+u)^2, u = w e^al.
With sum aggregation al_t = tau(x) - tau(a):   Ctrb_t(x) = K_t c_t z/(1+c_t z)^2,
  K_t = 1-tau(t)^2, c_t = tau(t) e^{-tau(a)}, z = e^{tau(x)} in [1,e].
Setting tau(t)=tau(t') the crossing point solves z* = 1/sqrt(c_t c_t'), so a
pseudo-nonmonotonic effect exists iff  e^-2 < c_t c_t' < 1.
"""
from fast import *
import numpy as np

nodes=['a','x','b','t',"t'"]; att=[('a','t'),('b',"t'")]; sup=[('x','t'),('x',"t'")]
ev = make_eval(nodes,att,sup)
XG = np.linspace(0,1,20001)

def check(tau, sem="Euler-based"):
    s = ev(tau, XG, sem)
    return pnm(s['t'], s["t'"]), s

# analytic prediction
for ta, tb, tt in [(0.8,0.1,0.6), (0.9,0.0,0.6), (0.7,0.0,0.65), (1.0,0.0,0.7), (0.6,0.0,0.7)]:
    tau={'a':ta,'b':tb,'t':tt,"t'":tt}
    ct, ctp = tt*np.exp(-ta), tt*np.exp(-tb)
    prod = ct*ctp; zstar = 1/np.sqrt(prod)
    ok, s = check(tau)
    d = np.diff(s['t'])-np.diff(s["t'"])
    cross = XG[np.argmin(np.abs(d))] if ok else None
    print(f"tau(a)={ta} tau(b)={tb} tau(t)=tau(t')={tt} | c_t*c_t'={prod:.4f} "
          f"(need {np.exp(-2):.4f}..1) z*={zstar:.4f} -> tau(x)*={np.log(zstar):.4f} "
          f"| PNM={'YES' if ok else 'no'}" + (f" observed crossing at tau(x)={cross:.4f}" if ok else ""))

print()
print("Same structure, all five semantics (tau(a)=0.8, tau(b)=0.1, tau(t)=tau(t')=0.6):")
tau={'a':0.8,'b':0.1,'t':0.6,"t'":0.6}
for sem in VSEM:
    s = ev(tau, XG, sem)
    res = 'YES' if pnm(s['t'], s["t'"]) else 'no'
    print(f"  {sem:<18} pseudo-nonmonotonic: {res}")
