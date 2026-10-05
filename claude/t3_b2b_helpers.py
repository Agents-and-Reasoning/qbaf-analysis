"""Helpers for task T3, agent B2b (strong pseudo-nonmonotonic effects).  [Added by Claude]

Imports nmelib (not edited). Contents:
  * strong_margin / strong_points: strong-PNM margin of curves Delta(s) on a grid (batched).
  * EB chain model (brief section 2): x is a source, two attack chains x->a1->...->t and
    x->b1->...->t', each chain node with a constant co-attacker offset c >= 0.
  * Reduced shapes: x a source, a "core" of x-dependent arguments that are ancestors-or-self of
    t or t', plus constant source arguments attached to core arguments. Every acyclic QBAG with
    designated (x,t,t') reduces to one of these without increasing the number of arguments
    (see T3_B2b.md, Lemma R).
  * Differential evolution over initial strengths (vectorised, one process), continuous or on the
    2-decimal grid (integrality), and certification via nmelib.certify_strong_pnm.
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

SEM_SHORT = {"QuadraticEnergy": "QE", "DFQuAD": "DFQuAD", "SquaredDFQuAD": "SD-DFQuAD",
             "EulerBased": "EB", "EulerBasedTop": "EBT"}


# ----------------------------------------------------------------------------- margins
def strong_margin(D):
    """D: array (..., G) of Delta = sigma(t)-sigma(t') on an increasing grid of tau(x).
    Returns max over i<j<k and both sign patterns of min(sg*D_i, -sg*D_j, sg*D_k).
    Positive iff the grid shows a strong PNM; then it is the margin of the best grid triple."""
    best = None
    for sg in (1.0, -1.0):
        y = sg * D
        lm = np.maximum.accumulate(y, axis=-1)
        rm = np.flip(np.maximum.accumulate(np.flip(y, -1), axis=-1), -1)
        m = np.minimum(np.minimum(lm[..., :-2], -y[..., 1:-1]), rm[..., 2:]).max(-1)
        best = m if best is None else np.maximum(best, m)
    return best


def strong_points(D, xs):
    """Best grid triple (s1,s2,s3) and its margin for a single curve D (G,)."""
    best = (-np.inf, None)
    for sg in (1.0, -1.0):
        y = sg * D
        lm = np.maximum.accumulate(y)
        rm = np.maximum.accumulate(y[::-1])[::-1]
        m = np.minimum(np.minimum(lm[:-2], -y[1:-1]), rm[2:])
        j = int(np.argmax(m)) + 1
        if m[j - 1] > best[0]:
            i = int(np.argmax(y[:j]))
            k = j + 1 + int(np.argmax(y[j + 1:]))
            best = (float(m[j - 1]), (float(xs[i]), float(xs[j]), float(xs[k])))
    return best


def weak_margin(D):
    """Turn margin of D (weak PNM in the derivative-free sense): max over i<j<k of
    min(D_j-D_i, D_j-D_k) or min(D_i-D_j, D_k-D_j)."""
    best = None
    for sg in (1.0, -1.0):
        y = sg * D
        lmin = np.minimum.accumulate(y, axis=-1)
        rmin = np.flip(np.minimum.accumulate(np.flip(y, -1), axis=-1), -1)
        m = np.minimum(y[..., 1:-1] - lmin[..., :-2], y[..., 1:-1] - rmin[..., 2:]).max(-1)
        best = m if best is None else np.maximum(best, m)
    return best


# ----------------------------------------------------------------------------- EB chain model
def eb_phi(u, w, c):
    """EB final strength of an argument with IS w, one x-dependent attacker of FS u and constant
    co-attackers of total FS c (attack-only): 1-(1-w^2)/(1+w e^{-c-u})."""
    return 1.0 - (1.0 - w * w) / (1.0 + w * np.exp(-c - u))


def eb_chain(u, ws, cs):
    for w, c in zip(ws, cs):
        u = eb_phi(u, w, c)
    return u


def chain_qbag(ws_a, cs_a, ws_b, cs_b, prefix=(), x_tau=0.5, share=None):
    """Realise the chain model as a QBAG. Branch A ends in t, branch B in t'. A constant offset c>0
    is realised by ceil(c) source co-attackers with IS c/ceil(c) each. `prefix` = list of (w,c) for
    the arguments between x and the branch point. Returns (QBAG, x, t, t')."""
    tau, att = {"x": x_tau}, []

    def add_chain(names, ws, cs, start):
        prev = start
        for nm, w, c in zip(names, ws, cs):
            tau[nm] = float(w)
            att.append((prev, nm))
            if c > 0:
                m = int(math.ceil(c - 1e-12))
                for j in range(m):
                    z = f"z_{nm}" if m == 1 else f"z{j + 1}_{nm}"
                    tau[z] = float(c) / m
                    att.append((z, nm))
            prev = nm
        return prev

    b = add_chain([f"p{i + 1}" for i in range(len(prefix))], [w for w, _ in prefix],
                  [c for _, c in prefix], "x")
    na = [f"a{i + 1}" for i in range(len(ws_a) - 1)] + ["t"]
    nb = [f"b{i + 1}" for i in range(len(ws_b) - 1)] + ["t'"]
    add_chain(na, ws_a, cs_a, b)
    add_chain(nb, ws_b, cs_b, b)
    return L.QBAG(tau, att=att), "x", "t", "t'"


# ----------------------------------------------------------------------------- reduced shapes
class Shape:
    """Reduced shape. Core args 0..k-1 (0 = x), core edges (i, j, pol) with pol 'a'/'s',
    t, t2 core indices, sources: tuple of frozensets of (core index, pol)."""

    def __init__(self, k, edges, t, t2, sources):
        self.k, self.edges, self.t, self.t2 = k, tuple(sorted(edges)), t, t2
        self.sources = tuple(sorted(tuple(sorted(s)) for s in sources))
        self.n = k + len(self.sources)

    def names(self):
        core = ["x"] + [f"c{i}" for i in range(1, self.k)]
        core[self.t], core[self.t2] = "t", "t'"
        return core, [f"z{i + 1}" for i in range(len(self.sources))]

    def qbag(self, tau=None):
        core, src = self.names()
        att, sup = [], []
        for i, j, p in self.edges:
            (att if p == "a" else sup).append((core[i], core[j]))
        for z, s in zip(src, self.sources):
            for j, p in s:
                (att if p == "a" else sup).append((z, core[j]))
        tau = tau or {}
        return L.QBAG({a: tau.get(a, 0.5) for a in core + src}, att=att, sup=sup)

    def free(self):
        core, src = self.names()
        return core[1:] + src

    def key(self):
        return json.dumps([self.k, self.edges, self.t, self.t2, self.sources])

    def describe(self):
        G = self.qbag()
        return "att=" + ",".join(f"{a}>{b}" for a, b in G.att) + (
            " sup=" + ",".join(f"{a}>{b}" for a, b in G.sup) if G.sup else "")


def _canon(k, edges, t, t2, sources):
    """Canonical key under relabelling of core args 1..k-1 and swapping t <-> t'."""
    best = None
    for perm in itertools.permutations(range(1, k)):
        mp_ = {0: 0, **{i + 1: perm[i] for i in range(k - 1)}}
        e = tuple(sorted((mp_[i], mp_[j], p) for i, j, p in edges))
        s = tuple(sorted(tuple(sorted((mp_[j], p) for j, p in src)) for src in sources))
        for a, b in ((t, t2), (t2, t)):
            cand = (e, mp_[a], mp_[b], s)
            if best is None or cand < best:
                best = cand
    return best


def _reach(k, edges):
    succ = {i: [] for i in range(k)}
    for i, j, _ in edges:
        succ[i].append(j)
    desc = {}
    for i in reversed(range(k)):
        d = {i}
        for j in succ[i]:
            d |= desc[j]
        desc[i] = d
    return desc


def core_dags(k, polarity, multitree):
    """Cores with k args: 0 = x unique source, args in topological order, each arg i>=1 with a
    nonempty set of core parents. polarity in {'a','s','both'}. Yields (edges, t, t2) with
    sinks within {t,t2} and every arg an ancestor-or-self of t or t2."""
    pols = ["a", "s"] if polarity == "both" else [polarity]
    parent_choices = []
    for i in range(1, k):
        opts = []
        for r in range(1, i + 1):
            for ps in itertools.combinations(range(i), r):
                for pp in itertools.product(pols, repeat=r):
                    opts.append(tuple((p, i, q) for p, q in zip(ps, pp)))
        parent_choices.append(opts)
    for combo in itertools.product(*parent_choices):
        edges = [e for grp in combo for e in grp]
        desc = _reach(k, edges)
        if multitree:
            # unique paths: count paths from each node
            ok = True
            cnt = np.zeros((k, k), dtype=int)
            for i in range(k):
                cnt[i, i] = 1
            for i in reversed(range(k)):
                for a, b, _ in edges:
                    if a == i:
                        cnt[i] += cnt[b]
            for i in range(k):
                for j in range(k):
                    if i != j and cnt[i, j] > 1:
                        ok = False
            if not ok:
                continue
        sinks = [i for i in range(k) if desc[i] == {i}]
        if len(sinks) > 2:
            continue
        for t, t2 in itertools.combinations(range(1, k), 2):
            if not set(sinks) <= {t, t2}:
                continue
            if all(t in desc[i] or t2 in desc[i] for i in range(k)):
                yield edges, t, t2


def reduced_shapes(n_max, polarity, multitree, n_min=3, x_reaches_both=True, max_sources=None):
    """All reduced shapes up to isomorphism with n_min <= n <= n_max arguments."""
    pols = ["a", "s"] if polarity == "both" else [polarity]
    seen, out = set(), []
    for k in range(3, n_max + 1):
        for edges, t, t2 in core_dags(k, polarity, multitree):
            desc = _reach(k, edges)
            nodes = list(range(1, k))
            att_opts = []
            for r in range(1, k):
                for S in itertools.combinations(nodes, r):
                    if multitree and any(b in desc[a] for a in S for b in S if a != b):
                        continue
                    if multitree:  # two attachment args with a common descendant -> two paths
                        if any(desc[a] & desc[b] for a, b in itertools.combinations(S, 2)):
                            continue
                    for pp in itertools.product(pols, repeat=r):
                        att_opts.append(frozenset(zip(S, pp)))
            m_max = n_max - k if max_sources is None else min(n_max - k, max_sources)
            for m in range(0, m_max + 1):
                if k + m < n_min:
                    continue
                for srcs in itertools.combinations_with_replacement(range(len(att_opts)), m):
                    sources = [att_opts[i] for i in srcs]
                    key = _canon(k, edges, t, t2, sources)
                    if key in seen:
                        continue
                    seen.add(key)
                    out.append(Shape(k, key[0], key[1], key[2], key[3]))
    return out


def mt_branches(shape):
    """For a reduced multitree shape: (r, p, q, A, B) with r = length of the common prefix x..b,
    p, q = lengths of b..t and b..t' (in edges), A, B = lists of core indices of the two branches
    after b (first element = child of b)."""
    par = {}
    for i, j, _ in shape.edges:
        assert j not in par, "core argument with two core parents: not a multitree core"
        par[j] = i

    def path(v):
        out = [v]
        while out[-1] != 0:
            out.append(par[out[-1]])
        return out[::-1]
    pt, pt2 = path(shape.t), path(shape.t2)
    r = 0
    while r + 1 < min(len(pt), len(pt2)) and pt[r + 1] == pt2[r + 1]:
        r += 1
    return r, len(pt) - 1 - r, len(pt2) - 1 - r, pt[r + 1:], pt2[r + 1:]


def classify_mt(shape, sem, pol):
    """Lemma that excludes strong PNM in a reduced one-polarity multitree shape (pol 'a' or 's'), or None.
    P parity (attack-only); N nested topics (QE, SD-DFQuAD, EB, EBT); D1 depth one (EB, SD-DFQuAD; EBT and
    QE only without co-parents of t, t'); T EBT depth one, attack, one-sided or shared co-attackers;
    S2, S3 SD-DFQuAD attack; S4 SD-DFQuAD support, branches {1,2} without co-supporters after b."""
    if pol == "a":
        return classify_aomt(shape, sem)
    r, p, q, A, B = mt_branches(shape)
    src_of = lambda v: frozenset(i for i, s in enumerate(shape.sources) if any(j == v for j, _ in s))
    if sem == "DFQuAD":
        return "C1"
    if p == 0 or q == 0:
        return "N"
    if p == 1 and q == 1:
        if sem in ("EulerBased", "SquaredDFQuAD"):
            return "D1"
        if not src_of(A[0]) and not src_of(B[0]):
            return "D1" if sem == "EulerBasedTop" else "Q1"
        return None
    if sem == "SquaredDFQuAD" and {p, q} == {1, 2} and not any(src_of(v) for v in A + B):
        return "S4"
    if sem == "SquaredDFQuAD" and p == 2 and q == 2 and src_of(A[0]) == src_of(B[0]):
        return "S2"
    return None


def classify_aomt(shape, sem):
    """Lemma that excludes strong PNM in a reduced attack-only multitree shape, or None.
    N: nested topics (EB, SD-DFQuAD); P: parity (all five); D1: both topics children of the branch
    point (EB, SD-DFQuAD); S2: SD-DFQuAD, p = q = 2 and the two first-level arguments have the same
    set of constant co-attackers."""
    r, p, q, A, B = mt_branches(shape)
    src_of = lambda v: frozenset(i for i, s in enumerate(shape.sources) if any(j == v for j, _ in s))
    if sem == "DFQuAD":
        return "C1"
    if (p - q) % 2:
        return "P"
    if p == 0 or q == 0:
        return "N"
    if sem == "QuadraticEnergy":
        if p == 1 and q == 1 and not src_of(A[0]) and not src_of(B[0]):
            return "Q1"
        return None
    if sem == "EulerBasedTop":
        if p == 1 and q == 1:
            sa, sb = src_of(A[0]), src_of(B[0])
            if not sa or not sb or sa == sb:
                return "T"
        return None
    if p == 1 and q == 1:
        return "D1"
    if sem == "SquaredDFQuAD" and p == 2 and q == 2:
        if src_of(A[0]) == src_of(B[0]):
            return "S2"
    if sem == "SquaredDFQuAD" and {p, q} == {1, 3}:
        if not any(src_of(v) for v in A + B):
            return "S3"
    return None


def reduce_qbag(G, sem, x, t, t2, s_ref=0.5):
    """Lemma R: the reduced QBAG of (G, x, t, t2). Keeps the core (args reachable from x that are
    ancestors-or-self of t or t2) with its internal edges, drops all edges into x, and turns every
    constant (not x-dependent) parent of a core argument other than x into a source whose IS is its
    FS in G. Everything else is deleted. Returns (canonical Shape, reduced QBAG)."""
    import networkx as nx
    D = nx.DiGraph()
    D.add_nodes_from(G.args)
    D.add_edges_from(G.att + G.sup)
    anc = nx.ancestors(D, t) | {t} | nx.ancestors(D, t2) | {t2}
    xdep = (nx.descendants(D, x) | {x}) & anc
    pol = {**{e: "a" for e in G.att}, **{e: "s" for e in G.sup}}
    core = [n for n in G.order if n in xdep]
    assert core[0] == x
    cidx = {n: i for i, n in enumerate(core)}
    edges = [(cidx[u], cidx[v], pol[(u, v)]) for (u, v) in pol if u in xdep and v in xdep and v != x]
    consts = [u for u in G.order if u not in xdep and any(
        (u, v) in pol and v in xdep and v != x for v in core)]
    fs = G.fs_mp(sem, x, s_ref, dps=30)
    sources = [frozenset((cidx[v], pol[(u, v)]) for v in core if (u, v) in pol and v != x)
               for u in consts]
    key = _canon(len(core), edges, cidx[t], cidx[t2], sources)
    tau = {n: G.tau[n] for n in core}
    tau.update({u: float(fs[u]) for u in consts})
    att = [(u, v) for (u, v), p in pol.items() if p == "a" and v in xdep and v != x and
           (u in xdep or u in consts)]
    sup = [(u, v) for (u, v), p in pol.items() if p == "s" and v in xdep and v != x and
           (u in xdep or u in consts)]
    return Shape(len(core), key[0], key[1], key[2], key[3]), L.QBAG(tau, att=att, sup=sup)


# ----------------------------------------------------------------------------- DE over IS
class Objective:
    """Vectorised objective for scipy DE: X has shape (D, S) (free IS values; or integers 0..100
    when scale=100). mode 'margin' returns -margin; 'ratio' returns -margin/max|Delta|."""

    def __init__(self, G, sem, x, t, t2, free, grid, mode="margin", scale=1.0, fixed=None):
        self.G, self.sem, self.x, self.t, self.t2 = G, sem, x, t, t2
        self.free, self.grid, self.mode, self.scale = free, np.asarray(grid), mode, scale
        self.fixed = fixed or {}
        self.nev = 0

    def delta(self, X):
        X = np.atleast_2d(np.asarray(X, dtype=float))
        if X.shape[0] != len(self.free):
            X = X.T
        tau = {a: (X[i] / self.scale)[:, None] for i, a in enumerate(self.free)}
        tau.update({a: v for a, v in self.fixed.items()})
        sig = self.G.sweep(self.sem, self.x, self.grid, tau=tau)
        D = sig[self.t] - sig[self.t2]
        return np.broadcast_to(D, (X.shape[1], len(self.grid)))

    def __call__(self, X):
        D = self.delta(X)
        self.nev += D.shape[0]
        m = strong_margin(D)
        if self.mode == "ratio":
            sc = np.abs(D).max(-1)
            r = np.where(sc > 1e-11, m / np.maximum(sc, 1e-300), -1.0)
            return -r
        return -m


def de_run(G, sem, x, t, t2, free, grid, mode="margin", nice=False, seed=0, maxiter=300,
           popsize=20, init=None, bounds=None, fixed=None, tol=0.0, mutation=(0.5, 1.0),
           recombination=0.7):
    from scipy.optimize import differential_evolution
    scale = 100.0 if nice else 1.0
    obj = Objective(G, sem, x, t, t2, free, grid, mode, scale, fixed)
    if bounds is None:
        bounds = [(0, 100)] * len(free) if nice else [(0.0, 1.0)] * len(free)
    kw = dict(bounds=bounds, seed=seed, maxiter=maxiter, popsize=popsize, polish=False, tol=tol,
              vectorized=True, updating="deferred", mutation=mutation,
              recombination=recombination)
    if nice:
        kw["integrality"] = [True] * len(free)
    if init is not None:
        kw["init"] = init
    res = differential_evolution(obj, **kw)
    xbest = res.x / scale
    return {"x": xbest, "val": -float(res.fun), "nev": obj.nev, "nit": int(res.nit)}


# ----------------------------------------------------------------------------- certification
def refine_points(G, sem, x, t, t2, n=4001, nice=False):
    """Best grid triple on a fine grid (or the 0.01 grid if nice)."""
    xs = np.linspace(0, 1, 101 if nice else n)
    sig = G.sweep(sem, x, xs)
    D = sig[t] - sig[t2]
    return strong_points(D, xs)


def certify(G, sem, x, t, t2, pts, dps=60):
    pts = [float(p) for p in pts]
    c = L.certify_strong_pnm(G, sem, x, t, t2, pts, dps=dps)
    return c


def round_pts(pts):
    return [round(float(p), 2) for p in pts]


def witness_record(rid, G, sem, x, t, t2, pts, cert, paper_ref="", notes="", cells=None,
                   agent="B2b"):
    tau = {a: float(v) for a, v in G.tau.items()}
    nice = all(abs(round(v, 2) - v) < 1e-12 for v in tau.values()) and all(
        abs(round(p, 2) - p) < 1e-12 for p in pts)
    paths = G.path_parities()
    reach_both = (x, t) in paths and (x, t2) in paths
    return {"id": rid, "semantics": sem, "effect": "strongPNM",
            "graph": {"tau": tau, "att": [list(e) for e in G.att], "sup": [list(e) for e in G.sup]},
            "x": x, "t": t, "t2": t2, "points": [float(p) for p in pts],
            "margin_mp": float(cert["margin_mp"]), "margin_qbafpy": float(cert["margin_qbafpy"]),
            "topology": G.topology(), "paper_ref": paper_ref, "notes": notes,
            "n_args": len(G.args), "x_reaches_both": bool(reach_both), "also_strong": None,
            "nice": bool(nice), "cells": cells or [], "agent": agent}


def cells_for(G, sem, effect="strongPNM", reach_both=True):
    """Table-1 rows a witness backs (narrower classes back wider rows)."""
    top = G.topology()
    s = SEM_SHORT[sem]
    rows = ["gen"]
    if top["attack_only"]:
        rows.append("AO")
    if top["support_only"]:
        rows.append("SO")
    if top["consistent_polarity"] and reach_both:
        rows.append("CP")
    if top["multitree"] and reach_both:
        rows.append("MT")
        if top["attack_only"]:
            rows.append("AOMT")
        if top["support_only"]:
            rows.append("SOMT")
    return [f"{effect}/{r}/{s}" for r in rows]


def save_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=float)


def load_json(path):
    with open(path) as f:
        return json.load(f)


NOISE = 1e-9   # grid margins below this are treated as floating-point noise (never reported)


def nice_polish(G, sem, x, t, t2, free, tau0, max_rounds=200, radius=(1, 2, 3), seed=0,
                n_random=400):
    """Hill-climb on the 2-decimal grid: IS values in {0,...,100}/100, margin on the 0.01 grid of
    tau(x). Moves: every single coordinate by +-r (r in radius), every pair by +-1; then random
    perturbations. Returns (margin, tau dict)."""
    rng = np.random.default_rng(seed)
    grid = np.linspace(0, 1, 101)
    obj = Objective(G, sem, x, t, t2, free, grid, "margin", scale=100.0)
    cur = np.clip(np.round(np.asarray(tau0, dtype=float) * 100), 0, 100)
    best = -float(obj(cur[:, None])[0])
    d = len(free)
    for _ in range(max_rounds):
        moves = []
        for i in range(d):
            for r in radius:
                for sg in (1, -1):
                    m = np.zeros(d)
                    m[i] = sg * r
                    moves.append(m)
        for i, j in itertools.combinations(range(d), 2):
            for si in (1, -1):
                for sj in (1, -1):
                    m = np.zeros(d)
                    m[i], m[j] = si, sj
                    moves.append(m)
        cand = np.clip(cur[None, :] + np.array(moves), 0, 100)
        vals = -obj(cand.T)
        k = int(np.argmax(vals))
        if vals[k] > best + 1e-15:
            best, cur = float(vals[k]), cand[k]
            continue
        # random kicks
        cand = np.clip(cur[None, :] + rng.integers(-4, 5, size=(n_random, d)), 0, 100)
        vals = -obj(cand.T)
        k = int(np.argmax(vals))
        if vals[k] > best + 1e-15:
            best, cur = float(vals[k]), cand[k]
            continue
        break
    return best, {a: float(cur[i]) / 100 for i, a in enumerate(free)}


def raw_polish(G, sem, x, t, t2, free, tau0, n=2001, maxiter=4000):
    """Nelder-Mead on the margin over a fine grid of tau(x); IS clipped to [0,1]."""
    from scipy.optimize import minimize
    grid = np.linspace(0, 1, n)
    obj = Objective(G, sem, x, t, t2, free, grid, "margin")
    f = lambda z: float(obj(np.clip(z, 0, 1)[:, None])[0])
    x0 = np.asarray(tau0, dtype=float)
    res = minimize(f, x0, method="Nelder-Mead", options=dict(maxiter=maxiter, xatol=1e-10,
                                                              fatol=1e-15))
    z = np.clip(res.x, 0, 1)
    if f(z) > f(x0):
        z = x0
    return -f(z), {a: float(z[i]) for i, a in enumerate(free)}


def summarize_shapes(path):
    """Per n: number of shapes, number with a found witness (best grid margin > NOISE), best margin,
    best nice margin, total evaluations. Returns (rows, data)."""
    d = load_json(path)
    rows = {}
    for r in d["shapes"]:
        n = r["n"]
        e = rows.setdefault(n, {"n": n, "shapes": 0, "found": 0, "found_nice": 0, "best": -1.0,
                                "best_nice": -1.0, "evals": 0, "best_desc": None,
                                "best_nice_desc": None})
        e["shapes"] += 1
        e["evals"] += r["n_evals"]
        m = max(r["margin_best"], r["rand_best"])
        if m > NOISE:
            e["found"] += 1
        if r["nice_best"] > NOISE:
            e["found_nice"] += 1
        if m > e["best"]:
            e["best"], e["best_desc"] = m, r["desc"]
        if r["nice_best"] > e["best_nice"]:
            e["best_nice"], e["best_nice_desc"] = r["nice_best"], r["desc"]
    return [rows[n] for n in sorted(rows)], d


class Timer:
    def __init__(self):
        self.t0 = time.time()

    def __call__(self):
        return time.time() - self.t0
