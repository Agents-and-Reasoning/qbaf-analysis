"""Shared toolkit for the (pseudo-)nonmonotonic effects analysis.  [Added by Claude]

Acyclic QBAGs only. Five modular semantics, as implemented in QBAF-Py:

    name             aggregation  influence
    DFQuAD           product      linear(1)
    SquaredDFQuAD    product      1-max(1)
    QuadraticEnergy  sum          2-max(1)
    EulerBased       sum          euler
    EulerBasedTop    top          euler

Layers:
  * `QBAG`: graph + initial strengths, with topology predicates.
  * `QBAG.sweep`: vectorised numpy evaluation over a grid of tau(x), and
    optionally a batch of tau assignments, for searches.
  * `QBAG.fs_mp`: scalar mpmath evaluation at arbitrary precision, for certification.
  * `qbafpy_fs`: evaluation by the reference C library QBAF-Py.
  * Effect detectors on curves (`find_nm`, `find_weak_pnm`, `find_strong_pnm`)
    return witness points `s1 < s2 < s3`; `certify_*` re-checks them in mpmath
    and in QBAF-Py and reports margins.

Effects are detected by finite differences on the curve s -> sigma(t) where
tau(x) = s. Nonmonotonic effect <=> the curve is not monotone, i.e. there are
s1<s2<s3 with sigma(s2) strictly above or below both neighbours. Under
differentiability this is exactly a sign change of Ctrb (mean value theorem);
weak PNM is the same for Delta = sigma(t) - sigma(t'); strong PNM is a sign
pattern +,-,+ (or -,+,-) of Delta at s1<s2<s3.
"""
from __future__ import annotations

import itertools
import math
import random
from dataclasses import dataclass, field

import mpmath as mp
import numpy as np

SEMANTICS = ["QuadraticEnergy", "DFQuAD", "SquaredDFQuAD", "EulerBased", "EulerBasedTop"]
QBAFPY_NAME = {s: f"{s}_model" for s in SEMANTICS}
AGG = {"QuadraticEnergy": "sum", "DFQuAD": "product", "SquaredDFQuAD": "product",
       "EulerBased": "sum", "EulerBasedTop": "top"}
INF = {"QuadraticEnergy": ("pmax", 2), "DFQuAD": ("linear", 1), "SquaredDFQuAD": ("pmax", 1),
       "EulerBased": ("euler", None), "EulerBasedTop": ("euler", None)}


# ----------------------------------------------------------------------------- numpy
def _agg_np(kind, A, S, like):
    if kind == "sum":
        return (sum(S) if S else 0.0) - (sum(A) if A else 0.0) + 0 * like
    if kind == "product":
        pa = np.prod([1.0 - a for a in A], axis=0) if A else 1.0
        ps = np.prod([1.0 - s for s in S], axis=0) if S else 1.0
        return pa - ps + 0 * like
    if kind == "top":
        ms = np.max(S, axis=0) if S else 0.0
        ma = np.max(A, axis=0) if A else 0.0
        return ms - ma + 0 * like
    raise ValueError(kind)


def _inf_np(kind, p, w, a):
    if kind == "linear":
        return w - w * np.maximum(0.0, -a) + (1.0 - w) * np.maximum(0.0, a)
    if kind == "pmax":
        def h(z):
            m = np.maximum(0.0, z) ** p
            return m / (1.0 + m)
        return w - w * h(-a) + (1.0 - w) * h(a)
    if kind == "euler":
        return 1.0 - (1.0 - w * w) / (1.0 + w * np.exp(a))
    raise ValueError(kind)


# ----------------------------------------------------------------------------- mpmath
def _agg_mp(kind, A, S):
    if kind == "sum":
        return mp.fsum(S) - mp.fsum(A)
    if kind == "product":
        pa = mp.fprod([1 - a for a in A]) if A else mp.mpf(1)
        ps = mp.fprod([1 - s for s in S]) if S else mp.mpf(1)
        return pa - ps
    if kind == "top":
        return (max(S) if S else mp.mpf(0)) - (max(A) if A else mp.mpf(0))
    raise ValueError(kind)


def _inf_mp(kind, p, w, a):
    if kind == "linear":
        return w - w * max(mp.mpf(0), -a) + (1 - w) * max(mp.mpf(0), a)
    if kind == "pmax":
        def h(z):
            m = max(mp.mpf(0), z) ** p
            return m / (1 + m)
        return w - w * h(-a) + (1 - w) * h(a)
    if kind == "euler":
        return 1 - (1 - w * w) / (1 + w * mp.e ** a)
    raise ValueError(kind)


# ----------------------------------------------------------------------------- graph
@dataclass
class QBAG:
    tau: dict                      # arg -> initial strength (float, or str for exact decimals)
    att: list = field(default_factory=list)   # [(src, tgt)]
    sup: list = field(default_factory=list)

    def __post_init__(self):
        self.args = list(self.tau)
        # duplicates are dropped (order kept), as QBAF-Py stores relations as sets  [T1]
        self.att = list(dict.fromkeys(tuple(e) for e in self.att))
        self.sup = list(dict.fromkeys(tuple(e) for e in self.sup))
        assert not set(self.att) & set(self.sup), "Att and Supp must be disjoint"
        for s, t in self.att + self.sup:
            assert s in self.tau and t in self.tau, (s, t)
        self.parA = {n: [s for s, t in self.att if t == n] for n in self.args}
        self.parS = {n: [s for s, t in self.sup if t == n] for n in self.args}
        self.order = self._topo()

    # -- structure
    def _topo(self):
        indeg = {a: 0 for a in self.args}
        for _, t in self.att + self.sup:
            indeg[t] += 1
        q = [a for a in self.args if indeg[a] == 0]
        order = []
        while q:
            n = q.pop(0)
            order.append(n)
            for s, t in self.att + self.sup:
                if s == n:
                    indeg[t] -= 1
                    if indeg[t] == 0:
                        q.append(t)
        if len(order) != len(self.args):
            raise ValueError("graph is cyclic")
        return order

    def path_parities(self):
        """count[(u, v)] = (#even paths, #odd paths) from u to v, for u != v."""
        succ = {n: [] for n in self.args}
        for s, t in self.att:
            succ[s].append((t, 1))
        for s, t in self.sup:
            succ[s].append((t, 0))
        cnt = {}
        for u in self.args:
            c = {n: [0, 0] for n in self.args}
            c[u][0] = 1
            for n in self.order[self.order.index(u):]:
                for m, par in succ[n]:
                    c[m][par] += c[n][0]
                    c[m][1 - par] += c[n][1]
            for v in self.args:
                if v != u and (c[v][0] or c[v][1]):
                    cnt[(u, v)] = tuple(c[v])
        return cnt

    def is_attack_only(self):
        return not self.sup

    def is_support_only(self):
        return not self.att

    def is_multitree(self):
        return all(e + o <= 1 for e, o in self.path_parities().values())

    def is_consistent_polarity(self):
        return all(e == 0 or o == 0 for e, o in self.path_parities().values())

    def topology(self):
        return {"attack_only": self.is_attack_only(), "support_only": self.is_support_only(),
                "multitree": self.is_multitree(), "consistent_polarity": self.is_consistent_polarity()}

    # -- evaluation
    def sweep(self, sem, x, grid, tau=None):
        """Vectorised FS. `tau` overrides (values may be arrays of shape (B,1)); tau(x)=grid.
        Returns dict arg -> array broadcast to (B, G) or (G,)."""
        kind_a = AGG[sem]
        kind_i, p = INF[sem]
        tau = {**self.tau, **(tau or {})}
        grid = np.asarray(grid, dtype=float)
        # common shape, so that batched (B,1) strengths and the (G,) grid mix in aggregations  [T1 fix]
        zero = np.zeros(np.broadcast_shapes(grid.shape, *[np.shape(tau[n]) for n in self.args if n != x]))
        sig = {}
        for n in self.order:
            w = grid if n == x else np.asarray(tau[n], dtype=float)
            agg = _agg_np(kind_a, [sig[q] for q in self.parA[n]], [sig[q] for q in self.parS[n]], 0 * w)
            sig[n] = _inf_np(kind_i, p, w + zero, agg) + zero
        return sig

    def fs_mp(self, sem, x=None, s=None, tau=None, dps=60):
        """Scalar FS in mpmath at `dps` digits; tau(x)=s if given. Strengths given as str stay exact."""
        kind_a = AGG[sem]
        kind_i, p = INF[sem]
        tau = {**self.tau, **(tau or {})}
        with mp.workdps(dps):
            sig = {}
            for n in self.order:
                w = mp.mpf(str(s) if (n == x and s is not None) else str(tau[n]))
                agg = _agg_mp(kind_a, [sig[q] for q in self.parA[n]], [sig[q] for q in self.parS[n]])
                sig[n] = _inf_mp(kind_i, p, w, agg)
            return sig


def qbafpy_fs(G: QBAG, sem, x=None, s=None, tau=None):
    from qbaf import QBAFramework
    t = {**G.tau, **(tau or {})}
    if x is not None and s is not None:
        t[x] = s
    f = QBAFramework(G.args, [float(t[n]) for n in G.args], list(G.att), list(G.sup),
                     semantics=QBAFPY_NAME[sem])
    return {n: f.final_strengths[n] for n in G.args}


# ----------------------------------------------------------------------------- gradient contribution  [T1]
def ctrb_mp(G: QBAG, sem, x, t, s, h="1e-30", dps=60):
    """Ctrb^d_t(x) at tau(x)=s (Def. 3.1 of the journal draft), as one-sided difference
    quotients with step h in mpmath: returns (left, right); None where s-h<0 or s+h>1.
    Away from kinks both agree with the derivative up to O(h)."""
    with mp.workdps(dps):
        s, h = mp.mpf(str(s)), mp.mpf(h)
        f = lambda u: G.fs_mp(sem, x, u, dps=dps)[t]
        f0 = f(s)
        left = (f0 - f(s - h)) / h if s - h >= 0 else None
        right = (f(s + h) - f0) / h if s + h <= 1 else None
        return left, right


def qbafpy_ctrb(G: QBAG, sem, x, t, s):
    """Ctrb^d_t(x) at tau(x)=s as computed by QBAF-Py's own `determine_gradient_ctrb`
    (forward difference, eps ~1.5e-8; backward at s=1)."""
    from qbaf import QBAFramework
    from qbaf_ctrbs.gradient import determine_gradient_ctrb
    t_ = {**G.tau, x: s}
    f = QBAFramework(G.args, [float(t_[n]) for n in G.args], list(G.att), list(G.sup),
                     semantics=QBAFPY_NAME[sem])
    return determine_gradient_ctrb(t, x, f)


# ----------------------------------------------------------------------------- detectors
def _three_points(y, xs, tol):
    """Return (s1,s2,s3) with y(s2) strictly above or below both y(s1), y(s3) by > tol, else None."""
    y = np.asarray(y)
    i_max, i_min = int(np.argmax(y)), int(np.argmin(y))
    for i in (i_max, i_min):
        if 0 < i < len(y) - 1:
            l = int(np.argmin(y[:i])) if i == i_max else int(np.argmax(y[:i]))
            r = i + 1 + (int(np.argmin(y[i + 1:])) if i == i_max else int(np.argmax(y[i + 1:])))
            if min(abs(y[i] - y[l]), abs(y[i] - y[r])) > tol:
                return float(xs[l]), float(xs[i]), float(xs[r])
    return None


def find_nm(G, sem, x, t, n=2001, tol=1e-12):
    xs = np.linspace(0, 1, n)
    return _three_points(G.sweep(sem, x, xs)[t], xs, tol)


def find_weak_pnm(G, sem, x, t, t2, n=2001, tol=1e-12):
    xs = np.linspace(0, 1, n)
    sig = G.sweep(sem, x, xs)
    return _three_points(sig[t] - sig[t2], xs, tol)


def find_strong_pnm(G, sem, x, t, t2, n=2001, tol=1e-12):
    """Delta = sigma(t)-sigma(t') with sign pattern +,-,+ or -,+,- on s1<s2<s3."""
    xs = np.linspace(0, 1, n)
    sig = G.sweep(sem, x, xs)
    d = sig[t] - sig[t2]
    for sgn in (1, -1):
        pos = np.where(sgn * d > tol)[0]
        neg = np.where(-sgn * d > tol)[0]
        if len(pos) and len(neg):
            mid = neg[(neg > pos.min()) & (neg < pos.max())]
            if len(mid):
                j = int(mid[np.argmax(-sgn * d[mid])])
                l = int(pos[pos < j][np.argmax(sgn * d[pos[pos < j]])])
                r = int(pos[pos > j][np.argmax(sgn * d[pos[pos > j]])])
                return float(xs[l]), float(xs[j]), float(xs[r])
    return None


# ----------------------------------------------------------------------------- certification
def _vals(G, sem, x, pts, targets, dps):
    mpv = [[G.fs_mp(sem, x, s, dps=dps)[t] for t in targets] for s in pts]
    lib = [[qbafpy_fs(G, sem, x, s)[t] for t in targets] for s in pts]
    return mpv, lib


def certify_nm(G, sem, x, t, pts, dps=60):
    """Exact-ish check of a nonmonotonic witness. Returns dict with margin (>0 means certified)."""
    (a,), (b,), (c,) = _vals(G, sem, x, pts, [t], dps)[0]
    margin = min(b - a, b - c) if b > a else min(a - b, c - b)
    lib = [v[0] for v in _vals(G, sem, x, pts, [t], dps)[1]]
    lib_margin = min(lib[1] - lib[0], lib[1] - lib[2]) if lib[1] > lib[0] else min(lib[0] - lib[1], lib[2] - lib[1])
    return {"points": pts, "fs_mp": [mp.nstr(v, 15) for v in (a, b, c)],
            "margin_mp": float(margin), "margin_qbafpy": lib_margin,
            "certified": margin > 0 and lib_margin > 0}


def certify_weak_pnm(G, sem, x, t, t2, pts, dps=60):
    mpv, lib = _vals(G, sem, x, pts, [t, t2], dps)
    d = [u - v for u, v in mpv]
    dl = [u - v for u, v in lib]
    m = min(d[1] - d[0], d[1] - d[2]) if d[1] > d[0] else min(d[0] - d[1], d[2] - d[1])
    ml = min(dl[1] - dl[0], dl[1] - dl[2]) if dl[1] > dl[0] else min(dl[0] - dl[1], dl[2] - dl[1])
    return {"points": pts, "delta_mp": [mp.nstr(v, 15) for v in d], "margin_mp": float(m),
            "margin_qbafpy": ml, "certified": m > 0 and ml > 0}


def certify_strong_pnm(G, sem, x, t, t2, pts, dps=60):
    mpv, lib = _vals(G, sem, x, pts, [t, t2], dps)
    d = [u - v for u, v in mpv]
    dl = [u - v for u, v in lib]
    sgn = 1 if d[0] > 0 else -1
    m = min(sgn * d[0], -sgn * d[1], sgn * d[2])
    ml = min(sgn * dl[0], -sgn * dl[1], sgn * dl[2])
    return {"points": pts, "delta_mp": [mp.nstr(v, 15) for v in d], "margin_mp": float(m),
            "margin_qbafpy": ml, "certified": m > 0 and ml > 0}


# ----------------------------------------------------------------------------- random graphs
def random_dag(n, p_edge=0.4, p_att=0.5, rng=None, multitree=False, kind="bipolar"):
    """Random acyclic QBAG on args a0..a{n-1} (topological order = index).
    kind in {'bipolar','attack','support'}; multitree=True keeps at most one path per pair."""
    rng = rng or random.Random()
    names = [f"a{i}" for i in range(n)]
    reach = {u: {u} for u in names}           # descendants incl. self
    att, sup = [], []
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    rng.shuffle(pairs)
    for i, j in pairs:
        if rng.random() > p_edge:
            continue
        u, v = names[i], names[j]
        if multitree:
            anc = [a for a in names if u in reach[a]]
            if any(reach[a] & reach[v] for a in anc):
                continue
        pol = {"attack": 1, "support": 0}.get(kind, int(rng.random() < p_att))
        (att if pol else sup).append((u, v))
        for a in names:
            if u in reach[a]:
                reach[a] |= reach[v]
    tau = {a: rng.random() for a in names}
    return QBAG(tau, att, sup)


def contributor_topic_pairs(G):
    """(x, t) with at least one path x -> t."""
    return sorted(G.path_parities().keys())


if __name__ == "__main__":
    # smoke test: the journal draft's Fig. 4 (attack-only, DFQuAD, nonmonotonic)
    G = QBAG({"t": 0.5, "a": 0.7, "b": 0.7, "c": 1.0, "d": 0.5, "x": 0.5},
             att=[("a", "t"), ("b", "t"), ("c", "t"), ("x", "a"), ("x", "b"), ("x", "d"), ("d", "c")])
    print(G.topology())
    w = find_nm(G, "DFQuAD", "x", "t")
    print("NM witness", w, certify_nm(G, "DFQuAD", "x", "t", w))
    for s in (0.2, 0.8):   # Def. 3.1: Ctrb changes sign
        print(f"Ctrb at {s}: mp {[mp.nstr(v, 8) for v in ctrb_mp(G, 'DFQuAD', 'x', 't', s)]}"
              f"  qbafpy {qbafpy_ctrb(G, 'DFQuAD', 'x', 't', s):.8f}")
    for sem in SEMANTICS:
        a = G.sweep(sem, "x", np.array([0.3]))["t"][0]
        b = qbafpy_fs(G, sem, "x", 0.3)["t"]
        c = G.fs_mp(sem, "x", 0.3)["t"]
        print(f"{sem:16s} numpy-qbafpy {abs(a-b):.1e}  mp-qbafpy {abs(float(c)-b):.1e}")
