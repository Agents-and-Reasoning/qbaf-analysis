"""Build and execute R1_figures.ipynb (revision R1 of the proposals).  [Added by Claude]

    python r1_make_nb.py
"""
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("""**Notebook by Claude (revision R1 of the proposals, 2026-10-04).** Proposals only: the authors decide.

The first author's feedback on the T5 proposals asked for two pictures:

* **P12** (proof of Prop 3.2(i)): why the draft's step "we set $s^* = \\tau'(t') := r'$" fails, shown on Figure 4 plus
  an isolated second topic $t'$;
* **P18** (after Prop 4.3): the graphs of the smallest nonmonotonic examples, with their plots.

All code is in `r1_figures.py` (it uses `nmelib` and the TikZ helper of `t3_b3_helpers`). Outputs: plot PDFs in
`nme-supp/findings/fig/R1_*.pdf` (copied to `nme-supp/proposals/figures/` for upload), TikZ in
`nme-supp/findings/R1_figures.tex`, certificates in `nme-supp/findings/R1_checks.json`.""")

code("""import json
import r1_figures as R
ex, exact, plots, certs, tz12 = R.main(write=True)""")

md("""## P12: the construction of Prop 3.2(i) on Figure 4

Under DFQuAD, in Figure 4 the FS of $t$ as a function of $s = \\tau(x)$ is $f(s) = \\frac14 (1-s)(0.3 + 0.7 s)^2$
(exact, with sympy; it agrees with nmelib at 60 digits). It rises from $f(0) = 0.0225$ to its maximum
$f(11/21) = 10/189 \\approx 0.0529$ and falls to $f(1) = 0$, so $r = 0 < r' = 11/21 < r'' = 1$ is a triple of
case (i) of the draft's proof (a peak). The table gives $\\sigma(t) - \\sigma(t')$ at $r, r', r''$ for three choices
of the IS $s^*$ of the isolated $t'$:

* the draft's $s^* = r' = 11/21$ (an IS of $x$, not a FS): $\\sigma(t) - \\sigma(t') < 0$ everywhere, the curves never meet;
* $s^* = f(r') = 10/189$: the middle comparison is an equality, and $\\sigma(t) \\le \\sigma(t')$ everywhere;
* $s^* = 0.03$ (Figure 3), strictly between $\\max\\{f(r), f(r'')\\} = 0.0225$ and $f(r')$: signs $-, +, -$.""")

code("""import pandas as pd
print('f(s) =', exact['f'], '| critical points:', exact['critical_points'], '| values:', exact['values'])
print('max |formula - nmelib (60 digits)| on a grid:', exact['max_abs_dev_formula_vs_nmelib'])
pd.DataFrame([{'choice': c['choice'], 's*': c['s_star'], 'Delta(r)': c['delta_at_r_rp_rpp'][0],
               "Delta(r')": c['delta_at_r_rp_rpp'][1], "Delta(r'')": c['delta_at_r_rp_rpp'][2],
               'max Delta on [0,1]': round(c['max_delta_on_[0,1]'], 6),
               'strong effect at r, r\\', r\\'\\'': c['strong_effect_at_these_points']} for c in exact['choices']])""")

md("""Certificates (`nmelib.certify_strong_pnm`, mpmath at 60 digits and QBAF-Py) for $s^* = 0.03$ and $0.04$ at the
points $0, 0.52, 1$, with the roles of the topics as in Def 3.1 (first topic $t'$, second $t$):""")

code("""{k: {kk: v[kk] for kk in ('delta_mp', 'margin_mp', 'margin_qbafpy', 'certified')} for k, v in certs.items()}""")

code("""from IPython.display import IFrame, display
import matplotlib.pyplot as plt
import numpy as np
fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
G = R.fig4_plus(0.03); xs = np.linspace(0, 1, 1001); y = G.sweep('DFQuAD', 'x', xs)['t']
for ax, top in zip(axs, (0.56, 0.062)):
    ax.plot(xs, y, 'k', label='FS of t')
    for v, ls, lab in ((11/21, '-.', "IS of t' = r' = 11/21"), (10/189, '--', "IS of t' = f(r') = 10/189"), (0.03, ':', "IS of t' = 0.03")):
        if v <= top: ax.axhline(v, ls=ls, label=lab)
    ax.set_ylim(0, top); ax.set_xlabel('IS of x'); ax.legend(fontsize=8)
plt.show()""")

md("""## P18: the smallest nonmonotonic examples

Each record is re-certified with `nmelib.certify_nm` (mpmath at 60 digits and QBAF-Py, both margins > 0). The TikZ
labels give IS and FS at $\\tau(x) = 0.5$, as in the paper's figures.""")

code("""pd.DataFrame([{k: e[k] for k in ('id', 'semantics', 'n_args', 'points', 'fs_at_points', 'margin_mp', 'margin_qbafpy', 'certified')}
              | {'attack_only': e['topology']['attack_only']} for e in ex])""")

code("""fig, axs = plt.subplots(2, 4, figsize=(16, 6.5)); axs = axs.ravel()
recs =R.load([e['id'] for e in ex])
for ax, e in zip(axs, ex):
    G = R.qbag(recs[e['id']]); sem = recs[e['id']]['semantics']
    y = G.sweep(sem, 'x', xs)['t']
    ax.plot(xs, y, 'k'); ax.plot(e['points'], G.sweep(sem, 'x', np.array(e['points']))['t'], 'o', mfc='white', color='k')
    ax.set_title(f"{e['semantics']}, {e['n_args']} arguments, margin {e['margin_mp']:.2g}", fontsize=10)
    ax.ticklabel_format(useOffset=False)
axs[-1].axis('off'); plt.tight_layout(); plt.show()""")

code("""print(open(R.TEX_OUT, encoding='utf-8').read()[:3000])""")

nb = nbf.v4.new_notebook()
nb.cells = cells
nb.metadata["kernelspec"] = {"name": "nme", "display_name": "Python (nme)", "language": "python"}
NotebookClient(nb, timeout=1200, kernel_name="nme", resources={"metadata": {"path": str(HERE)}}).execute()
nbf.write(nb, HERE / "R1_figures.ipynb")
print("written", HERE / "R1_figures.ipynb")
