"""Independent checker for the T6 critic review.  [Written by Claude, task T6 (critic)]

Written from the formulas of the journal draft (Table 2/3 of main.tex), without nmelib.
Two evaluators of the five modular semantics on acyclic QBAGs:

* exact: rational arithmetic (fractions.Fraction) for QE, DFQuAD and SD-DFQuAD, whose
  aggregation and influence functions are rational;
* interval: mpmath interval arithmetic (mp.iv, 60 digits) for all five, needed for the
  Euler-based EB and EBT. A sign is certified only if the interval excludes 0.

Both carry a forward-mode derivative with respect to tau(x) (dual numbers), so the
gradient contribution Ctrb of Definition 3.1 is computed exactly (or enclosed), not by
finite differences. At a kink (a max{0, .} or a top-aggregation tie at which the
derivative of the argument is not 0) the derivative does not exist: `Kink` is raised.

A third, float evaluator (numpy, vectorised over a grid of tau(x)) is used for random
tests and searches. `qbafpy_fs` calls QBAF-Py for the spot checks.
"""
from __future__ import annotations

import itertools
import random
from fractions import Fraction as Fr

import mpmath as mp
import numpy as np

SEMS = ["QuadraticEnergy", "DFQuAD", "SquaredDFQuAD", "EulerBased", "EulerBasedTop"]
SHORT = {"QuadraticEnergy": "QE", "DFQuAD": "DFQuAD", "SquaredDFQuAD": "SD-DFQuAD",
         "EulerBased": "EB", "EulerBasedTop": "EBT"}
# Table 3 of the draft: (aggregation, influence)
SPEC = {"QuadraticEnergy": ("sum", ("pmax", 2)), "DFQuAD": ("product", ("linear", 1)),
        "SquaredDFQuAD": ("product", ("pmax", 1)), "EulerBased": ("sum", ("euler", None)),
        "EulerBasedTop": ("top", ("euler", None))}
RATIONAL = {"QuadraticEnergy", "DFQuAD", "SquaredDFQuAD"}


class Kink(Exception):
    pass


# ------------------------------------------------------------------ graphs
class G:
    def __init__(self, tau, att, sup):
        self.tau = dict(tau)
        self.att = [tuple(e) for e in att]
        self.sup = [tuple(e) for e in sup]
        for u, v in self.att + self.sup:
            assert u in self.tau and v in self.tau, (u, v)
        assert not (set(self.att) & set(self.sup)), "attack and support not disjoint"
        self.args = list(self.tau)
        self.parA = {a: [u for u, v in self.att if v == a] for a in self.args}
        self.parS = {a: [u for u, v in self.sup if v == a] for a in self.args}
        self.order = self._topo()

    @classmethod
    def from_record(cls, r):
        g = r["graph"]
        return cls(g["tau"], g["att"], g["sup"])

    def _topo(self):
        indeg = {a: len(self.parA[a]) + len(self.parS[a]) for a in self.args}
        ch = {a: [] for a in self.args}
        for u, v in self.att + self.sup:
            ch[u].append(v)
        q = [a for a in self.args if indeg[a] == 0]
        out = []
        while q:
            a = q.pop(0)
            out.append(a)
            for v in ch[a]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        if len(out) != len(self.args):
            raise ValueError("cyclic")
        return out

    # path parities: P[u][v] = set of parities (0 even, 1 odd) of paths u -> v (length >= 0)
    def path_parities(self):
        P = {u: {v: set() for v in self.args} for u in self.args}
        for u in self.args:
            P[u][u].add(0)
            for v in self.order:
                for p in self.parS[v]:
                    P[u][v] |= P[u][p]
                for p in self.parA[v]:
                    P[u][v] |= {1 - q for q in P[u][p]}
        return P

    def path_counts(self):
        C = {u: {v: 0 for v in self.args} for u in self.args}
        for u in self.args:
            C[u][u] = 1
            for v in self.order:
                if v == u:
                    continue
                C[u][v] = sum(C[u][p] for p in self.parA[v] + self.parS[v])
        return C

    def topology(self):
        C = self.path_counts()
        P = self.path_parities()
        return {"attack_only": not self.sup, "support_only": not self.att,
                "multitree": all(C[u][v] <= 1 for u in self.args for v in self.args),
                "consistent_polarity": all(len(P[u][v]) <= 1 for u in self.args for v in self.args)}


# ------------------------------------------------------------------ dual numbers
class D:
    """value v and derivative d w.r.t. tau(x); components are Fractions or mp.iv intervals."""
    __slots__ = ("v", "d")

    def __init__(self, v, d=0):
        self.v, self.d = v, d

    def _c(self, o):
        return o if isinstance(o, D) else D(o, 0)

    def __add__(self, o):
        o = self._c(o); return D(self.v + o.v, self.d + o.d)
    __radd__ = __add__

    def __sub__(self, o):
        o = self._c(o); return D(self.v - o.v, self.d - o.d)

    def __rsub__(self, o):
        return self._c(o) - self

    def __neg__(self):
        return D(-self.v, -self.d)

    def __mul__(self, o):
        o = self._c(o); return D(self.v * o.v, self.d * o.v + self.v * o.d)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = self._c(o); return D(self.v / o.v, (self.d * o.v - self.v * o.d) / (o.v * o.v))

    def __rtruediv__(self, o):
        return self._c(o) / self


def _sign(z, iv):
    """+1, -1 or 0 (exactly zero / interval containing 0)."""
    if iv:
        if z.a > 0:
            return 1
        if z.b < 0:
            return -1
        return 0
    return (z > 0) - (z < 0)


def _is_zero(z, iv):
    return (z.a <= 0 <= z.b) if iv else z == 0


_DERIV = [True]
_SIDE = [0]   # +1: right derivative (at s = 0), -1: left derivative (at s = 1), 0: two-sided


def pos(z: D, iv, smooth_at_zero=False):
    """max{0, z} with derivative. At z = 0 the derivative exists only if z.d = 0 or
    smooth_at_zero (h with p = 2); otherwise Kink is raised (only when derivatives are needed)."""
    sg = _sign(z.v, iv)
    if sg > 0:
        return z
    if sg < 0:
        return D(z.v * 0, z.d * 0)
    if iv:  # interval containing 0: enclose max{0, z}
        val = mp.iv.mpf([max(0, z.v.a), max(0, z.v.b)])
        if smooth_at_zero or not _DERIV[0]:
            return D(val, mp.iv.mpf([min(0, z.d.a), max(0, z.d.b)]))
        raise Kink("max{0,z}: sign of z undecided")
    if smooth_at_zero or z.d == 0 or not _DERIV[0]:
        return D(Fr(0), Fr(0))
    if _SIDE[0]:  # one-sided derivative at an end point of [0,1]
        return D(Fr(0), z.d if _SIDE[0] * z.d > 0 else Fr(0))
    raise Kink("max{0,z} at z=0")


def dmax(cands, iv):
    """max of a list of duals (top aggregation); Kink at a tie with different derivatives."""
    best = []
    for c in cands:
        if not best:
            best = [c]; continue
        s = _sign(c.v - best[0].v, iv)
        if s > 0:
            best = [c]
        elif s == 0:
            best.append(c)
    if len(best) > 1:
        d0 = best[0].d
        if _DERIV[0] and _SIDE[0] and not iv:  # one-sided: the branch that wins on that side
            return max(best, key=lambda c: _SIDE[0] * c.d)
        for c in best[1:]:
            if _DERIV[0] and not _is_zero(c.d - d0, iv):
                raise Kink("top-aggregation tie")
        if iv:  # union of the tied values
            lo = max(c.v.a for c in best); hi = max(c.v.b for c in best)
            return D(mp.iv.mpf([lo, hi]), best[0].d)
    return best[0]


def num(x, iv):
    if iv:
        return mp.iv.mpf(str(x)) if not isinstance(x, Fr) else mp.iv.mpf(x.numerator) / x.denominator
    return x if isinstance(x, Fr) else Fr(str(x))


def evaluate(g: G, sem, x=None, s=None, iv=False, tau=None):
    """Final strengths (as duals, derivative w.r.t. tau(x)) of all arguments with tau(x) = s."""
    agg_kind, (inf_kind, p) = SPEC[sem]
    if not iv and sem not in RATIONAL:
        raise ValueError("exact mode only for rational semantics")
    t_ = {**g.tau, **(tau or {})}
    one = num(1, iv)
    zero = num(0, iv)
    I1 = D(one, zero)  # constants as duals: mp.iv numbers do not return NotImplemented
    sig = {}
    for a in g.order:
        w = D(num(s, iv), one) if (a == x and s is not None) else D(num(t_[a], iv), zero)
        A = [sig[u] for u in g.parA[a]]
        S = [sig[u] for u in g.parS[a]]
        if agg_kind == "sum":
            al = D(zero, zero)
            for z in S:
                al = al + z
            for z in A:
                al = al - z
        elif agg_kind == "product":
            pa = D(one, zero)
            for z in A:
                pa = pa * (I1 - z)
            ps = D(one, zero)
            for z in S:
                ps = ps * (I1 - z)
            al = pa - ps
        else:  # top
            ms = dmax([D(zero, zero)] + S, iv)
            ma = dmax([D(zero, zero)] + A, iv)
            al = ms - ma
        if inf_kind == "linear":   # Linear(1)
            sig[a] = w - w * pos(-al, iv) + (I1 - w) * pos(al, iv)
        elif inf_kind == "pmax":   # p-Max(1)
            def h(z):
                m = pos(z, iv, smooth_at_zero=(p >= 2))
                mp_ = m
                for _ in range(p - 1):
                    mp_ = mp_ * m
                return mp_ / (I1 + mp_)
            sig[a] = w - w * h(-al) + (I1 - w) * h(al)
        else:                      # Euler-based
            e = D(mp.iv.exp(al.v), mp.iv.exp(al.v) * al.d)
            sig[a] = I1 - (I1 - w * w) / (I1 + w * e)
    return sig


def fs(g, sem, x, s, iv=None, deriv=False):
    """Final strengths at tau(x) = s. With deriv=True, Kink is raised where Ctrb does not exist."""
    if iv is None:
        iv = sem not in RATIONAL
    _DERIV[0] = deriv
    try:
        if iv:
            with mp.workdps(60):
                return evaluate(g, sem, x, s, iv=True)
        return evaluate(g, sem, x, s, iv=False)
    finally:
        _DERIV[0] = True


# ------------------------------------------------------------------ certification
def _lo_hi(z, iv):
    return (z.a, z.b) if iv else (z, z)


def turn_margin(vals, iv):
    """vals = [y1, y2, y3]; returns a certified lower bound of the turn margin
    min(|y2-y1|, |y2-y3|) with y2 strictly above or below both, else a value <= 0."""
    d1 = vals[1] - vals[0]
    d2 = vals[1] - vals[2]
    lo1, hi1 = _lo_hi(d1, iv)
    lo2, hi2 = _lo_hi(d2, iv)
    peak = min(lo1, lo2)          # > 0 certifies a peak
    valley = min(-hi1, -hi2)      # > 0 certifies a valley
    return peak if peak > 0 else valley if valley > 0 else max(peak, valley)


def strong_margin(ds, iv):
    """ds = [D1, D2, D3]; certified lower bound of min |Di| for a sign pattern +,-,+ or -,+,-."""
    los = [_lo_hi(d, iv) for d in ds]
    a = min(los[0][0], -los[1][1], los[2][0])     # + - +
    b = min(-los[0][1], los[1][0], -los[2][1])    # - + -
    return a if a > 0 else b if b > 0 else max(a, b)


def certify(r, iv=None):
    """Re-certify one witness record with this module. Returns (margin, kind)."""
    g = G.from_record(r)
    sem, x, t, t2, pts = r["semantics"], r["x"], r["t"], r.get("t2"), r["points"]
    if iv is None:
        iv = sem not in RATIONAL
    vals = [fs(g, sem, x, s, iv) for s in pts]
    if r["effect"] == "NM":
        m = turn_margin([v[t].v for v in vals], iv)
    elif r["effect"] == "weakPNM":
        m = turn_margin([v[t].v - v[t2].v for v in vals], iv)
    elif r["effect"] == "strongPNM":
        m = strong_margin([v[t].v - v[t2].v for v in vals], iv)
    else:
        raise ValueError(r["effect"])
    return (float(m.a) if iv and hasattr(m, "a") else float(m)), ("iv60" if iv else "exact")


def ctrb(g, sem, x, t, s, iv=None, one_sided_at_ends=True):
    """Exact (or enclosed) gradient contribution Ctrb_t(x) at tau(x) = s; Kink if it does not exist.
    At s = 0 and s = 1 the one-sided derivative is returned (Def. 3.1 with I = [0,1])."""
    _SIDE[0] = (1 if s == 0 else -1 if s == 1 else 0) if one_sided_at_ends else 0
    try:
        return fs(g, sem, x, s, iv, deriv=True)[t].d
    finally:
        _SIDE[0] = 0


# ------------------------------------------------------------------ floats (numpy) for searches
def sweep(g: G, sem, x, xs, tau=None):
    agg_kind, (inf_kind, p) = SPEC[sem]
    t_ = {**g.tau, **(tau or {})}
    xs = np.asarray(xs, dtype=float)
    sig = {}
    for a in g.order:
        w = xs if a == x else np.full_like(xs, float(t_[a]))
        A = [sig[u] for u in g.parA[a]]
        S = [sig[u] for u in g.parS[a]]
        if agg_kind == "sum":
            al = sum(S, np.zeros_like(xs)) - sum(A, np.zeros_like(xs))
        elif agg_kind == "product":
            pa = np.ones_like(xs)
            for z in A:
                pa = pa * (1 - z)
            ps = np.ones_like(xs)
            for z in S:
                ps = ps * (1 - z)
            al = pa - ps
        else:
            ms = np.max(np.vstack([np.zeros_like(xs)] + S), axis=0)
            ma = np.max(np.vstack([np.zeros_like(xs)] + A), axis=0)
            al = ms - ma
        if inf_kind == "linear":
            sig[a] = w - w * np.maximum(0, -al) + (1 - w) * np.maximum(0, al)
        elif inf_kind == "pmax":
            h = lambda z: np.maximum(0, z) ** p / (1 + np.maximum(0, z) ** p)
            sig[a] = w - w * h(-al) + (1 - w) * h(al)
        else:
            sig[a] = 1 - (1 - w * w) / (1 + w * np.exp(al))
    return sig


def qbafpy_fs(g: G, sem, x=None, s=None):
    from qbaf import QBAFramework
    t_ = dict(g.tau)
    if x is not None:
        t_[x] = s
    f = QBAFramework(list(g.args), [float(t_[a]) for a in g.args], list(g.att), list(g.sup),
                     semantics=f"{sem}_model")
    return {a: f.final_strengths[a] for a in g.args}


def random_dag(n, rng, p_edge=0.45, p_att=0.5, kind="bipolar", multitree=False, ndec=2):
    names = ["x"] + [f"a{i}" for i in range(1, n)]
    att, sup = [], []
    ncount = {u: {u: 1} for u in names}  # path counts from u (built incrementally)
    for j in range(1, n):
        v = names[j]
        for i in range(j):
            u = names[i]
            if rng.random() >= p_edge:
                continue
            if multitree:
                # adding u->v must keep <= 1 path between every pair
                tmp_att, tmp_sup = att + [(u, v)], sup
                gg = G({a: 0.5 for a in names[:j + 1]}, tmp_att, tmp_sup)
                if any(c > 1 for row in gg.path_counts().values() for c in row.values()):
                    continue
            if kind == "attack" or (kind == "bipolar" and rng.random() < p_att):
                att.append((u, v))
            else:
                sup.append((u, v))
    tau = {a: round(rng.random(), ndec) for a in names}
    return G(tau, att, sup)
