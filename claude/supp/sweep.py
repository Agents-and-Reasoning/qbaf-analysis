from fast import *
import numpy as np, random, sys

TOPOS = {
 "Fig1 bipolar":    (['x','a','b','c','t',"t'"],
    [('c',"t'"),('a','t'),('b','t')],
    [('x','a'),('x','b'),('x','c'),('a',"t'"),('b',"t'"),('c','t')], 't', "t'"),
 "Fig2 ATTACK-ONLY":(['x','d','b','a','c','t'],
    [('x','d'),('x','b'),('x','a'),('d','c'),('b','t'),('a','t'),('c','t')], [], 't', None),
 "Fig3 SUPPORT-ONLY":(['x','a','t',"t'"], [],
    [('x','a'),('x','t'),('x',"t'"),('a',"t'")], 't', "t'"),
 "Fig4 MULTITREE":  (['a','x','b','t',"t'"],
    [('a','t'),('b',"t'")], [('x','t'),('x',"t'")], 't', "t'"),
 # attack-only with an extra offset node so aggregates differ between branches
 "ATTACK-ONLY+off": (['x','d','b','a','c','t','o'],
    [('x','d'),('x','b'),('x','a'),('d','c'),('b','t'),('a','t'),('c','t'),('o','b')], [], 't', None),
}
XG = np.linspace(0,1,801)

for name,(nodes,att,sup,t,tp) in TOPOS.items():
    ev = make_eval(nodes,att,sup); free=[n for n in nodes if n!='x']
    print("="*84); print(name); print("="*84); sys.stdout.flush()
    for sem in VSEM:
        rng=random.Random(7); wnm=wpnm=None
        for _ in range(40000):
            tau={n:round(rng.random(),3) for n in free}
            s=ev(tau,XG,sem); yt=s[t]
            if wnm is None and nm(yt,1e-11): wnm=(dict(tau),yt.min(),yt.max())
            if tp and wpnm is None and pnm(yt,s[tp],1e-11): wpnm=dict(tau)
            if wnm and (wpnm or not tp): break
        print(f"  {sem:<18} NM:{'YES' if wnm else ' no'}   "
              f"PNM:{('YES' if wpnm else ' no') if tp else '  -'}")
        if wnm:  print(f"{'':21}NM  IS={wnm[0]} FS(t)∈[{wnm[1]:.4f},{wnm[2]:.4f}]")
        if wpnm: print(f"{'':21}PNM IS={wpnm}")
        sys.stdout.flush()
    print()
