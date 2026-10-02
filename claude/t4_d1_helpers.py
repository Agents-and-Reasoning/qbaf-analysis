"""Helpers for T4, agent D1: nonmonotonic effects (NM) and sum aggregation; minimal NM witnesses.
[Written by Claude, task T4, agent D1]

Contents
  * Single-topic reduced shapes: signed DAG shapes with contributor x (node 0) and topic t (node 1),
    up to isomorphism (permutations of nodes 2..n-1). Reduced = (R1) x is a source, (R2) every other
    argument is reachable from x or is a source ("constant") whose children are all reachable from x,
    (R3) every argument is t or an ancestor of t, (R4') no argument other than x, t lies on every x->t path.
    For minimal sizes these suffice (findings T4_D1.md, Lemma R-NM).
  * Structural classes of a shape: gen, AO, SO, mixed (x->t paths of both parities), L2 (all x->t paths
    have length 2), L2P (L2 and every intermediate has x as its only parent: the class of the write-up's
    Prop 10), EQ / EQk (all x->t paths of equal length k), FANk (k-fan: internally disjoint x->t paths of
    length k whose internal nodes have exactly one parent), DIR (edge x->t).
  * Batched numpy evaluation of FS(t) over a grid of tau(x) for a batch of IS assignments, for the five
    semantics (same formulas as nmelib, which stays the reference) and for custom (aggregation, influence)
    pairs used in the theory checks ("SUM-1max", "SUM-lin", "SUM-3max", "SUM-asym", "PROD-2max").
  * mpmath + QBAF-Py evaluation of the custom semantics (QBAF-Py with custom aggregation/influence).
  * NM margin on a grid (signed: > 0 iff a witness triple exists on the grid), random + DE search,
    2-decimal "nice" witnesses, certification (nmelib.certify_nm for the five semantics), JSON records.
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402
import t3_b2a_helpers as H3  # noqa: E402  (weak_margin, search_objective, random_taus)

SEMS = L.SEMANTICS
SHORT = {"QuadraticEnergy": "QE", "DFQuAD": "DFQuAD", "SquaredDFQuAD": "SD-DFQuAD",
         "EulerBased": "EB", "EulerBasedTop": "EBT"}
DATA = os.path.join(HERE, "t4_data", "d1")

# custom semantics for the theory checks: name -> (aggregation kind, (influence kind, p))
CUSTOM = {
    "SUM-1max": ("sum", ("pmax", 1)),
    "SUM-3max": ("sum", ("pmax", 3)),
    "SUM-lin": ("sum", ("linear", 1)),
    "SUM-asym": ("sum", ("asym", None)),     # h_2 for positive aggregates, h_1 for negative ones
    "PROD-2max": ("product", ("pmax", 2)),
}


def sem_kinds(sem):
    if sem in CUSTOM:
        return CUSTOM[sem]
    return L.AGG[sem], L.INF[sem]


# ============================================================================ shapes
def _succ(n, edges):
    s = [[] for _ in range(n)]
    for u, v, *_ in edges:
        s[u].append(v)
    return s


def _reach_from(n, edges, src, banned=None):
    succ = _succ(n, edges)
    seen = {src}
    st = [src]
    while st:
        a = st.pop()
        for b in succ[a]:
            if b != banned and b not in seen:
                seen.add(b)
                st.append(b)
    return seen


def canon(n, edges, signed=True):
    """Canonical form under permutations of nodes 2..n-1 (x = 0 and t = 1 fixed)."""
    others = list(range(2, n))
    best = None
    for perm in itertools.permutations(others):
        m = {0: 0, 1: 1}
        m.update(zip(others, perm))
        if signed:
            e = tuple(sorted((m[u], m[v], p) for u, v, p in edges))
        else:
            e = tuple(sorted((m[u], m[v]) for u, v in edges))
        if best is None or e < best:
            best = e
    return best


def _dpart_ok(d, edges):
    """D = {1..d}, t = 1. All D nodes reachable from x; every D node != t reaches t; no dominator."""
    n = d + 1
    R0 = _reach_from(n, edges, 0)
    if any(v not in R0 for v in range(1, d + 1)):
        return False
    for v in range(2, d + 1):
        if 1 not in _reach_from(n, edges, v):
            return False
    for b in range(2, d + 1):
        if 1 not in _reach_from(n, edges, 0, banned=b):
            return False
    return True


def dparts(d):
    """Unsigned D-parts on {0} u D, D = {1..d}, labelled so that x, 2, ..., d, t is a topological order
    (every DAG has such a labelling), up to isomorphism."""
    order = [0] + list(range(2, d + 1)) + [1]
    cand = [(order[i], order[j]) for i in range(len(order)) for j in range(i + 1, len(order))]
    seen, out = set(), []
    for mask in range(1, 2 ** len(cand)):
        e = [cand[i] for i in range(len(cand)) if mask >> i & 1]
        if not _dpart_ok(d, e):
            continue
        c = canon(d + 1, e, signed=False)
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def unsigned_shapes(n):
    """Reduced unsigned single-topic shapes with n nodes: a D-part on {0..d} plus n-1-d constants
    (sources d+1..n-1), each with a nonempty set of children in D. Up to isomorphism."""
    out, seen = [], set()
    for d in range(1, n):
        k = n - 1 - d
        D = list(range(1, d + 1))
        targets = [tuple(D[i] for i in range(d) if m >> i & 1) for m in range(1, 2 ** d)]
        for dp in dparts(d):
            for combo in itertools.combinations_with_replacement(range(len(targets)), k):
                e = list(dp)
                for j, ti in enumerate(combo):
                    e += [(d + 1 + j, v) for v in targets[ti]]
                cf = canon(n, e, signed=False)
                if cf not in seen:
                    seen.add(cf)
                    out.append(cf)
    return out


def xt_paths(n, edges):
    """All x->t paths as (node tuple, parity) with parity = number of attacks mod 2."""
    succ = [[] for _ in range(n)]
    for u, v, p in edges:
        succ[u].append((v, p))
    out = []

    def rec(v, path, par):
        if v == 1:
            out.append((tuple(path), par))
            return
        for w, p in succ[v]:
            rec(w, path + [w], par ^ p)
    rec(0, [0], 0)
    return out


def classes_of(n, edges):
    """Structural classes of a signed single-topic shape (see module docstring)."""
    paths = xt_paths(n, edges)
    pars = {p for _, p in paths}
    lens = {len(pt) - 1 for pt, _ in paths}
    npar = [0] * n
    for _, v, _p in edges:
        npar[v] += 1
    cl = {"gen"}
    if all(p == 1 for *_, p in edges):
        cl.add("AO")
    if all(p == 0 for *_, p in edges):
        cl.add("SO")
    if pars == {0, 1}:
        cl.add("mixed")
    inter = set()
    for pt, _ in paths:
        inter |= set(pt[1:-1])
    if len(lens) == 1:
        k = next(iter(lens))
        cl.add("EQ")
        cl.add(f"EQ{k}")
        if k == 2:
            cl.add("L2")
            if all(npar[m] == 1 for m in inter):
                cl.add("L2P")
        internals = [set(pt[1:-1]) for pt, _ in paths]
        disjoint = all(not (a & b) for a, b in itertools.combinations(internals, 2))
        if disjoint and all(npar[m] == 1 for m in inter):
            cl.add(f"FAN{k}")
            cl.add("FAN")
    if any(u == 0 and v == 1 for u, v, _ in edges):
        cl.add("DIR")
    return cl


def shape_info(n, edges):
    paths = xt_paths(n, edges)
    R0 = _reach_from(n, edges, 0)
    return {"n_paths": len(paths), "lengths": sorted(len(pt) - 1 for pt, _ in paths),
            "n_const": sum(1 for v in range(1, n) if v not in R0)}


def signed_shapes(n, kinds=("bipolar",), need_mixed=True, cache=True):
    """Signed reduced single-topic shapes with n nodes, as list of (edges, classes).
    kinds: ('bipolar',) all signings; ('attack',) attack-only. need_mixed: keep only shapes with x->t paths
    of both parities (others have no NM: T2_C2, consistent polarity)."""
    tag = "-".join(kinds)
    path = os.path.join(DATA, f"_nmshapes_n{n}_{tag}_{int(need_mixed)}.json")
    if cache and os.path.exists(path):
        return [(tuple(tuple(e) for e in E), set(cl)) for E, cl in json.load(open(path))]
    out, seen = [], set()
    for ue in unsigned_shapes(n):
        E = len(ue)
        if "bipolar" in kinds:
            sigs = itertools.product((0, 1), repeat=E)
        else:
            sigs = ([(1,) * E] if "attack" in kinds else []) + ([(0,) * E] if "support" in kinds else [])
        for sg in sigs:
            e = [(u, v, p) for (u, v), p in zip(ue, sg)]
            cl = classes_of(n, e)
            if need_mixed and "mixed" not in cl:
                continue
            cf = canon(n, e, signed=True)
            if cf in seen:
                continue
            seen.add(cf)
            out.append((cf, classes_of(n, cf)))
    if cache:
        os.makedirs(DATA, exist_ok=True)
        json.dump([[list(map(list, e)), sorted(cl)] for e, cl in out], open(path, "w"))
    return out


def names_of(n):
    nm = {0: "x", 1: "t"}
    for i, v in enumerate(range(2, n)):
        nm[v] = "abcdefghijklmnopqrs"[i]
    return nm


def shape_str(n, edges):
    nm = names_of(n)
    return ", ".join(f"{nm[u]}{'-' if p else '+'}{nm[v]}" for u, v, p in edges)


# ============================================================================ numpy evaluation
def _agg(kind, A, S):
    if kind == "sum":
        return (sum(S) if S else 0.0) - (sum(A) if A else 0.0)
    if kind == "product":
        pa = 1.0
        for q in A:
            pa = pa * (1.0 - q)
        ps = 1.0
        for q in S:
            ps = ps * (1.0 - q)
        return pa - ps
    if kind == "top":
        ma = np.maximum.reduce(A) if len(A) > 1 else (A[0] if A else 0.0)
        ms = np.maximum.reduce(S) if len(S) > 1 else (S[0] if S else 0.0)
        return ms - ma
    raise ValueError(kind)


def _inf(kind, p, w, a):
    if kind == "linear":
        return w - w * np.maximum(0.0, -a) + (1.0 - w) * np.maximum(0.0, a)
    if kind == "pmax":
        m1 = np.maximum(0.0, -a) ** p
        m2 = np.maximum(0.0, a) ** p
        return w - w * m1 / (1.0 + m1) + (1.0 - w) * m2 / (1.0 + m2)
    if kind == "euler":
        return 1.0 - (1.0 - w * w) / (1.0 + w * np.exp(a))
    if kind == "asym":
        m1 = np.maximum(0.0, -a)
        m2 = np.maximum(0.0, a) ** 2
        return w - w * m1 / (1.0 + m1) + (1.0 - w) * m2 / (1.0 + m2)
    raise ValueError(kind)


class NMShape:
    """Compiled signed single-topic shape; tau vector = IS of nodes 1..n-1 (x's IS is the sweep variable)."""

    def __init__(self, n, edges):
        self.n = n
        self.edges = tuple(tuple(e) for e in edges)
        self.order = H3.topo_order(n, self.edges)
        self.parA = {v: [u for u, w, p in self.edges if w == v and p == 1] for v in range(n)}
        self.parS = {v: [u for u, w, p in self.edges if w == v and p == 0] for v in range(n)}

    def names(self):
        return names_of(self.n)

    def fs(self, sem, T, s):
        """All FS, each broadcast to (B, G). T: (B, n-1), s: (G,)."""
        ka, (ki, p) = sem_kinds(sem)
        B, G = T.shape[0], s.shape[0]
        sig = [None] * self.n
        for v in self.order:
            if v == 0:
                if not self.parA[0] and not self.parS[0]:
                    sig[0] = np.broadcast_to(s[None, :], (B, G))
                else:   # x with parents (theory checks only): FS(x) = iota(s, alpha_x)
                    A = [sig[u] for u in self.parA[0]]
                    S = [sig[u] for u in self.parS[0]]
                    sig[0] = np.broadcast_to(_inf(ki, p, s[None, :], _agg(ka, A, S)), (B, G))
                continue
            w = T[:, v - 1:v]
            A = [sig[u] for u in self.parA[v]]
            S = [sig[u] for u in self.parS[v]]
            if not A and not S:
                sig[v] = np.broadcast_to(w, (B, G))
                continue
            sig[v] = np.broadcast_to(_inf(ki, p, w, _agg(ka, A, S)), (B, G))
        return sig

    def fs_t(self, sem, T, s):
        return np.ascontiguousarray(self.fs(sem, T, s)[1])

    def qbag(self, tau_vec, as_str=True, x_is="0.5"):
        nm = self.names()
        tau = {nm[0]: x_is}
        for v in range(1, self.n):
            val = float(tau_vec[v - 1])
            tau[nm[v]] = f"{val:.2f}" if as_str else repr(val)
        att = [(nm[u], nm[v]) for u, v, p in self.edges if p == 1]
        sup = [(nm[u], nm[v]) for u, v, p in self.edges if p == 0]
        return L.QBAG(tau, att, sup)


# ============================================================================ margins and search
GRID101 = np.linspace(0.0, 1.0, 101)
GRID201 = np.linspace(0.0, 1.0, 201)


def nm_margin(F):
    """Signed NM margin of each row of F (B, G) = non-monotonicity margin (t3 weak_margin applied to FS(t))."""
    return H3.weak_margin(F)


def nm_margin_ends(F):
    return H3.margin_fixed_ends(F)


def search_nm(shape: NMShape, sem, rng, n_random=2000, de_runs=1, de_maxiter=150, de_pop=15, grid=GRID101,
              run_de=True, stop_at=None):
    """Random sampling, then DE on the signed NM margin (t3 search objective). Returns dict."""
    from scipy.optimize import differential_evolution
    k = shape.n - 1
    T = H3.random_taus(rng, n_random, k)
    o = H3.search_objective(shape.fs_t(sem, T, grid))
    j = int(np.argmax(o))
    best = {"obj": float(o[j]), "tau": T[j].tolist(), "stage": "random", "n_random": n_random, "n_de": 0,
            "de_evals": 0}
    if run_de and not (stop_at is not None and best["obj"] > stop_at):
        order = np.argsort(-o)
        for _ in range(de_runs):
            npop = de_pop * k
            init = np.vstack([T[order[:npop // 3]], rng.random((npop - npop // 3, k))])

            def f(X):
                X = np.atleast_2d(X.T) if X.ndim == 2 else X[None, :]
                return -H3.search_objective(shape.fs_t(sem, X, grid))

            res = differential_evolution(f, [(0.0, 1.0)] * k, init=init, maxiter=de_maxiter, tol=0, atol=0,
                                         mutation=(0.5, 1.0), recombination=0.7, polish=False,
                                         vectorized=True, updating="deferred", seed=int(rng.integers(2**31)))
            best["n_de"] += 1
            best["de_evals"] += int(res.nfev)
            if -res.fun > best["obj"]:
                best.update(obj=float(-res.fun), tau=[float(v) for v in res.x], stage="de")
    best["margin"] = float(nm_margin(shape.fs_t(sem, np.asarray(best["tau"])[None, :], grid))[0])
    return best


def nm_score(shape, sem, T, fixed_ends=False, grid=None):
    grid = GRID101 if grid is None else grid
    F = shape.fs_t(sem, T, grid)
    return (nm_margin_ends if fixed_ends else nm_margin)(F)


def nice_climb(shape, sem, tau, fixed_ends=False, steps=(0.01, 0.02, 0.05, 0.1), max_rounds=300):
    """Round tau to 2 decimals and hill-climb on the 0.01 grid (single and pairwise moves) to maximise the
    101-grid NM margin (or the (0, s, 1) margin). Returns (tau_nice, margin)."""
    k = shape.n - 1
    t = np.clip(np.round(np.asarray(tau, dtype=float), 2), 0, 1)
    cur = float(nm_score(shape, sem, t[None, :], fixed_ends)[0])
    for _ in range(max_rounds):
        cands = []
        for i in range(k):
            for st in steps:
                for sg in (-1, 1):
                    u = t.copy()
                    u[i] = round(min(1.0, max(0.0, u[i] + sg * st)), 2)
                    cands.append(u)
        for i, j in itertools.combinations(range(k), 2):
            for si in (-1, 1):
                for sj in (-1, 1):
                    u = t.copy()
                    u[i] = round(min(1.0, max(0.0, u[i] + si * 0.01)), 2)
                    u[j] = round(min(1.0, max(0.0, u[j] + sj * 0.01)), 2)
                    cands.append(u)
        C = np.array(cands)
        sc = nm_score(shape, sem, C, fixed_ends)
        j = int(np.argmax(sc))
        if sc[j] > cur + 1e-15:
            cur, t = float(sc[j]), C[j]
        else:
            break
    return np.round(t, 2), cur


def best_points(shape, sem, tau, fixed_ends=False):
    """Witness triple on the 0.01 grid of s (free, or (0, s, 1)). Returns (pts, grid margin)."""
    F = shape.fs_t(sem, np.asarray(tau, float)[None, :], GRID101)[0]
    if not fixed_ends:
        pts, m = H3.triple_from_grid(F, GRID101)
        return pts, m
    Di = F[1:-1]
    sc = np.maximum(np.minimum(Di - F[0], Di - F[-1]), np.minimum(F[0] - Di, F[-1] - Di))
    i = int(np.argmax(sc))
    return ((0.0, float(GRID101[i + 1]), 1.0) if sc[i] > 0 else None), float(sc[i])


def certify(shape, sem, tau, pts, as_str=True):
    """nmelib.certify_nm (mpmath 60 digits + QBAF-Py), tau as exact 2-decimal strings (as_str) or raw floats."""
    G = shape.qbag(tau, as_str=as_str)
    pts = tuple(float(f"{p:.2f}") for p in pts) if as_str else tuple(float(p) for p in pts)
    if sem in CUSTOM:
        c = certify_nm_custom(G, sem, "x", "t", pts)
    else:
        c = L.certify_nm(G, sem, "x", "t", pts)
    return {"points": list(pts), "margin_mp": float(c["margin_mp"]), "margin_qbafpy": float(c["margin_qbafpy"]),
            "certified": bool(c["certified"]), "fs_mp": c.get("fs_mp")}


def nice_witness(shape, sem, tau_raw, prefer_ends=0.7):
    """Nice (2-decimal) witness from a raw optimum: climb for free triples and for (0, s, 1); prefer (0, s, 1)
    if its margin is within `prefer_ends` of the free one. Certify. Returns dict or None."""
    tf, mf = nice_climb(shape, sem, tau_raw, fixed_ends=False)
    te, me = nice_climb(shape, sem, tau_raw, fixed_ends=True)
    if me > 0 and me >= prefer_ends * mf:
        tau, (pts, gm) = te, best_points(shape, sem, te, fixed_ends=True)
    else:
        tau, (pts, gm) = tf, best_points(shape, sem, tf, fixed_ends=False)
    if pts is None or gm <= 0:
        return None
    c = certify(shape, sem, tau, pts)
    return {"tau": [float(v) for v in tau], "points": c["points"], "grid_margin": gm, "free_margin": mf,
            "ends_margin": me, "cert": c}


# ============================================================================ custom semantics (mp + QBAF-Py)
def _inf_mp_custom(kind, p, w, a):
    if kind == "asym":
        m1 = max(mp.mpf(0), -a)
        m2 = max(mp.mpf(0), a) ** 2
        return w - w * m1 / (1 + m1) + (1 - w) * m2 / (1 + m2)
    return L._inf_mp(kind, p, w, a)


def fs_mp_custom(G: L.QBAG, sem, x=None, s=None, dps=60):
    ka, (ki, p) = sem_kinds(sem)
    with mp.workdps(dps):
        sig = {}
        for nd in G.order:
            w = mp.mpf(str(s) if (nd == x and s is not None) else str(G.tau[nd]))
            agg = L._agg_mp(ka, [sig[q] for q in G.parA[nd]], [sig[q] for q in G.parS[nd]])
            sig[nd] = _inf_mp_custom(ki, p, w, agg)
        return sig


def qbafpy_fs_custom(G: L.QBAG, sem, x=None, s=None):
    """QBAF-Py with custom aggregation/influence functions (same formulas)."""
    from qbaf import QBAFramework
    ka, (ki, p) = sem_kinds(sem)
    t = dict(G.tau)
    if x is not None and s is not None:
        t[x] = s

    def agg(A, S):
        if ka == "sum":
            return sum(S) - sum(A)
        if ka == "product":
            return math.prod(1.0 - a for a in A) - math.prod(1.0 - q for q in S)
        if ka == "top":
            return (max(S) if S else 0.0) - (max(A) if A else 0.0)
        raise ValueError(ka)

    def inf(w, a):
        if ki == "linear":
            return w - w * max(0.0, -a) + (1.0 - w) * max(0.0, a)
        if ki == "pmax":
            m1, m2 = max(0.0, -a) ** p, max(0.0, a) ** p
            return w - w * m1 / (1.0 + m1) + (1.0 - w) * m2 / (1.0 + m2)
        if ki == "asym":
            m1, m2 = max(0.0, -a), max(0.0, a) ** 2
            return w - w * m1 / (1.0 + m1) + (1.0 - w) * m2 / (1.0 + m2)
        if ki == "euler":
            return 1.0 - (1.0 - w * w) / (1.0 + w * math.exp(a))
        raise ValueError(ki)

    f = QBAFramework(G.args, [float(t[n]) for n in G.args], list(G.att), list(G.sup),
                     aggregation_function=agg, influence_function=inf, min_strength=0.0, max_strength=1.0)
    return {n: f.final_strengths[n] for n in G.args}


def certify_nm_custom(G, sem, x, t, pts, dps=60):
    mpv = [fs_mp_custom(G, sem, x, s, dps)[t] for s in pts]
    lib = [qbafpy_fs_custom(G, sem, x, s)[t] for s in pts]

    def marg(v):
        a, b, c = v
        return min(b - a, b - c) if b > a else min(a - b, c - b)
    m, ml = marg(mpv), marg(lib)
    return {"points": pts, "fs_mp": [mp.nstr(v, 15) for v in mpv], "margin_mp": float(m),
            "margin_qbafpy": float(ml), "certified": m > 0 and ml > 0}


# ============================================================================ records
STRUCT = ["gen", "AO", "L2", "L2P", "EQ", "FAN3", "FAN4", "DIR"]


def record(shape, sem, tau, cert, wid, cells, notes="", paper_ref=""):
    G = shape.qbag(tau, as_str=True)
    nm = shape.names()
    taud = {nm[0]: 0.5}
    for v in range(1, shape.n):
        taud[nm[v]] = float(f"{tau[v - 1]:.2f}")
    topo = G.topology()
    cl = classes_of(shape.n, shape.edges)
    topo.update({k: (k in cl) for k in ("L2", "L2P", "EQ", "FAN3", "FAN4", "DIR")})
    topo["path_lengths"] = shape_info(shape.n, shape.edges)["lengths"]
    nice = all(abs(round(v, 2) - v) < 1e-12 for v in taud.values()) and \
        all(abs(round(p, 2) - p) < 1e-12 for p in cert["points"])
    return {"id": wid, "semantics": sem, "effect": "NM",
            "graph": {"tau": taud, "att": [list(e) for e in G.att], "sup": [list(e) for e in G.sup]},
            "x": "x", "t": "t", "t2": None, "points": cert["points"],
            "margin_mp": cert["margin_mp"], "margin_qbafpy": cert["margin_qbafpy"],
            "topology": topo, "paper_ref": paper_ref, "notes": notes, "n_args": shape.n,
            "x_reaches_both": None, "also_strong": None, "nice": bool(nice), "cells": cells, "agent": "D1"}


def cells_for(cl, sem):
    sh = SHORT.get(sem, sem)
    return [f"NM/{r}/{sh}" for r in STRUCT if r in cl]


# ============================================================================ secant-polynomial criterion (Lemma S)
LIP = {"QuadraticEnergy": 3 * math.sqrt(3) / 8, "EulerBased": 0.25}


def secant_poly(n, edges):
    """Multilinear polynomial P(lambda) with Q_alpha(t) = P(lambda) (sum aggregation), as a sympy expression in
    symbols l2..l{n-1} (one per x-dependent argument other than x, t). Constants contribute nothing."""
    import sympy as sp
    order = H3.topo_order(n, edges)
    R0 = _reach_from(n, edges, 0)
    lam = {v: sp.Symbol(f"l{v}") for v in range(2, n) if v in R0}
    Q = {0: sp.Integer(1)}
    for v in order:
        if v == 0 or v not in R0:
            continue
        a = sum(((-1) ** p) * Q[u] for u, w, p in edges if w == v and u in R0)
        if v == 1:
            return sp.expand(a), lam
        Q[v] = sp.expand(lam[v] * a)
    raise RuntimeError


def secant_signs(n, edges, Lc):
    """(min, max) of P over the vertices of [0, Lc]^k. min >= 0 or max <= 0 => alpha_t monotone (no NM)."""
    import sympy as sp
    P, lam = secant_poly(n, edges)
    syms = list(lam.values())
    f = sp.lambdify(syms, P, "math")
    vals = [float(f(*v)) for v in itertools.product((0.0, Lc), repeat=len(syms))] if syms else [float(P)]
    return min(vals), max(vals), P


# ============================================================================ theory checks (Theorem A)
def random_L2_graph(rng, n_mid, mode, n_const_x=0, n_const_t=0, n_const_m=1):
    """Random QBAG in which every x->t path has length 2 (x = 0, t = 1, intermediates 2..n_mid+1).
    mode 'pure' : intermediates have x as their only parent (hypothesis (ii)).
    mode 'shift': one constant q is a parent of every intermediate m, with the polarity of the edge x->m (ii').
    mode 'free' : n_const_m constants, each a parent of a random nonempty set of intermediates, random polarity.
    x gets n_const_x constant parents and t gets n_const_t constant parents (random polarities).
    Returns (n, edges, tau) with tau the IS of nodes 1..n-1."""
    mids = list(range(2, 2 + n_mid))
    edges = []
    sx = {}
    for m in mids:
        sx[m] = int(rng.integers(2))
        edges.append((0, m, sx[m]))
        edges.append((m, 1, int(rng.integers(2))))
    nxt = 2 + n_mid
    if mode == "shift":
        q = nxt
        nxt += 1
        for m in mids:
            edges.append((q, m, sx[m]))
    elif mode == "free":
        for _ in range(n_const_m):
            q = nxt
            nxt += 1
            k = int(rng.integers(1, n_mid + 1))
            for m in rng.choice(mids, size=k, replace=False):
                edges.append((q, int(m), int(rng.integers(2))))
    for _ in range(n_const_x):
        edges.append((nxt, 0, int(rng.integers(2))))
        nxt += 1
    for _ in range(n_const_t):
        edges.append((nxt, 1, int(rng.integers(2))))
        nxt += 1
    n = nxt
    tau = rng.random(n - 1)
    return n, tuple(edges), tau


def theorem_a_check(sems, modes, n_graphs=2000, seed=1, grid=None):
    """For each (mode, sem): number of random graphs (with random n_mid in 2..5, constants on x and t) whose
    FS(t) is non-monotone on the grid (margin > 1e-12), and the largest margin seen."""
    grid = np.linspace(0, 1, 2001) if grid is None else grid
    rng = np.random.default_rng(seed)
    out = {}
    for mode in modes:
        specs = []
        for _ in range(n_graphs):
            specs.append(random_L2_graph(rng, int(rng.integers(2, 6)), mode, n_const_x=int(rng.integers(0, 3)),
                                         n_const_t=int(rng.integers(0, 3)), n_const_m=int(rng.integers(1, 3))))
        for sem in sems:
            cnt, mx = 0, -1.0
            for n, e, tau in specs:
                S = NMShape(n, e)
                m = float(nm_margin(S.fs_t(sem, tau[None, :], grid))[0])
                cnt += int(m > 1e-12)
                mx = max(mx, m)
            out[(mode, sem)] = (cnt, len(specs), mx)
    return out


def secant_range(n, edges, Lc):
    """Fast numeric version of secant_signs: (min, max) of P_G over the vertices {0, Lc}^k."""
    R0 = _reach_from(n, edges, 0)
    order = H3.topo_order(n, edges)
    var = [v for v in order if v in R0 and v not in (0, 1)]
    k = len(var)
    V = np.array(list(itertools.product((0.0, Lc), repeat=k))) if k else np.zeros((1, 0))
    lam = {v: V[:, i] for i, v in enumerate(var)}
    Q = {0: np.ones(len(V))}
    for v in order:
        if v == 0 or v not in R0:
            continue
        a = sum(((-1) ** p) * Q[u] for u, w, p in edges if w == v and u in R0)
        if v == 1:
            return float(a.min()), float(a.max())
        Q[v] = lam[v] * a
    raise RuntimeError


def lemma_s_monotone(n, edges, Lc):
    mn, mx = secant_range(n, edges, Lc)
    return mn >= 0 or mx <= 0


# ============================================================================ witnesses from search records
def raw_witness(shape, sem, tau, n_grid=2001):
    """Certify the unrounded optimum: witness triple from a fine grid, IS as raw floats."""
    s = np.linspace(0, 1, n_grid)
    F = shape.fs_t(sem, np.asarray(tau, float)[None, :], s)[0]
    pts, m = H3.triple_from_grid(F, s)
    if pts is None:
        return None
    c = certify(shape, sem, tau, pts, as_str=False)
    return {"tau": [float(v) for v in tau], "points": c["points"], "grid_margin": m, "cert": c, "raw": True}


def best_witness(shape, sem, tau_raw):
    """Nice 2-decimal witness if it certifies with margin > 0, else the raw one."""
    w = nice_witness(shape, sem, tau_raw)
    if w is not None and w["cert"]["certified"]:
        w["raw"] = False
        return w
    return raw_witness(shape, sem, tau_raw)


def load_search(paths):
    out = []
    for p in paths:
        d = json.load(open(p))
        for r in d["results"]:
            r = dict(r)
            r["n"] = d["meta"]["n"]
            r["edges"] = tuple(tuple(e) for e in r["edges"])
            r["classes"] = set(r["classes"])
            out.append(r)
    return out


# ============================================================================ Theorem B (QE, depth 2): construction
# Pair cases (kappa of the sigma=+ intermediate, kappa of the sigma=- intermediate) -> (c, p_plus, p_minus, points)
# F(u) = sigma_1 g_{p1}(u + kappa_1 c) + sigma_2 g_{p2}(u + kappa_2 c), g_p(y) = p h(y+) - (1-p) h(y-), h = h_2.
THM_B_CASES = {
    (1, 0): (1.0, 1.0, 1.0, (0.0, 0.2, 1.0)),     # F1 = h(1+u) - h(u)          peak
    (0, 1): (1.0, 1.0, 1.0, (0.0, 0.2, 1.0)),     # -F1
    (1, -1): (1.0, 1.0, 0.5, (0.0, 0.3, 0.8)),    # F2 = h(1+u) + h(1-u)/2      peak
    (-1, 1): (1.0, 0.5, 1.0, (0.0, 0.3, 0.8)),    # -F2
    (0, -1): (1.0, 1.0, 0.0, (0.0, 0.5, 1.0)),    # F3 = h(u) + h(1-u)          valley
    (-1, 0): (1.0, 0.0, 1.0, (0.0, 0.5, 1.0)),    # -F3
    (-1, -1): (0.5, 1.0, 0.0, (0.0, 0.5, 1.0)),   # F4 = h(|u - 1/2|) (whole kappa=-1 group)  valley
}


def l2_structure(n, edges):
    """For an L2 shape (x = 0, t = 1, constants = sources other than x): intermediates M, x-polarity bits sx,
    t-polarity bits et, parity signs sig (+1 even, -1 odd), constants."""
    R0 = _reach_from(n, edges, 0)
    M = [v for v in range(2, n) if v in R0]
    sx = {v: p for u, v, p in edges if u == 0}
    et = {u: p for u, v, p in edges if v == 1 and u in M}
    sig = {m: (-1) ** (sx[m] + et[m]) for m in M}
    consts = [q for q in range(2, n) if q not in R0]
    return M, sx, et, sig, consts


def theorem_b_construct(n, edges):
    """QE construction of Theorem B. Returns (tau vector for nodes 1..n-1, points, case) or None if the shape
    satisfies structural (ii') or has a single parity."""
    M, sx, et, sig, consts = l2_structure(n, edges)
    if len(set(sig.values())) < 2:
        return None
    viol = None
    for q in consts:
        ch = {v: p for u, v, p in edges if u == q and v in M}
        if ch and (set(ch) != set(M) or any(ch[m] != sx[m] for m in M)):
            viol = q
            break
    if viol is None:
        return None
    ch = {v: p for u, v, p in edges if u == viol and v in M}
    kap = {m: (0 if m not in ch else (1 if ch[m] == sx[m] else -1)) for m in M}
    plus = [m for m in M if sig[m] == 1]
    minus = [m for m in M if sig[m] == -1]
    p = {}
    if any(kap[m] == -1 for m in plus) and any(kap[m] == -1 for m in minus):
        case = (-1, -1)
        c, _, _, pts = THM_B_CASES[case]
        for m in M:
            p[m] = (1.0 if sig[m] == 1 else 0.0) if kap[m] == -1 else 0.0
    else:
        pair = None
        for m1 in plus:
            for m2 in minus:
                if (kap[m1], kap[m2]) not in ((1, 1), (0, 0), (-1, -1)):
                    pair = (m1, m2)
                    break
            if pair:
                break
        assert pair is not None, "pair lemma violated"
        m1, m2 = pair
        case = (kap[m1], kap[m2])
        c, p1, p2, pts = THM_B_CASES[case]
        for m in M:
            p[m] = 1.0 if kap[m] == -1 else 0.0
        p[m1], p[m2] = p1, p2
    tau = np.zeros(n - 1)
    tau[0] = 0.5                                   # t
    for m in M:                                    # p = 1 - w (x supports m), p = w (x attacks m)
        tau[m - 1] = 1.0 - p[m] if sx[m] == 0 else p[m]
    for q in consts:
        tau[q - 1] = c if q == viol else 0.0
    return tau, pts, case


def random_reduced_L2(rng, n_mid, n_const):
    """Random reduced L2 shape: x -> m -> t for every intermediate, constants (sources) with random children
    among the intermediates and t, random polarities."""
    mids = list(range(2, 2 + n_mid))
    E = []
    for m in mids:
        E += [(0, m, int(rng.integers(2))), (m, 1, int(rng.integers(2)))]
    for j in range(n_const):
        q = 2 + n_mid + j
        targets = [v for v in mids + [1] if rng.random() < 0.5] or [int(rng.choice(mids))]
        E += [(q, v, int(rng.integers(2))) for v in targets]
    return 2 + n_mid + n_const, tuple(E)


# ============================================================================ fans of depth k, Fig 1 topology
def fan_shapes(k, nb=2):
    """Pure fans with nb = 2 branches of length k (x -> b_1 -> ... -> b_{k-1} -> t), all signings with x->t
    paths of both parities, up to swapping the branches. Nodes: x = 0, t = 1, branch j uses 2 + j(k-1) .. ."""
    assert nb == 2
    n = 2 + 2 * (k - 1)
    out, seen = [], set()
    for sg in itertools.product((0, 1), repeat=2 * k):
        b1, b2 = sg[:k], sg[k:]
        if sum(b1) % 2 == sum(b2) % 2:
            continue
        key = tuple(sorted((b1, b2)))
        if key in seen:
            continue
        seen.add(key)
        E = []
        for j, bs in enumerate(key):
            nodes = [0] + [2 + j * (k - 1) + i for i in range(k - 1)] + [1]
            E += [(nodes[i], nodes[i + 1], bs[i]) for i in range(k)]
        out.append((n, tuple(sorted(E))))
    return out


def fig1_shapes():
    """The write-up's / journal's Fig. 1 topology (x supports a, b, c; a, b attack t, c supports t; a, b support
    t', c attacks t'), as two single-topic shapes (topic t, resp. t'): nodes x=0, topic=1, a=2, b=3, c=4."""
    base = [(0, 2, 0), (0, 3, 0), (0, 4, 0)]
    return (5, tuple(sorted(base + [(2, 1, 1), (3, 1, 1), (4, 1, 0)]))), \
           (5, tuple(sorted(base + [(2, 1, 0), (3, 1, 0), (4, 1, 1)])))


def fig1_check(sems, n_samples=3000, seed=99, n_grid=401):
    """Count random IS assignments (a, b, c, t, t' uniform) with an NM on t or on t', per semantics."""
    rng = np.random.default_rng(seed)
    T = rng.random((n_samples, 5))          # a, b, c, t, t'
    (n, et), (_, ett) = fig1_shapes()
    St, Stt = NMShape(n, et), NMShape(n, ett)
    grid = np.linspace(0, 1, n_grid)
    out = {}
    for sem in sems:
        Tt = np.column_stack([T[:, 3], T[:, 0], T[:, 1], T[:, 2]])     # nodes 1..4 = topic, a, b, c
        Ttt = np.column_stack([T[:, 4], T[:, 0], T[:, 1], T[:, 2]])
        m1 = nm_margin(St.fs_t(sem, Tt, grid))
        m2 = nm_margin(Stt.fs_t(sem, Ttt, grid))
        out[sem] = {"t": int((m1 > 1e-12).sum()), "t'": int((m2 > 1e-12).sum()),
                    "either": int(((m1 > 1e-12) | (m2 > 1e-12)).sum()), "max_margin": float(max(m1.max(), m2.max()))}
    return out
