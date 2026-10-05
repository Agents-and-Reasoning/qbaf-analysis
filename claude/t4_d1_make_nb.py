"""Generate and execute T4_D1.ipynb.  [Written by Claude, task T4, agent D1]
Usage: python t4_d1_make_nb.py   (needs t4_data/d1/build.json from t4_d1_build.py)
"""
import os
import sys

import nbformat as nbf
from nbclient import NotebookClient

HERE = os.path.dirname(os.path.abspath(__file__))
cells = []


def md(s):
    cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))


def code(s):
    cells.append(nbf.v4.new_code_cell(s.strip("\n")))


md(r"""
# T4 / D1: when can sum-aggregation semantics have nonmonotonic effects?

**Notebook by Claude (task T4, agent D1).** Findings: `nme-supp/findings/T4_D1.md`; witnesses:
`nme-supp/findings/T4_D1_witnesses.json` (written by the last cell).

What this notebook does (every reported witness is re-certified live: mpmath at 60 digits **and** QBAF-Py):
1. Audits Prop 10 ("depth-2 cancellation") of `nme-supp/nonmonotonic_semantics.tex` and checks the corrected
   statement (Theorem A) numerically; certifies a witness for each dropped hypothesis.
2. Theorem B (QE, all x→t paths of length 2): exact characterisation; exact rational check of the four core cases and
   the construction run on all 5-argument depth-2 shapes and on random larger ones.
3. Lemma S (secant polynomial), Lemma C7 (Sturm-sequence proof), Corollary S1 (direct edge).
4. Classification of all 4-argument reduced shapes for QE and EB (Prop N4).
5. Minimal NM sizes per semantics × topology, with the best certified witness per cell.
6. Writes the witness JSON.

Search data (cached, produced by `t4_d1_search.py`, `t4_d1_ebdir.py`, `t4_d1_build.py`) are in `t4_data/d1/`.
Semantics as in `nmelib.py` (QE = sum + 2-max, DFQuAD = product + linear, SD-DFQuAD = product + 1-max,
EB = sum + Euler, EBT = top + Euler). Custom semantics for the theory checks: SUM-1max, SUM-3max (sum + p-max), SUM-asym
(sum aggregation, influence with $h_2$ for positive and $h_1$ for negative aggregates).
""")

code(r"""
import json, os, sys, time, itertools, collections, math
import numpy as np, sympy as sp, mpmath as mp
sys.path.insert(0, os.path.abspath('.'))
import nmelib as L
import t4_d1_helpers as D
import t4_d1_build as B
import qbaf
print('numpy', np.__version__, '| sympy', sp.__version__, '| mpmath', mp.__version__)
BUILD = json.load(open('t4_data/d1/build.json'))
T0 = time.time()
CERTS = []          # every live certification of this notebook: (label, margin_mp, margin_qbafpy)
def cert_live(n, edges, sem, tau, pts, label, as_str=None):
    S = D.NMShape(n, [tuple(e) for e in edges])
    if as_str is None:
        as_str = all(abs(round(v, 2) - v) < 1e-12 for v in tau) and all(abs(round(p, 2) - p) < 1e-12 for p in pts)
    c = D.certify(S, sem, tau, pts, as_str=as_str)
    CERTS.append((label, c['margin_mp'], c['margin_qbafpy']))
    assert c['certified'], (label, c)
    return c
def fmt(c):
    return f"margin mp {c['margin_mp']:.3e} / QBAF-Py {c['margin_qbafpy']:.3e}"
""")

md(r"""
## 1. Prop 10 (depth-2 cancellation): audit

### 1.1 Lemma 9 (separability)
Derivative-free form used below (Definition S in the findings): $\iota(w,\alpha)=w+A(w)h(\alpha)$ for $\alpha\ge0$ and
$w-B(w)h(-\alpha)$ for $\alpha\le0$, with **one** non-decreasing $h$, $h(0)=0$. The $p$-max family satisfies it with
$A=1-w$, $B=w$. For the Euler influence, $\iota_e(w,\alpha)-w=w(1-w)(e^\alpha-1)/(1+we^\alpha)$, so the ratio between two
values of $w$ depends on $\alpha$: not separable. The write-up's numbers (ratio 1.985, ..., 5.052) are re-computed.
""")

code(r"""
w, a = sp.symbols('w alpha', positive=True)
# nmelib's p-max influence equals the separable form w + (1-w) h_p(alpha) (alpha >= 0), w - w h_p(-alpha) (alpha <= 0)
rng0 = np.random.default_rng(0)
for p in (1, 2, 3):
    W, A = rng0.random(10000), rng0.uniform(-3, 3, 10000)
    hh = lambda z: np.maximum(z, 0)**p / (1 + np.maximum(z, 0)**p)
    sep = np.where(A >= 0, W + (1-W)*hh(A), W - W*hh(-A))
    print(f'p = {p}: max |nmelib - separable form| over 10,000 random (w, alpha):', np.abs(D._inf('pmax', p, W, A) - sep).max())
iota_e = 1 - (1 - w**2)/(1 + w*sp.exp(a))
print('EB: iota_e - w =', sp.factor(sp.simplify(iota_e - w)))
d = lambda wv, s: (1-wv*wv)*wv*math.exp(s)/(1+wv*math.exp(s))**2
print('EB derivative ratio w=0.3 vs 0.8 at s=0.2,0.5,0.9,1.5,2.5:', [round(d(0.3, s)/d(0.8, s), 3) for s in (0.2, 0.5, 0.9, 1.5, 2.5)])
print('p-max ratio (1-0.3)/(1-0.8) =', round(0.7/0.2, 3))
""")

md(r"""
### 1.2 Theorem A (corrected Prop 10) on random depth-2 graphs
Random QBAGs in which every x→t path has length 2 (2–5 intermediates), with 0–2 constant parents of x and 0–2 of t:
* `pure`: intermediates have x as their only parent (hypothesis (ii));
* `shift`: one constant is a parent of every intermediate m with the polarity of (x, m) (hypothesis (ii'));
* `free`: constants attached to random intermediates with random polarity (neither (ii) nor (ii')).

Expected (Theorem A): no NM in `pure`/`shift` for QE, SUM-1max, SUM-3max; NM possible in all other cells
(SUM-asym: η not even; EB: not separable; DFQuAD: product aggregation). 1,000 graphs per mode, 2,001-point grid.
""")

code(r"""
sems_a = ['QuadraticEnergy', 'SUM-1max', 'SUM-3max', 'SUM-asym', 'EulerBased', 'DFQuAD']
TA = D.theorem_a_check(sems_a, ['pure', 'shift', 'free'], n_graphs=1000, seed=1)
print(f"{'mode':6s} " + ' '.join(f'{s:>16s}' for s in sems_a))
for mode in ['pure', 'shift', 'free']:
    print(f"{mode:6s} " + ' '.join(f"{TA[(mode, s)][0]:>5d}/1000 {TA[(mode, s)][2]:+.0e}" for s in sems_a))
for mode in ['pure', 'shift']:
    for s in ['QuadraticEnergy', 'SUM-1max', 'SUM-3max']:
        assert TA[(mode, s)][0] == 0
""")

md(r"""
### 1.3 The Fig. 1 topology (write-up §7, journal Fig. 1)
x supports a, b, c; a, b attack t and support t'; c supports t and attacks t'. Theorem A applies to both topics.
3,000 random IS assignments (seed 99; the write-up's run used QBAF-Py with another RNG, so counts differ).
""")

code(r"""
F1 = D.fig1_check(['QuadraticEnergy', 'SUM-1max', 'SUM-3max', 'EulerBased', 'DFQuAD', 'SquaredDFQuAD', 'EulerBasedTop'])
for s, v in F1.items():
    print(f'{s:16s} NM on t: {v["t"]:5d}  on t\': {v["t\'"]:5d}  either: {v["either"]:5d}   max margin {v["max_margin"]:.2e}')
assert F1['QuadraticEnergy']['either'] == 0 and F1['SUM-1max']['either'] == 0 and F1['SUM-3max']['either'] == 0
""")

md(r"""
### 1.4 Each hypothesis of Prop 10 is needed (certified witnesses)
| hypothesis dropped | witness |
|---|---|
| (i) all x→t paths have length 2 | QE, 4 arguments, attack-only: x→t direct plus two depth-2 paths, no extra parents. This also refutes the write-up's Remark ("a witness needs depth ≥ 3 or intermediates with additional parents") |
| (ii) intermediates have x as only parent | QE, 5 arguments, all paths of length 2 (best of Theorem B's 84 shapes) |
| η even (Definition) | SUM-asym, 4 arguments, Fig.-1-type fan (custom semantics; QBAF-Py with custom functions) |
| separable influence | EB, 4 arguments, same fan |
| sum aggregation | DFQuAD, SD-DFQuAD, EBT, 4 arguments, same fan class |
| depth 2 (equal length k = 3, pure fan) | QE, 6 arguments (two disjoint branches of length 3) |
""")

code(r"""
TB = BUILD['table']
def show(label, n, edges, sem, w):
    c = cert_live(n, edges, sem, w['tau'], w['points'], label)
    nm = D.names_of(n)
    tau = {nm[v]: w['tau'][v-1] for v in range(1, n)}
    print(f"{label}\n   {D.shape_str(n, [tuple(e) for e in edges])}\n   IS {tau}, points {c['points']}, {fmt(c)}")
    return c
# (i) dropped: QE, x-t, x-a, x-b, a-t, b-t (attack-only)
e_u2 = ((0, 1, 1), (0, 2, 1), (0, 3, 1), (2, 1, 1), (3, 1, 1))
r_u2 = [r for r in BUILD['n4'] if r['sem'] == 'QuadraticEnergy' and tuple(map(tuple, r['edges'])) == tuple(sorted(e_u2))][0]
show('(i) dropped: QE, depth <= 2 with direct edge, attack-only', 4, r_u2['edges'], 'QuadraticEnergy', r_u2['witness'])
c = TB['QuadraticEnergy|L2']
show('(ii) dropped: QE, all paths of length 2, one constant', 5, c['edges'], 'QuadraticEnergy', c['witness'])
x = BUILD['extra']['SUM-asym']
show('eta not even: SUM-asym on the fan x+a, x-b, a+t, b+t', 4, x['edges'], 'SUM-asym', x['witness'])
for sem in ['EulerBased', 'DFQuAD', 'SquaredDFQuAD', 'EulerBasedTop']:
    c = TB[f'{sem}|L2P']
    show(f'{sem} in class L2P (Prop 10 graph class)', c['n_min_found'], c['edges'], sem, c['witness'])
c = TB['QuadraticEnergy|FAN3']
_ = show('depth 3: QE pure fan of depth 3', c['n_min_found'], c['edges'], 'QuadraticEnergy', c['witness'])
""")

md(r"""
## 2. Theorem B: QE with all x→t paths of length 2

Reduced setting (x a source, every argument not reachable from x a source). Theorem B: an NM exists for some IS
**iff** the x→t paths have both parities **and** some constant q with a child among the intermediates is not a parent
of every intermediate m with the polarity of (x, m). The "if" direction is a construction; it reduces to four functions
of u = IS(x) (and their negatives), with $h(z)=z^2/(1+z^2)$:
$F_1=h(1+u)-h(u)$, $F_2=h(1+u)+\tfrac12h(1-u)$, $F_3=h(u)+h(1-u)$, $F_4=h(|u-\tfrac12|)$.
Exact rational check of the witness triples:
""")

code(r"""
u = sp.Rational
hq = lambda z: (max(z, 0))**2 / (1 + (max(z, 0))**2)
FF = {'F1': (lambda v: hq(1+v) - hq(v), (u(0), u(1, 5), u(1))),
      'F2': (lambda v: hq(1+v) + hq(1-v)/2, (u(0), u(3, 10), u(4, 5))),
      'F3': (lambda v: hq(v) + hq(1-v), (u(0), u(1, 2), u(1))),
      'F4': (lambda v: hq(abs(v - u(1, 2))), (u(0), u(1, 2), u(1)))}
for k, (f, pts) in FF.items():
    vals = [sp.nsimplify(f(p)) for p in pts]
    peak = min(vals[1] - vals[0], vals[1] - vals[2]); valley = min(vals[0] - vals[1], vals[2] - vals[1])
    m = max(peak, valley)
    print(k, 'at', [str(p) for p in pts], '=', [str(v) for v in vals], ' exact margin', m, '=', float(m))
    assert m > 0
""")

md(r"""
The construction (`t4_d1_helpers.theorem_b_construct`) sets all IS in {0, 1/2, 1}. It is applied to every 5-argument
depth-2 shape that violates (ii') (84 shapes) and to 600 random reduced depth-2 shapes with 6–10 arguments; every
output is certified (mpmath + QBAF-Py). The shapes satisfying (ii') are covered by Theorem A.
""")

code(r"""
n5 = BUILD['n5L2']
tabB = collections.Counter((r['struct_ii'], r['status']) for r in n5)
print('n = 5, class L2, QE: (structural (ii\'), search status) ->', dict(tabB))
assert all((r['status'] == 'NM') == (not r['struct_ii']) for r in n5)
mins = []
for r in n5:
    if r['struct_ii']:
        continue
    e = tuple(map(tuple, r['edges']))
    tau, pts, case = D.theorem_b_construct(5, e)
    c = cert_live(5, e, 'QuadraticEnergy', list(tau), list(pts), 'ThmB-n5', as_str=True)
    mins.append(c['margin_mp'])
print(f'construction certified on {len(mins)} shapes; smallest margin {min(mins):.3e}')
rng = np.random.default_rng(2026)
done = cases = 0; casec = collections.Counter(); mins2 = []
while done < 600:
    n, e = D.random_reduced_L2(rng, int(rng.integers(2, 6)), int(rng.integers(1, 4)))
    if n > 10:
        continue
    out = D.theorem_b_construct(n, e)
    if out is None:
        continue
    tau, pts, case = out
    casec[case] += 1
    c = cert_live(n, e, 'QuadraticEnergy', list(tau), list(pts), 'ThmB-random', as_str=True)
    mins2.append(c['margin_mp']); done += 1
print('random reduced L2 graphs (6-10 arguments): 600 constructions certified; cases used', dict(casec),
      f'; smallest margin {min(mins2):.3e}')
""")

md(r"""
## 3. Lemma S (secant polynomial), Lemma C7, Corollary S1

Lemma S: under sum aggregation with an influence that is non-decreasing and $L$-Lipschitz in α, for $u<u'$ the
difference quotient of $\alpha_t$ equals $P_G(\lambda)=\sum_{\pi:x\to t}\operatorname{sgn}(\pi)\prod_{v\in\mathrm{int}(\pi)}\lambda_v$
with secant slopes $\lambda_v\in[0,L]$. $P_G$ is multilinear, so if it has one sign at all vertices of $[0,L]^k$, $f_t$ is
monotone. $L=3\sqrt3/8$ (QE), $1/4$ (EB).
""")

code(r"""
n4 = BUILD['n4']
for sem in ['QuadraticEnergy', 'EulerBased']:
    reasons = collections.Counter((r['status'], r.get('reason')) for r in n4 if r['sem'] == sem)
    print(D.SHORT[sem], dict(reasons))
    assert all(r['status'] == 'NM' or r.get('reason') for r in n4 if r['sem'] == sem)
print()
print('Lemma C7 shapes (QE): P_G =')
for r in n4:
    if r['sem'] == 'QuadraticEnergy' and r.get('reason') == 'Lemma C7':
        P, lam = D.secant_poly(4, [tuple(e) for e in r['edges']])
        print('  ', D.shape_str(4, [tuple(e) for e in r['edges']]), '  P =', P)
""")

md(r"""
**Lemma C7** (QE; the four shapes x→t, x supports a, a→t, a→b, b→t with both a-paths opposite to x→t). With
$c=1-\mathrm{IS}(a)$ and $v=\mathrm{FS}(a)=1-c(1-h(u))$: $\varepsilon\,\alpha_t'(u)\ge 1-c\,h'(u)\,(1+h'(v)) = 1-A(u)B(v)$, $A(u)=2u/(1+u^2)$,
$B(v)=(1-v)(1+h'(v))$, $v\ge h(u)$. For $v\ge1/2$: $AB\le \tfrac12(1+3\sqrt3/8)<1$. For $v\le 1/2$ the worst $u$ is
$\sqrt{v/(1-v)}$, giving $\Phi(v)=2\sqrt{v(1-v)}\,(1-v)(1+h'(v))$; $\Phi<1$ on $[0,\tfrac12]$ iff the numerator polynomial
of $1-\Phi^2$ has no root there (Sturm count, exact):
""")

code(r"""
v = sp.symbols('v')
hp = lambda z: 2*z/(1+z**2)**2
num, den = sp.fraction(sp.together(1 - 4*v*(1-v)**3*(1+hp(v))**2))
P = sp.Poly(sp.expand(num), v)
print('denominator', sp.factor(den), '| numerator degree', P.degree(), '| value at 0:', P.eval(0),
      '| real roots in [0, 1/2]:', P.count_roots(0, sp.Rational(1, 2)))
assert P.eval(0) > 0 and P.count_roots(0, sp.Rational(1, 2)) == 0
vv = np.linspace(0, 0.5, 200001)
Phi = 2*np.sqrt(vv*(1-vv))*(1-vv)*(1+2*vv/(1+vv**2)**2)
print(f'max Phi on [0,1/2] = {Phi.max():.6f} at v = {vv[Phi.argmax()]:.4f};  v >= 1/2 bound: {0.5*(1+3*math.sqrt(3)/8):.4f}')
# the same bound when x ATTACKS a exceeds 1 (consistent with the certified NM shapes of that kind)
c_, u_ = np.meshgrid(np.linspace(0, 1, 1001), np.linspace(0, 1, 1001))
hh = lambda z: z*z/(1+z*z); hpn = lambda z: 2*z/(1+z*z)**2
print('x attacks a: sup c h\'(u)(1 + h\'(c(1-h(u)))) =', round(float((c_*hpn(u_)*(1+hpn(c_*(1-hh(u_))))).max()), 4))
""")

md(r"""
**Corollary S1 (direct edge).** If x→t has polarity ε, then $\varepsilon P_G\ge 1-\sum_{\pi\text{ opposite}}L^{|\mathrm{int}\,\pi|}$;
on $n$ arguments the sum over all paths of length ≥ 2 is at most $(1+L)^{n-2}-1$ (a DAG has at most one path per set of
internal nodes). So NM with a direct edge needs $(1+L)^{n-2}\ge2$: $n\ge4$ for QE, $n\ge6$ for EB.
""")

code(r"""
for name, Lc in (('QE', 3*math.sqrt(3)/8), ('EB', 0.25)):
    print(name, [(n, round((1+Lc)**(n-2) - 1, 4)) for n in range(3, 8)])
ebs = json.load(open('t4_data/d1/ebdir_screen.json'))['stats'] if os.path.exists('t4_data/d1/ebdir_screen.json') else None
print('EB, 6 arguments, direct edge: screen', ebs)
""")

md(r"""
**Proposition FD (QE, fan with a direct edge).** If the x-dependent part of $t$'s parents is a direct edge x→t of
polarity ε plus intermediates $m$ with x as only parent ($x\to m\to t$), then by the computation of Theorem A
$\alpha_t(u)=\varepsilon u+K+C\,h(u)$ with $C=\sum_m e_m s_m\psi_m$, and for $\mathrm{IS}(t)\in(0,1)$: NM iff $\varepsilon C<0$ and
$|C|>8/(3\sqrt3)\approx1.5396$ (since $\max h'=3\sqrt3/8$, $h'(0)=0$). Check against the grid detector on random IS for all
14 signed 4-argument shapes of this kind (x→t, x→a, x→b, a→t, b→t):
""")

code(r"""
TH = 8/(3*math.sqrt(3))
rng = np.random.default_rng(11); grid = np.linspace(0, 1, 2001)
u2 = [r for r in n4 if r['sem'] == 'QuadraticEnergy' and
      D.canon(4, [(a, b) for a, b, p in map(tuple, r['edges'])], signed=False) == ((0, 1), (0, 2), (0, 3), (2, 1), (3, 1))]
agree = dis = near = 0
for r in u2:
    e = [tuple(x) for x in r['edges']]; S = D.NMShape(4, e)
    eps = 1 - 2*[p for a, b, p in e if (a, b) == (0, 1)][0]
    T = rng.random((3000, 3)); T[:, 0] = rng.uniform(0.01, 0.99, 3000)
    C = np.zeros(3000)
    for m in (2, 3):
        sm = 1 - 2*[p for a, b, p in e if (a, b) == (0, m)][0]; em = 1 - 2*[p for a, b, p in e if (a, b) == (m, 1)][0]
        psi = 1 - T[:, m-1] if sm == 1 else T[:, m-1]
        C += em*sm*psi
    pred = (eps*C < 0) & (np.abs(C) > TH)
    obs = D.nm_margin(S.fs_t('QuadraticEnergy', T, grid)) > 1e-12
    ok = np.abs(np.abs(C) - TH) > 2e-3
    agree += int((pred == obs)[ok].sum()); dis += int((pred != obs)[ok].sum()); near += int((~ok).sum())
print(f'{len(u2)} shapes x 3000 IS: agree {agree}, disagree {dis} (excluding {near} samples with ||C| - 8/(3 sqrt 3)| <= 2e-3)')
assert dis == 0
""")

md(r"""
## 4. Classification of all 4-argument reduced shapes (Prop N4)
Reduced single-topic shapes with x→t paths of both parities (186 up to isomorphism). For QE and EB every shape is
either certified NM (witness re-certified here) or excluded by a named theorem (Thm A, Lemma S, Lemma C7).
""")

code(r"""
U = collections.defaultdict(lambda: collections.Counter())
for r in n4:
    e = [tuple(x) for x in r['edges']]
    ue = D.canon(4, [(a, b) for a, b, p in e], signed=False)
    U[ue][(D.SHORT[r['sem']], r['status'])] += 1
    if r['status'] == 'NM':
        w = r['witness']
        cert_live(4, e, r['sem'], w['tau'], w['points'], f"N4-{D.SHORT[r['sem']]}")
nm = D.names_of(4)
print(f"{'unsigned shape':48s} {'signings':>8s} {'QE NM':>6s} {'EB NM':>6s}")
for ue, cnt in U.items():
    tot = cnt[('QE', 'NM')] + cnt[('QE', 'no NM')]
    print(f"{', '.join(nm[a]+'->'+nm[b] for a, b in ue):48s} {tot:8d} {cnt[('QE', 'NM')]:6d} {cnt[('EB', 'NM')]:6d}")
print('total', sum(c[('QE', 'NM')] for c in U.values()), 'QE and', sum(c[('EB', 'NM')] for c in U.values()), 'EB shapes with NM;',
      len([c for c in CERTS if c[0].startswith('N4')]), 'witnesses re-certified; min margin',
      f"{min(c[1] for c in CERTS if c[0].startswith('N4')):.2e}")
""")

md(r"""
## 5. Minimal NM witness size per semantics × topology
Classes: gen (acyclic), AO (attack-only), L2 (all x→t paths of length 2), L2P (L2 and intermediates have x as only
parent: the class of Prop 10), FAN3 / FAN4 (two internally disjoint x→t paths of length 3 / 4, internal arguments with a
single parent), DIR (x attacks or supports t directly). Upper bounds: certified witnesses (re-certified below). Lower bounds:
see the `why` column (proofs in the findings).
""")

code(r"""
WHY = {
 ('QuadraticEnergy', 'gen'): 'NM3 (n=3 impossible)', ('QuadraticEnergy', 'AO'): 'NM3',
 ('QuadraticEnergy', 'L2'): 'Thm A: 4-arg L2 shapes are L2P', ('QuadraticEnergy', 'L2P'): 'Thm A (never)',
 ('QuadraticEnergy', 'DIR'): 'NM3 / Cor S1',
 ('EulerBased', 'gen'): 'NM3', ('EulerBased', 'AO'): 'NM3 + Lemma S (all 8 AO 4-arg shapes)',
 ('EulerBased', 'DIR'): 'Cor S1 (n>=6)',
}
for s in D.SEMS:
    for c in ['L2', 'L2P']:
        WHY.setdefault((s, c), 'two length-2 paths need 2 intermediates')
    WHY.setdefault((s, 'FAN3'), 'two disjoint length-3 paths: n>=6')
    WHY.setdefault((s, 'FAN4'), 'two disjoint length-4 paths: n>=8')
    WHY.setdefault((s, 'gen'), 'n>=3 trivially'); WHY.setdefault((s, 'AO'), 'n>=3 trivially'); WHY.setdefault((s, 'DIR'), 'n>=3 trivially')
CL = ['gen', 'AO', 'L2', 'L2P', 'FAN3', 'FAN4', 'DIR']
TABLE = {}
for s in D.SEMS:
    for c in CL:
        cell = TB.get(f'{s}|{c}')
        if cell is None or cell['witness'] is None:
            TABLE[(s, c)] = None
            continue
        w = cell['witness']
        cc = cert_live(cell['n_min_found'], cell['edges'], s, w['tau'], w['points'], f'table-{s}-{c}')
        TABLE[(s, c)] = (cell['n_min_found'], cc['margin_mp'], cc['margin_qbafpy'], not w['raw'])
print(f"{'':10s}" + ''.join(f'{c:>22s}' for c in CL))
for s in D.SEMS:
    row = []
    for c in CL:
        t = TABLE[(s, c)]
        row.append('x (Thm A)' if (s == 'QuadraticEnergy' and c == 'L2P') else ('-' if t is None else f"{t[0]}  ({t[1]:.1e}{'' if t[3] else ' raw'})"))
    print(f'{D.SHORT[s]:10s}' + ''.join(f'{x:>22s}' for x in row))
print()
for (s, c), why in sorted(WHY.items()):
    if c in CL:
        print(f'{D.SHORT[s]:10s} {c:5s} lower bound: {why}')
""")

code(r"""
print('EB attack-only, n = 5: shapes with NM')
for r in BUILD['n5AO_EB']:
    e = [tuple(x) for x in r['edges']]; w = r['witness']
    c = cert_live(5, e, 'EulerBased', w['tau'], w['points'], 'EB-AO-n5')
    print(f"  {D.shape_str(5, e):40s} {fmt(c)} {'(2-dec IS)' if not w['raw'] else '(raw IS)'}")
for f in ('n6_FAN3_EQ3.json', 'fan4.json', 'ebdir_n6.json', 'ebdir_n7.json'):
    p = os.path.join('t4_data/d1', f)
    if os.path.exists(p):
        d = json.load(open(p))
        pos = collections.Counter((r['sem'], 'pos' if r['margin'] > 1e-9 else 'neg') for r in d['results'])
        print(f, 'meta:', {k: d['meta'][k] for k in ('n', 'n_shapes') if k in d['meta']},
              {D.SHORT.get(s, s): (pos[(s, 'pos')], pos[(s, 'pos')] + pos[(s, 'neg')]) for s in d['meta']['sems']})
""")

md(r"""
### 5.1 Comparison with the journal's attack-only figures, and plots
Journal Fig. 7 (QE, attack-only) has 5 arguments and Fig. 9 (EB, attack-only) 6; the minima are 4 and 5. Their NM
margins (best grid triple, certified) next to the minimal witnesses. Plots saved to `nme-supp/findings/fig/`.
""")

code(r"""
fig7 = L.QBAG({'t': '1.0', 'c': '1.0', 'a': '0.9', 'b': '0.5', 'x': '0.5'},
              att=[('a', 'c'), ('b', 'a'), ('b', 't'), ('c', 't'), ('x', 'b'), ('x', 'a')])
fig9 = L.QBAG({'t': '0.500', 'c': '0.500', 'd': '0.500', 'a': '0.015', 'b': '0.015', 'x': '0.500'},
              att=[('a', 't'), ('b', 't'), ('c', 't'), ('d', 'c'), ('x', 'a'), ('x', 'b'), ('x', 'd')])
for name, G, sem in (('journal Fig 7 (QE, AO, 5 args)', fig7, 'QuadraticEnergy'), ('journal Fig 9 (EB, AO, 6 args)', fig9, 'EulerBased')):
    pts = L.find_nm(G, sem, 'x', 't', n=2001)
    c = L.certify_nm(G, sem, 'x', 't', pts)
    print(f'{name}: points {tuple(round(p, 4) for p in pts)}, margin mp {c["margin_mp"]:.3e} / QBAF-Py {c["margin_qbafpy"]:.3e}')
for s_, c_ in (('QuadraticEnergy', 'AO'), ('EulerBased', 'AO')):
    t = TABLE[(s_, c_)]
    print(f'minimal {D.SHORT[s_]} AO witness: {t[0]} args, margin mp {t[1]:.3e}')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
figdir = os.path.abspath(os.path.join('..', '..', 'nme-supp', 'findings', 'fig')); os.makedirs(figdir, exist_ok=True)
for (s_, c_), fn in ((('QuadraticEnergy', 'AO'), 'T4D1_QE_AO_n4.pdf'), (('EulerBased', 'AO'), 'T4D1_EB_AO_n5.pdf'),
                     (('QuadraticEnergy', 'L2'), 'T4D1_QE_L2_n5.pdf'), (('QuadraticEnergy', 'FAN3'), 'T4D1_QE_FAN3_n6.pdf')):
    cell = TB[f'{s_}|{c_}']; n = cell['n_min_found']; e = [tuple(x) for x in cell['edges']]; w = cell['witness']
    S = D.NMShape(n, e); xs = np.linspace(0, 1, 501)
    F = S.fs_t(s_, np.asarray(w['tau'])[None, :], xs)[0]
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    ax.plot(xs, F, label='FS of t'); ax.scatter(w['points'], S.fs_t(s_, np.asarray(w['tau'])[None, :], np.asarray(w['points']))[0], s=12)
    ax.set_xlabel('IS of x'); ax.set_ylabel('FS'); ax.legend(); ax.set_title(f'{D.SHORT[s_]}, {c_}, {n} arguments', fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(figdir, fn)); plt.close(fig)
    print('saved', fn, '|', D.shape_str(n, e), '| IS', [round(v, 4) for v in w['tau']])
""")

md(r"""
## 6. Witness JSON
One record per distinct witness: table cells, the N4 classification witnesses, Theorem B constructions (n = 5),
EB attack-only (n = 5), the custom SUM-asym witness. Ids `T4D1-...`.
""")

code(r"""
recs, seen = [], {}
def add(n, edges, sem, w, wid, notes='', paper_ref='', cert=None):
    e = tuple(map(tuple, edges))
    key = (sem, e, tuple(np.round(w['tau'], 12)), tuple(w['points']))
    if key in seen:
        return seen[key]
    S = D.NMShape(n, e)
    c = cert or D.certify(S, sem, w['tau'], w['points'], as_str=not w.get('raw', False))
    assert c['certified']
    cl = D.classes_of(n, e)
    r = D.record(S, sem, w['tau'], c, wid, D.cells_for(cl, sem), notes=notes, paper_ref=paper_ref)
    if w.get('raw'):
        nm = S.names(); r['graph']['tau'] = {nm[0]: 0.5, **{nm[v]: float(w['tau'][v-1]) for v in range(1, n)}}
        r['nice'] = False
    recs.append(r); seen[key] = wid
    return wid
for s in D.SEMS:
    for c in CL:
        cell = TB.get(f'{s}|{c}')
        if cell and cell['witness']:
            add(cell['n_min_found'], cell['edges'], s, cell['witness'], f"T4D1-{D.SHORT[s]}-{c}-NM-n{cell['n_min_found']}",
                notes=f'Best certified witness found at the minimal size for class {c}.', paper_ref='Prop 10 / Table (NM block)')
k = collections.Counter()
for r in n4:
    if r['status'] == 'NM':
        k[r['sem']] += 1
        add(4, r['edges'], r['sem'], r['witness'], f"T4D1-{D.SHORT[r['sem']]}-N4-{k[r['sem']]:02d}",
            notes='Prop N4 classification witness (4 arguments).')
j = 0
for r in n5:
    if not r['struct_ii']:
        e = tuple(map(tuple, r['edges'])); tau, pts, case = D.theorem_b_construct(5, e); j += 1
        add(5, e, 'QuadraticEnergy', {'tau': list(tau), 'points': list(pts)}, f'T4D1-QE-L2-ThmB-{j:02d}',
            notes=f'Theorem B construction, case {case}; IS in {{0, 1/2, 1}}.')
for i, r in enumerate(BUILD['n5AO_EB']):
    add(5, r['edges'], 'EulerBased', r['witness'], f'T4D1-EB-AO-n5-{i+1:02d}', notes='EB attack-only, minimal size 5.')
x = BUILD['extra']['SUM-asym']
add(4, x['edges'], 'SUM-asym', x['witness'], 'T4D1-SUMasym-L2P-NM-n4',
    notes='Custom semantics: sum aggregation, influence with h_2 for alpha>0 and h_1 for alpha<0 (separable in the '
          'write-up\'s sense but eta not even). QBAF-Py margin computed with custom aggregation/influence functions.')
need = ['id', 'semantics', 'effect', 'graph', 'x', 't', 't2', 'points', 'margin_mp', 'margin_qbafpy', 'topology', 'paper_ref',
        'notes', 'n_args', 'x_reaches_both', 'also_strong', 'nice', 'cells', 'agent']
assert all(all(k in r for k in need) for r in recs) and len({r['id'] for r in recs}) == len(recs)
out = os.path.abspath(os.path.join('..', '..', 'nme-supp', 'findings', 'T4_D1_witnesses.json'))
json.dump(recs, open(out, 'w'), indent=1)
mm = [min(r['margin_mp'], r['margin_qbafpy']) for r in recs]
print(len(recs), 'records written to', out, '| min margin', f'{min(mm):.2e}', '| below 1e-4:', sum(m < 1e-4 for m in mm),
      '| below 1e-6:', sum(m < 1e-6 for m in mm), '| nice:', sum(r['nice'] for r in recs))
print('live certifications in this notebook:', len(CERTS), '| all positive:', all(a > 0 and b > 0 for _, a, b in CERTS),
      f'| total time {time.time()-T0:.0f}s')
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "nme", "display_name": "Python (nme)", "language": "python"}
path = os.path.join(HERE, "T4_D1.ipynb")
if "--no-exec" not in sys.argv:
    NotebookClient(nb, timeout=3600, kernel_name="nme", resources={"metadata": {"path": HERE}}).execute()
nbf.write(nb, path)
errs = sum(1 for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.get("output_type") == "error")
print("written", path, "| code cells", sum(c.cell_type == "code" for c in nb.cells), "| errors", errs)
