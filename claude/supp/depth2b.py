from fast import *
import numpy as np, random
nodes=['x','a','b','c','t',"t'"]
att=[('c',"t'"),('a','t'),('b','t')]
sup=[('x','a'),('x','b'),('x','c'),('a',"t'"),('b',"t'"),('c','t')]
ev=make_eval(nodes,att,sup); XG=np.linspace(0,1,401); free=['a','b','c','t',"t'"]
VSEM["1-max (sum)"]=(vagg_sum, vinf_pmax(1)); VSEM["3-max (sum)"]=(vagg_sum, vinf_pmax(3))
order=["QE (quad.energy)","1-max (sum)","3-max (sum)","DF-QuAD","SquaredDFQuAD","Euler-based","Euler-based top"]
print("Depth-2 fan topology (Fig 1 shape): 60k random IS assignments per semantics\n")
for sem in order:
    rng=random.Random(99); found=None
    for _ in range(60000):
        tau={k:rng.random() for k in free}
        if nm(ev(tau,XG,sem)['t'],1e-13): found={k:round(v,3) for k,v in tau.items()}; break
    a=VSEM[sem][0]; aggn="SUM" if a is vagg_sum else ("PROD" if a is vagg_product else "TOP")
    print(f"  {sem:<18} agg={aggn:<5} NM: {'YES  '+str(found) if found else 'NONE found'}")
