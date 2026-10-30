"""QE (quadratic energy) nonmonotonic effect in the ATTACK-ONLY Fig-2 topology.

QE = sum aggregation + 2-max influence  i(w,al) = w - w h(-al) + (1-w) h(al),
     h(z) = max(0,z)^2/(1+max(0,z)^2),  h'(z) = 2z/(1+z^2)^2  (z>0).

Chain rule along the two path classes x->{a,b}->t (even? no: 2 attacks -> EVEN, +)
and x->d->c->t (3 attacks -> ODD, -) gives

  Ctrb_t(x) = i'_t * h'(tau_x) * ( tau_a + tau_b - tau_c * tau_d * h'(sigma_d) )

The common factor h'(tau_x) is POSITIVE, so the sign is carried entirely by the
bracket. sigma_d = tau_d (1 - h(tau_x)) sweeps [tau_d/2, tau_d] as tau_x: 0->1,
and h' is non-monotone (peak 0.6495 at z=1/sqrt3), so the bracket flips sign iff
  (tau_a+tau_b)/(tau_c tau_d)  lies inside  h'([tau_d/2, tau_d]).
"""
from fast import *
import numpy as np

hp = lambda z: 2*z/(1+z*z)**2
nodes=['x','d','b','a','c','t']
att=[('x','d'),('x','b'),('x','a'),('d','c'),('b','t'),('a','t'),('c','t')]
ev = make_eval(nodes, att, [])
XG = np.linspace(0,1,20001)

print("h' range over sigma_d in [tau_d/2, tau_d] vs threshold (tau_a+tau_b)/(tau_c tau_d)\n")
for td,ta,tb,tc,tt in [(0.5,0.15,0.15,1.0,0.5), (0.5,0.10,0.10,1.0,0.5),
                       (0.4,0.10,0.10,1.0,0.5), (0.5,0.15,0.15,1.0,0.9),
                       (0.5,0.30,0.30,1.0,0.5)]:
    tau={'d':td,'a':ta,'b':tb,'c':tc,'t':tt}
    lo, hi = sorted([hp(td/2), hp(td)])
    thr = (ta+tb)/(tc*td)
    s = ev(tau, XG, "QE (quad.energy)"); y=s['t']
    print(f"tau(d)={td} tau(a)=tau(b)={ta} tau(c)={tc} tau(t)={tt} | "
          f"h' in [{lo:.4f},{hi:.4f}] threshold={thr:.4f} inside={lo<thr<hi} "
          f"| NONMONOTONIC={'YES' if nm(y) else 'no'} "
          f"FS(t) in [{y.min():.5f},{y.max():.5f}] extremum at tau(x)={XG[np.argmax(y)]:.3f}")

print("\nAll five semantics on the witness tau(d)=0.5, tau(a)=tau(b)=0.15, tau(c)=1.0, tau(t)=0.5:")
tau={'d':0.5,'a':0.15,'b':0.15,'c':1.0,'t':0.5}
for sem in VSEM:
    y = ev(tau, XG, sem)['t']
    print(f"  {sem:<18} nonmonotonic: {'YES' if nm(y) else 'no ':<4} "
          f"FS(t) in [{y.min():.5f},{y.max():.5f}], peak at tau(x)={XG[np.argmax(y)]:.3f}")
