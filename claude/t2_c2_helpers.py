"""Helpers for task T2, agent C2 (Prop 4.1 / Lemma 4.2).  [Added by Claude]

Kept separate from nmelib.py (agent C1 edits nmelib in parallel).  Contents:

  * polarity bookkeeping:  polarity_sets (DP over a topological order),
    brute_force_parities (explicit path enumeration, for validation), is_balanced;
  * random consistent-polarity DAG generators: random_balanced_dag,
    random_greedy_consistent_dag, random_rejection_consistent_dag;
  * the contrived semantics CE1, CE2, CE3 used as counterexamples for
    "Principle 1 alone suffices", in numpy (vectorised), mpmath and QBAF-Py
    (custom aggregation / influence functions; CE2 is not modular, so no QBAF-Py);
  * sweep_any: one entry point for the 5 standard semantics (via nmelib) and CE1-3;
  * principle1_check: numerical check of Principle 1 under four readings.
"""
from __future__ import annotations

import itertools
import random
from fractions import Fraction

import mpmath as mp
import numpy as np

import nmelib as nl
from nmelib import QBAG, SEMANTICS

EVEN, ODD = 0, 1


# ----------------------------------------------------------------------------- polarity
def polarity_sets(G: QBAG, x):
    """P[v] = set of polarities (0 even, 1 odd) of directed paths x -> v.
    The trivial path counts, so P[x] = {0}.  Computed by the recursion
    P(x) = {0};  P(v) = U_{(u,v) in E} (P(u) xor [(u,v) in Att])  for v != x,
    evaluated along G.order (every parent precedes its child)."""
    att = set(G.att)
    P = {v: set() for v in G.args}
    P[x] = {EVEN}
    for v in G.order:
        if v == x:
            continue
        for u in G.parA[v] + G.parS[v]:
            flip = 1 if (u, v) in att else 0
            P[v] |= {p ^ flip for p in P[u]}
    return {v: frozenset(s) for v, s in P.items()}


def all_paths(G: QBAG, x, t):
    """All directed paths x -> t as edge lists (trivial path [] if x == t)."""
    succ = {n: [] for n in G.args}
    for s, d in G.att + G.sup:
        succ[s].append(d)
    out = []

    def rec(n, acc):
        if n == t:
            out.append(list(acc))
            return
        for m in succ[n]:
            acc.append((n, m))
            rec(m, acc)
            acc.pop()

    rec(x, [])
    return out


def brute_force_parities(G: QBAG, x, t):
    att = set(G.att)
    return frozenset(sum(1 for e in p if e in att) % 2 for p in all_paths(G, x, t))


def is_balanced(G: QBAG):
    """True iff there is a potential p: Args -> {0,1} with (u,v) in Att <=> p(u) != p(v)
    (structural balance of the underlying signed graph; implies consistent polarity)."""
    adj = {n: [] for n in G.args}
    for s, d in G.att:
        adj[s].append((d, 1)); adj[d].append((s, 1))
    for s, d in G.sup:
        adj[s].append((d, 0)); adj[d].append((s, 0))
    pot = {}
    for r in G.args:
        if r in pot:
            continue
        pot[r] = 0
        stack = [r]
        while stack:
            n = stack.pop()
            for m, f in adj[n]:
                if m not in pot:
                    pot[m] = pot[n] ^ f
                    stack.append(m)
                elif pot[m] != pot[n] ^ f:
                    return False
    return True


def n_multi_path_pairs(G: QBAG):
    return sum(1 for e, o in G.path_parities().values() if e + o >= 2)


# ----------------------------------------------------------------------------- generators
def _tau(names, rng, p_extreme=0.25):
    """Random initial strengths; with prob p_extreme a value from {0, 0.5, 1} (kinks/ties)."""
    return {a: (rng.choice([0.0, 0.5, 1.0]) if rng.random() < p_extreme else rng.random()) for a in names}


def random_balanced_dag(n, p_edge, rng):
    """Edges i<j with prob p_edge; potentials p_i in {0,1}; attack iff p_i != p_j.
    Every path u->v then has parity p_u xor p_v: consistent polarity by construction."""
    names = [f"a{i}" for i in range(n)]
    pot = [rng.randint(0, 1) for _ in range(n)]
    att, sup = [], []
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p_edge:
                (att if pot[i] != pot[j] else sup).append((names[i], names[j]))
    return QBAG(_tau(names, rng), att, sup)


def random_greedy_consistent_dag(n, p_edge, rng):
    """Edges i<j in random order; random label; keep an edge (trying both labels) only if
    the graph stays of consistent polarity.  Produces non-balanced graphs too."""
    names = [f"a{i}" for i in range(n)]
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    rng.shuffle(pairs)
    att, sup = [], []
    tau = {a: 0.5 for a in names}
    for i, j in pairs:
        if rng.random() > p_edge:
            continue
        e = (names[i], names[j])
        first = rng.randint(0, 1)
        for lab in (first, 1 - first):
            A, S = (att + [e], sup) if lab else (att, sup + [e])
            if QBAG(tau, A, S).is_consistent_polarity():
                att, sup = A, S
                break
    return QBAG(_tau(names, rng), att, sup)


def random_rejection_consistent_dag(n, p_edge, rng, max_tries=10000):
    """nmelib.random_dag (bipolar) conditioned on consistent polarity, by rejection."""
    for _ in range(max_tries):
        G = nl.random_dag(n, p_edge=p_edge, rng=rng)
        if G.is_consistent_polarity():
            return QBAG(_tau(G.args, rng), G.att, G.sup)
    return None


# ----------------------------------------------------------------------------- contrived semantics
# CE1  (modular; satisfies Principle 1 in the in-degree-1 reading only):
#      aggregation  alpha_sat = N - 2*max(0, N-1)^2,  N = sum(sup) - sum(att);  Euler influence.
# CE2  (not modular; satisfies Principle 1 in every reading):
#      sigma(v) = iota_e(tau(v), A_v),  A_v = sum_{sup} e(u) - sum_{att} e(u),
#      e(v) = tau(v) * (1 - 2 g_v (1 - g_v)),  g_v = clip(A_v, 0, 1)   ("emitted strength").
# CE3  (modular; satisfies Principle 1 in every reading; NM only with x = t):
#      aggregation  alpha = 1 if v has a supporter else 0;  influence  iota(w, a) = w + a*4w(1-w)^2.
# CE4  (modular; sign-consistent Sum aggregation, influence non-decreasing in the aggregate but
#      NOT in the initial strength; violates Principle 1 in the out-degree reading):
#      iota(w, a) = w + c(a)^+ * 4w(1-w)^2 + c(a)^- * w,  c(a) = clip(a, -1, 1),
#      c^+ = max(0, c), c^- = min(0, c).

def _euler_np(w, a):
    return 1.0 - (1.0 - w * w) / (1.0 + w * np.exp(a))


def _euler_mp(w, a):
    return 1 - (1 - w * w) / (1 + w * mp.e ** a)


def _f3(w):  # CE3 influence with a = 1
    return w + 4.0 * w * (1.0 - w) ** 2


CUSTOM = ["CE1", "CE2", "CE3", "CE4"]


def sweep_any(G: QBAG, sem, x, grid, tau=None):
    """Vectorised FS of every argument with tau(x) = grid (shape (G,)), other strengths from
    tau (scalars or arrays (B,1)).  sem in nmelib.SEMANTICS or CUSTOM."""
    if sem in SEMANTICS:
        return G.sweep(sem, x, grid, tau)
    tau = {**G.tau, **(tau or {})}
    grid = np.asarray(grid, dtype=float)
    sig, emit = {}, {}
    for n in G.order:
        w = (grid if n == x else np.asarray(tau[n], dtype=float)) + 0 * grid
        if sem == "CE1":
            N = sum(sig[q] for q in G.parS[n]) - sum(sig[q] for q in G.parA[n]) + 0 * w
            agg = N - 2.0 * np.maximum(0.0, N - 1.0) ** 2
            sig[n] = _euler_np(w, agg)
        elif sem == "CE2":
            A = sum(emit[q] for q in G.parS[n]) - sum(emit[q] for q in G.parA[n]) + 0 * w
            sig[n] = _euler_np(w, A)
            g = np.clip(A, 0.0, 1.0)
            emit[n] = w * (1.0 - 2.0 * g * (1.0 - g))
        elif sem == "CE3":
            a = 1.0 if G.parS[n] else 0.0
            sig[n] = w + a * 4.0 * w * (1.0 - w) ** 2
        elif sem == "CE4":
            N = sum(sig[q] for q in G.parS[n]) - sum(sig[q] for q in G.parA[n]) + 0 * w
            c = np.clip(N, -1.0, 1.0)
            sig[n] = w + np.maximum(c, 0.0) * 4.0 * w * (1.0 - w) ** 2 + np.minimum(c, 0.0) * w
        else:
            raise ValueError(sem)
    return sig


def fs_mp_any(G: QBAG, sem, x=None, s=None, tau=None, dps=60):
    """Scalar FS at `dps` digits (strings stay exact decimals)."""
    if sem in SEMANTICS:
        return G.fs_mp(sem, x, s, tau, dps)
    tau = {**G.tau, **(tau or {})}
    with mp.workdps(dps):
        sig, emit = {}, {}
        for n in G.order:
            w = mp.mpf(str(s) if (n == x and s is not None) else str(tau[n]))
            if sem == "CE1":
                N = mp.fsum(sig[q] for q in G.parS[n]) - mp.fsum(sig[q] for q in G.parA[n])
                agg = N - 2 * max(mp.mpf(0), N - 1) ** 2
                sig[n] = _euler_mp(w, agg)
            elif sem == "CE2":
                A = mp.fsum(emit[q] for q in G.parS[n]) - mp.fsum(emit[q] for q in G.parA[n])
                sig[n] = _euler_mp(w, A)
                g = min(max(A, mp.mpf(0)), mp.mpf(1))
                emit[n] = w * (1 - 2 * g * (1 - g))
            elif sem == "CE3":
                a = 1 if G.parS[n] else 0
                sig[n] = w + a * 4 * w * (1 - w) ** 2
            elif sem == "CE4":
                N = mp.fsum(sig[q] for q in G.parS[n]) - mp.fsum(sig[q] for q in G.parA[n])
                c = min(max(N, mp.mpf(-1)), mp.mpf(1))
                sig[n] = w + max(c, mp.mpf(0)) * 4 * w * (1 - w) ** 2 + min(c, mp.mpf(0)) * w
            else:
                raise ValueError(sem)
        return sig, emit


def ce2_aggregates_exact(G: QBAG, x, s):
    """CE2 with exact rational arithmetic: returns {v: A_v} (aggregate entering iota_e).
    Since iota_e(w, .) is strictly increasing for 0 < w < 1, the order of sigma(t) values
    equals the order of A_t values for fixed tau(t) in (0,1)."""
    tau = {k: Fraction(str(v)) for k, v in G.tau.items()}
    tau[x] = Fraction(str(s))
    emit, Aagg = {}, {}
    for n in G.order:
        A = sum((emit[q] for q in G.parS[n]), Fraction(0)) - sum((emit[q] for q in G.parA[n]), Fraction(0))
        Aagg[n] = A
        g = min(max(A, Fraction(0)), Fraction(1))
        emit[n] = tau[n] * (1 - 2 * g * (1 - g))
    return Aagg


def qbafpy_fs_custom(G: QBAG, sem, x=None, s=None):
    """CE1 / CE3 / CE4 evaluated by QBAF-Py with custom aggregation and influence functions."""
    import math
    from qbaf import QBAFramework
    t = dict(G.tau)
    if x is not None and s is not None:
        t[x] = s
    if sem == "CE1":
        def agg(A, S):
            N = sum(S) - sum(A)
            return N - 2.0 * max(0.0, N - 1.0) ** 2

        def inf(w, a):
            return 1.0 - (1.0 - w * w) / (1.0 + w * math.exp(a))
    elif sem == "CE3":
        def agg(A, S):
            return 1.0 if len(S) > 0 else 0.0

        def inf(w, a):
            return w + a * 4.0 * w * (1.0 - w) ** 2
    elif sem == "CE4":
        def agg(A, S):
            return sum(S) - sum(A)

        def inf(w, a):
            c = min(max(a, -1.0), 1.0)
            return w + max(c, 0.0) * 4.0 * w * (1.0 - w) ** 2 + min(c, 0.0) * w
    else:
        raise ValueError("QBAF-Py supports only modular semantics: CE1, CE3, CE4")
    f = QBAFramework(G.args, [float(t[n]) for n in G.args], list(G.att), list(G.sup),
                     aggregation_function=agg, influence_function=inf,
                     min_strength=0.0, max_strength=1.0)
    return {n: f.final_strengths[n] for n in G.args}


def certify_nm_any(G, sem, x, t, pts, dps=60):
    """NM certificate for any semantics: mpmath (dps digits) + QBAF-Py (if modular)."""
    vals = [fs_mp_any(G, sem, x, s, dps=dps) for s in pts]
    v = [(val[0] if isinstance(val, tuple) else val)[t] for val in vals]
    a, b, c = v
    m = min(b - a, b - c) if b > a else min(a - b, c - b)
    out = {"points": list(pts), "fs_mp": [mp.nstr(z, 15) for z in v], "margin_mp": float(m)}
    if sem in SEMANTICS:
        lib = [nl.qbafpy_fs(G, sem, x, s)[t] for s in pts]
    elif sem in ("CE1", "CE3", "CE4"):
        lib = [qbafpy_fs_custom(G, sem, x, s)[t] for s in pts]
    else:
        lib = None
    if lib is not None:
        ml = min(lib[1] - lib[0], lib[1] - lib[2]) if lib[1] > lib[0] else min(lib[0] - lib[1], lib[2] - lib[1])
        out.update(fs_qbafpy=lib, margin_qbafpy=ml)
    else:
        out.update(fs_qbafpy=None, margin_qbafpy=None)
    out["certified"] = m > 0 and (lib is None or out["margin_qbafpy"] > 0)
    return out


# ----------------------------------------------------------------------------- Principle 1
READINGS = ["literal", "in1", "out1", "path1"]


def applicable_edges(G: QBAG, reading):
    """Edges (y, x) to which Principle 1 applies under a reading.
    literal: R(y) = {(y,x)} with R(.) = INCOMING edges (journal draft's definition) -> never;
    in1:     R(x) = {(y,x)}  (y is the only attacker/supporter of x);
    out1:    y's only OUTGOING edge is (y,x)   (Yin, Potyka, Toni IJCAI-24, Def. 4);
    path1:   (y,x) is an edge and the only path y -> x  (Yin et al. arXiv:2507.11323v1, Def. 8)."""
    edges = [(e, "att") for e in G.att] + [(e, "sup") for e in G.sup]
    out = []
    pp = G.path_parities()
    for (y, x), lab in edges:
        inc_y = [(s, d) for s, d in G.att + G.sup if d == y]
        if reading == "literal":
            ok = inc_y == [(y, x)]
        elif reading == "in1":
            ok = [(s, d) for s, d in G.att + G.sup if d == x] == [(y, x)]
        elif reading == "out1":
            ok = [(s, d) for s, d in G.att + G.sup if s == y] == [(y, x)]
        elif reading == "path1":
            ok = sum(pp[(y, x)]) == 1
        else:
            raise ValueError(reading)
        if ok:
            out.append(((y, x), lab))
    return out


def principle1_check(G: QBAG, sem, reading, grid=np.linspace(0, 1, 41), tol=1e-12):
    """Numerical check of Principle 1 on one QBAG, all applicable edges.
    (i)/(ii): sigma(x) with vs without the edge (y,x), at G.tau.
    (iii)/(iv): sigma(x) must be non-increasing (attack) / non-decreasing (support) in tau(y),
    checked on consecutive grid points of tau(y) (all pairs tau(y) <= tau'(y) on the grid).
    Returns (n_instances, n_violations, worst_violation, example)."""
    n_inst = n_viol = 0
    worst, example = 0.0, None
    for (y, x), lab in applicable_edges(G, reading):
        sgn = -1.0 if lab == "att" else 1.0
        # removal
        A = [e for e in G.att if e != (y, x)]
        S = [e for e in G.sup if e != (y, x)]
        G2 = QBAG(G.tau, A, S)
        with_e = sweep_any(G, sem, y, np.array([G.tau[y]]))[x][0]
        without = sweep_any(G2, sem, y, np.array([G.tau[y]]))[x][0]
        v = -sgn * (with_e - without)     # >0 means violation
        n_inst += 1
        if v > tol:
            n_viol += 1
            if v > worst:
                worst, example = v, ("removal", (y, x), lab)
        # IS monotonicity
        curve = sweep_any(G, sem, y, grid)[x]
        d = -sgn * np.diff(curve)          # >0 means violation
        n_inst += 1
        if d.max() > tol:
            n_viol += 1
            if d.max() > worst:
                k = int(np.argmax(d))
                worst, example = float(d.max()), ("IS", (y, x), lab, float(grid[k]), float(grid[k + 1]))
    return n_inst, n_viol, worst, example


def ctrb_mp_any(G: QBAG, sem, x, t, s, h="1e-20", dps=60):
    """Ctrb = d sigma(t) / d tau(x) at tau(x) = s, by a central difference with step h evaluated at
    `dps` digits (truncation error O(h^2) for C^3 curves; s +- h must stay in [0,1])."""
    with mp.workdps(dps):
        hh = mp.mpf(h)
        s0 = mp.mpf(str(s))

        def f(z):
            r = fs_mp_any(G, sem, x, z, dps=dps)
            return (r[0] if isinstance(r, tuple) else r)[t]

        return (f(s0 + hh) - f(s0 - hh)) / (2 * hh)
