"""Helpers for T3, agent B2a (weak pseudo-nonmonotonic effects: minimal sizes, best witnesses).
[Written by Claude, task T3, agent B2a]

Contents
  * Reduced shapes: enumeration of signed DAG shapes with designated contributor x (node 0) and topics
    t (node 1), t' (node 2), up to isomorphism (permutations of the other nodes and the swap t<->t').
  * A fast batched evaluator of Delta(s) = sigma(t) - sigma(t') for a batch of IS assignments on a grid of
    tau(x) = s, for the five semantics (same formulas as nmelib, which stays the reference).
  * The weak-PNM margin on a grid (signed: > 0 iff a witness triple exists on the grid).
  * Search: random sampling + scipy differential_evolution (vectorised, no worker processes).
  * Nice witnesses: rounding to 2 decimals + discrete hill climbing on the 0.01 grid, then certification
    with nmelib (mpmath 60 digits + QBAF-Py).

Reduced shapes (why they suffice; proved in the findings, Lemma R):
  (R1) x is a source; (R2) every other argument is either x-dependent (reachable from x) or a source
  ("constant"); constants only point to x-dependent arguments; (R3) every argument is t, t', or an
  ancestor of t or t'; (R4) no x-dependent argument other than t, t' lies on every x->t and every x->t'
  path (else contract it into the contributor).
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nmelib as L  # noqa: E402

SEMS = L.SEMANTICS
SHORT = {"QuadraticEnergy": "QE", "DFQuAD": "DFQuAD", "SquaredDFQuAD": "SD-DFQuAD",
         "EulerBased": "EB", "EulerBasedTop": "EBT"}
ROWS = ["gen", "AO", "SO", "CP", "MT", "AOMT", "SOMT"]


# ============================================================================ shapes
# A signed shape is (n, edges) with edges a sorted tuple of (u, v, p), p = 1 attack, 0 support.
# Node 0 = x, 1 = t, 2 = t'. Nodes 3.. are the others.

def _reach(n, edges):
    succ = [[] for _ in range(n)]
    for u, v, *_ in edges:
        succ[u].append(v)
    R = []
    for u in range(n):
        seen, st = {u}, [u]
        while st:
            a = st.pop()
            for b in succ[a]:
                if b not in seen:
                    seen.add(b)
                    st.append(b)
        R.append(seen)
    return R


def is_acyclic(n, edges):
    indeg = [0] * n
    succ = [[] for _ in range(n)]
    for u, v, *_ in edges:
        succ[u].append(v)
        indeg[v] += 1
    q = [i for i in range(n) if indeg[i] == 0]
    k = 0
    while q:
        a = q.pop()
        k += 1
        for b in succ[a]:
            indeg[b] -= 1
            if indeg[b] == 0:
                q.append(b)
    return k == n


def path_parities(n, edges):
    """cnt[u][v] = [#even, #odd] paths u->v (u != v), via topological DP."""
    order = topo_order(n, edges)
    pos = {a: i for i, a in enumerate(order)}
    succ = [[] for _ in range(n)]
    for u, v, p in edges:
        succ[u].append((v, p))
    cnt = []
    for u in range(n):
        c = [[0, 0] for _ in range(n)]
        c[u][0] = 1
        for a in order[pos[u]:]:
            for b, p in succ[a]:
                c[b][p] += c[a][0]
                c[b][1 - p] += c[a][1]
        c[u] = [0, 0]
        cnt.append(c)
    return cnt


def topo_order(n, edges):
    indeg = [0] * n
    succ = [[] for _ in range(n)]
    for u, v, *_ in edges:
        succ[u].append(v)
        indeg[v] += 1
    q = sorted(i for i in range(n) if indeg[i] == 0)
    out = []
    while q:
        a = q.pop(0)
        out.append(a)
        for b in sorted(succ[a]):
            indeg[b] -= 1
            if indeg[b] == 0:
                q.append(b)
    assert len(out) == n
    return out


def classes_of(n, edges):
    """Set of Table-1 rows the signed shape belongs to."""
    ao = all(p == 1 for *_, p in edges)
    so = all(p == 0 for *_, p in edges)
    cnt = path_parities(n, edges)
    mt = all(cnt[u][v][0] + cnt[u][v][1] <= 1 for u in range(n) for v in range(n))
    cp = all(cnt[u][v][0] == 0 or cnt[u][v][1] == 0 for u in range(n) for v in range(n))
    out = {"gen"}
    if ao: out.add("AO")
    if so: out.add("SO")
    if cp: out.add("CP")
    if mt: out.add("MT")
    if mt and ao: out.add("AOMT")
    if mt and so: out.add("SOMT")
    return out


def canon(n, edges, signed=True):
    """Canonical form under permutations of nodes 3..n-1 and the swap 1<->2."""
    others = list(range(3, n))
    best = None
    for swap in (False, True):
        for perm in itertools.permutations(others):
            m = {0: 0, 1: 2 if swap else 1, 2: 1 if swap else 2}
            for a, b in zip(others, perm):
                m[a] = b
            if signed:
                e = tuple(sorted((m[u], m[v], p) for u, v, p in edges))
            else:
                e = tuple(sorted((m[u], m[v]) for u, v in edges))
            if best is None or e < best:
                best = e
    return best


def _reduced_ok(n, d_nodes, edges):
    """Check (R3) and (R4) for an unsigned D-part (edges among {0} u D)."""
    R = _reach(n, edges)
    # every D node is reachable from x and is t, t' or an ancestor of t or t'
    for v in d_nodes:
        if v not in R[0]:
            return False
        if v not in (1, 2) and not (1 in R[v] or 2 in R[v]):
            return False
    # (R4): no b in D\{t,t'} dominates both t and t'
    for b in d_nodes:
        if b in (1, 2):
            continue
        e2 = [(u, v) for u, v in edges if u != b and v != b]
        R2 = _reach(n, e2)
        if 1 not in R2[0] and 2 not in R2[0]:
            return False
    return True


def unsigned_dparts(d):
    """All unsigned D-parts with D = {1..d} (1 = t, 2 = t'), x = 0, up to iso (perms of 3..d, swap 1,2).
    Each D node has a parent in {0} u D; reduced conditions hold."""
    n = d + 1
    D = list(range(1, d + 1))
    pairs = list(itertools.combinations(D, 2))
    seen = set()
    out = []
    for xmask in range(1, 2 ** d):
        xe = [(0, D[i]) for i in range(d) if xmask >> i & 1]
        for ori in itertools.product((0, 1, 2), repeat=len(pairs)):
            e = list(xe)
            for (a, b), o in zip(pairs, ori):
                if o == 1:
                    e.append((a, b))
                elif o == 2:
                    e.append((b, a))
            if not is_acyclic(n, e):
                continue
            if not _reduced_ok(n, D, e):
                continue
            c = canon(n, e, signed=False)
            if c in seen:
                continue
            seen.add(c)
            out.append(c)
    return out


def unsigned_shapes(n):
    """Unsigned reduced shapes with n nodes: D-part on {0..d} plus k = n-1-d constant sources d+1..n-1,
    each with a nonempty set of targets in D. Up to iso."""
    out, seen = [], set()
    for d in range(2, n):
        k = n - 1 - d
        D = list(range(1, d + 1))
        targets = [tuple(D[i] for i in range(d) if m >> i & 1) for m in range(1, 2 ** d)]
        for dp in unsigned_dparts(d):
            for combo in itertools.combinations_with_replacement(range(len(targets)), k):
                e = list(dp)
                for j, ti in enumerate(combo):
                    c = d + 1 + j
                    e += [(c, v) for v in targets[ti]]
                cf = canon(n, e, signed=False)
                if cf in seen:
                    continue
                seen.add(cf)
                out.append(cf)
    return out


def signed_shapes(n, kinds=("bipolar",), only_multitree=False):
    """Signed reduced shapes with n nodes. kinds subset of {'attack','support','bipolar'}:
    'attack' = all edges attacks, 'support' = all supports, 'bipolar' = all signings (incl. the two above).
    Returns list of (edges, classes)."""
    out, seen = [], set()
    for ue in unsigned_shapes(n):
        if only_multitree:
            cnt = path_parities(n, [(u, v, 0) for u, v in ue])
            if any(cnt[a][b][0] > 1 for a in range(n) for b in range(n)):
                continue
        E = len(ue)
        if "bipolar" in kinds:
            sigs = itertools.product((0, 1), repeat=E)
        else:
            sigs = ([(1,) * E] if "attack" in kinds else []) + ([(0,) * E] if "support" in kinds else [])
        for sg in sigs:
            e = [(u, v, p) for (u, v), p in zip(ue, sg)]
            cf = canon(n, e, signed=True)
            if cf in seen:
                continue
            seen.add(cf)
            out.append((cf, classes_of(n, cf)))
    return out


# ============================================================================ evaluation
class Shape:
    """Compiled signed shape for batched evaluation of Delta(s) = sigma(t) - sigma(t')."""

    def __init__(self, n, edges):
        self.n, self.edges = n, tuple(tuple(e) for e in edges)
        self.order = topo_order(n, self.edges)
        self.parA = {v: [u for u, w, p in self.edges if w == v and p == 1] for v in range(n)}
        self.parS = {v: [u for u, w, p in self.edges if w == v and p == 0] for v in range(n)}
        self.sources = [v for v in range(n) if not self.parA[v] and not self.parS[v]]
        # relevant arguments: x, t, t' and their ancestors (others don't affect Delta)
        self.free = [v for v in range(1, n)]          # parameters: tau of nodes 1..n-1

    def names(self):
        """Readable names: x, t, t' and a, b, c, ... for the others."""
        nm = {0: "x", 1: "t", 2: "t'"}
        for i, v in enumerate(range(3, self.n)):
            nm[v] = "abcdefghijklmnopqrs"[i]
        return nm

    def qbag(self, tau_vec, as_str=True):
        """nmelib QBAG; tau_vec has length n-1 (tau of nodes 1..n-1); tau(x)=0.5 placeholder.
        as_str=True: exact 2-decimal strings; False: raw floats (repr)."""
        nm = self.names()
        tau = {nm[0]: "0.5"}
        for v in range(1, self.n):
            val = float(tau_vec[v - 1])
            tau[nm[v]] = f"{val:.2f}" if as_str else repr(val)
        att = [(nm[u], nm[v]) for u, v, p in self.edges if p == 1]
        sup = [(nm[u], nm[v]) for u, v, p in self.edges if p == 0]
        return L.QBAG(tau, att, sup)

    def delta(self, sem, T, s):
        """T: (B, n-1) IS of nodes 1..n-1; s: (G,) grid. Returns Delta (B, G)."""
        a, b = self.topics(sem, T, s)
        return a - b

    def topics(self, sem, T, s):
        """(sigma(t), sigma(t')), each (B, G)."""
        kind_a = L.AGG[sem]
        kind_i, p = L.INF[sem]
        B, G = T.shape[0], s.shape[0]
        sig = [None] * self.n
        for v in self.order:
            if v == 0:
                sig[0] = np.broadcast_to(s[None, :], (B, G))
                continue
            w = T[:, v - 1:v]                       # (B,1)
            A = [sig[u] for u in self.parA[v]]
            S = [sig[u] for u in self.parS[v]]
            if not A and not S:
                sig[v] = np.broadcast_to(w, (B, G))
                continue
            agg = _agg(kind_a, A, S)
            sig[v] = _inf(kind_i, p, w, agg)
        return np.broadcast_to(sig[1], (B, G)), np.broadcast_to(sig[2], (B, G))


def _agg(kind, A, S):
    if kind == "sum":
        a = sum(A) if A else 0.0
        b = sum(S) if S else 0.0
        return b - a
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
    raise ValueError(kind)


# ============================================================================ margins
def weak_margin(D, return_idx=False):
    """Signed weak-PNM margin of each row of D (B, G): max over interior i of
    max( min(D_i - min_{j<i} D_j, D_i - min_{j>i} D_j),  min(max_{j<i} D_j - D_i, max_{j>i} D_j - D_i) ).
    > 0 iff some grid triple (j < i < k) has D_i strictly above (or below) both D_j and D_k."""
    pmin = np.minimum.accumulate(D, axis=1)
    pmax = np.maximum.accumulate(D, axis=1)
    smin = np.minimum.accumulate(D[:, ::-1], axis=1)[:, ::-1]
    smax = np.maximum.accumulate(D[:, ::-1], axis=1)[:, ::-1]
    Di = D[:, 1:-1]
    peak = np.minimum(Di - pmin[:, :-2], Di - smin[:, 2:])
    vall = np.minimum(pmax[:, :-2] - Di, smax[:, 2:] - Di)
    m = np.maximum(peak, vall)
    if not return_idx:
        return m.max(axis=1)
    i = m.argmax(axis=1)
    return m.max(axis=1), i + 1, peak[np.arange(len(i)), i] >= vall[np.arange(len(i)), i]


def triple_from_grid(d, s):
    """Witness triple (s1, s2, s3) on the grid for a single row d (G,), or None."""
    m, i, is_peak = weak_margin(d[None, :], return_idx=True)
    if m[0] <= 0:
        return None, float(m[0])
    i = int(i[0])
    if is_peak[0]:
        l = int(np.argmin(d[:i])); r = i + 1 + int(np.argmin(d[i + 1:]))
    else:
        l = int(np.argmax(d[:i])); r = i + 1 + int(np.argmax(d[i + 1:]))
    return (float(s[l]), float(s[i]), float(s[r])), float(m[0])


def search_objective(D):
    """Objective for DE (to maximise): the margin when positive; otherwise margin / range(Delta) in [-1, 0]
    (scale-free closeness to a turning point); -1 for (numerically) constant Delta, so that the degenerate
    flat curves (e.g. tau(t) = 1 under EB) are not an attractor."""
    m = weak_margin(D)
    rg = D.max(axis=1) - D.min(axis=1)
    rel = np.where(rg > 1e-9, m / np.maximum(rg, 1e-300), -1.0)
    return np.where(m > 0, m, np.minimum(rel, 0.0))


def margin_fixed_ends(D):
    """Margin restricted to triples (0, s, 1): max_i min(|D_i - D_0|, |D_i - D_end|) with consistent sign."""
    D0, D1 = D[:, :1], D[:, -1:]
    Di = D[:, 1:-1]
    peak = np.minimum(Di - D0, Di - D1)
    vall = np.minimum(D0 - Di, D1 - Di)
    return np.maximum(peak, vall).max(axis=1)


# ============================================================================ search
GRID101 = np.linspace(0.0, 1.0, 101)


def random_taus(rng, B, k):
    """Uniform on [0,1]^k mixed with 'extreme-biased' samples (each coordinate in {0, 1} w.p. 0.2)."""
    T = rng.random((B, k))
    half = B // 2
    mask = rng.random((half, k)) < 0.2
    T[:half][mask] = rng.integers(0, 2, size=mask.sum())
    return T


def search_shape(shape: Shape, sem, rng, n_random=2000, de_runs=1, de_maxiter=150, de_pop=15,
                 grid=GRID101, run_de=True):
    """Random sampling, then DE on the signed margin. Returns dict with best margin and tau."""
    from scipy.optimize import differential_evolution
    k = shape.n - 1
    T = random_taus(rng, n_random, k)
    o = search_objective(shape.delta(sem, T, grid))
    j = int(np.argmax(o))
    best = {"obj": float(o[j]), "tau": T[j].tolist(), "stage": "random", "n_random": n_random,
            "n_de": 0, "de_evals": 0}
    if run_de:
        order = np.argsort(-o)
        for r in range(de_runs):
            npop = de_pop * k
            init = np.vstack([T[order[:npop // 3]], rng.random((npop - npop // 3, k))])

            def f(X):
                X = np.atleast_2d(X.T) if X.ndim == 2 else X[None, :]
                return -search_objective(shape.delta(sem, X, grid))

            res = differential_evolution(f, [(0.0, 1.0)] * k, init=init, maxiter=de_maxiter, tol=0, atol=0,
                                         mutation=(0.5, 1.0), recombination=0.7, polish=False,
                                         vectorized=True, updating="deferred",
                                         seed=int(rng.integers(2**31)))
            best["n_de"] += 1
            best["de_evals"] += int(res.nfev) * npop
            if -res.fun > best["obj"]:
                best.update(obj=float(-res.fun), tau=[float(v) for v in res.x], stage="de")
    best["margin"] = float(weak_margin(shape.delta(sem, np.asarray(best["tau"])[None, :], grid))[0])
    return best


def nice_climb(shape: Shape, sem, tau, fixed_ends=False, steps=(0.01, 0.02, 0.05, 0.1), max_rounds=200, genuine=False):
    """Round tau to 2 decimals and hill-climb coordinatewise on the 0.01 grid to maximise the 101-grid margin
    (or the (0, s, 1) margin if fixed_ends). Returns (tau_nice, margin)."""
    k = shape.n - 1
    t = np.clip(np.round(np.asarray(tau, dtype=float), 2), 0, 1)
    def sc_(X):
        return score(shape, sem, X, fixed_ends=fixed_ends, genuine=genuine)

    cur = float(sc_(t[None, :])[0])
    for _ in range(max_rounds):
        cands = []
        for i in range(k):
            for st in steps:
                for sg in (-1, 1):
                    u = t.copy()
                    u[i] = round(min(1.0, max(0.0, u[i] + sg * st)), 2)
                    cands.append(u)
        # pairwise moves (helps on ridges)
        for i, j in itertools.combinations(range(k), 2):
            for si in (-1, 1):
                for sj in (-1, 1):
                    u = t.copy()
                    u[i] = round(min(1.0, max(0.0, u[i] + si * 0.01)), 2)
                    u[j] = round(min(1.0, max(0.0, u[j] + sj * 0.01)), 2)
                    cands.append(u)
        C = np.array(cands)
        sc = sc_(C)
        j = int(np.argmax(sc))
        if sc[j] > cur + 1e-15:
            cur, t = float(sc[j]), C[j]
        else:
            break
    return np.round(t, 2), cur


def nice_points(shape, sem, tau_nice):
    """Best triple on the 0.01 grid (free) and best (0, s, 1) triple, with grid margins."""
    d = shape.delta(sem, np.asarray(tau_nice, float)[None, :], GRID101)[0]
    free, mfree = triple_from_grid(d, GRID101)
    D = d[None, :]
    Di = d[1:-1]
    peak = np.minimum(Di - d[0], Di - d[-1])
    vall = np.minimum(d[0] - Di, d[-1] - Di)
    sc = np.maximum(peak, vall)
    i = int(np.argmax(sc))
    ends = (0.0, float(GRID101[i + 1]), 1.0) if sc[i] > 0 else None
    return free, mfree, ends, float(sc[i])


def certify(shape, sem, tau_nice, pts, strong_check=True):
    """Certify with nmelib (mpmath 60 digits + QBAF-Py); tau as exact 2-decimal strings."""
    G = shape.qbag(tau_nice, as_str=True)
    pts = tuple(float(f"{p:.2f}") for p in pts)
    c = L.certify_weak_pnm(G, sem, "x", "t", "t'", pts)
    out = {"points": list(pts), "margin_mp": c["margin_mp"], "margin_qbafpy": c["margin_qbafpy"],
           "certified": bool(c["certified"]), "delta_mp": c["delta_mp"]}
    if strong_check:
        sp = L.find_strong_pnm(G, sem, "x", "t", "t'", n=2001)
        if sp is None:
            out["also_strong"] = False
            out["strong"] = None
        else:
            cs = L.certify_strong_pnm(G, sem, "x", "t", "t'", sp)
            out["also_strong"] = bool(cs["certified"])
            out["strong"] = {"points": list(sp), "margin_mp": cs["margin_mp"],
                             "margin_qbafpy": cs["margin_qbafpy"], "certified": bool(cs["certified"])}
    return out


def shape_str(n, edges):
    nm = Shape(n, edges).names()
    return ", ".join(f"{nm[u]}{'-' if p else '+'}>{nm[v]}" for u, v, p in edges)


def record(shape, sem, tau_nice, cert, wid, cells, notes="", paper_ref=""):
    G = shape.qbag(tau_nice, as_str=True)
    nm = shape.names()
    tau = {nm[0]: 0.5}
    for v in range(1, shape.n):
        tau[nm[v]] = float(f"{tau_nice[v - 1]:.2f}")
    topo = G.topology()
    nice = all(abs(round(v, 2) - v) < 1e-12 for v in tau.values()) and \
        all(abs(round(p, 2) - p) < 1e-12 for p in cert["points"])
    return {"id": wid, "semantics": sem, "effect": "weakPNM",
            "graph": {"tau": tau, "att": [list(e) for e in G.att], "sup": [list(e) for e in G.sup]},
            "x": "x", "t": "t", "t2": "t'", "points": cert["points"],
            "margin_mp": cert["margin_mp"], "margin_qbafpy": cert["margin_qbafpy"],
            "topology": topo, "paper_ref": paper_ref, "notes": notes,
            "n_args": shape.n, "x_reaches_both": True,
            "also_strong": cert.get("also_strong"), "nice": bool(nice), "cells": cells, "agent": "B2a",
            "strong_check": cert.get("strong")}


def cells_for(classes, sem):
    sh = SHORT[sem]
    return [f"weakPNM/{r}/{sh}" for r in ROWS if r in classes]


# ============================================================================ post-processing
def load_results(paths):
    """Records from search JSON files, with n added."""
    out = []
    for p in paths:
        d = json.load(open(p))
        n = d["meta"]["n"]
        for r in d["results"]:
            r = dict(r)
            r["n"] = n
            r["edges"] = tuple(tuple(e) for e in r["edges"])
            out.append(r)
    return out


def summarize(recs, thr=1e-7):
    """best[(row, sem, variant, n)] = (margin, n_shapes, n_positive); variant in {'any', 'incomp'}."""
    best = {}
    for r in recs:
        for row in r["classes"]:
            for var in (["any", "incomp"] if r["incomp"] else ["any"]):
                k = (row, r["sem"], var, r["n"])
                b = best.setdefault(k, [-9.0, 0, 0])
                b[0] = max(b[0], r["margin"])
                b[1] += 1
                b[2] += int(r["margin"] > thr)
    return best


def nice_from_record(r, fixed_ends_pref=0.7):
    """Nice witness from a search record: climb (free points) and climb (0,s,1); certify the better choice.
    Returns dict with tau_nice, points, grid margins, certification."""
    S = Shape(r["n"], r["edges"])
    sem = r["sem"]
    tf, mf = nice_climb(S, sem, r["tau"], fixed_ends=False)
    te, me = nice_climb(S, sem, r["tau"], fixed_ends=True)
    # (0, s, 1) preferred if within the factor of the free margin
    if me > 0 and me >= fixed_ends_pref * mf:
        tau, (_, _, ends, m_ends) = te, nice_points(S, sem, te)
        pts, gm = ends, m_ends
    else:
        tau = tf
        free, mfree, _, _ = nice_points(S, sem, tf)
        pts, gm = free, mfree
    if pts is None or gm <= 0:
        return None
    cert = certify(S, sem, tau, pts)
    return {"shape": S, "sem": sem, "tau": [float(v) for v in tau], "points": cert["points"], "grid_margin": gm,
            "free_margin": mf, "ends_margin": me, "cert": cert, "raw_margin": r["margin"]}


def raw_certify(r, n_grid=2001):
    """Certify the raw (unrounded) optimum on a fine grid: returns margins (mp, qbafpy)."""
    S = Shape(r["n"], r["edges"])
    s = np.linspace(0, 1, n_grid)
    d = S.delta(r["sem"], np.asarray(r["tau"])[None, :], s)[0]
    pts, m = triple_from_grid(d, s)
    if pts is None:
        return None
    G = S.qbag(r["tau"], as_str=False)
    c = L.certify_weak_pnm(G, r["sem"], "x", "t", "t'", pts)
    return {"points": list(pts), "margin_mp": c["margin_mp"], "margin_qbafpy": c["margin_qbafpy"],
            "certified": bool(c["certified"])}


def score(shape: Shape, sem, T, fixed_ends=False, genuine=False, grid=None):
    """Weak-PNM grid margin of each row of T; with genuine=True, -1 where sigma(t) or sigma(t') alone is
    non-monotone on the grid (i.e. the 'PNM' would contain a nonmonotonic effect on a topic)."""
    grid = GRID101 if grid is None else grid
    a, b = shape.topics(sem, T, grid)
    m = (margin_fixed_ends if fixed_ends else weak_margin)(a - b)
    if genuine:
        nm = np.maximum(weak_margin(np.ascontiguousarray(a)), weak_margin(np.ascontiguousarray(b))) > 1e-12
        m = np.where(nm, -1.0, m)
    return m


def topic_nm(shape: Shape, sem, tau, grid=None):
    """Grid NM margins of sigma(t) and sigma(t') at a single tau (positive = nonmonotonic)."""
    grid = np.linspace(0, 1, 2001) if grid is None else grid
    a, b = shape.topics(sem, np.asarray(tau, float)[None, :], grid)
    return float(weak_margin(np.ascontiguousarray(a))[0]), float(weak_margin(np.ascontiguousarray(b))[0])


def exhaustive_grid(shape: Shape, sem, step=0.01, fixed_ends=False, batch=20000, top=1, genuine=False):
    """Exhaustive search over tau in {0, step, ..., 1}^(n-1) (decimal grid), with the witness points on the
    0.01 grid (free triple, or (0, s, 1) if fixed_ends). Returns list of (margin, tau) of the `top` best."""
    k = shape.n - 1
    vals = np.round(np.arange(0, 1 + 1e-9, step), 10)
    m = len(vals)
    total = m ** k
    mf = margin_fixed_ends if fixed_ends else weak_margin
    best = []
    for start in range(0, total, batch):
        idx = np.arange(start, min(total, start + batch))
        T = np.empty((len(idx), k))
        r = idx.copy()
        for j in range(k - 1, -1, -1):
            T[:, j] = vals[r % m]
            r //= m
        sc = score(shape, sem, T, fixed_ends=fixed_ends, genuine=genuine)
        if top == 1:
            j = int(np.argmax(sc))
            if not best or sc[j] > best[0][0]:
                best = [(float(sc[j]), T[j].copy())]
        else:
            jj = np.argsort(-sc)[:top]
            best = sorted(best + [(float(sc[j]), T[j].copy()) for j in jj], key=lambda z: -z[0])[:top]
    return best


def score2(shape: Shape, sem, T, genuine=False):
    """(free-triple margin, (0,s,1) margin) on the 0.01 grid of s, for each row of T (genuine: see score)."""
    a, b = shape.topics(sem, T, GRID101)
    D = a - b
    mf, me = weak_margin(D), margin_fixed_ends(D)
    if genuine:
        nm = np.maximum(weak_margin(np.ascontiguousarray(a)), weak_margin(np.ascontiguousarray(b))) > 1e-12
        mf, me = np.where(nm, -1.0, mf), np.where(nm, -1.0, me)
    return mf, me


def _grid_iter(vals, k, batch=20000):
    m = len(vals)
    total = m ** k
    for start in range(0, total, batch):
        idx = np.arange(start, min(total, start + batch))
        T = np.empty((len(idx), k))
        r = idx.copy()
        for j in range(k - 1, -1, -1):
            T[:, j] = vals[r % m]
            r //= m
        yield T


def best_nice(shape: Shape, sem, raw_tau=None, genuine=False, n_seeds=6):
    """Best 2-decimal IS assignment for (free triple) and for ((0, s, 1) triple), witness points on the 0.01 grid.
    n = 3: exhaustive over the 0.01 grid. n >= 4: exhaustive over a coarse grid (0.05 for n = 4, 0.1 for n >= 5),
    then local refinement on the 0.01 grid from the best coarse points and from the rounded raw optimum
    (n = 4: repeated exhaustive 9^3 windows; n >= 5: coordinate hill climbing).
    Returns dict(free=(margin, tau), ends=(margin, tau), method=str)."""
    k = shape.n - 1
    if shape.n == 3:
        best = {"free": (-9.0, None), "ends": (-9.0, None)}
        for T in _grid_iter(np.round(np.arange(0, 1.0001, 0.01), 2), k):
            mf, me = score2(shape, sem, T, genuine)
            for key, m in (("free", mf), ("ends", me)):
                j = int(np.argmax(m))
                if m[j] > best[key][0]:
                    best[key] = (float(m[j]), np.round(T[j], 2))
        best["method"] = "exhaustive 0.01 grid"
        return best
    step = 0.05 if shape.n == 4 else 0.1
    vals = np.round(np.arange(0, 1.0001, step), 2)
    pools = {"free": [], "ends": []}
    for T in _grid_iter(vals, k):
        mf, me = score2(shape, sem, T, genuine)
        for key, m in (("free", mf), ("ends", me)):
            jj = np.argsort(-m)[:n_seeds]
            pools[key] = sorted(pools[key] + [(float(m[j]), T[j].copy()) for j in jj], key=lambda z: -z[0])[:n_seeds]
    best = {}
    for key in ("free", "ends"):
        seeds = [t for _, t in pools[key]]
        if raw_tau is not None:
            seeds.append(np.clip(np.round(np.asarray(raw_tau, float), 2), 0, 1))
        cur_best = (-9.0, None)
        for t in seeds:
            if shape.n == 4:
                t = np.round(t, 2)
                m_cur = float(score2(shape, sem, t[None, :], genuine)[0 if key == "free" else 1][0])
                for _ in range(30):
                    off = np.round(np.arange(-0.04, 0.0401, 0.01), 2)
                    W = np.array(list(itertools.product(off, repeat=k))) + t[None, :]
                    W = np.clip(np.round(W, 2), 0, 1)
                    sc = score2(shape, sem, W, genuine)[0 if key == "free" else 1]
                    j = int(np.argmax(sc))
                    if sc[j] > m_cur + 1e-15:
                        m_cur, t = float(sc[j]), W[j]
                    else:
                        break
            else:
                t, m_cur = nice_climb(shape, sem, t, fixed_ends=(key == "ends"), genuine=genuine)
            if m_cur > cur_best[0]:
                cur_best = (m_cur, np.round(t, 2))
        best[key] = cur_best
    best["method"] = (f"exhaustive {step} grid + local 0.01-grid refinement "
                      f"({'9^3 windows' if shape.n == 4 else 'hill climbing'}) from the best coarse points and the DE optimum")
    return best


def best_simple(shape: Shape, sem, genuine=False):
    """Exhaustive over tau in {0, 0.1, ..., 1}^(n-1) (one-decimal IS), witness points on the 0.01 grid.
    Returns dict(free=(margin, tau), ends=(margin, tau), method=str)."""
    k = shape.n - 1
    best = {"free": (-9.0, None), "ends": (-9.0, None)}
    for T in _grid_iter(np.round(np.arange(0, 1.0001, 0.1), 1), k):
        mf, me = score2(shape, sem, T, genuine)
        for key, m in (("free", mf), ("ends", me)):
            j = int(np.argmax(m))
            if m[j] > best[key][0]:
                best[key] = (float(m[j]), np.round(T[j], 1))
    best["method"] = "exhaustive 0.1 grid (one-decimal IS)"
    return best
