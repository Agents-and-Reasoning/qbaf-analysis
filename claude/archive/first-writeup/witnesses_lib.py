"""Verify the three headline witnesses using QBAF-Py itself (not my reimplementation)."""
from qbaf import QBAFramework
import numpy as np

def fs(nodes, tau, att, sup, sem, x, xval, targets):
    t = dict(tau); t[x] = xval
    f = QBAFramework(nodes, [t[n] for n in nodes], list(att), list(sup), semantics=sem)
    return [f.final_strengths[g] for g in targets]

def curve(nodes, tau, att, sup, sem, x, targets, n=2001):
    xs = np.linspace(0,1,n)
    ys = np.array([fs(nodes,tau,att,sup,sem,x,v,targets) for v in xs])
    return xs, ys

def nm(y,tol=1e-12):
    d=np.diff(y); return d.max()>tol and d.min()<-tol

print("W1. QE nonmonotonic effect in an ATTACK-ONLY QBAG (Prop. 3.3 for QuadraticEnergy)")
nodes=['x','d','b','a','c','t']
att=[('x','d'),('x','b'),('x','a'),('d','c'),('b','t'),('a','t'),('c','t')]
tau={'x':.5,'d':.5,'b':.15,'a':.15,'c':1.0,'t':.5}
xs,ys=curve(nodes,tau,att,[],'QuadraticEnergy_model','x',['t'])
y=ys[:,0]; i=int(np.argmin(y))
print(f"    tau: d=0.5 a=b=0.15 c=1.0 t=0.5 | nonmonotonic={nm(y)}")
print(f"    sigma(t): tau(x)=0 -> {y[0]:.6f};  min {y.min():.6f} at tau(x)={xs[i]:.3f};  tau(x)=1 -> {y[-1]:.6f}")
print(f"    Ctrb sign flips: decreasing then increasing  (reversal depth {y[0]-y.min():.2e})\n")

print("W2. Euler-based pseudo-nonmonotonic effect in a MULTITREE-LIKE QBAG (footnote 4)")
nodes=['a','x','b','t',"t'"]; att=[('a','t'),('b',"t'")]; sup=[('x','t'),('x',"t'")]
tau={'a':.8,'x':.5,'b':.1,'t':.6,"t'":.6}
xs,ys=curve(nodes,tau,att,sup,'EulerBased_model','x',['t',"t'"])
d=np.diff(ys[:,0])-np.diff(ys[:,1]); k=int(np.argmin(np.abs(d)))
print(f"    tau: a=0.8 b=0.1 t=t'=0.6 | Ctrb_t - Ctrb_t' changes sign = {d.max()>0 and d.min()<0}")
print(f"    predicted crossing tau(x)* = ln(1/sqrt(c_t c_t')) = {np.log(1/np.sqrt(.6*np.exp(-.8)*.6*np.exp(-.1))):.4f}")
print(f"    observed  crossing tau(x)* = {xs[k]:.4f}")
print(f"    at tau(x)=0.50: Ctrb_t {'>' if d[1000]>0 else '<'} Ctrb_t' ;  at tau(x)=0.99: Ctrb_t {'>' if d[1980]>0 else '<'} Ctrb_t'\n")

print("W3. QE has NO nonmonotonic effect in the depth-2 fan of Fig. 1 (cancellation)")
nodes=['x','a','b','c','t',"t'"]
att=[('c',"t'"),('a','t'),('b','t')]
sup=[('x','a'),('x','b'),('x','c'),('a',"t'"),('b',"t'"),('c','t')]
import random
rng=random.Random(5); hits=0; N=3000
for _ in range(N):
    tau={k:rng.random() for k in nodes}
    _,ys=curve(nodes,tau,att,sup,'QuadraticEnergy_model','x',['t'],n=201)
    if nm(ys[:,0],1e-13): hits+=1
print(f"    QuadraticEnergy: {hits}/{N} random initial-strength assignments show a nonmonotonic effect")
rng=random.Random(5); hits=0
for _ in range(N):
    tau={k:rng.random() for k in nodes}
    _,ys=curve(nodes,tau,att,sup,'DFQuAD_model','x',['t'],n=201)
    if nm(ys[:,0],1e-13): hits+=1
print(f"    DFQuAD         : {hits}/{N}   (same assignments)")
