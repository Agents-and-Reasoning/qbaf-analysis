"""Generate T3_B2a.ipynb (then execute it with nbclient).  [Written by Claude]"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []


def md(s):
    C.append(nbf.v4.new_markdown_cell(s))


def code(s):
    C.append(nbf.v4.new_code_cell(s))


md("""# Notebook by Claude (task T3, agent B2a)

**Weak pseudo-nonmonotonic effects (weak PNM): minimal sizes and best witnesses, per Table 1 cell.**

Written by Claude for the NME paper (Kampik, Ganguly, Naudot). Proposals only: the authors decide.
Findings: `nme-supp/findings/T3_B2a.md`. Witnesses: `nme-supp/findings/T3_B2a_witnesses.json`.

What this notebook does (heavy searches ran as scripts and are loaded from `t3_data/b2a/`):
1. Reduced shapes (Lemma R): counts per n and row.
2. Facts (F3) used in the proofs: Lipschitz bounds of the influence functions (sympy).
3. All 3-argument QBAGs: complete classification (proofs in the findings; numerical sanity checks here), and the
   closed-form criterion for the EB/EBT fork.
4. Lemma C (topic chains in multitrees): numerical sanity check.
5. Systematic search results (n = 3..6): per row, semantics and topic variant, minimal n and evidence counts.
6. Every reported witness is re-certified live: mpmath (60 digits) and QBAF-Py, plus topology predicates and the
   strong-PNM check (`also_strong`).
7. Comparison with the T1 witnesses (brief §1).

Conventions: x = contributor, t, t' = topics, s = IS of x. Δ(s) = σ(t) − σ(t'). A weak PNM is a triple s1<s2<s3
with Δ(s2) strictly above or below Δ(s1) and Δ(s3) (T2: equivalent to Def 3.1 for the five semantics). Margin =
min of the two gaps. Topic variant "any": t, t' arbitrary; "incomp": neither topic reaches the other.""")

code("""import os, sys, json, time, itertools, glob
import numpy as np, pandas as pd, sympy as sp, mpmath as mp
sys.path.insert(0, os.path.abspath('.'))
import nmelib as L
import t3_b2a_helpers as H
DATA = 't3_data/b2a'
WFILE = '../../nme-supp/findings/T3_B2a_witnesses.json'
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40); pd.set_option('display.max_rows', 400)
t_start = time.time()
print('numpy', np.__version__, '| sympy', sp.__version__, '| mpmath', mp.__version__)""")

md("""## 1. Reduced shapes (Lemma R)

Lemma R (findings §3, PROVED): if a QBAG in a row has a weak PNM with x reaching both topics, then a QBAG in the same
row with at most as many arguments and at least the same margin has one where (R1) x has no parents, (R2) every other
argument is reachable from x or is a parentless "constant" pointing only to x-reachable arguments, (R3) every argument
is t, t' or an ancestor of one, and, for rows SO/CP/MT/AOMT/SOMT, (R4) no x-reachable argument other than t, t' lies
on all x→t and all x→t' paths. The enumeration uses (R1)-(R4) for all rows, up to isomorphism (permutations of the
other arguments, swap t↔t'). For gen/AO, (R4) is a restriction of the search (it doesn't affect minimal sizes, which are 3).""")

code("""rows = []
for n in (3, 4, 5):
    t0 = time.time()
    ss = H.signed_shapes(n)
    cnt = {r: sum(r in cl for _, cl in ss) for r in H.ROWS}
    inc = sum((2 not in H._reach(n, e)[1]) and (1 not in H._reach(n, e)[2]) for e, _ in ss)
    rows.append({'n': n, 'unsigned': len(H.unsigned_shapes(n)), **cnt, 'incomparable topics': inc, 'time_s': round(time.time()-t0, 1)})
import pickle
p6 = f'{DATA}/_shapes_n6_bipolar_1.pkl'
if os.path.exists(p6):
    mt6 = pickle.load(open(p6, 'rb'))
    rows.append({'n': 6, 'unsigned': 13340, 'MT': len(mt6), 'AOMT': sum('AOMT' in c for _, c in mt6), 'SOMT': sum('SOMT' in c for _, c in mt6),
                 'AO': 13340, 'SO': 13340, 'incomparable topics': None})
pd.DataFrame(rows).set_index('n')""")

md("""## 2. Facts used in the proofs: Lipschitz bounds (F3)

ι_w(α) is the influence function. QE: ι = w + (1−w)h(α) for α ≥ 0, w − w h(−α) for α < 0 with h(a) = a²/(1+a²);
SD-DFQuAD: h(a) = a/(1+a); DFQuAD: h(a) = a; EB/EBT: ι = 1 − (1−w²)/(1+w e^α).""")

code("""a, w, y = sp.symbols('a w y', nonnegative=True)
hQ = a**2/(1+a**2); dQ = sp.diff(hQ, a)
crit = sp.solve(sp.diff(dQ, a), a)
print('QE  : h\\'(a) =', sp.simplify(dQ), '| max at a =', crit, '=', sp.nsimplify(dQ.subs(a, crit[0])), '~', float(dQ.subs(a, crit[0])))
hS = a/(1+a); print('SD  : h\\'(a) =', sp.simplify(sp.diff(hS, a)), '<= 1 (a >= 0)')
f = 1-(1-w**2)/(1+w*sp.exp(a))
print('EB  : d iota/d alpha - (1-w^2) w e^a/(1+w e^a)^2 =', sp.simplify(sp.diff(f, a)-(1-w**2)*w*sp.exp(a)/(1+w*sp.exp(a))**2))
print('      max_y y/(1+y)^2 =', sp.maximum(y/(1+y)**2, y, sp.Interval(0, sp.oo)))
# numerical Lipschitz constants of the five influence maps on a fine grid (alpha in [-3,3], w in [0,1])
A = np.linspace(-3, 3, 6001); Wg = np.linspace(0, 1, 101)[:, None]
for sem in H.SEMS:
    k, p = L.INF[sem]
    V = H._inf(k, p, Wg, A[None, :])
    print(f'{sem:16s} max slope {np.max(np.abs(np.diff(V, axis=1))/np.diff(A)):.4f}   min slope {np.min(np.diff(V, axis=1)/np.diff(A)):.2e}')""")

md("""## 3. All QBAGs with three arguments (Proposition N3)

With 3 arguments and x reaching both topics, x has no parents and the QBAG is one of 15 shapes (up to t↔t').
The search (20,000 random IS + 3 DE runs × 300 generations per shape and semantics, grid of 101 points) is cheap,
so it is loaded from `n3_full.json` and summarised. For every positive case the best nice witness is found by
**exhaustive search over the 0.01 grid** of (τ(t), τ(t')) and certified. The negative cases are PROVED in the findings
(§3, Prop. N3); below, a dense numerical check (20,000 random IS each, 1001-point grid) agrees.""")

code("""n3 = H.load_results([f'{DATA}/n3_full.json'])
tab = {}
for r in n3:
    tab.setdefault(H.shape_str(3, r['edges']), {})[H.SHORT[r['sem']]] = r['margin']
    tab[H.shape_str(3, r['edges'])]['rows'] = ','.join(x for x in H.ROWS if x in r['classes'])
df3 = pd.DataFrame(tab).T[['rows', 'QE', 'DFQuAD', 'SD-DFQuAD', 'EB', 'EBT']]
df3.map(lambda v: v if isinstance(v, str) else ('%.3g' % v if v > 1e-7 else 'none'))""")

code("""# dense check of the negative cases: Delta monotone for 20,000 random IS assignments on a 1001-point grid
rng = np.random.default_rng(2026)
s_fine = np.linspace(0, 1, 1001)
neg = []
for e, cl in H.signed_shapes(3):
    S = H.Shape(3, e)
    for sem in H.SEMS:
        best = -1.0
        for _ in range(10):
            T = H.random_taus(rng, 2000, 2)
            best = max(best, float(H.weak_margin(S.delta(sem, T, s_fine)).max()))
        pos = [r['margin'] for r in n3 if r['edges'] == tuple(e) and r['sem'] == sem][0] > 1e-7
        neg.append({'shape': H.shape_str(3, e), 'sem': H.SHORT[sem], 'search positive': pos, 'dense max margin': best})
dn = pd.DataFrame(neg)
print('negative cases: max dense margin =', dn[~dn['search positive']]['dense max margin'].max(),
      '(<= 1e-12 means monotone up to rounding)')
print('positive cases: min dense margin =', dn[dn['search positive']]['dense max margin'].min())
print('consistency (positive iff dense margin > 1e-9):', ((dn['dense max margin'] > 1e-9) == dn['search positive']).all())""")

code("""# best nice witness per positive 3-argument case: exhaustive over the 0.01 grid for (tau(t), tau(t')), points (0, s, 1) preferred
out = []
for e, cl in H.signed_shapes(3):
    S = H.Shape(3, e)
    for sem in H.SEMS:
        (mf, tf), = H.exhaustive_grid(S, sem, 0.01, fixed_ends=False)
        if mf <= 1e-9:
            continue
        (me, te), = H.exhaustive_grid(S, sem, 0.01, fixed_ends=True)
        if me >= 0.7 * mf:
            tau = te; _, _, pts, _ = H.nice_points(S, sem, te)
        else:
            tau = tf; pts, _, _, _ = H.nice_points(S, sem, tf)
        c = H.certify(S, sem, tau, pts)
        out.append({'shape': H.shape_str(3, e), 'rows': ','.join(x for x in H.ROWS if x in cl), 'sem': H.SHORT[sem],
                    'tau(t)': tau[0], "tau(t')": tau[1], 'points': c['points'], 'margin_mp': c['margin_mp'],
                    'margin_qbafpy': c['margin_qbafpy'], 'certified': c['certified'], 'also_strong': c['also_strong'],
                    'free-triple grid margin': mf})
d3 = pd.DataFrame(out); print('all certified:', d3.certified.all(), '| count', len(d3)); d3""")

md("""**EB/EBT fork, closed form (Proposition EB-fork, PROVED in findings §3).** For x→t, x→t' with the same polarity
ε, w = τ(t), w' = τ(t') ∈ (0,1): weak PNM ⇔ (C q(E0)² − 1)(C q(E1)² − 1) < 0 with C = (1−w²)w / ((1−w'²)w'),
q(E) = (1+w'E)/(1+wE), [E0, E1] = [1, e] (supports) or [1/e, 1] (attacks). Check against the grid detector:""")

code("""def eb_fork_crit(w, wp, eps):
    E0, E1 = (1, np.e) if eps > 0 else (np.exp(-1), 1)
    Cc = (1-w**2)*w/((1-wp**2)*wp); q = lambda E: (1+wp*E)/(1+w*E)
    return (Cc*q(E0)**2-1)*(Cc*q(E1)**2-1) < 0
rng = np.random.default_rng(7); s2 = np.linspace(0, 1, 2001)
for eps, edges in ((1, ((0,1,0),(0,2,0))), (-1, ((0,1,1),(0,2,1)))):
    S = H.Shape(3, edges); W = rng.random((4000, 2))*0.98 + 0.01
    for sem in ('EulerBased', 'EulerBasedTop'):
        m = H.weak_margin(S.delta(sem, W, s2)); c = np.array([eb_fork_crit(a, b, eps) for a, b in W])
        print(f'eps={eps:+d} {sem:14s}: criterion true {c.sum():4d}, grid detector true {(m > 1e-13).sum():4d}, agreement {np.mean(c == (m > 1e-13)):.4f}')""")

md("""**Side result (NM block, not B2a's cells): NM with three arguments.** NM on a topic needs two x→topic paths of
different parity (T2), which with three arguments happens only in the four non-CP triangles. Exhaustive search over
the 0.01 grid of (τ(t), τ(t')): DFQuAD, SD-DFQuAD and EBT have an NM already with 3 arguments (also attack-only);
QE and EB have none (PROVED in findings §3, Remark NM3: with sum aggregation and Lipschitz constant L < 1 the
aggregate stays strictly monotone in s).""")

code("""rows_nm = []
for e, cl in H.signed_shapes(3):
    if 'CP' in cl: continue
    S = H.Shape(3, e)
    for sem in H.SEMS:
        best = (-1, None, None)
        for T in H._grid_iter(np.round(np.arange(0, 1.0001, 0.01), 2), 2):
            a_, b_ = S.topics(sem, T, H.GRID101)
            for nm, arr in (('t', a_), ("t'", b_)):
                m = H.weak_margin(np.ascontiguousarray(arr)); j = int(np.argmax(m))
                if m[j] > best[0]: best = (float(m[j]), T[j], nm)
        d = {'shape': H.shape_str(3, e), 'rows': ','.join(x for x in H.ROWS if x in cl), 'sem': H.SHORT[sem]}
        if best[0] > 1e-12:
            G = S.qbag(best[1]); w_ = L.find_nm(G, sem, 'x', best[2]); c = L.certify_nm(G, sem, 'x', best[2], w_)
            d.update({'NM on': best[2], 'tau(t), tau(t')': tuple(best[1]), 'points': w_, 'margin_mp': c['margin_mp'],
                      'margin_qbafpy': c['margin_qbafpy'], 'certified': c['certified']})
        else:
            d.update({'NM on': 'none (0.01 grid)'})
        rows_nm.append(d)
pd.DataFrame(rows_nm)""")

md("""## 3b. Twin topics (Lemma T) and the optimal 4-argument witnesses

Lemma T (PROVED, findings §3): for QE, DFQuAD, SD-DFQuAD, if t and t' have the same attackers and supporters, then
Δ(s) = (τ(t) − τ(t'))·(1 − h(|α(s)|)) with α the common aggregate and h(a) = a²/(1+a²), a/(1+a), a. Numerical check on
random graphs with a pair of twins added; then the closed-form optimal margins of Corollaries T1/T2 (sympy) next to the
certified 2-decimal witnesses.""")

code("""rng_t = __import__('random').Random(3); worst = {}; cnt = 0
hfun = {'QuadraticEnergy': lambda a: a**2/(1+a**2), 'SquaredDFQuAD': lambda a: a/(1+a), 'DFQuAD': lambda a: a}
s201 = np.linspace(0, 1, 201)
for it in range(400):
    G0 = L.random_dag(rng_t.randint(3, 7), p_edge=0.5, rng=rng_t)
    pa = [a_ for a_ in G0.args if rng_t.random() < 0.5]; ps = [a_ for a_ in G0.args if a_ not in pa and rng_t.random() < 0.5]
    if not pa and not ps: continue
    tau = dict(G0.tau); tau['T'] = rng_t.random(); tau['T2'] = rng_t.random()
    G2 = L.QBAG(tau, G0.att + [(a_, 'T') for a_ in pa] + [(a_, 'T2') for a_ in pa], G0.sup + [(a_, 'T') for a_ in ps] + [(a_, 'T2') for a_ in ps])
    for x in G0.args:
        for sem, h in hfun.items():
            sig = G2.sweep(sem, x, s201)
            alpha = H._agg(L.AGG[sem], [sig[a_] for a_ in pa], [sig[a_] for a_ in ps]) + 0*s201
            worst[sem] = max(worst.get(sem, 0), float(np.abs(sig['T'] - sig['T2'] - (tau['T'] - tau['T2'])*(1 - h(np.abs(alpha)))).max())); cnt += 1
print(cnt, 'checks; max |Delta - twin formula|:', worst)

a_ = sp.symbols('a', nonnegative=True)
H_ = {'QE': a_**2/(1+a_**2), 'SD-DFQuAD': a_/(1+a_), 'DFQuAD': a_}
for nm, h in H_.items():
    t1 = h.subs(a_, sp.Rational(1, 2)); cstar = 1/(2 - h.subs(a_, 1)); t2 = sp.simplify(h.subs(a_, cstar))
    print(f'{nm:10s} T1 (MT, n=4): h(1/2) = {t1} = {float(t1):.4f} | T2 (CP, n=4): c* = {cstar}, h(c*) = {t2} = {float(t2):.4f}')
# the T1 witnesses, exact 2-decimal IS (x-t, x-t', a+t, a+t'; tau(t)=0, tau(t')=1, tau(a)=0.5) and T2 with tau(a)=0.67 / 1
G_T1 = L.QBAG({'x': '0.5', 't': '0', "t'": '1', 'a': '0.5'}, [('x', 't'), ('x', "t'")], [('a', 't'), ('a', "t'")])
G_T2 = lambda ca: L.QBAG({'x': '0.5', 't': '1', "t'": '0', 'a': ca}, [('x', 'a'), ('a', 't'), ('a', "t'")], [('x', 't'), ('x', "t'")])
for sem in ('QuadraticEnergy', 'SquaredDFQuAD', 'DFQuAD'):
    c1 = L.certify_weak_pnm(G_T1, sem, 'x', 't', "t'", (0, 0.5, 1))
    ca = '1' if sem == 'DFQuAD' else '0.67'
    G2_ = G_T2(ca); w_ = L.find_weak_pnm(G2_, sem, 'x', 't', "t'", n=101)
    c2 = L.certify_weak_pnm(G2_, sem, 'x', 't', "t'", w_)
    print(f'{H.SHORT[sem]:10s} T1 witness margin mp {c1["margin_mp"]:.6f} qbafpy {c1["margin_qbafpy"]:.6f} | '
          f'T2 witness (tau(a)={ca}) at {w_}: mp {c2["margin_mp"]:.6f} qbafpy {c2["margin_qbafpy"]:.6f}', G_T1.topology()['multitree'], G2_.topology()['consistent_polarity'])""")

md("""**Support-only DFQuAD, closed form (Remark SO-DFQuAD).** Complete support-only DAG x, t, v2, …, t' with all
other IS 0: Δ = y^k − y, y = 1 − s, k = 2^(n−2); margin (1 − 1/k)·k^(−1/(k−1)). Compared with mpmath on the explicit graphs:""")

code("""for n in (3, 4, 5, 6):
    k = 2**(n-2); ystar = k**(-1/(k-1)); closed = (1-1/k)*ystar
    names = ['x', 't'] + [f'v{i}' for i in range(2, n-1)] + ["t'"]
    G = L.QBAG({v: '0' for v in names}, [], [(names[i], names[j]) for i in range(n) for j in range(i+1, n)])
    s2 = round(1 - ystar, 6)
    c = L.certify_weak_pnm(G, 'DFQuAD', 'x', 't', "t'", (0, s2, 1))
    print(f'n={n}: k={k:3d} closed form {closed:.6f} | mpmath margin at (0, {s2}, 1): {c["margin_mp"]:.6f}, QBAF-Py {c["margin_qbafpy"]:.6f}, SO: {G.is_support_only()}')""")

md("""## 4. Lemma C (topic chains in multitrees): numerical sanity check

Lemma C (PROVED, findings §3): in a multitree, if x reaches t and t reaches t', Δ is monotone (all five semantics).
Check: random multitrees (`nmelib.random_dag(multitree=True)`, bipolar / attack-only / support-only, 4–8 arguments,
random IS), every triple (x, t, t') with x→…→t→…→t', 201-point grid.""")

code("""rng_py = __import__('random').Random(11); s201 = np.linspace(0, 1, 201)
worst, ntrip = -1.0, 0
for it in range(600):
    G = L.random_dag(rng_py.randint(4, 8), p_edge=0.5, rng=rng_py, multitree=True, kind=['bipolar', 'attack', 'support'][it % 3])
    pp = G.path_parities()
    for x in G.args:
        for t in G.args:
            if (x, t) not in pp: continue
            for t2 in G.args:
                if (t, t2) not in pp: continue
                for sem in H.SEMS:
                    sig = G.sweep(sem, x, s201)
                    worst = max(worst, float(H.weak_margin((sig[t]-sig[t2])[None, :])[0])); ntrip += 1
print(f'{ntrip} (graph, x, t, t\\', sem) chains checked; max weak-PNM grid margin = {worst:.2e} (<= ~1e-16: monotone)')""")

md("""## 5. Systematic search: results per cell

Runs (all on reduced shapes (R1)-(R4), 101-point grid for s; scripts `t3_b2a_search.py`, `t3_b2a_queue2.sh`,
`t3_b2a_queue3.sh`; cached in `t3_data/b2a/`). Objective for DE: the weak-PNM grid margin when positive, otherwise
margin / range(Δ) (scale-free distance to a turning point; constant Δ penalised). Coverage:
* n = 3, 4: every shape (all rows), every semantics, random IS + DE ("full").
* n = 5: rows MT (full; only shapes with incomparable topics, the others are excluded by Lemma C), AO and SO (full);
  CP and gen: screening (random IS for every shape) + DE on the 60 best shapes per (semantics, topic variant).
* n = 6: MT full (incomparable topics), AO and SO screening + DE; QE, SD-DFQuAD, EB, EBT in one run, DFQuAD in a
  separate run (`*_dfquad.json`). CP and gen at n = 6 are covered only through these subclasses.
In the table: "positive shapes / searched shapes (best grid margin)"; "screen" = screening counts (random IS only).""")

code("""metas = []
for f in sorted(glob.glob(f'{DATA}/n*_full*.json') + glob.glob(f'{DATA}/n*_screen*.json')):
    m = json.load(open(f))['meta']
    metas.append({'file': os.path.basename(f), 'n': m['n'], 'rows': ','.join(m['rows']), 'mode': m['mode'], 'shapes': m['n_shapes'],
                  'sems': len(m['sems']), 'random/shape/sem': m['n_random'], 'DE runs x gens': f"{m['de_runs']}x{m['de_maxiter']}",
                  'time_min': round(m['time_s']/60, 1)})
pd.DataFrame(metas)""")

code("""summ = json.load(open(f'{DATA}/summary.json'))
S_ = summ['summary']; SCR = summ['screen']
def cover(row, n):
    # files whose requested rows contain the row's class (then every shape of the row at that n was searched)
    sup = {'gen': {'gen'}, 'AO': {'gen','AO'}, 'SO': {'gen','SO','CP'}, 'CP': {'gen','CP'}, 'MT': {'gen','CP','MT'},
           'AOMT': {'gen','AO','CP','MT','AOMT'}, 'SOMT': {'gen','SO','CP','MT','SOMT'}}[row]
    return [m for m in metas if m['n'] == n and set(m['rows'].split(',')) & sup]
rows_out = []
for row in H.ROWS:
    for sem in H.SEMS:
        for var in ('any', 'incomp'):
            d = {'row': row, 'sem': H.SHORT[sem], 'topics': var}
            for n in (3, 4, 5, 6):
                k = f'{row}|{sem}|{var}|{n}'
                fl = cover(row, n)
                full = any(m['mode'] == 'full' for m in fl)
                if k in S_ and full:
                    v = S_[k]; d[f'n{n}'] = f"{v['positive']}/{v['shapes']} {v['best']:.2g}" if v['positive'] else f"0/{v['shapes']}"
                elif f'{row}|{sem}|{var}|{n}' in SCR:
                    v = SCR[f'{row}|{sem}|{var}|{n}']; d[f'n{n}'] = f"screen {v['positive']}/{v['shapes']} {max(v['best'], S_.get(k, {'best': -1})['best']):.2g}"
                else:
                    d[f'n{n}'] = '-'
            rows_out.append(d)
print('entries: "positive shapes / searched shapes  best grid margin"; "screen": random screening only (+DE on the top shapes)')
pd.DataFrame(rows_out)""")

md("""## 6. The reported witnesses, re-certified live

For every record of `T3_B2a_witnesses.json`: rebuild the QBAG from the JSON (IS as exact 2-decimal strings), check
the topology predicates and that x reaches both topics, certify the weak PNM in mpmath (60 digits) and QBAF-Py, and
re-run the strong-PNM detector (`find_strong_pnm`, 2001 points) and certify it when found (`also_strong`), and check
that neither topic alone has a nonmonotonic effect (`find_nm` + `certify_nm`; "genuine" witnesses, relevant for gen/AO
where NM exists).""")

code("""W = json.load(open(WFILE))
chk = []
for w in W:
    tau = {k: f'{v:.2f}' for k, v in w['graph']['tau'].items()}
    G = L.QBAG(tau, [tuple(e) for e in w['graph']['att']], [tuple(e) for e in w['graph']['sup']])
    pts = tuple(w['points'])
    c = L.certify_weak_pnm(G, w['semantics'], w['x'], w['t'], w['t2'], pts)
    topo = G.topology()
    pp = G.path_parities()
    reach = (w['x'], w['t']) in pp and (w['x'], w['t2']) in pp
    incomp = (w['t'], w['t2']) not in pp and (w['t2'], w['t']) not in pp
    sp_ = L.find_strong_pnm(G, w['semantics'], w['x'], w['t'], w['t2'], n=2001)
    strong = False if sp_ is None else bool(L.certify_strong_pnm(G, w['semantics'], w['x'], w['t'], w['t2'], sp_)['certified'])
    nice = all(abs(round(float(v), 2) - float(v)) < 1e-12 for v in tau.values()) and all(abs(round(p, 2) - p) < 1e-12 for p in pts)
    nmt = {}
    for tt in (w['t'], w['t2']):
        z = L.find_nm(G, w['semantics'], w['x'], tt)
        nmt[tt] = bool(z is not None and L.certify_nm(G, w['semantics'], w['x'], tt, z)['certified'])
    gstr = ', '.join([f'{a}-{b}' for a, b in w['graph']['att']] + [f'{a}+{b}' for a, b in w['graph']['sup']])
    tstr = ', '.join(f'{k}={v}' for k, v in w['graph']['tau'].items() if k != w['x'])
    chk.append({'id': w['id'], 'sem': H.SHORT[w['semantics']], 'n': len(G.args), 'graph (- attack, + support)': gstr, 'IS (x varies)': tstr, 'points': pts,
                'margin_mp': c['margin_mp'], 'margin_qbafpy': c['margin_qbafpy'], 'certified': c['certified'],
                'mp=json': abs(c['margin_mp'] - w['margin_mp']) < 1e-12, 'topology=json': topo == w['topology'],
                'x reaches both': reach, 'incomp': incomp, 'incomp=json': incomp == w['t_t2_incomparable'],
                'also_strong': strong, 'strong=json': strong == w['also_strong'], 'nice': nice,
                'NM on a topic': any(nmt.values()), 'nm=json': nmt == w['nm_on_topic']})
dw = pd.DataFrame(chk)
print(len(dw), 'witnesses | all certified:', dw.certified.all(), '| min margin:', dw[['margin_mp','margin_qbafpy']].min().min(),
      '| all consistent with JSON:', dw[['mp=json','topology=json','incomp=json','strong=json','nm=json']].all().all(),
      '| NM on a topic anywhere:', dw['NM on a topic'].any(),
      '| x reaches both:', dw['x reaches both'].all(), '| nice:', dw.nice.all())
dw""")

md("""## 7. Per-cell result: minimal n and best witnesses

For each cell and topic variant: n_min (least n with a witness), the best nice (2-decimal) witness at n_min
("minimal"), the best nice witness found with n ≤ 6 ("best"), and the best one-decimal witnesses at n_min and
n_min + 1 ("simple", "simple+1"); entries are "id | n | margin" with margin = min(mpmath, QBAF-Py), "strong" if the
same QBAG also has a strong PNM. Last column: the best T1 witness from the brief §1 (margin, n).""")

code("""T1 = {  # brief §1 (weak PNM block): (margin, n)
 'gen': {'QE': (3.9e-2, 4), 'DFQuAD': (3.0e-1, 6), 'SD-DFQuAD': (6.5e-2, 4), 'EB': (1.6e-2, 4), 'EBT': (3.5e-2, 5)},
 'AO': {'QE': (2.1e-2, 8), 'DFQuAD': (7.9e-2, 6), 'SD-DFQuAD': (1.7e-2, 4), 'EB': (4.5e-3, 4), 'EBT': (3.4e-2, 4)},
 'SO': {'QE': (3.7e-3, 6), 'DFQuAD': (1.2e-1, 5), 'SD-DFQuAD': (7.8e-3, 5), 'EB': (1.6e-2, 4), 'EBT': (2.4e-2, 5)},
 'CP': {'QE': (3.9e-2, 4), 'DFQuAD': (1.2e-1, 5), 'SD-DFQuAD': (6.5e-2, 4), 'EB': (1.6e-2, 4), 'EBT': (3.5e-2, 5)},
 'MT': {'QE': (3.9e-2, 4), 'DFQuAD': (8.0e-2, 5), 'SD-DFQuAD': (6.5e-2, 4), 'EB': (4.5e-3, 4), 'EBT': (3.5e-2, 5)},
 'AOMT': {'QE': (1.9e-2, 5), 'SD-DFQuAD': (1.7e-2, 4), 'EB': (4.5e-3, 4), 'EBT': (3.4e-2, 4)},
 'SOMT': {'QE': (3.7e-3, 6), 'SD-DFQuAD': (7.8e-3, 5), 'EB': (1.5e-3, 4), 'EBT': (2.4e-2, 5)}}
byid = {w['id']: w for w in W}
sel = {}
for w in W:
    for s_ in w['selected_for']:
        kind, row, sem, var = s_.split('/')
        sel[(row, sem, var, kind)] = w
mg = lambda z: min(z['margin_mp'], z['margin_qbafpy'])
def fmt(z):
    if not z: return None
    tau = {k: v for k, v in z['graph']['tau'].items() if k != 'x'}
    return f"{z['id']} | n{z['n_args']} | {mg(z):.3g}" + (' | strong' if z['also_strong'] else '')
tables = {}
for var in ('any', 'incomp'):
    tbl = []
    for row in H.ROWS:
        for sem in ['QE', 'DFQuAD', 'SD-DFQuAD', 'EB', 'EBT']:
            if row in ('AOMT', 'SOMT') and sem == 'DFQuAD':
                tbl.append({'row': row, 'sem': sem, 'n_min': 'none (PROVED, T1 C1)'}); continue
            d = {'row': row, 'sem': sem}
            mn = sel.get((row, sem, var, 'minimal'))
            d['n_min'] = mn['n_args'] if mn else None
            for kind in ('minimal', 'best', 'simple', 'simple+1'):
                d[kind] = fmt(sel.get((row, sem, var, kind)))
            t1 = T1.get(row, {}).get(sem)
            d['T1 (margin, n)'] = f'{t1[0]:.2g}, n{t1[1]}' if t1 else None
            tbl.append(d)
    tables[var] = pd.DataFrame(tbl)
print('topics: any'); display(tables['any'])
print('topics: incomparable (neither topic reaches the other)'); display(tables['incomp'])
""")

code("""print(f'notebook run time: {time.time() - t_start:.0f} s')""")

nb["cells"] = C
nb.metadata["kernelspec"] = {"name": "nme", "display_name": "Python (nme)", "language": "python"}
nbf.write(nb, "T3_B2a.ipynb")
print("written T3_B2a.ipynb with", len(C), "cells")
