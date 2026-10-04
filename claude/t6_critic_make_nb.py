"""Builds and executes T6_critic.ipynb (kernel nme).  [Claude, T6 critic]"""
import nbformat as nbf
from nbclient import NotebookClient

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
cells = [
    md("**Notebook by Claude (task T6, critic).** Independent checks behind `nme-supp/proposals/REVIEW.md`.\n\n"
       "All values come from `t6_critic_lib.py`, written from the formulas of the draft (Tables 2 and 3) without `nmelib`: "
       "exact rational arithmetic for QE, DFQuAD and SD-DFQuAD, 60-digit interval arithmetic for EB and EBT, and "
       "forward-mode derivatives for the contributions of Definition 3.1 (no finite differences). A sign or margin is "
       "certified only if the exact value is positive or the interval excludes 0."),
    md("## 1. The evaluator against QBAF-Py, finite differences, and nmelib against QBAF-Py\n"
       "300 random QBAGs (3 to 9 arguments, bipolar / attack-only / support-only) at a random IS of x, all five semantics."),
    code("%run t6_critic_xcheck.py"),
    md("## 2. All 732 witness records of T1-T4\nMargins re-computed with my code and compared with the stored ones; "
       "topology flags re-computed with my own predicates; the 80 witness ids cited in `proposals.tex`."),
    code("%run t6_critic_recertify.py"),
    md("## 3. Table 1 (as proposed in P3) against the certified witnesses"),
    code("%run t6_critic_table1.py"),
    md("## 4. Every QBAG drawn in the draft and in the proposals\nPrinted IS:FS labels recomputed at the printed IS; "
       "effects searched on a 4,001-point grid and certified at the points found. Expected mismatches: Fig 3 (t, d), "
       "Fig 12 ('683'), and Fig 13 of the draft (Fig 5's graph with DFQuAD values; under EB it has no strong effect)."),
    code("%run t6_critic_figs.py"),
    md("## 5. 'Set tau(x) = a, then b' items of the appendix (draft and P27-P29), and the printed Delta values\n"
       "Exact contributions; at tau(x) = 0 or 1 the one-sided derivative."),
    code("%run t6_critic_claims.py"),
    md("## 6. Propositions of the proposals: closed forms and random tests\n"
       "P12 (Prop 3.2 example), P21 and P23 (the red TO CHECK propositions), polarity-monotone (P16/P34), mt-shape and "
       "eb6 (P24/P38), qe-fig4, depth2 and the minimal sizes (P18/P36), depth bounds (P39), counterexamples (P35). "
       "Runs about two minutes."),
    code("%run t6_critic_props.py"),
    md("## 7. Prop eb6(ii): the apparent exceptions of the 2,001-point grid\nAll are grid artefacts: p or q within "
       "4e-4 of 0 or 1 (or 1 - tau(t) about 1e-4), so one monotone piece is shorter than the grid step. A "
       "200,001-point grid shows both a rise and a fall in every case."),
    code("""import random, numpy as np
from t6_critic_lib import *
from t6_critic_props import is_monotone, XS
rng = random.Random(38); cases = []
for _ in range(20000):
    w, w2, p, q = [rng.random() for _ in range(4)]
    g = G({"x": 0.5, "t": w, "t'": w2, "a": p, "b": q}, [("a", "t"), ("b", "t'")], [("x", "t"), ("x", "t'")])
    for sem in ("EulerBased", "EulerBasedTop"):
        sweep(g, sem, "x", XS)   # keeps the random stream identical to check_eb6
    if abs(w - w2) > 1e-3:
        for sem in ("DFQuAD", "SquaredDFQuAD", "QuadraticEnergy"):
            s = sweep(g, sem, "x", XS)
            if is_monotone(s["t"] - s["t'"], 1e-15):
                cases.append((sem, g))
for sem, g in cases:
    lo, hi = sorted([g.tau["a"], g.tau["b"]])
    xs = np.unique(np.concatenate([np.linspace(0, 1, 200001), np.linspace(max(0, lo - 1e-3), min(1, hi + 1e-3), 200001)]))
    s = sweep(g, sem, "x", xs); dd = np.diff(s["t"] - s["t'"])
    print(f"{SHORT[sem]:9s} tau={g.tau}  max rise {dd.max():.1e}  max fall {(-dd).max():.1e}")"""),
    md("## 8. P11: Figure 10 (EBT), the contribution changes sign at a kink without vanishing"),
    code("""from fractions import Fraction as Fr
from t6_critic_claims import graph_of
g = graph_of("fig:graph-attack-only-ebt", "main")
xs = np.linspace(0.47, 0.49, 200001); sig = sweep(g, "EulerBasedTop", "x", xs)
d = sig["x"] - sig["b"]; print("tie of a's attackers x and b (top aggregation) at s =", xs[np.where(np.diff(np.sign(d)))[0]])
for s in ["0.4790", "0.4795", "0.4797", "0.4800"]:
    print(s, float(ctrb(g, "EulerBasedTop", "x", "t", Fr(s)).mid))"""),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "nme", "display_name": "Python (nme)", "language": "python"}})
NotebookClient(nb, timeout=3600, kernel_name="nme", resources={"metadata": {"path": "."}}).execute()
nbf.write(nb, "T6_critic.ipynb")
errs = [o for c in nb.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "error"]
print("code cells:", sum(c.cell_type == "code" for c in nb.cells), "errors:", len(errs))
