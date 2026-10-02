"""Build and execute T4_D2.ipynb (task T4, agent D2).  [Claude]

Run from nme-nb/claude:  ../../.venv/Scripts/python t4_d2_make_nb.py
The notebook loads the cached runs in t4_data/d2/ (produced by t4_d2_run_p12.py, t4_d2_run_layered.py,
t4_d2_run_layered2.py, t4_d2_run_f6.py, t4_d2_run_best.py), re-checks the closed forms symbolically,
re-certifies every reported witness live (mpmath 60 digits + QBAF-Py) and writes
nme-supp/findings/T4_D2_witnesses.json.
"""
import time

import nbformat as nbf
from nbclient import NotebookClient

cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip("\n")))


md(r"""
# T4 / D2: closed-form criteria (generalisations of Props 12 and 14)

Notebook by Claude (task T4, agent D2).

Sources: `nme-supp/nonmonotonic_semantics.tex` (Prop 12 = QE, attack-only Fig 2 topology; Prop 14 = EB, multitree),
journal draft `nme-supp/overleaf-snapshot/main.tex` (Fig 4 = same topology as Prop 12; Fig 6 = same topology as Prop 14).
Findings with statements and proofs: `nme-supp/findings/T4_D2.md`. Helpers: `t4_d2_helpers.py` (nmelib is not modified).
Cached runs: `t4_data/d2/` (scripts `t4_d2_run_*.py`). Every witness reported here is re-certified live below
(mpmath at 60 digits and QBAF-Py).

Sections: **1** Prop 12 re-derived and tested; **2** Theorem L (generalisation of Prop 12); **3** the Fig 6 / Prop 14
fork topology under all five semantics (EB/EBT closed form, no strong PNM; DFQuAD, SD-DFQuAD, QE criteria);
**4** witness file.
""")

code(r"""
import json, sys, time
import numpy as np, mpmath as mp, sympy as sp
sys.path.insert(0, ".")
import nmelib as nl
import t4_d2_helpers as H
DATA = "t4_data/d2/"
WIT = []          # witness records (positive, certified)
NEG = []          # negative examples (no effect)
def show(d): print(json.dumps(d, indent=1, default=str))
def cert_and_record(rid, sem, effect, G, x, t, t2, pts, paper_ref, notes, cells, also_strong=None):
    c = H.certify(G, sem, effect, x, t, t2, pts)
    assert c["certified"], (rid, c)
    WIT.append(H.make_record(rid, sem, effect, G, x, t, t2, pts, c, paper_ref, notes, cells, also_strong))
    print(f"{rid:34s} {H.SHORT[sem]:10s} {effect:9s} pts={pts}  margin_mp={c['margin_mp']:.4g}  margin_qbafpy={c['margin_qbafpy']:.4g}")
    return c
""")

# ------------------------------------------------------------------------------------------------ section 1
md(r"""
## 1. Prop 12 (QE, attack-only, Fig 2 / journal Fig 4 topology)

$G$: $x$ attacks $a,b,d$; $d$ attacks $c$; $a,b,c$ attack $t$. $h(z)=z^2/(1+z^2)$, $h'(z)=2z/(1+z^2)^2$.
Prop 12 claims $\mathrm{Ctrb}=\tau(t)h'(\Sigma)h'(s)[\tau_a+\tau_b-\tau_c\tau_d h'(\sigma_d)]$ and
NM $\iff\theta=(\tau_a+\tau_b)/(\tau_c\tau_d)\in\operatorname{int}h'([\tau_d/2,\tau_d])$.

### 1.1 Symbolic re-derivation (sympy)
Checks: the Ctrb identity; the reparametrisation $\Sigma=\Psi(u)$, $u=h(s)$, with $\Psi'(u)=\tau_c\tau_d h'(\tau_d(1-u))-A$;
$h''$; $\max h'=3\sqrt3/8$ at $1/\sqrt3$; the threshold $\tau_d^\ast$ where $h'(\tau_d/2)=h'(\tau_d)$.
""")
code(r"""
s,ta,tb,tc,td,tt,u,z = sp.symbols('s tau_a tau_b tau_c tau_d tau_t u z', nonnegative=True)
h = lambda v: v**2/(1+v**2); hp = lambda v: 2*v/(1+v**2)**2
sa, sb, sd = ta*(1-h(s)), tb*(1-h(s)), td*(1-h(s)); sc = tc*(1-h(sd)); Sig = sa+sb+sc; st = tt*(1-h(Sig))
print("Ctrb identity:", sp.simplify(sp.diff(st, s) - tt*hp(Sig)*hp(s)*(ta+tb-tc*td*hp(sd))) == 0)
Psi = (ta+tb)*(1-u) + tc*(1-h(td*(1-u)))
print("Sigma = Psi(h(s)):", sp.simplify(Psi.subs(u, h(s)) - Sig) == 0,
      "| Psi'(u) = tc td h'(td(1-u)) - A:", sp.simplify(sp.diff(Psi, u) - (tc*td*hp(td*(1-u)) - (ta+tb))) == 0)
zz = sp.symbols('zz', positive=True)
print("h''(z) =", sp.factor(sp.diff(hp(zz), zz)), "| max h' =", sp.nsimplify(hp(1/sp.sqrt(3))), "at 1/sqrt(3)")
sol = [r for r in sp.solve(sp.Eq(hp(zz/2), hp(zz)), zz) if r.is_real and r > 0]
print("tau_d* (h'(td/2) = h'(td)):", sol, "=", [sp.N(r, 8) for r in sol],
      "| equals sqrt(2(3sqrt2-2)/7):", [sp.simplify(r - sp.sqrt(2*(3*sp.sqrt(2)-2)/7)) == 0 for r in sol])
print("sigma_c >= tau_c/2 since sigma_d <= 1 and h(1) =", h(sp.Integer(1)))
""")

md(r"""
### 1.2 Hidden hypotheses and the boundary of the "iff"
* $\tau(t)=0$: $\sigma(t)\equiv0$, no NM, although $\theta$ may lie inside (literal statement false).
* $\tau(c)\tau(d)=0$: $\theta$ undefined; the bracket is $\tau_a+\tau_b\ge0$, no NM.
* $\theta=m$ (endpoint of the image): bracket of one sign, no NM (open interval correct). $\theta=M=3\sqrt3/8$ is irrational,
  so it cannot occur with rational inputs; near-$M$ cases are in the near-boundary set (1.3).
* With $\tau_t>0$ and $\tau_c\tau_d>0$: $\Sigma\ge\sigma_c\ge\tau_c/2>0$, so $h'(\Sigma)>0$, and the literal statement is correct.
""")
code(r"""
grid, rnd, nb = H.p12_grids()
lit_tt0 = sum(1 for r in grid if r[2]*r[3] > 0 and r[4] == 0 and H.p12_range(r[3])[0] < (r[0]+r[1])/(r[2]*r[3]) < H.p12_range(r[3])[1])
print("grid points where the literal Prop 12 predicts NM but tau_t = 0:", lit_tt0, "| theta undefined (tau_c tau_d = 0):",
      sum(1 for r in grid if r[2]*r[3] == 0), "of", len(grid))
# counterexample to the literal statement: Cor example with tau_t = 0
G0 = H.p12_graph(0.15, 0.15, 1.0, 0.5, 0.0)
print("tau_t=0:", H.p12_criterion_exact(0.15, 0.15, 1.0, 0.5, 0.0), "| sigma(t) at s=0,.5,1:",
      [nl.qbafpy_fs(G0, "QuadraticEnergy", "x", s)["t"] for s in (0, .5, 1)])
# boundary theta = m: tau_d = 1 -> m = h'(1) = 1/2; A = 0.5, tau_c = 1
print("theta = m case:", H.p12_criterion_exact(0.5, 0.0, 1.0, 1.0, 1.0), "exact depth:", H.p12_exact_depth(0.5, 0.0, 1.0, 1.0, 1.0)[0])
NEG.append({"id": "neg-QE-P12-boundary", "what": "Prop 12 topology, theta = m = 1/2 (tau_a=.5, tau_b=0, tau_c=tau_d=tau_t=1)",
            "exact_turn_depth": H.p12_exact_depth(0.5, 0.0, 1.0, 1.0, 1.0)[0]})
""")

md(r"""
### 1.3 Criterion vs numerical sweeps
Three parameter sets (`t4_d2_run_p12.py`): the full grid $\tau_a,\tau_b,\tau_d\in\{0,0.1,\dots,1\}$, $\tau_c\in\{0,.25,.5,.75,1\}$,
$\tau_t\in\{0,.5,1\}$ (19,965 sets); 5,000 uniform random sets (4 decimals); 2,000 *near-boundary* sets with $\theta$ within
$\pm10^{-3}$ (relative) of $m$ or $M$. The criterion is evaluated in exact rational arithmetic (comparison with $3\sqrt3/8$ via
$\theta^2<27/64$). The sweep: nmelib QE, 2001-point grid in $\tau(x)$, NM iff the turn depth exceeds $10^{-12}$.
For every disagreement the exact turn depth is computed from the critical points of $\Psi$ (Lemma M: $\sigma(t)$ is monotone
between them), and the sweep is repeated on a 200,001-point grid.
""")
code(r"""
r = json.load(open(DATA + "p12_sweep.json"))
for k, v in r.items():
    rows = v["disagreements_or_boundary"]; dis = [x for x in rows if x["crit"] != x["num"]]
    print(f"{k:13s} n={v['n']:6d}  criterion NM={v['n_crit_NM']:5d}  sweep NM={v['n_num_NM']:5d}  disagreements={len(dis):3d}  "
          f"exact boundary cases={sum(x['boundary'] for x in rows)}")
dis = [x for x in r["nearboundary"]["disagreements_or_boundary"] if x["crit"] != x["num"]]
print("all disagreements are 'criterion NM, sweep none':", all(x["crit"] and not x["num"] for x in dis))
print("exact depth of the disagreements: max %.2e, min %.2e" % (max(x["exact_depth"] for x in dis), min(x["exact_depth"] for x in dis)))
EX = [H.p12_exact(*x["tau"]) for x in dis]
near = [min(min(r_, 1 - r_) for r_ in e["roots_s"]) < 2e-3 for e in EX]
print("turning point (sign change of Psi') within 2e-3 of s=0 or s=1:", sum(near), "of", len(dis),
      "| the others: turning points", [[round(r_, 4) for r_ in e["roots_s"]] for e, nr in zip(EX, near) if not nr],
      "exact depth <= %.2e" % max([e["depth"] for e, nr in zip(EX, near) if not nr] or [0]))
T = np.array([x["tau"] for x in dis]); fine = H.p12_sweep(T, n=200001, batch=10)
left = [x["exact_depth"] for x, d in zip(dis, fine) if d <= 1e-12]
print(f"re-detected on a 200,001-point grid: {(fine > 1e-12).sum()} of {len(dis)}; the remaining {len(left)} have exact depth "
      f"<= {max(left):.2e} (below the detector tolerance 1e-12)")
""")
md(r"""
The disagreement with the largest exact depth, certified at its exact optimal triple (Lemma M): a genuine NM of depth
$\approx8\cdot10^{-10}$ whose turning point lies within the last cell of the 2001-point grid.
""")
code(r"""
x0 = max(dis, key=lambda x: x["exact_depth"]); e0 = H.p12_exact(*x0["tau"])
G = H.p12_graph(*x0["tau"])
print("tau =", x0["tau"], "| turning point s =", e0["roots_s"], "| optimal triple", e0["triple"], "exact depth %.3e" % e0["depth"])
c = nl.certify_nm(G, "QuadraticEnergy", "x", "t", e0["triple"])
print({k: c[k] for k in ("points", "margin_mp", "margin_qbafpy")}, "(both positive; the QBAF-Py margin is near float resolution)")
""")

md(r"""
### 1.4 Certified examples (Prop 12 topology)
Positive: the write-up's example (Cor 13) and the best 2-decimal example on a 0.05-grid search (`t4_d2_run_best.py`;
the depth is proportional to $\tau(t)$, so $\tau(t)=1$). Negative: $\theta=0.4$ (below the image) and $\theta=1.2$ (above).
""")
code(r"""
best = json.load(open(DATA + "best.json"))
print("best on the 0.05 grid (tau_a, tau_b, tau_c, tau_d, tau_t):", best["p12"][0]["tau"], "exact depth %.6f" % best["p12"][0]["exact_depth"])
REF12 = "Claude write-up Prop 12 / journal Fig 4 topology / App. Prop 5.1 (QE)"
for rid, tau in (("T4D2-QE-AO-NM-p12-cor13", (0.15, 0.15, 1.0, 0.5, 0.5)), ("T4D2-QE-AO-NM-p12-best", (0.3, 0.3, 1.0, 1.0, 1.0))):
    dep, cp, _ = H.p12_exact_depth(*tau)
    G = H.p12_graph(*tau)
    w = nl.find_nm(G, "QuadraticEnergy", "x", "t")
    pts = [0.0, round(w[1], 2), 1.0]
    print("criterion:", H.p12_criterion_exact(*tau)[1], "| exact depth %.6f, critical s %s" % (dep, [round(v, 4) for v in cp]))
    cert_and_record(rid, "QuadraticEnergy", "NM", G, "x", "t", None, pts, REF12,
                    f"Prop 12' / Theorem L: theta={(tau[0]+tau[1])/(tau[2]*tau[3]):.3f} in int h'([{tau[3]/2},{tau[3]}]). Exact optimal depth {dep:.4g}.",
                    ["NM/gen/QE", "NM/AO/QE"])
for tau in ((0.1, 0.1, 1.0, 0.5, 0.5), (0.3, 0.3, 1.0, 0.5, 0.5)):
    G = H.p12_graph(*tau); dep = H.p12_exact_depth(*tau)[0]
    c = nl.certify_nm(G, "QuadraticEnergy", "x", "t", [0.0, 0.47, 1.0])
    print("negative", tau, H.p12_criterion_exact(*tau)[1]["theta"], "| exact depth", dep, "| sweep:", nl.find_nm(G, "QuadraticEnergy", "x", "t"),
          "| certify_nm at (0,.47,1): margin_mp %.3g (not a witness)" % c["margin_mp"])
    NEG.append({"id": f"neg-QE-P12-theta{(tau[0]+tau[1])/(tau[2]*tau[3]):.1f}", "tau": tau, "exact_turn_depth": dep, "margin_mp_at_(0,.47,1)": c["margin_mp"]})
""")

# ------------------------------------------------------------------------------------------------ section 2
md(r"""
## 2. Theorem L: the depth-3 attack fan (generalisation of Prop 12)

Class: attack-only, $x$'s children $Y$ (only $x$ among the arguments reachable from $x$ attacks them), second layer $C$
(all $x$-dependent attackers of $c\in C$ lie in $Y$, $D(c)$), topic $t$ attacked by $A\subseteq Y$ and by all of $C$;
any $x$-independent extra attackers ($\alpha_y$ on $y$, $\gamma_c$ on $c$, $\kappa$ on $t$, $P$ on $x$).
**Theorem L** (all $\alpha_y=\alpha$): with $u=h(\sigma(x)+\alpha)\in U=[h(\alpha),h(\alpha+1/(1+P^2))]$,
$A=\sum_{y\in A}\tau_y$, $\delta_c=\sum_{y\in D(c)}\tau_y$, $G(u)=\sum_c\tau_c\delta_c h'(\delta_c(1-u)+\gamma_c)$:
NM $\iff\tau(t)>0$ and $\min_U G<A<\max_U G$.
""")
code(r"""
S, al, P, tx = sp.symbols('S alpha P tau_x', nonnegative=True)
t1, t2, t3, tc1, tc2, g1, g2, ka = sp.symbols('t1 t2 t3 tc1 tc2 g1 g2 kappa', positive=True)
print("sigma(x) = tau_x/(1+P^2):", sp.simplify(tx*(1-h(P)) - tx/(1+P**2)) == 0)
sy = {k: v*(1-h(S+al)) for k, v in (("y1", t1), ("y2", t2), ("y3", t3))}
Sig = sy["y1"] + sy["y2"] + tc1*(1-h(sy["y2"]+sy["y3"]+g1)) + tc2*(1-h(sy["y3"]+g2)) + ka   # A={y1,y2}, D(c1)={y2,y3}, D(c2)={y3}
A_, d1, d2 = t1+t2, t2+t3, t3
Psi = A_*(1-u) + tc1*(1-h(d1*(1-u)+g1)) + tc2*(1-h(d2*(1-u)+g2)) + ka
Gu = tc1*d1*hp(d1*(1-u)+g1) + tc2*d2*hp(d2*(1-u)+g2)
print("Sigma_t = Psi(h(S+alpha)):", sp.simplify(Psi.subs(u, h(S+al)) - Sig) == 0, "| Psi'(u) = G(u) - A:", sp.simplify(sp.diff(Psi, u) - (Gu - A_)) == 0)
ta_, tc_, td_, ad = sp.symbols('tau_a tau_c tau_d alpha_d', positive=True)
sd_ = td_*(1-h(S+ad)); F = -ta_*hp(S) + tc_*td_*hp(sd_)*hp(S+ad)
print("unequal offsets, F = dSigma/ds:", sp.simplify(sp.diff(ta_*(1-h(S)) + tc_*(1-h(sd_)), S) - F) == 0, "| h'(1) =", hp(sp.Integer(1)))
""")
md(r"""
### 2.1 Theorem L vs sweeps
`t4_d2_run_layered.py`: 4,000 random instances (1–4 children, 1–3 second-layer arguments, random $D(c)$, shared extra
attacker of all children with prob. 1/2, extra attackers of $c$/$t$/$x$ with prob. 0.3; half with small length-2 mass).
`t4_d2_run_layered2.py`: (a) 1,500 near-boundary instances ($A$ within $\pm10^{-3}$ relative of $\min G$ or $\max G$);
(b) 3,000 instances with *unequal* offsets, tested against the exact $s$-domain criterion ($F=d\Sigma_t/ds$ takes both strict
signs on $[0,1/(1+P^2)]$); (c) 2,000 instances of Prop L-fail's hypothesis (sweep on 20,001 points).
""")
code(r"""
L1 = json.load(open(DATA + "layered.json")); L2 = json.load(open(DATA + "layered2.json"))
print("random (equal offsets):", L1["summary"]["equal"])
nbd = L2["nearboundary"]
print("near-boundary: n=%d criterion NM=%d sweep NM=%d disagreements=%d" % (nbd["n"], nbd["crit_NM"], nbd["num_NM"], len(nbd["disagreements"])))
if nbd["disagreements"]:
    d = nbd["disagreements"]
    print("  all 'criterion NM, sweep none':", all(x["crit"] for x in d), "| criterion margin max %.2e" % max(x["crit_margin"] for x in d),
          "| re-detected on 200,001 points: %d of %d" % (sum(x["fine_depth"] > 1e-12 for x in d), len(d)),
          "| fine-grid depth of the rest <= %.2e" % max([x["fine_depth"] for x in d if x["fine_depth"] <= 1e-12] or [0]))
    ed = [H.layered_exact_depth(x["spec"]) for x in d]
    print("  exact depths (Lemma M) of all near-boundary disagreements: min %.2e, max %.2e, all > 0: %s; of those missed on 200,001 points: max %.2e"
          % (min(ed), max(ed), all(v > 0 for v in ed), max([v for x, v in zip(d, ed) if x["fine_depth"] <= 1e-12] or [0])))
un = L2["unequal"]
print("unequal offsets (exact F criterion): n=%d criterion NM=%d sweep NM=%d disagreements=%d" % (un["n"], un["crit_NM"], un["num_NM"], len(un["disagreements"])))
for x in un["disagreements"][:10]:
    Gx = H.layered_graph(x["spec"]); fine = H.turn_depth(Gx.sweep("QuadraticEnergy", "x", np.linspace(0, 1, 400001))["t"][None])[0]
    print("   ", "crit", x["crit"], "Fmax %.2e Fmin %.2e" % (x["Fmax"], x["Fmin"]), "sweep depth %.2e, on 400,001 points %.2e" % (x["num_depth"], fine))
lf = L2["lfail"]
print("Prop L-fail: n=%d, NM detected in %d (20,001-point sweep)" % (lf["n"], lf["num_NM"]))
for x in lf["not_detected"]:
    s0, dep = H.lfail_exact_depth(x["spec"])
    print("   undetected: tau_a=%.3f tau_c=%.3f tau_d=%.3f alpha_d=%.3f -> minimum of sigma(t) at s=%.2e, exact depth %.2e"
          % (x["spec"]["Y"]["a"], x["spec"]["C"]["c"][0], x["spec"]["Y"]["d"], x["spec"]["alpha"]["d"], s0, dep))
""")
md(r"""
### 2.2 Certified examples for Theorem L
* L2: three parallel length-2 attackers and two length-3 chains (equal $\tau_d=1$): $\theta=\sum\tau_{a_i}/(\delta\sum\tau_{c_j})$.
* L-shared: one second-layer argument with two attackers $d_1,d_2$ ($\delta_c=\tau_{d_1}+\tau_{d_2}$), and a child that attacks both $t$ and $c$.
* L-xpar: $x$ attacked ($P=1$, so $\sigma(x)\in[0,1/2]$): positive for $\theta=0.55$; negative for $\theta=0.6$ (NM without the attacker on $x$).
* L-fail: unequal offsets, $\theta=1>27/32$, NM (impossible with equal offsets since $\theta\ge3\sqrt3/8$).
""")
code(r"""
REFL = "Theorem L (T4_D2.md), generalising Claude write-up Prop 12; journal App. Prop 5.1 (QE, AO)"
def lay(rid, spec, notes, expect=True):
    G = H.layered_graph(spec); crit, margin, (lo, hi, A) = H.layered_criterion(spec)
    w = nl.find_nm(G, "QuadraticEnergy", "x", "t", n=4001)
    print(rid, "| criterion:", crit, "A=%.3f, G(U)=[%.4f, %.4f]" % (A, lo, hi), "| sweep:", w)
    assert crit == expect and (w is not None) == expect
    if expect:
        pts = [w[0], round(w[1], 2), w[2]]
        cert_and_record(rid, "QuadraticEnergy", "NM", G, "x", "t", None, pts, REFL, notes, ["NM/gen/QE", "NM/AO/QE"])
    else:
        dep = H.layered_numeric(spec, n=200001)[0]
        NEG.append({"id": rid, "spec": spec, "criterion_margin": margin, "sweep_depth_200001": dep}); print("   negative, sweep depth on 200,001 points:", dep)
specL2 = {"tt": 1.0, "Y": {"a1": .2, "a2": .2, "a3": .2, "d1": 1.0, "d2": 1.0}, "At": ["a1", "a2", "a3"],
          "C": {"c1": (.5, ["d1"]), "c2": (.5, ["d2"])}, "alpha": 0.0}
lay("T4D2-QE-AO-NM-L2-parallel", specL2, "Cor L2: 3 parallel length-2 attackers, 2 length-3 chains, theta = 0.6/(1*1) in int h'([1/2,1]) = (1/2, 3sqrt3/8).")
specLs = {"tt": 1.0, "Y": {"a": .05, "d1": .5, "d2": .5}, "At": ["a", "d1"], "C": {"c": (1.0, ["d1", "d2"])}, "alpha": 0.0}
lay("T4D2-QE-AO-NM-L-shared", specLs, "Theorem L: c attacked by d1,d2 (delta_c = 1); d1 attacks both t and c (A = 0.55, G(U) = h'([1/2,1]) = [1/2, 3sqrt3/8]).")
specLx = {"tt": 1.0, "Y": {"a": .55, "d": 1.0}, "At": ["a"], "C": {"c": (1.0, ["d"])}, "alpha": 0.0, "P": 1.0}
lay("T4D2-QE-AO-NM-L-xattacked", specLx, "Theorem L with an attacker of x (P = 1, sigma(x) in [0,1/2]): U = [0, 1/5], G(U) = h'([4/5, 1]) = [1/2, 0.5947].")
lay("neg-QE-L-xattacked", {**specLx, "Y": {"a": .6, "d": 1.0}}, "", expect=False)
specLf = {"tt": 1.0, "Y": {"a": 1.0, "d": 1.0}, "At": ["a"], "C": {"c": (1.0, ["d"])}, "alpha": {"a": 0.0, "d": 1.0}}
G = H.layered_graph(specLf); w = nl.find_nm(G, "QuadraticEnergy", "x", "t", n=4001); print("L-fail sweep:", w)
cert_and_record("T4D2-QE-AO-NM-L-fail", "QuadraticEnergy", "NM", G, "x", "t", None, [0.0, round(w[1], 2), 1.0],
                "Prop L-fail (T4_D2.md): unequal offsets break Theorem L",
                "Unequal offsets: only d has an extra attacker e (alpha_d = 1). theta = 1 > 27/32 forces NM (Prop L-fail); with equal offsets theta >= 3sqrt3/8 excludes NM.",
                ["NM/gen/QE", "NM/AO/QE"])
""")

# ------------------------------------------------------------------------------------------------ section 3
md(r"""
## 3. The Fig 6 / Prop 14 fork topology, all five semantics

$G_6$: $x$ supports $t$ and $t'$, $a$ attacks $t$, $b$ attacks $t'$ (journal Fig 6 = Claude write-up Prop 14 topology).
$w=\tau(t)$, $w'=\tau(t')$, $p=\tau(a)$, $q=\tau(b)$, $s=\tau(x)$, $\Delta=\sigma(t)-\sigma(t')$.

### 3.1 Symbolic checks
(i) The aggregate of $t$ is $s-p$ under sum, product and top aggregation, so EB and EBT coincide on $G_6$.
(ii) EB: $(1+cz)(1+c'z)\Delta$ is affine in $z=e^s$ (no strong PNM); $(1+cz)^2(1+c'z)^2\,d\Delta/dz=L(z)P(z)$ with $L$ affine,
$P>0$; the contribution crossing $Kc(1+c'z)^2=K'c'(1+cz)^2$ is a quadratic with roots $z^\ast$ and a negative one;
Prop 14 is the case $w=w'$. (iii) the closed forms of $\sigma(t)$ per semantics agree with nmelib.
""")
code(r"""
p_, q_, s_, sa_, sb_ = sp.symbols('p q s sigma_a sigma_x', nonnegative=True)
print("aggregate of t: sum", sp.simplify((s_ - p_) - (s_ - p_)) == 0, "| product", sp.simplify(((1 - p_) - (1 - s_)) - (s_ - p_)) == 0,
      "| top (single supporter, single attacker): max{s}-max{p} = s-p")
K, K2, c_, c2_, zz = sp.symbols('K K2 c c2 z', positive=True)
st_, st2_ = 1 - K/(1 + c_*zz), 1 - K2/(1 + c2_*zz)
num = sp.expand(sp.cancel((st_ - st2_)*(1 + c_*zz)*(1 + c2_*zz)))
print("EB: (1+cz)(1+c'z) Delta =", sp.collect(num, zz), "| degree in z:", sp.degree(num, zz))
al_, be_ = sp.sqrt(K*c_), sp.sqrt(K2*c2_)
Lz = al_*(1 + c2_*zz) - be_*(1 + c_*zz); Pz = al_*(1 + c2_*zz) + be_*(1 + c_*zz)
print("EB: (1+cz)^2(1+c'z)^2 dDelta/dz == L(z) P(z):", sp.simplify(sp.expand((sp.diff(st_, zz) - sp.diff(st2_, zz))*(1 + c_*zz)**2*(1 + c2_*zz)**2) - sp.expand(Lz*Pz)) == 0)
quad = sp.expand(K*c_*(1 + c2_*zz)**2 - K2*c2_*(1 + c_*zz)**2)
print("crossing equation is quadratic in z:", sp.degree(quad, zz) == 2, "| = L*P:", sp.simplify(quad - sp.expand(Lz*Pz)) == 0,
      "| roots:", [sp.simplify(r) for r in sp.solve(Lz, zz)], "and", [sp.simplify(r) for r in sp.solve(Pz, zz)], "(negative)")
k_, pp_, qq_ = sp.symbols('k pp qq', positive=True)    # w = w': K = K2 = k, pp = sqrt(c), qq = sqrt(c')
print("Prop 14 case w = w': L(z) =", sp.factor(sp.expand(sp.sqrt(k_)*pp_*(1 + qq_**2*zz) - sp.sqrt(k_)*qq_*(1 + pp_**2*zz))))
rng = np.random.default_rng(1); err = 0
for sem in H.SEMS:
    for _ in range(200):
        w_, w2_, pq, qq, ss = rng.random(5); Gq = H.f6_graph(w_, w2_, pq, qq)
        err = max(err, abs(float(Gq.fs_mp(sem, "x", ss)["t"] - H.f6_sigma_mp(sem, mp.mpf(str(w_)), mp.mpf(str(pq)), mp.mpf(str(ss))))))
print("closed-form sigma(t) vs nmelib (mp), 1000 random points: max error %.1e" % err)
""")
md(r"""
### 3.2 EB = EBT on $G_6$ (numerically) and the hidden hypothesis of Prop 14
""")
code(r"""
g = np.round(np.linspace(0, 1, 11), 10); Tg = np.array([(a, b, c, d) for a in g for b in g for c in g for d in g])
_, A1, B1 = H.f6_batch_curves("EulerBased", Tg, n=201); _, A2, B2 = H.f6_batch_curves("EulerBasedTop", Tg, n=201)
print("max |sigma_EB - sigma_EBT| over the 0.1-grid x 201 points:", max(np.abs(A1 - A2).max(), np.abs(B1 - B2).max()))
print("Prop 14 literal statement with w = w' = 1, p = .8, q = .1: c c' = e^-0.9 =", float(mp.e**-0.9), "in (e^-2, 1), but",
      "sigma(t), sigma(t') =", [nl.qbafpy_fs(H.f6_graph(1, 1, .8, .1), "EulerBased", "x", s_v)["t"] for s_v in (0, 1)],
      "(constant); exact weak depth:", H.f6_exact("EulerBased", 1.0, 1.0, 0.8, 0.1)["weak_depth"])
""")
md(r"""
### 3.3 Criteria vs sweeps on $G_6$
`t4_d2_run_f6.py`: for each semantics, the full grid $(w,w',p,q)\in\{0,0.1,\dots,1\}^4$ (14,641 sets) and 3,000 random sets
(3 decimals). Criterion: EB/EBT Theorem EB6 ($L(1)L(e)<0$; strong never); DFQuAD Prop DF6 (exact rational arithmetic);
SD-DFQuAD Prop SD6; QE Prop QE6 (finite test on the $R$-points, roots of the quintic numerators). Sweep: nmelib on 2001
points, weak iff the turn depth of $\Delta$ exceeds $10^{-12}$, strong iff the alternation depth does.
""")
code(r"""
print(f"{'sem':10s} {'set':7s} {'n':>6s} {'weak crit':>9s} {'weak num':>8s} {'strong crit':>11s} {'strong num':>10s} {'disagree':>8s} {'max strong depth (num)':>22s}")
for sem in ["QE", "DFQuAD", "SD-DFQuAD", "EB", "EBT"]:
    r = json.load(open(DATA + f"f6_sweep_{sem}.json"))
    for k, v in r.items():
        print(f"{sem:10s} {k:7s} {v['n']:6d} {v['crit_weak']:9d} {v['num_weak']:8d} {v['crit_strong']:11d} {v['num_strong']:10d} {len(v['disagreements']):8d} {v['max_num_sdepth']:22.4g}")
""")
md(r"""
Live spot check: the criteria re-evaluated now on 300 random grid points per semantics against a fresh sweep.
""")
code(r"""
rng = np.random.default_rng(5); idx = rng.choice(len(Tg), 300, replace=False)
for sem in H.SEMS:
    wd, sd_ = H.f6_sweep(sem, Tg[idx]); bad = 0
    for i, row in enumerate(Tg[idx]):
        cw, cs = H.f6_criterion(sem, *[repr(float(v)) for v in row])
        bad += (cw != (wd[i] > 1e-12)) or (cs != (sd_[i] > 1e-12))
    print(f"{H.SHORT[sem]:10s} disagreements: {bad} / 300")
""")
md(r"""
**Weak PNM is generic on $G_6$ for DFQuAD, SD-DFQuAD and QE** (Props DF6(i), SD6(iii), QE6(iii)). Check of the three
closed forms against the exact criteria (sign of $\Delta'$ on the pieces, decided in rational arithmetic):
DFQuAD: $0<p,q<1$ $\Rightarrow$ (weak $\iff w\ne w'$); SD-DFQuAD: $0<p,q<1$ $\Rightarrow$ (weak $\iff p\ne q$ or $w\ne w'$);
QE: $w,w'\in(0,1)$ $\Rightarrow$ (weak $\iff p\ne q$, or $p=q\in(0,1)$ and $w\ne w'$).
""")
code(r"""
rng = np.random.default_rng(11); g5 = [0.0, 0.25, 0.5, 0.75, 1.0]
rows = [(round(a, 3), round(b, 3), c, d) for a, b in rng.uniform(0.001, 0.999, (80, 2)) for c in g5 for d in g5]
rows += [(a, a, c, d) for a in (0.2, 0.7) for c in g5 for d in g5]
bad = sum(H.f6_criterion("QuadraticEnergy", *[repr(float(v)) for v in r_])[0] != ((r_[2] != r_[3]) or (0 < r_[2] < 1 and r_[0] != r_[1])) for r_ in rows)
print("QE  (w,w' in (0,1)):", bad, "disagreements of", len(rows))
rows = [tuple(round(v, 3) for v in r_) for r_ in np.c_[rng.uniform(0, 1, (1500, 2)), rng.uniform(0.001, 0.999, (1500, 2))]]
rows += [(a, a, c, c) for a in (0.2, 0.7) for c in (0.3, 0.6)] + [(a, a, c, d) for a in (0.2, 0.7) for c, d in ((0.3, 0.6), (0.6, 0.3))]
bad = sum(H.f6_criterion("SquaredDFQuAD", *[repr(float(v)) for v in r_])[0] != ((r_[2] != r_[3]) or (r_[0] != r_[1])) for r_ in rows)
print("SD  (p,q in (0,1)):  ", bad, "disagreements of", len(rows))
bad = sum(H.f6_criterion("DFQuAD", *[repr(float(v)) for v in r_])[0] != (r_[0] != r_[1]) for r_ in rows)
print("DFQuAD (p,q in (0,1)):", bad, "disagreements of", len(rows))
# Prop SD6(iii): the algebra of the proof, and a random check of the four one-sided limits
w_, w2_, lam = sp.symbols('w w2 lam', real=True)
A1, A2, A3, A4 = w_ - lam*w2_, (1 - w_) - lam*w2_, lam*(1 - w_) - w2_, lam*(1 - w_) - (1 - w2_)
print("SD6(iii): A1 + A4 =", sp.factor(sp.expand(A1 + A4)), "| (1-lam+lam^2)(1+lam) - lam(1+lam^2) =",
      sp.expand((1 - lam + lam**2)*(1 + lam) - lam*(1 + lam**2)))
rr = np.random.default_rng(0); W_ = rr.random((200000, 2)); PQ = np.sort(rr.random((200000, 2)), axis=1)
l_ = 1/(1 + PQ[:, 1] - PQ[:, 0])**2; ww, vv = W_[:, 0], W_[:, 1]
V = np.c_[ww - l_*vv, (1 - ww) - l_*vv, l_*(1 - ww) - vv, l_*(1 - ww) - (1 - vv)]
print("SD6(iii): random (w, w', p<q), 200,000 sets; four limits lack a strict sign in", int((~((V.max(1) > 0) & (V.min(1) < 0))).sum()))
# QE6(iii): on the 0.1 grid every numerical weak-PNM negative with p != q has w or w' in {0,1}
wdq, _ = H.f6_sweep("QuadraticEnergy", Tg)
negq = [r_ for r_, d_ in zip(Tg, wdq) if d_ <= 1e-12 and r_[2] != r_[3]]
print("QE6(iii): 0.1-grid negatives with p != q:", len(negq), "| all with w or w' in {0,1}:", all(r_[0] in (0, 1) or r_[1] in (0, 1) for r_ in negq))
""")
md(r"""
### 3.4 The journal's Fig 6 values under all five semantics (Lemma M: exact optimal margins)
""")
code(r"""
for sem in H.SEMS:
    ex = H.f6_exact(sem, 0.1, 0.2, 0.8, 1.0)
    print(f"{H.SHORT[sem]:10s} R-points {[round(v, 5) for v in ex['pts']]}  Delta {[round(v, 5) for v in ex['vals']]}  weak depth {ex['weak_depth']:.5f}  strong depth {ex['strong_depth']:.5f}")
print("DFQuAD closed form (Prop DF6):", {k: v for k, v in H.dfquad_criterion(0.1, 0.2, 0.8, 1.0).items()})
""")
md(r"""
### 3.5 QE: no closed form in radicals
For the Fig 6 values the unique turning point of $\Delta$ under QE is the real root of an irreducible quintic. Its Galois group is
$S_5$ (sympy), confirmed independently by Dedekind's theorem: the quintic is irreducible mod 13 (a 5-cycle) and factors as
$2+1+1+1$ mod 107 (a transposition); a transitive subgroup of $S_5$ with a 5-cycle and a transposition is $S_5$.
""")
code(r"""
from sympy.polys.numberfields.galoisgroups import galois_group
s5 = sp.symbols('s')
cs = H.qe_poly_fr(H.Fr(4, 5), H.Fr(1), 1, -1, H.Fr(9, 10), H.Fr(1, 5))      # piece (0.8, 1): s > p, s < q
poly = sp.Poly(sum(sp.Rational(c.numerator, c.denominator)*s5**i for i, c in enumerate(cs)), s5)
prim = sp.Poly(sp.primitive(poly.as_expr())[1], s5)
print("N(s) =", prim.as_expr(), "| irreducible over Q:", prim.is_irreducible)
print("real roots:", [sp.N(r, 10) for r in sp.real_roots(prim)])
print("Galois group (sympy):", galois_group(prim, by_name=True)[0])
for pr in (13, 107):
    fl = sp.factor_list(prim.as_expr(), modulus=pr)[1]
    print(f"  mod {pr}: degrees", sorted(sp.Poly(f, s5).degree() for f, e in fl for _ in range(e)), "| p divides disc or lead:",
          sp.discriminant(prim) % pr == 0 or prim.LC() % pr == 0)
""")

md(r"""
### 3.6 Certified examples on $G_6$ (positive and negative, every semantics)
Positive witnesses: the best 2-decimal examples of a 0.05-grid search with exact optima (Lemma M, `t4_d2_run_best.py`), the
journal's Fig 6 (DFQuAD), and the write-up's Cor 15 (EB). Negative examples: the criterion says no, the exact $R$-point
analysis gives depth 0, and `certify_*` at the natural triple gives a non-positive margin.
""")
code(r"""
best = json.load(open(DATA + "best.json"))
for sem in ["QE", "DFQuAD", "SD-DFQuAD", "EB", "EBT"]:
    b = best[sem]
    print(f"{sem:10s} 0.05-grid: weak in {b['n_weak']}/{b['n_grid']}, strong in {b['n_strong']}/{b['n_grid']}")
    for eff in ("weak", "strong"):
        if b[eff]:
            c0 = b[eff][0]
            print(f"   best {eff}: tau(t,t',a,b) = {c0['tau']}, exact optimal depth {c0['exact_depth']:.5g} at {[round(v, 4) for v in c0['exact_triple']]}, "
                  f"2-decimal points {c0['pts2']} -> margin {c0['margin2']:.5g}")
""")
code(r"""
REF6 = "journal Fig 6 topology (= Claude write-up Prop 14 topology) / Prop 4.6"
def f6_wit(rid, sem, eff, T, pts, notes):
    G = H.f6_graph(*T); ex = H.f6_exact(sem, *T)
    cells = [f"{eff}PNM/{row}/{H.SHORT[sem]}" for row in ("gen", "CP", "MT")]
    also = ex["strong_depth"] > 0 if eff == "weak" else None
    return cert_and_record(rid, sem, eff + "PNM", G, "x", "t", "t'", pts, REF6, notes + f" Exact optimal {eff} depth {ex[eff + '_depth']:.4g} (Lemma M).", cells, also)
picked = {}
for sem in H.SEMS:
    b = best[H.SHORT[sem]]
    for eff in ("weak", "strong"):
        if b[eff]:
            c0 = b[eff][0]; picked[(sem, eff)] = c0
            f6_wit(f"T4D2-{H.SHORT[sem]}-MT-{eff}-G6best", sem, eff, c0["tau"], c0["pts2"], f"Best 2-decimal example on the 0.05 grid, G6 topology ({H.SHORT[sem]}).")
f6_wit("T4D2-DFQuAD-MT-strong-journalFig6", "DFQuAD", "strong", (0.1, 0.2, 0.8, 1.0), [0.0, 0.8, 1.0],
       "Journal Fig 6 as printed. Prop DF6: Delta(0)=0.02, Delta(0.8)=-0.06, Delta(1)=0.08; margin 0.02 is optimal for these tau.")
f6_wit("T4D2-EB-MT-weak-cor15", "EulerBased", "weak", (0.6, 0.6, 0.8, 0.1), [0.0, 0.96, 1.0],
       "Claude write-up Cor 15 (w = w' = 0.6): c c' = 0.36 e^-0.9 in (e^-2, 1), s* = 0.9608. Tiny margin.")
""")
code(r"""
def f6_neg(name, sem, T, pts):
    G = H.f6_graph(*T); ex = H.f6_exact(sem, *T); cw, cs = H.f6_criterion(sem, *T)
    cw_ = H.certify(G, sem, "weakPNM", "x", "t", "t'", pts); cs_ = H.certify(G, sem, "strongPNM", "x", "t", "t'", pts)
    nw, ns = H.f6_sweep(sem, np.array([T], dtype=float), n=20001)
    print(f"{name:28s} {H.SHORT[sem]:10s} tau={T} criterion weak={cw} strong={cs} | exact depths {ex['weak_depth']:.3g}/{ex['strong_depth']:.3g} "
          f"| sweep(20001) {nw[0]:.2g}/{ns[0]:.2g} | certify at {pts}: weak {cw_['margin_mp']:.3g}, strong {cs_['margin_mp']:.3g}")
    NEG.append({"id": name, "semantics": sem, "tau(t,t',a,b)": T, "criterion": [cw, cs], "exact_depths": [ex["weak_depth"], ex["strong_depth"]],
                "sweep_depths_20001": [float(nw[0]), float(ns[0])], "certify_margins_at_pts": [cw_["margin_mp"], cs_["margin_mp"]], "pts": pts})
# negatives: weak (and hence strong) absent
f6_neg("neg-EB-G6-journalFig6", "EulerBased", (0.1, 0.2, 0.8, 1.0), [0.0, 0.5, 1.0])
f6_neg("neg-EBT-G6-journalFig6", "EulerBasedTop", (0.1, 0.2, 0.8, 1.0), [0.0, 0.5, 1.0])
f6_neg("neg-DFQuAD-G6-equal-w", "DFQuAD", (0.3, 0.3, 0.2, 0.7), [0.0, 0.5, 1.0])
f6_neg("neg-SD-G6-q1", "SquaredDFQuAD", (0.1, 0.2, 0.3, 1.0), [0.0, 0.5, 1.0])
f6_neg("neg-QE-G6-w2zero", "QuadraticEnergy", (0.2, 0.0, 0.1, 1.0), [0.0, 0.5, 1.0])
f6_neg("neg-QE-G6-twins-p1", "QuadraticEnergy", (0.3, 0.6, 1.0, 1.0), [0.0, 0.5, 1.0])
# negatives for strong only (weak present): journal Fig 6 values under SD and QE; EB best weak example
f6_neg("neg-strong-SD-journalFig6", "SquaredDFQuAD", (0.1, 0.2, 0.8, 1.0), [0.0, 0.8, 1.0])
f6_neg("neg-strong-QE-journalFig6", "QuadraticEnergy", (0.1, 0.2, 0.8, 1.0), [0.0, 0.83, 1.0])
eb = picked[("EulerBased", "weak")]
f6_neg("neg-strong-EB-G6best-weak", "EulerBased", tuple(eb["tau"]), eb["pts2"])
f6_neg("neg-strong-DFQuAD-G6", "DFQuAD", (0.1, 0.2, 0.8, 0.9), [0.0, 0.8, 1.0])
""")
md(r"""
### 3.7 How large is the EB weak-PNM region on $G_6$?
The write-up (after Cor 15) says the condition "effectively forces $\tau(t)\approx\tau(t')$" and that a grid search "will rarely
land in it". With $w\ne w'$ allowed (Theorem EB6) the region is not small; the effect sizes are.
""")
code(r"""
for sem in ("EB",):
    r = json.load(open(DATA + f"f6_sweep_{sem}.json"))
    print(f"EB weak PNM: grid {r['grid']['crit_weak']}/{r['grid']['n']} = {r['grid']['crit_weak']/r['grid']['n']:.1%}, "
          f"random {r['random']['crit_weak']}/{r['random']['n']} = {r['random']['crit_weak']/r['random']['n']:.1%}; "
          f"largest weak depth on the 0.1 grid {r['grid']['max_num_wdepth']:.3g}, on the 0.05 grid {best['EB']['weak'][0]['exact_depth']:.3g}")
for sem in ("QE", "DFQuAD", "SD-DFQuAD"):
    r = json.load(open(DATA + f"f6_sweep_{sem}.json"))
    print(f"{sem:10s} weak {r['grid']['crit_weak']/r['grid']['n']:.1%}, strong {r['grid']['crit_strong']/r['grid']['n']:.2%} of the 0.1 grid; "
          f"max weak depth {r['grid']['max_num_wdepth']:.3g}, max strong depth {r['grid']['max_num_sdepth']:.3g}")
""")
md(r"""
### 3.8 $x$ with parents
Under EB, $\sigma(x)=1-(1-w^2)/(1+we^{\alpha})$ is strictly increasing in $w=\tau(x)$ with $\sigma(x)=0$ at $w=0$ and $1$ at $w=1$,
whatever the aggregate $\alpha$ of $x$. So parents of $x$ change nothing in Theorem EB6. Check: the best EB example with an
extra attacker and an extra supporter of $x$.
""")
code(r"""
T = eb["tau"]; G = H.f6_graph(*T)
Gp = nl.QBAG({**G.tau, "u": 0.7, "v": 0.4}, att=G.att + [("u", "x")], sup=G.sup + [("v", "x")])
xs = np.linspace(0, 1, 5); print("sigma(x) at tau(x) = 0, .25, .5, .75, 1:", np.round(Gp.sweep("EulerBased", "x", xs)["x"], 6))
w_ = nl.find_weak_pnm(Gp, "EulerBased", "x", "t", "t'", n=4001); print("weak PNM with parents of x:", w_)
cert_and_record("T4D2-EB-MT-weak-xparents", "EulerBased", "weakPNM", Gp, "x", "t", "t'", [0.0, round(w_[1], 2), 1.0], REF6,
                "Theorem EB6(v): x with an attacker u and a supporter v; sigma(x) still ranges over [0,1].",
                ["weakPNM/gen/EB", "weakPNM/MT/EB"], also_strong=False)
""")

# ------------------------------------------------------------------------------------------------ section 4
md(r"""
## 4. Witness file and negative examples
""")
code(r"""
for r_ in WIT:
    assert r_["margin_mp"] > 0 and r_["margin_qbafpy"] > 0
json.dump(WIT, open("../../nme-supp/findings/T4_D2_witnesses.json", "w"), indent=1)
print(len(WIT), "witness records written; smallest margin %.3g (%s)" % min((r_["margin_mp"], r_["id"]) for r_ in WIT))
for r_ in WIT:
    print(f"{r_['id']:36s} {r_['effect']:9s} n={r_['n_args']} nice={r_['nice']} margin_mp={r_['margin_mp']:.4g} qbafpy={r_['margin_qbafpy']:.4g} topology={r_['topology']}")
json.dump(NEG, open(DATA + "negatives.json", "w"), indent=1, default=str)
print(len(NEG), "negative examples (t4_data/d2/negatives.json)")
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "nme", "display_name": "Python (nme)", "language": "python"}
t0 = time.time()
NotebookClient(nb, timeout=1800, kernel_name="nme", resources={"metadata": {"path": "."}}).execute()
nbf.write(nb, "T4_D2.ipynb")
errs = sum(1 for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "error")
print(f"executed in {time.time()-t0:.0f}s, code cells {sum(c.cell_type == 'code' for c in nb.cells)}, errors {errs}")
