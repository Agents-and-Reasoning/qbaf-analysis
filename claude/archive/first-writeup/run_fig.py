from figures import *
import numpy as np

cases = [
    ("Fig 1  (bipolar, mixed polarity)", fig1, 'x', 't', "t'"),
    ("Fig 2  (ATTACK-ONLY)",             fig2, 'x', 't', None),
    ("Fig 3  (SUPPORT-ONLY)",            fig3, 'x', 't', "t'"),
    ("Fig 4  (MULTITREE-LIKE)",          fig4, 'x', 't', "t'"),
]

for title, G, x, t, tp in cases:
    print("="*78); print(title); print("="*78)
    print(f"{'semantics':<20}{'NM on t':<10}{'NM on t2':<10}{'pseudo-NM':<12}  FS(t) range / shape")
    for sem in SEMANTICS:
        xs, yt = fs_curve(G, sem, x, t)
        nm_t = nonmonotonic(yt)
        if tp:
            _, ytp = fs_curve(G, sem, x, tp)
            nm_tp, pnm = nonmonotonic(ytp), pseudo_nonmonotonic(yt, ytp)
        else:
            nm_tp, pnm = None, None
        # describe shape of FS(t)
        d = np.diff(yt); turns = int(np.sum(np.sign(d[:-1])*np.sign(d[1:]) < 0))
        shape = f"[{yt.min():.4f},{yt.max():.4f}] turning pts={turns}, argext={xs[np.argmax(yt) if d[0]>0 else np.argmin(yt)]:.2f}"
        print(f"{sem:<20}{str(nm_t):<10}{str(nm_tp):<10}{str(pnm):<12}  {shape}")
    print()
