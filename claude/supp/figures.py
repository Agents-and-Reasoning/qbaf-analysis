from qbag import *

# ---- Fig 1: nonmonotonic + pseudo-nonmonotonic (bipolar) ----
fig1 = QBAG(
    tau={'x':0.50,'a':0.0,'b':0.0,'c':0.0,'t':0.20,"t'":0.0},
    att=[('c',"t'"),('a','t'),('b','t')],
    sup=[('x','a'),('x','b'),('x','c'),('a',"t'"),('b',"t'"),('c','t')],
)
# ---- Fig 2: attack-only, nonmonotonic ----
fig2 = QBAG(
    tau={'x':0.50,'d':0.50,'b':0.70,'a':0.70,'c':1.00,'t':0.50},
    att=[('x','d'),('x','b'),('x','a'),('d','c'),('b','t'),('a','t'),('c','t')],
    sup=[],
)
# ---- Fig 3: support-only, pseudo-nonmonotonic ----
fig3 = QBAG(
    tau={'x':0.50,'a':0.25,'t':0.50,"t'":0.10},
    att=[],
    sup=[('x','a'),('x','t'),('x',"t'"),('a',"t'")],
)
# ---- Fig 4: multitree-like, pseudo-nonmonotonic ----
fig4 = QBAG(
    tau={'a':0.80,'x':0.50,'b':1.00,'t':0.10,"t'":0.20},
    att=[('a','t'),('b',"t'")],
    sup=[('x','t'),('x',"t'")],
)

if __name__ == "__main__":
    print("== sanity check vs. paper's reported DF-QuAD final strengths ==")
    agg, inf = SEMANTICS["DF-QuAD"]
    for name, G in [("Fig1",fig1),("Fig2",fig2),("Fig3",fig3),("Fig4",fig4)]:
        s = G.evaluate(agg, inf)
        print(f"  {name}: " + "  ".join(f"{k}={v:.3f}" for k,v in s.items()))
