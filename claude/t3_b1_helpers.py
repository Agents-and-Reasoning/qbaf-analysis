"""Helpers for T3 / agent B1.  [Written by Claude, task T3, agent B1]

Contents
  * Part 1: support-only DFQuAD path-count formula (sympy + numpy checks).
  * Part 2: weak-PNM criterion for support-only DFQuAD.
  * Part 3: two-chain model of one-polarity multitrees (Brief Sec. 2), margins on
    grids, realisation of a chain model as a QBAG, and certification wrappers.

nmelib.py is imported, never edited.
"""
from __future__ import annotations

import itertools
import math
import random

import mpmath as mp
import numpy as np

import nmelib as L

SEM_SHORT = {"QuadraticEnergy": "QE", "DFQuAD": "DFQuAD", "SquaredDFQuAD": "SD",
             "EulerBased": "EB", "EulerBasedTop": "EBT"}


# =============================================================================
# Part 1: path counts
# =============================================================================
def path_count_matrix(G):
    """N[(m, n)] = number of directed paths from m to n (trivial path counts: N[(n,n)] = 1)."""
    succ = {n: [] for n in G.args}
    for s, t in G.att + G.sup:
        succ[s].append(t)
    N = {}
    for m in G.args:
        c = {n: 0 for n in G.args}
        c[m] = 1
        for n in G.order[G.order.index(m):]:
            for v in succ[n]:
                c[v] += c[n]
        for n in G.args:
            N[(m, n)] = c[n]
    return N


def all_dags(n):
    """All DAGs on nodes 0..n-1 whose edges go from lower to higher index
    (every DAG on n nodes is isomorphic to one of them). Yields edge lists."""
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for mask in range(1 << len(pairs)):
        yield [pairs[k] for k in range(len(pairs)) if mask >> k & 1]


def canonical_dag(n, edges):
    """Canonical form under node relabelling (brute force over permutations; n <= 6)."""
    best = None
    for perm in itertools.permutations(range(n)):
        e = tuple(sorted((perm[a], perm[b]) for a, b in edges))
        if best is None or e < best:
            best = e
    return best


# =============================================================================
# Part 3: one-polarity chains
# =============================================================================
def node_map(sem, pol, w, c, u):
    """FS of a node with IS w whose single x-dependent parent has FS u (array), polarity pol
    ('att' or 'sup'), and whose constant co-parents (same polarity as pol) are summarised by c:
      sum aggregation (QE, EB):   c = sum of co-parents' FS  (>= 0)
      product (DFQuAD, SD):       c = prod of (1 - FS) over co-parents  (in [0,1])
      top (EBT):                  c = max of co-parents' FS  (in [0,1])"""
    agg = L.AGG[sem]
    kind, p = L.INF[sem]
    u = np.asarray(u, dtype=float)
    sg = -1.0 if pol == "att" else 1.0
    if agg == "sum":
        a = sg * (u + c)
    elif agg == "product":
        a = sg * (1.0 - c * (1.0 - u))
    else:
        a = sg * np.maximum(u, c)
    return L._inf_np(kind, p, w + 0 * u, a)


def chain_eval(sem, pol, params, u):
    """Compose node maps along a chain; params = [(w, c), ...] (empty = identity)."""
    v = np.asarray(u, dtype=float)
    for w, c in params:
        v = node_map(sem, pol, w, c, v)
    return v


def strong_margin(D):
    """max over i<j<k of min(D_i, -D_j, D_k), and the same for -D; returns (margin, (i,j,k), sign)."""
    D = np.asarray(D)
    best = (-np.inf, None, 0)
    for sg in (1, -1):
        d = sg * D
        n = len(d)
        pm = np.maximum.accumulate(d)          # pm[j] = max d[:j+1]
        sm = np.maximum.accumulate(d[::-1])[::-1]
        val = np.minimum(np.minimum(pm[:-2], -d[1:-1]), sm[2:])
        j = int(np.argmax(val)) + 1
        if val[j - 1] > best[0]:
            i = int(np.argmax(d[:j]))
            k = j + 1 + int(np.argmax(d[j + 1:]))
            best = (float(val[j - 1]), (i, j, k), sg)
    return best


def weak_margin(D):
    """Largest turn depth: max over j of min(D_j - min D[:j], D_j - min D[j+1:]) or reversed."""
    D = np.asarray(D)
    best = (-np.inf, None)
    for sg in (1, -1):
        d = sg * D
        pm = np.minimum.accumulate(d)
        sm = np.minimum.accumulate(d[::-1])[::-1]
        val = np.minimum(d[1:-1] - pm[:-2], d[1:-1] - sm[2:])
        j = int(np.argmax(val)) + 1
        if val[j - 1] > best[0]:
            i = int(np.argmin(d[:j]))
            k = j + 1 + int(np.argmin(d[j + 1:]))
            best = (float(val[j - 1]), (i, j, k))
    return best


def chains_to_qbag(sem, pol, p1, p2, prefix=(), tau_x=0.5, split_sum=1.0, names=None):
    """Realise the two-chain model as a QBAG.
    x is a source; optional prefix chain x -> b1 -> ... -> b (params like p1); then branch 1
    b -> n1_1 -> ... -> t and branch 2 b -> n2_1 -> ... -> t'.  An empty branch means t = b
    (resp. t' = b).  Each node with c != neutral gets fresh source co-parents of polarity pol:
      sum:     ceil(c / split_sum) sources of IS c/m each (m = number of sources)
      product: one source of IS 1 - c
      top:     one source of IS c
    Returns (G, x, t, t2)."""
    agg = L.AGG[sem]
    tau, att, sup = {"x": tau_x}, [], []
    E = att if pol == "att" else sup
    cnt = [0]

    def add_node(name, w, c, parent):
        tau[name] = w
        E.append((parent, name))
        neutral = (agg == "sum" and c == 0) or (agg == "product" and c == 1) or (agg == "top" and c == 0)
        if neutral:
            return
        if agg == "sum":
            m = max(1, math.ceil(c / split_sum - 1e-12))
            vals = [c / m] * m
        elif agg == "product":
            vals = [1 - c]
        else:
            vals = [c]
        for v in vals:
            cnt[0] += 1
            cn = f"k{cnt[0]}"
            tau[cn] = v
            E.append((cn, name))

    last = "x"
    for i, (w, c) in enumerate(prefix):
        nm = f"b{i + 1}"
        add_node(nm, w, c, last)
        last = nm
    b = last
    ends = []
    for br, ps in ((1, p1), (2, p2)):
        prev = b
        for i, (w, c) in enumerate(ps):
            nm = ("t" if br == 1 else "t'") if i == len(ps) - 1 else f"n{br}{i + 1}"
            add_node(nm, w, c, prev)
            prev = nm
        ends.append(prev)
    G = L.QBAG(tau, att, sup)
    return G, "x", ends[0], ends[1]


def certify_strong(G, sem, x, t, t2, pts, dps=60):
    r = L.certify_strong_pnm(G, sem, x, t, t2, list(pts), dps=dps)
    r["margin"] = min(r["margin_mp"], r["margin_qbafpy"])
    return r


def certify_weak(G, sem, x, t, t2, pts, dps=60):
    r = L.certify_weak_pnm(G, sem, x, t, t2, list(pts), dps=dps)
    r["margin"] = min(r["margin_mp"], r["margin_qbafpy"])
    return r


# -----------------------------------------------------------------------------
# Robust chain search: the IS of the last node of branch 1 (the topic t) is optimised on an
# inner grid, so that the outer optimiser sees the turn depth rather than a flat negative margin.
# -----------------------------------------------------------------------------
def strong_margin_rows(D):
    """Row-wise strong margin of a (W, U) array (both sign patterns)."""
    out = np.full(D.shape[0], -np.inf)
    for sg in (1, -1):
        d = sg * D
        pm = np.maximum.accumulate(d, axis=1)
        sm = np.maximum.accumulate(d[:, ::-1], axis=1)[:, ::-1]
        val = np.minimum(np.minimum(pm[:, :-2], -d[:, 1:-1]), sm[:, 2:]).max(axis=1)
        out = np.maximum(out, val)
    return out


def weak_margin_rows(D):
    out = np.full(D.shape[0], -np.inf)
    for sg in (1, -1):
        d = sg * D
        pm = np.minimum.accumulate(d, axis=1)
        sm = np.minimum.accumulate(d[:, ::-1], axis=1)[:, ::-1]
        val = np.minimum(d[:, 1:-1] - pm[:, :-2], d[:, 1:-1] - sm[:, 2:]).max(axis=1)
        out = np.maximum(out, val)
    return out


def chain_D_wt(sem, pol, p1, p2, U, WT):
    """D(u) for every value in WT of the IS of the last node of branch 1 (p1 non-empty).
    Returns array (len(WT), len(U))."""
    v = chain_eval(sem, pol, p1[:-1], U)
    c_last = p1[-1][1]
    g = node_map(sem, pol, np.asarray(WT)[:, None], c_last, v[None, :])
    h = chain_eval(sem, pol, p2, U)
    return g - h[None, :]


class ChainObjective:
    """Picklable objective for scipy's differential_evolution (workers=2).
    z = flattened (w, c) for branch 1 minus the last w, then branch 2.  Branch 1 must be non-empty."""

    def __init__(self, sem, pol, m1, m2, nU=401, nW=201, effect="strong"):
        self.sem, self.pol, self.m1, self.m2 = sem, pol, m1, m2
        self.U = np.linspace(0, 1, nU)
        self.WT = np.linspace(0, 1, nW)
        self.effect = effect

    def decode(self, z, wt):
        z = list(z)
        p1 = []
        for i in range(self.m1):
            if i < self.m1 - 1:
                p1.append((z.pop(0), z.pop(0)))
            else:
                p1.append((wt, z.pop(0)))
        p2 = [(z.pop(0), z.pop(0)) for _ in range(self.m2)]
        return p1, p2

    def best(self, z, rounds=4, nloc=21):
        p1, p2 = self.decode(z, 0.0)
        f = strong_margin_rows if self.effect == "strong" else weak_margin_rows
        WT = self.WT
        D = chain_D_wt(self.sem, self.pol, p1, p2, self.U, WT)
        m = f(D)
        i = int(np.argmax(m))
        best_m, best_w = float(m[i]), float(WT[i])
        step = WT[1] - WT[0]
        for _ in range(rounds):          # local refinement around the incumbent
            W2 = np.clip(np.linspace(best_w - step, best_w + step, nloc), 0.0, 1.0)
            m2 = f(chain_D_wt(self.sem, self.pol, p1, p2, self.U, W2))
            j = int(np.argmax(m2))
            if m2[j] > best_m:
                best_m, best_w = float(m2[j]), float(W2[j])
            step = 2 * step / (nloc - 1)
        return best_m, best_w

    def __call__(self, z):
        return -self.best(z)[0]

    def bounds(self, cmax):
        b = []
        for i in range(self.m1):
            if i < self.m1 - 1:
                b.append((0.0, 1.0))
            b.append((0.0, cmax))
        for i in range(self.m2):
            b += [(0.0, 1.0), (0.0, cmax)]
        return b


def neutral_c(sem):
    return 1.0 if L.AGG[sem] == "product" else 0.0


def cmax_for(sem, n_co=3):
    """Range of the co-parent summary c: sum -> [0, n_co]; product/top -> [0, 1]."""
    return float(n_co) if L.AGG[sem] == "sum" else 1.0


# =============================================================================
# Part 1 (cont.): symbolic and numerical checks of the path-count formula
# =============================================================================
def nonisomorphic_dags(n):
    """One representative edge list per isomorphism class of DAGs on n nodes."""
    seen, reps = set(), []
    for e in all_dags(n):
        c = canonical_dag(n, e)
        if c not in seen:
            seen.add(c)
            reps.append(list(c))
    return reps


def paths_networkx(n, edges, m, v):
    """Number of directed paths m -> v, by explicit enumeration (independent of path_count_matrix)."""
    import networkx as nx
    if m == v:
        return 1
    D = nx.DiGraph()
    D.add_nodes_from(range(n))
    D.add_edges_from(edges)
    return sum(1 for _ in nx.all_simple_paths(D, m, v))


def sympy_check_dag(n, edges):
    """For every choice of x: compute 1 - sigma(v) symbolically for DFQuAD on the support-only
    DAG (product aggregation of supporters, Linear(1) on a non-negative aggregate:
    sigma = w + (1-w)*(1 - prod(1 - sigma_p))) with symbolic tau, and compare with
    c_v * y**k_v, c_v = prod_{m != x} (1 - tau_m)**N(m,v), k_v = N(x,v), y = 1 - tau_x.
    Returns the number of (x, v) identities checked; raises on failure."""
    import sympy as sp
    tau = sp.symbols(f"tau0:{n}")
    par = {v: [a for a, b in edges if b == v] for v in range(n)}
    order, indeg = [], {v: len(par[v]) for v in range(n)}
    q = [v for v in range(n) if indeg[v] == 0]
    while q:                                # Kahn: topological order
        a = q.pop(0)
        order.append(a)
        for u, b in edges:
            if u == a:
                indeg[b] -= 1
                if indeg[b] == 0:
                    q.append(b)
    assert len(order) == n
    sig = {}
    for v in order:
        alpha = 1 - sp.Mul(*[(1 - sig[p]) for p in par[v]])
        sig[v] = tau[v] + (1 - tau[v]) * alpha
    N = {(m, v): paths_networkx(n, edges, m, v) for m in range(n) for v in range(n)}
    cnt = 0
    for x in range(n):
        y = 1 - tau[x]
        for v in range(n):
            c = sp.Mul(*[(1 - tau[m]) ** N[(m, v)] for m in range(n) if m != x])
            rhs = c * y ** N[(x, v)]
            if sp.expand(1 - sig[v] - rhs) != 0:
                raise AssertionError((n, edges, x, v))
            cnt += 1
    return cnt


def dfquad_generic_check(n, edges, rng, n_tau=20):
    """Generic DFQuAD (nmelib max-based formulas, any aggregate sign) vs the path-count formula,
    at random tau including values 0 and 1. Returns max abs error."""
    names = [f"a{i}" for i in range(n)]
    sup = [(names[a], names[b]) for a, b in edges]
    N = path_count_matrix(L.QBAG({v: 0.5 for v in names}, [], sup))
    err = 0.0
    for _ in range(n_tau):
        tau = {v: float(rng.choice([0.0, 1.0, rng.random(), rng.random(), rng.random()])) for v in names}
        G = L.QBAG(tau, [], sup)
        sig = G.sweep("DFQuAD", None, np.array([0.0]))
        for v in names:
            pred = 1 - np.prod([(1 - tau[m]) ** N[(m, v)] for m in names])
            err = max(err, abs(float(sig[v][0]) - pred))
    return err


def support_delta_coeffs(G, x, t, t2):
    """(c, k, c', k') with sigma(t) - sigma(t') = c' y^k' - c y^k, y = 1 - tau(x), for a
    support-only G under DFQuAD (path-count formula)."""
    N = path_count_matrix(G)
    def ck(v):
        c = 1.0
        for m in G.args:
            if m != x:
                c *= (1 - float(G.tau[m])) ** N[(m, v)]
        return c, N[(x, v)]
    c, k = ck(t)
    c2, k2 = ck(t2)
    return c, k, c2, k2


def weak_pnm_criterion(c, k, c2, k2):
    """Theorem B (support-only DFQuAD): weak PNM for (x,t,t') iff k != k', min(k,k') >= 1, and
    with (k_<, c_<) the pair with the smaller k: c_< > 0 and k_< c_< < k_> c_>.
    Returns (bool, s_star) where s_star = 1 - (k_< c_< / (k_> c_>))**(1/(k_> - k_<))."""
    if k == k2 or min(k, k2) < 1:
        return False, None
    (ks, cs), (kb, cb) = sorted([(k, c), (k2, c2)])
    if not (cs > 0 and ks * cs < kb * cb):
        return False, None
    return True, 1 - (ks * cs / (kb * cb)) ** (1.0 / (kb - ks))


def sign_changes(d, tol=1e-12):
    """Number of sign changes in the sequence d, ignoring entries with |d| <= tol."""
    s = np.sign(d[np.abs(d) > tol])
    return int(np.sum(s[1:] != s[:-1]))


def random_support_check(n_graphs=300, n_range=(6, 15), seed=0, grid=401):
    """Random support-only DAGs: (i) path-count formula vs nmelib (generic max-based DFQuAD) and
    vs QBAF-Py; (ii) sign changes of Delta for all triples; (iii) Theorem B criterion vs a grid
    turn detector.  Returns a dict of counts and maxima."""
    rng = random.Random(seed)
    xs = np.linspace(0, 1, grid)
    out = dict(graphs=0, nodes=0, max_err_np=0.0, max_err_qbafpy=0.0, triples=0, max_sign_changes=0,
               crit_true=0, crit_false=0, crit_true_turn_found=0, crit_false_turn_found=0,
               min_crit_margin=np.inf, tau_one_graphs=0)
    for gi in range(n_graphs):
        n = rng.randint(*n_range)
        G0 = L.random_dag(n, p_edge=rng.choice([0.2, 0.3, 0.45]), rng=rng, kind="support")
        tau = {v: rng.random() for v in G0.args}
        if gi % 5 == 0:                       # some IS equal to 1 or 0
            for v in rng.sample(G0.args, 2):
                tau[v] = rng.choice([0.0, 1.0])
            out["tau_one_graphs"] += 1
        G = L.QBAG(tau, [], G0.sup)
        N = path_count_matrix(G)
        out["graphs"] += 1
        out["nodes"] += n
        for x in G.args:
            sig = G.sweep("DFQuAD", x, xs)
            y = 1 - xs
            pred = {}
            for v in G.args:
                c = np.prod([(1 - tau[m]) ** N[(m, v)] for m in G.args if m != x])
                pred[v] = 1 - c * y ** N[(x, v)]
                out["max_err_np"] = max(out["max_err_np"], float(np.max(np.abs(sig[v] - pred[v]))))
            if gi % 10 == 0:                  # QBAF-Py at three points
                for s in (0.0, 0.37, 1.0):
                    lib = L.qbafpy_fs(G, "DFQuAD", x, s)
                    for v in G.args:
                        c = np.prod([(1 - tau[m]) ** N[(m, v)] for m in G.args if m != x])
                        out["max_err_qbafpy"] = max(out["max_err_qbafpy"],
                                                    abs(lib[v] - (1 - c * (1 - s) ** N[(x, v)])))
            reach = [v for v in G.args if N[(x, v)] > 0]
            for t in reach:
                for t2 in reach:
                    if t2 <= t:
                        continue
                    out["triples"] += 1
                    D = sig[t] - sig[t2]
                    out["max_sign_changes"] = max(out["max_sign_changes"], sign_changes(D))
                    c, k, c2, k2 = support_delta_coeffs(G, x, t, t2)
                    ok, sstar = weak_pnm_criterion(c, k, c2, k2)
                    turn = weak_margin(D)[0] > 1e-12
                    if ok:
                        out.setdefault("crit_cases", []).append((G, x, t, t2, sstar))
                        out["crit_true"] += 1
                        out["crit_true_turn_found"] += int(turn)
                        # exact-turn margin at (0, s*, 1) in float
                        d = lambda s: (1 - c * (1 - s) ** k) - (1 - c2 * (1 - s) ** k2)
                        v0, v1, v2 = d(0.0), d(sstar), d(1.0)
                        mm = min(v1 - v0, v1 - v2) if v1 > v0 else min(v0 - v1, v2 - v1)
                        out["min_crit_margin"] = min(out["min_crit_margin"], mm)
                        if mm <= 1e-12:
                            out.setdefault("tiny", []).append((c, k, c2, k2, sstar))
                    else:
                        out["crit_false"] += 1
                        out["crit_false_turn_found"] += int(turn)
    return out


def local_support_check(n_graphs=400, n_range=(5, 10), seed=1, grid=401):
    """Bipolar random DAGs; triples (x,t,t') such that no argument on an x->t or x->t' path is
    attacked (Corollary B').  Checks (i) 1-sigma(v) = c_v y^{k_v} for t, t' (ratio constant in s),
    (ii) at most one sign change of Delta."""
    rng = random.Random(seed)
    xs = np.linspace(0, 1, grid)
    y = 1 - xs
    out = dict(graphs=0, triples=0, max_abs_err=0.0, max_sign_changes=0, attacked_args_total=0)
    for _ in range(n_graphs):
        n = rng.randint(*n_range)
        G = L.random_dag(n, p_edge=0.4, p_att=0.35, rng=rng, kind="bipolar")
        out["graphs"] += 1
        N = path_count_matrix(G)
        attacked = {v for _, v in G.att}
        out["attacked_args_total"] += len(attacked)
        for x in G.args:
            sig = None
            reach = [v for v in G.args if N[(x, v)] > 0]
            def on_paths(t):
                return {v for v in G.args if N[(x, v)] > 0 and N[(v, t)] > 0}
            good = [t for t in reach if not (on_paths(t) & attacked)]
            for i, t in enumerate(good):
                for t2 in good[i + 1:]:
                    if sig is None:
                        sig = G.sweep("DFQuAD", x, xs)
                    out["triples"] += 1
                    for v in (t, t2):
                        k = N[(x, v)]
                        c_hat = 1 - sig[v][0]            # value at s = 0, i.e. y = 1
                        err = np.max(np.abs(sig[v] - (1 - c_hat * y ** k)))
                        out["max_abs_err"] = max(out["max_abs_err"], float(err))
                    out["max_sign_changes"] = max(out["max_sign_changes"], sign_changes(sig[t] - sig[t2]))
    return out


# =============================================================================
# Part 3 (cont.): chain reduction on an actual multitree (validation of Lemma C)
# =============================================================================
def unique_path(G, x, t):
    """The unique path x -> t in a multitree (list of nodes), or None."""
    succ = {n: [] for n in G.args}
    for s, v in G.att + G.sup:
        succ[s].append(v)
    paths = []
    def dfs(n, acc):
        if n == t:
            paths.append(acc)
            return
        for v in succ[n]:
            dfs(v, acc + [v])
    dfs(x, [x])
    assert len(paths) <= 1, "not a multitree for this pair"
    return paths[0] if paths else None


def split_paths(G, x, t, t2):
    """(prefix, branch1, branch2): prefix = [x, ..., b], branch_i = nodes after b on the path to t / t'."""
    P1, P2 = unique_path(G, x, t), unique_path(G, x, t2)
    j = 0
    while j + 1 < min(len(P1), len(P2)) and P1[j + 1] == P2[j + 1]:
        j += 1
    assert not set(P1[j + 1:]) & set(P2[j + 1:]), "paths re-merge"
    return P1[:j + 1], P1[j + 1:], P2[j + 1:]


def local_map_factory(G, sem, x, node, pred, s_ref=0.5):
    """phi_node(u): FS of `node` when its x-dependent parent `pred` has FS u (array) and all other
    parents keep their (s-independent) FS, computed generically with nmelib's aggregation/influence."""
    sig = G.sweep(sem, x, np.array([s_ref]))
    kind_a = L.AGG[sem]
    kind_i, p = L.INF[sem]
    w = float(G.tau[node])
    def phi(u):
        u = np.asarray(u, dtype=float)
        A = [u if q == pred else sig[q][0] + 0 * u for q in G.parA[node]]
        S = [u if q == pred else sig[q][0] + 0 * u for q in G.parS[node]]
        return L._inf_np(kind_i, p, w + 0 * u, L._agg_np(kind_a, A, S, 0 * u))
    return phi


def chain_reduction_check(G, sem, x, t, t2, grid=201):
    """max |Delta(s) - (Phi1 - Phi2)(f_b(s))| on a grid, plus the same for the graph G' in which
    all edges into b are deleted and b is the contributor (u = s on [0,1]).
    Returns (err_G, err_Gprime, (len prefix-1, len br1, len br2))."""
    pre, b1, b2 = split_paths(G, x, t, t2)
    b = pre[-1]
    xs = np.linspace(0, 1, grid)
    sig = G.sweep(sem, x, xs)
    def Phi(branch, u):
        prev = b
        for n in branch:
            u = local_map_factory(G, sem, x, n, prev)(u)
            prev = n
        return u
    D_red = Phi(b1, sig[b]) - Phi(b2, sig[b])
    err = float(np.max(np.abs((sig[t] - sig[t2]) - D_red)))
    # G': delete edges into b, contributor b
    Gp = L.QBAG(dict(G.tau), [e for e in G.att if e[1] != b], [e for e in G.sup if e[1] != b])
    sigp = Gp.sweep(sem, b, xs)
    errp = float(np.max(np.abs((sigp[t] - sigp[t2]) - (Phi(b1, xs) - Phi(b2, xs)))))
    return err, errp, (len(pre) - 1, len(b1), len(b2))


# T1's extractor of plotted curves from the snapshot's matplotlib PDFs (copied from T1_audit.ipynb, cell 3)
def pdf_curves(path):
    """Curves of a matplotlib plot PDF in data coordinates: {'solid': (N,2), 'dashed': (M,2)}."""
    import re, zlib
    data = open(path, "rb").read()
    txt = zlib.decompress(re.search(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S).group(1)).decode("latin1")
    xt, yt = [], []
    for m in re.finditer(r"([\d.]+) ([\d.]+) m\n([\d.]+) ([\d.]+) l\n\nB\n.*?\[ \((.*?)\) \] TJ", txt, re.S):
        x0, y0, x1, y1, lab = float(m[1]), float(m[2]), float(m[3]), float(m[4]), m[5]
        try:
            v = float(lab.replace("\u2212", "-"))
        except ValueError:
            continue
        (xt if abs(x0 - x1) < 1e-9 else yt).append((x0 if abs(x0 - x1) < 1e-9 else y0, v))
    fx = np.polyfit(*zip(*xt), 1)
    fy = np.polyfit(*zip(*yt), 1)
    curves = {}
    for m in re.finditer(r"re W n(.*?)\nS\n", txt, re.S):
        pts = [(float(a), float(b)) for a, b in re.findall(r"^([\d.\-]+) ([\d.\-]+) [ml]$", m[1], re.M)]
        if len(pts) < 2:
            continue
        key = "dashed" if re.search(r"\[ [\d.]+ [\d.]+ \] 0 d", m[1]) else "solid"
        P = np.array(pts)
        curves[key] = np.c_[np.polyval(fx, P[:, 0]), np.polyval(fy, P[:, 1])]
    return curves


# =============================================================================
# Part 3 (cont.): Lipschitz constants, empty branches, parity
# =============================================================================
def lipschitz_check(n_samples=3000, seed=2, grid=4001):
    """Local map u -> iota(w, alpha(u, co-parents)) for random w, random polarity of the
    x-dependent edge and random bipolar co-parents (0-3 attackers, 0-3 supporters).
    Returns {sem: (max observed slope / bound, max observed slope)} with
    bound = max(w,1-w) for DFQuAD, SD, QE and (1-w^2)/4 for EB, EBT."""
    rng = np.random.default_rng(seed)
    u = np.linspace(0, 1, grid)
    out = {}
    for sem in L.SEMANTICS:
        kind_a = L.AGG[sem]
        kind_i, p = L.INF[sem]
        worst_ratio, worst = 0.0, 0.0
        for _ in range(n_samples):
            w = float(rng.choice([rng.random(), 0.0, 1.0, 0.5], p=[0.85, 0.05, 0.05, 0.05]))
            A = [float(v) + 0 * u for v in rng.random(rng.integers(0, 4))]
            S = [float(v) + 0 * u for v in rng.random(rng.integers(0, 4))]
            (A if rng.random() < 0.5 else S).append(u)
            phi = L._inf_np(kind_i, p, w + 0 * u, L._agg_np(kind_a, A, S, 0 * u))
            slope = float(np.max(np.abs(np.diff(phi)) / np.diff(u)))
            bound = (1 - w * w) / 4 if kind_i == "euler" else max(w, 1 - w)
            worst = max(worst, slope)
            if bound > 0:
                worst_ratio = max(worst_ratio, slope / bound)
            elif slope > 1e-12:
                worst_ratio = np.inf
        out[sem] = (worst_ratio, worst)
    return out


def path_turns_check(n_graphs=200, seed=3, grid=401):
    """Random multitrees (bipolar, attack-only, support-only).  For every x and every pair t, t' with
    t on the path x -> t' (t = x allowed): largest turn depth of Delta (Theorem D says: none).
    For attack-only multitrees and pairs whose branches after the split have opposite parity:
    largest turn depth of Delta (Lemma P says: none).  All five semantics."""
    rng = random.Random(seed)
    xs = np.linspace(0, 1, grid)
    res = {"pairs_on_path": 0, "max_turn_on_path": 0.0, "max_sc_on_path": 0,
           "pairs_opp_parity": 0, "max_turn_opp_parity": 0.0, "max_sc_opp_parity": 0}
    for gi in range(n_graphs):
        kind = ["bipolar", "attack", "support"][gi % 3]
        G = L.random_dag(rng.randint(4, 9), p_edge=0.5, rng=rng, multitree=True, kind=kind)
        N = path_count_matrix(G)
        for x in G.args:
            R = [v for v in G.args if N[(x, v)] > 0]          # includes x itself
            on_path, opp = [], []
            for t in R:
                for t2 in R:
                    if t == t2:
                        continue
                    if N[(t, t2)] > 0:                         # t on the path x -> t2
                        on_path.append((t, t2))
                    elif kind == "attack" and t < t2 and N[(t2, t)] == 0:
                        pre, b1, b2 = split_paths(G, x, t, t2)
                        if (len(b1) - len(b2)) % 2:
                            opp.append((t, t2))
            if not (on_path or opp):
                continue
            for sem in L.SEMANTICS:
                sig = G.sweep(sem, x, xs)
                for t, t2 in on_path:
                    D = sig[t] - sig[t2]
                    res["pairs_on_path"] += 1
                    res["max_turn_on_path"] = max(res["max_turn_on_path"], weak_margin(D)[0])
                    res["max_sc_on_path"] = max(res["max_sc_on_path"], sign_changes(D))
                for t, t2 in opp:
                    D = sig[t] - sig[t2]
                    res["pairs_opp_parity"] += 1
                    res["max_turn_opp_parity"] = max(res["max_turn_opp_parity"], weak_margin(D)[0])
                    res["max_sc_opp_parity"] = max(res["max_sc_opp_parity"], sign_changes(D))
    return res


def co_values(sem, c):
    """IS values of the fresh source co-parents that realise the summary c (as in chains_to_qbag)."""
    agg = L.AGG[sem]
    if (agg == "sum" and c == 0) or (agg == "product" and c == 1) or (agg == "top" and c == 0):
        return []
    if agg == "sum":
        m = max(1, math.ceil(c - 1e-12))
        return [c / m] * m
    return [1 - c] if agg == "product" else [c]


def round_c(sem, c, nd=2):
    """Round the realising co-parent IS values to nd decimals; return the new summary c."""
    agg = L.AGG[sem]
    vals = [round(v, nd) for v in co_values(sem, c)]
    if agg == "sum":
        return round(float(sum(vals)), nd)
    if agg == "product":
        return round(float(1 - vals[0]), nd) if vals else 1.0
    return float(vals[0]) if vals else 0.0


def nice_round_chain(sem, pol, p1, p2, nd=2, nU=401):
    """Round every IS and co-parent IS to nd decimals, then rescan the IS of the two branch ends
    (the topics) over the nd-decimal grid and keep the best strong margin.  Branch 2 may be empty.
    Returns (margin_grid, p1r, p2r)."""
    U = np.linspace(0, 1, nU)
    r = lambda ps: [(round(w, nd), round_c(sem, c, nd)) for w, c in ps]
    q1, q2 = r(p1), r(p2)
    W = np.round(np.arange(0, 10 ** nd + 1) / 10 ** nd, nd)
    v1 = chain_eval(sem, pol, q1[:-1], U)
    G1 = node_map(sem, pol, W[:, None], q1[-1][1], v1[None, :])          # (nW, U)
    if q2:
        v2 = chain_eval(sem, pol, q2[:-1], U)
        G2 = node_map(sem, pol, W[:, None], q2[-1][1], v2[None, :])
    else:
        G2 = U[None, :]
    best = (-np.inf, None, None)
    for i in range(len(W)):
        m = strong_margin_rows(G1[i][None, :] - G2)
        j = int(np.argmax(m))
        if m[j] > best[0]:
            best = (float(m[j]), i, j)
    _, i, j = best
    q1 = q1[:-1] + [(float(W[i]), q1[-1][1])]
    if q2:
        q2 = q2[:-1] + [(float(W[j]), q2[-1][1])]
    return best[0], q1, q2


def strong_points(G, sem, x, t, t2, n=1001, nd=None):
    """Witness points of the best strong pattern on a grid (rounded to nd decimals if given)."""
    xs = np.linspace(0, 1, n)
    if nd is not None:
        xs = np.unique(np.round(xs, nd))
    sig = G.sweep(sem, x, xs)
    m, (i, j, k), sg = strong_margin(sig[t] - sig[t2])
    return m, [float(xs[i]), float(xs[j]), float(xs[k])]


# =============================================================================
# Template search (fixed small graph, free IS values): minimum number of arguments
# =============================================================================
class TemplateObjective:
    """Strong-PNM margin of a fixed QBAG template; the IS of every argument except x is free;
    the IS of t is optimised on an inner grid with local refinement (as in ChainObjective)."""

    def __init__(self, G, sem, x, t, t2, nU=301, nW=151):
        self.G, self.sem, self.x, self.t, self.t2 = G, sem, x, t, t2
        self.free = [a for a in G.args if a not in (x, t)]
        self.U = np.linspace(0, 1, nU)
        self.WT = np.linspace(0, 1, nW)

    def _margins(self, z, WT):
        tau = {a: float(v) for a, v in zip(self.free, z)}
        tau[self.t] = np.asarray(WT)[:, None]
        sig = self.G.sweep(self.sem, self.x, self.U, tau=tau)
        return strong_margin_rows(np.broadcast_to(sig[self.t] - sig[self.t2], (len(WT), len(self.U))))

    def best(self, z, rounds=4, nloc=21):
        m = self._margins(z, self.WT)
        i = int(np.argmax(m))
        bm, bw = float(m[i]), float(self.WT[i])
        step = self.WT[1] - self.WT[0]
        for _ in range(rounds):
            W2 = np.clip(np.linspace(bw - step, bw + step, nloc), 0, 1)
            m2 = self._margins(z, W2)
            j = int(np.argmax(m2))
            if m2[j] > bm:
                bm, bw = float(m2[j]), float(W2[j])
            step = 2 * step / (nloc - 1)
        return bm, bw

    def __call__(self, z):
        return -self.best(z)[0]

    def tau_of(self, z, wt):
        tau = {a: float(v) for a, v in zip(self.free, z)}
        tau[self.t] = float(wt)
        tau[self.x] = 0.5
        return tau


def round_template(obj, tau, nd=2, nU=401):
    """Round all free IS to nd decimals and rescan tau(t) and tau(t') over the nd-decimal grid."""
    W = np.round(np.arange(0, 10 ** nd + 1) / 10 ** nd, nd)
    U = np.linspace(0, 1, nU)
    base = {a: round(float(v), nd) for a, v in tau.items()}
    best = (-np.inf, None)
    for w2 in W:
        tt = dict(base)
        tt[obj.t2] = float(w2)
        tt[obj.t] = W[:, None]
        sig = obj.G.sweep(obj.sem, obj.x, U, tau={k: v for k, v in tt.items() if k != obj.x})
        m = strong_margin_rows(np.broadcast_to(sig[obj.t] - sig[obj.t2], (len(W), len(U))))
        i = int(np.argmax(m))
        if m[i] > best[0]:
            tt[obj.t] = float(W[i])
            best = (float(m[i]), dict(tt))
    return best


def sympy_c1_check(n, edges, pol):
    """T1's C1, symbolically: on a DAG class (n <= 5) that is a multitree, with all edges attacks
    (pol='att') or all supports (pol='sup'), DF-QuAD final strengths are polynomials of degree <= 1
    in tau_x for every x.  Generic Linear(1) with Max, using the sign of the product aggregate
    (<= 0 without supporters, >= 0 without attackers; NB-1a).  Returns (#(x, v) checked, max degree)."""
    import sympy as sp
    tau = sp.symbols(f"tau0:{n}")
    par = {v: [a for a, b in edges if b == v] for v in range(n)}
    order, indeg = [], {v: len(par[v]) for v in range(n)}
    q = [v for v in range(n) if indeg[v] == 0]
    while q:
        a = q.pop(0)
        order.append(a)
        for u, b in edges:
            if u == a:
                indeg[b] -= 1
                if indeg[b] == 0:
                    q.append(b)
    sig = {}
    for v in order:
        P = sp.Mul(*[(1 - sig[p]) for p in par[v]])
        sig[v] = tau[v] * P if pol == "att" else 1 - (1 - tau[v]) * P
    cnt, mxdeg = 0, 0
    for x in range(n):
        for v in range(n):
            d = sp.Poly(sp.expand(sig[v]), tau[x]).degree()
            mxdeg = max(mxdeg, d)
            cnt += 1
    return cnt, mxdeg
