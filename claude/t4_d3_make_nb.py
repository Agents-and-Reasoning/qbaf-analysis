"""Generate T4_D3.ipynb and execute it with nbclient (kernel `nme`).  [Written by Claude, task T4, agent D3]

Usage: python t4_d3_make_nb.py
"""
import os

import nbformat as nbf

HERE = os.path.dirname(os.path.abspath(__file__))
nb = nbf.v4.new_notebook()
C = []


def md(s):
    C.append(nbf.v4.new_markdown_cell(s))


def code(s):
    C.append(nbf.v4.new_code_cell(s))


md("""# Notebook by Claude (task T4, agent D3)

**How big are the effects? Depths of nonmonotonic (NM) and pseudo-nonmonotonic (weak / strong PNM) effects.**

Written by Claude for the NME paper (Kampik, Ganguly, Naudot). Proposals only: the authors decide.
Findings: `nme-supp/findings/T4_D3.md`. Witnesses: `nme-supp/findings/T4_D3_witnesses.json`.
Figure: `nme-supp/findings/fig/T4_magnitudes.pdf` (+ `T4D3_*.pdf`).

This notebook does no broad search. The searches (random screening + differential evolution over all reduced shapes)
ran as background scripts (`t4_d3_search.py`, `t4_d3_extend.py`, queues `t4_d3_queue*.sh`) and are cached in
`t4_data/d3/`; the optima were polished and certified by `t4_d3_build.py` (cached in `t4_data/d3/build.json`).
Here everything that is reported is **re-certified live** (mpmath at 60 digits and QBAF-Py, both margins printed),
and all closed forms and bounds are re-derived (sympy / interval arithmetic / mpmath).

Sections
1. Definitions; Lemma D1 (depth = min(rise, fall)) checked on random curves; Lemma D3 (Prop 3.2(i) construction halves the depth).
2. The earlier table (first-draft Fig 2 = journal Fig 4 topology): the aggregation column; DE redo; closed forms (DFQuAD = 1/4 exactly; QE bound).
3. NM depth: maxima per semantics, class and size; families; growth.
4. Weak / strong PNM depth per Table-1 row.
5. Bounds valid for every graph size (EBT, SD-DFQuAD, EB attack-only) and the amplification constructions (QE, EB).
6. Normalised variant (relative depth).
7. Figure.
8. Witness file.""")

code("""import json, math, os, sys, time
import numpy as np
import mpmath as mp
import sympy as sp
import matplotlib
import matplotlib.pyplot as plt
sys.path.insert(0, os.getcwd())
import nmelib as L
import t4_d3_helpers as H
import t4_d3_build as Bd
import t3_b2a_helpers as B
import t4_d3_report as R
DATA = H.DATA
FIND = H.FINDINGS
FIG = os.path.join(FIND, 'fig')
build = H.load_json(os.path.join(DATA, 'build.json'))
SH = H.SHORT
print('build from', build['built'], '| NM cells', len(build['nm']), '| PNM cells', len(build['pnm']))""")

# ----------------------------------------------------------------------------------------------- 1
md("""## 1. Definitions

For a continuous $f:[0,1]\\to\\mathbb R$ (here $f=f_t: s\\mapsto\\sigma(t)$ with $\\tau(x)=s$, or $f=\\Delta=f_t-f_{t'}$):

* **turning depth** $D(f)=\\sup_{s_1<s_2<s_3}\\max\\{\\min(f(s_2)-f(s_1),f(s_2)-f(s_3)),\\ \\min(f(s_1)-f(s_2),f(s_3)-f(s_2))\\}$ (clipped at 0);
* **crossing depth** $C(f)=\\sup_{s_1<s_2<s_3}\\max_{e=\\pm1}\\min(e f(s_1),-e f(s_2),e f(s_3))$ (clipped at 0).

NM depth $=D(f_t)$, weak-PNM depth $=D(\\Delta)$, strong-PNM depth $=C(\\Delta)$. These are exactly the suprema of the
margins that `certify_nm`, `certify_weak_pnm`, `certify_strong_pnm` report (Lemma D2), so every certified witness of
margin $m$ proves depth $\\ge m$.

**Lemma D1** (PROVED in the findings): $D(f)=\\min\\{R^+(f),R^-(f)\\}$ with $R^+$ the largest rise $\\sup_{a<b}f(b)-f(a)$ and
$R^-$ the largest fall. The same proof works on any finite grid, so the grid functions must agree exactly. Check on
random curves (random walks, random polynomials, and curves of random QBAGs):""")

code("""rng = np.random.default_rng(1)
Y = np.vstack([np.cumsum(rng.normal(size=(4000, 60)), axis=1),
               np.array([np.polyval(rng.normal(size=5), np.linspace(-1, 1, 60)) for _ in range(4000)])])
d = H.depth_nm(Y)
rp, rm = H.rise_fall(Y)
print('random curves:', len(Y), ' max |D - min(R+,R-)| =', np.abs(np.maximum(d, 0) - np.minimum(rp, rm)).max())
# curves of random QBAGs (all five semantics)
dev = 0.0; cnt = 0; nonmono = 0
for i in range(300):
    G = L.random_dag(7, p_edge=0.5, rng=__import__('random').Random(i))
    for sem in H.SEMS:
        y = G.sweep(sem, 'a0', np.linspace(0, 1, 401))
        for v in G.args[1:]:
            yy = np.asarray(y[v])[None, :]
            a = H.depth_nm(yy)[0]; p, m = H.rise_fall(yy)
            dev = max(dev, abs(max(a, 0) - min(p[0], m[0]))); cnt += 1; nonmono += a > 1e-12
print('QBAG curves:', cnt, ' nonmonotone:', nonmono, ' max deviation:', dev)""")

md("""**Lemma D3** (PROVED): if $\\sigma(t')\\equiv r$ is constant (e.g. $t'$ isolated, as in the construction of
Prop 3.2(i)), then $D(\\Delta)=D(f_t)$ and $C(\\Delta)\\le D(f_t)/2$, with equality for the midpoint $r$. So the
construction turns an NM of depth $D$ into a strong PNM of depth exactly $D/2$ (best IS of $t'$) and a weak PNM of depth
$D$, with one more argument, keeping attack-only. Check on the best general NM witnesses:""")

code("""for sem in H.SEMS:
    key = max([k for k in build['nm'] if k.startswith('gen|' + sem + '|')], key=lambda k: build['nm'][k]['margin_mp'])
    r = build['nm'][key]
    S = H.NMShape(r['n'], tuple(map(tuple, r['edges'])))
    G = S.qbag(r['tau'])
    pts = r['points']; v = r['sigma_t_at_points']
    peak = r['turn'] == 'peak'
    side = max(v[0], v[2]) if peak else min(v[0], v[2])
    rr = (v[1] + side) / 2
    G2 = L.QBAG({**G.tau, "t'": repr(rr)}, G.att, G.sup)
    cs = L.certify_strong_pnm(G2, sem, 'x', 't', "t'", pts)
    cw = L.certify_weak_pnm(G2, sem, 'x', 't', "t'", pts)
    print(f"{SH[sem]:9s} n={r['n']}+1  NM depth {r['margin_mp']:.6g}  strong {cs['margin_mp']:.6g} (= NM/2: {r['margin_mp']/2:.6g}, "
          f"qbafpy {cs['margin_qbafpy']:.6g})  weak {cw['margin_mp']:.6g}")""")

# ----------------------------------------------------------------------------------------------- 2
md("""## 2. The earlier table (first-draft Fig 2 = journal Fig 4 topology)

`nonmonotonic_semantics.tex` §8, Table 3: largest reversal depth over $2.5\\cdot10^4$ random IS on the attack-only
topology $x\\to a,b,d$; $d\\to c$; $a,b,c\\to t$ (all attacks). **Aggregation column:** the `.tex` source has
EulerBasedTop = top, EulerBased = sum, which matches `nmelib.AGG`/QBAF-Py. The compiled PDF (page 7, rendered at
110 dpi in this session) shows the same; only a text extraction (`pdftotext -layout`) misplaces the entries of that
column, which makes them look swapped. Check of the source:""")

code("""tex = open(os.path.join(H.FINDINGS, '..', 'nonmonotonic_semantics.tex'), encoding='utf-8').read()
i = tex.index('label{tab:amplitude}')
print(tex[i:i+620])
print({s: L.AGG[s] for s in L.SEMANTICS})""")

md("""Redo with DE (8 restarts per semantics, grid 201, Nelder-Mead polish on a 2001-point grid), certified live:""")

code("""rows = []
for sem in H.SEMS:
    r = build['fig4'][sem]
    G, pts, c, kind, osc = Bd.fig4_certify(sem, r['tau'])
    rows.append((sem, r['old'], c['margin_mp'], c['margin_qbafpy'], pts, r['tau'], kind))
    print(f"{SH[sem]:9s} old {r['old']:.3g}   DE {c['margin_mp']:.6g} (qbafpy {c['margin_qbafpy']:.6g})  x{c['margin_mp']/r['old']:.2f}"
          f"  restarts {[round(v, 6) for v in r['restarts']]}")
    print('          IS', {k: round(v, 4) for k, v in r['tau'].items()}, ' points', [round(p, 4) for p in pts], kind)""")

md("""**DFQuAD on this topology: the supremum is exactly 1/4 (PROVED, findings Prop F4(a)).** With $u=1-s$,
$\\sigma(t)=\\tau(t)\\,P(u)Q(u)$, $P=(1-\\alpha u)(1-\\beta u)$, $Q=c_0+qu$ ($\\alpha=\\tau(a)$, $\\beta=\\tau(b)$, $c_0=1-\\tau(c)$,
$q=\\tau(c)\\tau(d)$). The key identity (with $F=PQ$):
$(1-v)(F(v)-F(0))+v(F(v)-F(1)) = v(1-v)[q(\\alpha+\\beta-\\alpha\\beta(1+v))-c_0\\alpha\\beta]\\le v(1-v)\\le 1/4$.""")

code("""a, b, c0, q, v, s = sp.symbols('alpha beta c0 q v s')
F = lambda u: (1 - a*u)*(1 - b*u)*(c0 + q*u)
print('identity:', sp.expand((1-v)*(F(v)-F(0)) + v*(F(v)-F(1)) - v*(1-v)*(q*(a+b-a*b*(1+v)) - c0*a*b)) == 0)
ta, tb, tc, td, tt = sp.symbols('ta tb tc td tt')
sa, sb, sd_ = ta*(1-s), tb*(1-s), td*(1-s); sc = tc*(1-sd_); st = tt*(1-sa)*(1-sb)*(1-sc)
print('sigma_t = tau(t) P(1-s) Q(1-s):', sp.simplify(st - tt*F(1-s).subs({a: ta, b: tb, c0: 1-tc, q: tc*td})) == 0)
# numerical check of the closed form against nmelib
G = L.QBAG({'x': 0.5, 'd': 0.7, 'b': 0.3, 'a': 0.9, 'c': 0.6, 't': 0.8}, att=Bd.FIG4_ATT)
xs = np.linspace(0, 1, 11)
f = sp.lambdify(s, st.subs({ta: 0.9, tb: 0.3, tc: 0.6, td: 0.7, tt: 0.8}))
print('max |nmelib - closed form| =', np.abs(G.sweep('DFQuAD', 'x', xs)['t'] - f(xs)).max())
G = Bd.fam_fig4()
print('optimum tau(a)=tau(c)=tau(d)=tau(t)=1, tau(b)=0:', L.certify_nm(G, 'DFQuAD', 'x', 't', [0, 0.5, 1]))""")

md("""**QE on this topology: depth $\\le \\frac{3\\sqrt3}{8}\\cdot\\frac18\\cdot\\sup_{d}\\psi(d)$ with
$\\psi(d)=d\\cdot\\operatorname{osc}_{[d/2,d]}h'$ (PROVED, findings Prop F4(b); the sup of $\\psi$ by interval arithmetic).**
Prop 12's derivative formula is used in the form $\\Sigma'(w)=A-\\tau(c)\\tau(d)h'(\\tau(d)w)$, $w=1-h(s)\\in[1/2,1]$.""")

code("""t0 = time.time()
psi, box = H.qe_fig4_psi_bound(20000)
bound = 3*math.sqrt(3)/8 * psi / 8
print(f'sup psi <= {psi:.12f} (box {box}); psi(1) = 3sqrt3/8 - 1/2 = {3*math.sqrt(3)/8 - 0.5:.12f}   [{time.time()-t0:.0f}s]')
print(f'QE depth on the Fig 4 topology <= {bound:.6f};  DE optimum {build["fig4"]["QuadraticEnergy"]["margin_mp"]:.6f}'
      f'  (ratio {bound/build["fig4"]["QuadraticEnergy"]["margin_mp"]:.2f})')""")

# ----------------------------------------------------------------------------------------------- 3
md("""## 3. NM depth: maxima per semantics, class and size

Searches: reduced one-topic shapes (x a source, every argument an ancestor of t, constants only into x's descendants,
x→t paths of both parities: T2_C2 shows NM needs both). Counts: attack-only 1, 10, 142, 3,388 shapes for n = 3..6;
bipolar 4, 202, 18,436 for n = 3..5. n ≤ 4 (bipolar) and n ≤ 5 (attack-only): DE on every (shape, semantics);
n = 5 bipolar and n = 6 attack-only: random screen of every shape, DE on the 60 best per semantics; n = 6 bipolar:
one-node extensions of the 12 best 5-argument shapes per semantics (heuristic). Table: best certified depth per cell
(re-certified live; `margin_mp` / `margin_qbafpy`).""")

code("""def nm_table(row):
    print(f'NM depth, {row}:  max over reduced shapes with exactly n arguments (certified)')
    print(f"{'sem':10s}" + ''.join(f'{"n="+str(n):>14s}' for n in (3, 4, 5, 6)))
    out = {}
    for sem in H.SEMS:
        line = f'{SH[sem]:10s}'
        for n in (3, 4, 5, 6):
            r = build['nm'].get(f'{row}|{sem}|{n}')
            if r is None:
                line += f'{"none":>14s}'; continue
            S = H.NMShape(r['n'], tuple(map(tuple, r['edges'])))
            c = L.certify_nm(S.qbag(r['tau']), sem, 'x', 't', r['points'])
            assert c['certified'] and abs(c['margin_mp'] - r['margin_mp']) < 1e-12
            out[(sem, n)] = min(c['margin_mp'], c['margin_qbafpy'])
            line += f'{out[(sem, n)]:14.6g}'
        print(line)
    return out
NM_GEN = nm_table('gen'); print(); NM_AO = nm_table('AO')""")

code("""for row in ('gen', 'AO'):
    for sem in H.SEMS:
        best = max([v for k, v in build['nm'].items() if k.startswith(f'{row}|{sem}|')], key=lambda r: r['margin_mp'])
        S = H.NMShape(best['n'], tuple(map(tuple, best['edges'])))
        print(f"{row:3s} {SH[sem]:9s} n={best['n']}  depth {best['margin_mp']:.6g}  {S.edge_str()}")
        print(f"      IS(t, a, b, ...) = {[round(v, 4) for v in best['tau']]}  points {[round(p, 4) for p in best['points']]}"
              f"  {best['turn']}, sigma(t) = {[round(v, 6) for v in best['sigma_t_at_points']]}, turning points {best['turning_points']}")""")

md("""**Families (closed forms, PROVED by direct computation, certified below).**
* DFQuAD, general, 5 arguments ("tent"): $x\\!+\\!u, x\\!+\\!v, x\\!-\\!a, a\\!-\\!u, a\\!-\\!v, u\\!+\\!t, v\\!-\\!t$; IS $a=u=1$, $v=t=0$:
  $\\sigma(u)=\\min(1,2s)$, $\\sigma(v)=\\max(0,2s-1)$, $\\sigma(t)=1-|2s-1|$. Depth 1, the largest possible.
* DFQuAD, attack-only, $n=k+3$: $x$ attacks $c,a_1,\\dots,a_k$; $c$ attacks every $a_i$; every $a_i$ attacks $t$; all IS 1:
  $\\sigma(a_i)=s(1-s)$, $\\sigma(t)=(1-s(1-s))^k$, depth $1-(3/4)^k$. It equals the search optimum for n = 4, 5, 6.""")

code("""G = Bd.fam_dfquad_tent()
print('tent:', G.topology(), L.certify_nm(G, 'DFQuAD', 'x', 't', [0, 0.5, 1]))
for k in range(1, 7):
    G = Bd.fam_dfquad_ao(k)
    c = L.certify_nm(G, 'DFQuAD', 'x', 't', [0, 0.5, 1])
    srch = NM_AO.get(('DFQuAD', k + 3))
    print(f'AO family k={k} n={k+3}: depth {c["margin_mp"]:.8f} (qbafpy {c["margin_qbafpy"]:.8f}), 1-(3/4)^k = {1-0.75**k:.8f}'
          + (f', search optimum {srch:.8f}' if srch else ''))""")

# ----------------------------------------------------------------------------------------------- 4
md("""## 4. Weak and strong PNM depth per Table-1 row

Two-topic reduced shapes as in T3/B2a (x reaches both topics; (R4) imposed in every row, which is justified in the
consistent-polarity rows and a restriction in gen/AO). Strong: own DE runs, n = 3 (all shapes), 4 (screen, top 40),
5 (screen of all 62,724 shapes, top 25 per row and semantics), 6 (rows AO/SO/MT and their multitree subrows, screens).
Weak: own runs n = 3, 4 and T3/B2a's DE runs n = 5, 6. All re-certified live. In gen/AO the isolated-$t'$ construction
(Lemma D3) adds the lower bounds NM/2 (strong) and NM (weak) with one more argument; they are listed separately.""")

code("""ROWS = ['gen', 'AO', 'SO', 'CP', 'MT', 'AOMT', 'SOMT']
PNM = {}
for effect in ('weakPNM', 'strongPNM'):
    print(f'{effect}: best certified depth with n <= 6 (n of the arg-max), x reaches both topics')
    print(f"{'row':5s}" + ''.join(f'{SH[s]:>18s}' for s in H.SEMS))
    for row in ROWS:
        line = f'{row:5s}'
        for sem in H.SEMS:
            cand = [(k, v) for k, v in build['pnm'].items() if k.startswith(f'{effect}|{row}|{sem}|')]
            if not cand:
                line += f'{"-":>18s}'; continue
            k, r = max(cand, key=lambda kv: kv[1]['margin_mp'])
            S = B.Shape(r['n'], tuple(map(tuple, r['edges'])))
            G = S.qbag(r['tau'], as_str=False)
            cert = (L.certify_strong_pnm if effect == 'strongPNM' else L.certify_weak_pnm)(G, sem, 'x', 't', "t'", r['points'])
            assert cert['certified']
            m = min(cert['margin_mp'], cert['margin_qbafpy'])
            PNM[(effect, row, sem)] = (m, r['n'])
            line += f'{m:12.4g} (n{r["n"]})'
        print(line)
    print()""")

md("""T3's certified witnesses (findings/T3_witnesses.json; B2a weak incl. the hand-added complete DAGs K5/K6, B2b strong
per-cell searches up to 8 arguments), re-certified live, and the combined maximum per cell:""")

code("""T3W = R.t3_best('weakPNM'); T3S = R.t3_best('strongPNM')
for effect, T3 in (('weakPNM', T3W), ('strongPNM', T3S)):
    print(effect, ': max(own, T3)  [own | T3]')
    for row in ROWS:
        cells = []
        for sem in R.SEM_ORDER:
            own = PNM.get((effect, row, sem), (0.0, 0))
            t3 = T3.get((row, sem), (0.0, 0, ''))
            best = max((own[0], own[1], 'own'), (t3[0], t3[1], 'T3'))
            cells.append(f"{SH[sem]} {best[0]:.4g} (n{best[1]},{best[2]})" if best[0] > 0 else f"{SH[sem]} -")
        print(f'  {row:5s}', ' | '.join(cells))""")

md("""Lower bounds from NM via Lemma D3 (isolated $t'$; attack-only preserved), best NM with $n-1\\le 5$ (gen) / $\\le 6$ (AO)
arguments:""")

code("""for row, tab in (('gen', NM_GEN), ('AO', NM_AO)):
    for sem in H.SEMS:
        vals = [(v, n) for (s_, n), v in tab.items() if s_ == sem]
        if not vals:
            continue
        v, n = max(vals)
        print(f'{row:3s} {SH[sem]:9s} NM {v:.4g} (n={n}) -> strong >= {v/2:.4g}, weak >= {v:.4g} with n={n+1}'
              f'   [x-reaches-both best: strong {PNM.get(("strongPNM", row, sem), (float("nan"),))[0]:.4g}, '
              f'weak {PNM.get(("weakPNM", row, sem), (float("nan"),))[0]:.4g}]')""")

# ----------------------------------------------------------------------------------------------- 5
md("""## 5. Bounds for every graph size, and constructions

**Prop U (PROVED).** For every acyclic QBAG, every contributor and topic:
* SD-DFQuAD: $D\\le 1/2$ (product aggregate in $[-1,1]$, $\\iota_w(1)-\\iota_w(-1)=1/2$ for every $w$);
* EB, attack-only: $D<w_t-w_t^2\\le 1/4$ ($\\sigma(t)\\in(w_t^2,w_t]$);
* EBT: osc$(\\sigma(v))\\le\\rho^*$ for every argument; NM depth $\\le$ `nm_cap_gen` (general) and $\\le$ `nm_cap_AO`
  (attack-only), from $D(\\iota\\circ\\alpha)\\le L\\,D(\\alpha)$ and $D(\\max S - \\max A)\\le 2r^*$ (findings §4).""")

code("""t0 = time.time()
caps = H.ebt_caps()
print(json.dumps(caps, indent=1), f'[{time.time()-t0:.0f}s]')
e = mp.e
print('closed forms: rho_gen(w) = (1-w^2) w (e-1/e)/((1+w/e)(1+we)); rho_AO(w) = w(1-w)(1-1/e)/(1+w/e); rho_SO(w) = w(1-w)(e-1)/(1+we)')
w = mp.mpf(caps['rho']['AO'][1]); print('rho_AO check', (1-w**2)*(1/(1+w/e)-1/(1+w)) - w*(1-w)*(1-1/e)/(1+w/e))""")

code("""# every certified NM record respects the proved caps
viol = []
for k, r in build['nm'].items():
    row, sem, n = k.split('|')
    cap = {'SquaredDFQuAD': 0.5, 'EulerBasedTop': caps['nm_cap_gen'] if row == 'gen' else caps['nm_cap_AO'],
           'EulerBased': 0.25 if row == 'AO' else 1.0}.get(sem, 1.0)
    if r['margin_mp'] > cap + 1e-12:
        viol.append(k)
print('records violating a cap:', viol)
for sem, cap_g, cap_a in (('SquaredDFQuAD', 0.5, 0.5), ('EulerBasedTop', caps['nm_cap_gen'], caps['nm_cap_AO']), ('EulerBased', 1.0, 0.25)):
    print(f"{SH[sem]:9s} best gen {max(v for (s_, n), v in NM_GEN.items() if s_ == sem):.4g} <= cap {cap_g:.4g};"
          f"  best AO {max(v for (s_, n), v in NM_AO.items() if s_ == sem):.4g} <= cap {cap_a:.4g}")""")

md("""**Prop A (amplification, PROVED).** (a) QE and EB, general QBAGs: from any QBAG with a weak PNM of depth $m$ between
$u$ and $v$, a new topic $T$ supported by $k$ copies of $u$, attacked by $k$ copies of $v$ and shifted by constant
arguments has aggregate $\\ge km/2$ at $s_2$ and $\\le -km/2$ at $s_1,s_3$. QE with $\\tau(T)=0$: depth $\\ge h(km/2)\\to1$;
EB: depth $\\ge (1-w^2)[1/(1+we^{-km/2})-1/(1+we^{km/2})]\\to 1-w^2$. So the supremum over all general QBAGs is 1 for QE
and EB (never attained). (b) QE, attack-only: attacking an argument by $k$ copies of an argument with values $a<b$ maps
the ratio $a/b$ to $(1+k^2a^2)/(1+k^2b^2)\\to(a/b)^2$; iterating and finishing with $k=1/\\sqrt{ab}$ gives depth
$(1-\\rho)/(1+\\rho)\\to1$. Instances (certified for the small ones):""")

code("""baseQE, baseEB = Bd.BASE_QE, Bd.BASE_EB
grid = np.linspace(0, 1, 2001)
AMP = []
for sem, base, w, ks in (('QuadraticEnergy', baseQE, 0.0, (1, 2, 4, 8, 16, 32)), ('EulerBased', baseEB, 0.1, (1, 4, 16, 64))):
    for k in ks:
        G, pts = Bd.amplified(sem, base, k, w)
        y = G.sweep(sem, 'x', grid)['T']
        p, dd, kind = H.triple_nm(y, grid)
        c = L.certify_nm(G, sem, 'x', 'T', list(p))
        AMP.append((sem, k, len(G.args), c['margin_mp'], c['margin_qbafpy']))
        print(f"{SH[sem]:3s} k={k:3d} n={len(G.args):4d} depth {c['margin_mp']:.5f} (qbafpy {c['margin_qbafpy']:.5f})  attack-only={G.topology()['attack_only']}")
for r in H.qe_ao_amplification(levels=7):
    print('QE attack-only, levels', r['levels'], ' n ~', r['n'], ' depth', round(r['depth'], 5))""")

# ----------------------------------------------------------------------------------------------- 6
md("""## 6. Normalised variant

Relative depth $D(f_t)/\\operatorname{osc}(f_t)\\in(0,1]$: the share of $x$'s total effect on $t$ that is reversed (1 = the
curve returns to its starting level). It is scale-free, so it separates *shape* from *size*. At the depth maximisers:""")

code("""for row in ('gen', 'AO'):
    for sem in H.SEMS:
        best = max([v for k, v in build['nm'].items() if k.startswith(f'{row}|{sem}|')], key=lambda r: r['margin_mp'])
        print(f"{row:3s} {SH[sem]:9s} n={best['n']} depth {best['margin_mp']:.4g}  osc(sigma_t) {best['osc_t']:.4g}  relative {best['rel_depth']:.3f}")""")

# ----------------------------------------------------------------------------------------------- 7
md("""## 7. Figure `T4_magnitudes.pdf`""")

code("""fig = R.magnitude_figure(build, NM_GEN, NM_AO, os.path.join(FIG, 'T4_magnitudes.pdf'))
plt.show()
for sem in H.SEMS:
    R.paper_nm_plot(build, sem, os.path.join(FIG, f'T4D3_NM_gen_{SH[sem]}.pdf'))
print(sorted(f for f in os.listdir(FIG) if f.startswith('T4')))""")

# ----------------------------------------------------------------------------------------------- 8
md("""## 8. Witness file

One record per reported arg-max (raw, certified), plus the families and the Fig 4 optima; T3 schema.""")

code("""W = R.witness_records(build)
H.save_json(W, os.path.join(FIND, 'T4_D3_witnesses.json'))
bad = [w['id'] for w in W if not (w['margin_mp'] > 0 and w['margin_qbafpy'] > 0)]
print(len(W), 'records; non-positive margins:', bad, '; smallest margin', min(min(w['margin_mp'], w['margin_qbafpy']) for w in W))
print('flag < 1e-6:', [w['id'] for w in W if min(w['margin_mp'], w['margin_qbafpy']) < 1e-6])
print('note < 1e-4:', [w['id'] for w in W if min(w['margin_mp'], w['margin_qbafpy']) < 1e-4])""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "nme", "display_name": "Python (nme)", "language": "python"}
path = os.path.join(HERE, "T4_D3.ipynb")
nbf.write(nb, path)
if __name__ == "__main__":
    from nbclient import NotebookClient
    nb2 = nbf.read(path, as_version=4)
    NotebookClient(nb2, timeout=3600, kernel_name="nme", resources={"metadata": {"path": HERE}}).execute()
    nbf.write(nb2, path)
    print("executed", path)
