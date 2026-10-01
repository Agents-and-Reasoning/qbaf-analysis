"""Helpers for task T2, agent C1 (Def. 3.1 and Prop. 3.2 of the journal draft).  [Added by Claude]

Fix an acyclic QBAG G, a contributor x and a semantics; g_v(s) := sigma_{G <- tau(x)=s}(v).

Three layers, all independent of nmelib's float code paths:

1. `ExactCurves`: exact piecewise-rational curves g_v on [0,1] (sympy, rational arithmetic,
   exact real-algebraic breakpoints) for the three semantics whose formulas are rational:
   DFQuAD, SquaredDFQuAD, QuadraticEnergy. Gives exact kink points (one-sided derivatives),
   exact sign patterns of Delta = g_u - g_v and of Delta'.
2. `enclose`: rigorous interval enclosures (mpmath.iv) of g_v(J) and of every one-sided
   derivative g_v'(s+-), s in J, by forward-mode automatic differentiation, for all five
   semantics. Kinks are handled by taking hulls over the branches that can be active
   (influence branch a>=0 / a<=0, Top maximiser), or by forcing a branch.
3. Sign utilities: zigzag triples, strong-PNM sign patterns, bisection certificates.

Nothing here modifies nmelib. Candidates for merging into nmelib are listed in
nme-supp/findings/T2_C1.md.
"""
from __future__ import annotations

import mpmath as mp
import sympy as sp
from mpmath import iv

import nmelib as L

S = sp.Symbol("s", real=True)


def R(v):
    """Exact rational from a decimal (string or float printed with repr)."""
    return sp.Rational(str(v))


# =============================================================================================
# 1. exact piecewise-rational curves (DFQuAD, SquaredDFQuAD, QuadraticEnergy)
# =============================================================================================
def _num(r, d=60):
    return sp.N(r, d)


def _lt(a, b):
    """Exact strict comparison of real algebraic numbers; True only if provably a < b."""
    return bool(sp.Lt(a, b) == True)  # noqa: E712


def _alg_equal(a, b):
    if a == b:
        return True
    if abs(_num(a - b)) > sp.Float("1e-40"):
        return False
    z = sp.Dummy("z")
    return sp.minimal_polynomial(a - b, z) == z


def _rat_between(lo, hi):
    """A rational q with lo < q < hi (exactly checked)."""
    a, b = _num(lo, 80), _num(hi, 80)
    for digits in (6, 12, 24, 48, 79):
        q = sp.Rational(str(sp.N((a + b) / 2, digits)))
        if _lt(lo, q) and _lt(q, hi):
            return q
    raise ArithmeticError("could not separate")


def _sym_inf(kind, p, w, a, branch):
    """Influence formula on one branch (branch=+1: a>=0, -1: a<=0)."""
    if kind == "linear":
        return w + (1 - w) * a if branch > 0 else w + w * a
    if kind == "pmax":
        return w + (1 - w) * a**p / (1 + a**p) if branch > 0 else w / (1 + (-a) ** p)
    raise ValueError("ExactCurves supports linear and p-max influence only")


class ExactCurves:
    """Exact curves g_v on [0,1] for DFQuAD / SquaredDFQuAD / QuadraticEnergy.

    self.P      : sorted exact breakpoints 0 = P[0] < ... < P[m] = 1
    self.g[v]   : list of m sympy rational functions of S; g[v][i] is g_v on [P[i], P[i+1]]
    self.agg[v] : the aggregate a_v on each piece (same layout)
    Breakpoints are the zeros of aggregates that lie strictly inside a piece (candidate kinks).
    """

    def __init__(self, G: L.QBAG, sem, x, tau=None):
        assert sem in ("DFQuAD", "SquaredDFQuAD", "QuadraticEnergy"), sem
        self.G, self.sem, self.x = G, sem, x
        ka, (ki, p) = L.AGG[sem], L.INF[sem]
        tau = {**G.tau, **(tau or {})}
        self.tau = {n: R(v) for n, v in tau.items()}
        P = [sp.Integer(0), sp.Integer(1)]
        g, agg = {}, {}
        for n in G.order:
            w = S if n == x else self.tau[n]
            # aggregate on every current piece
            def agg_on(i):
                A = [g[q][i] for q in G.parA[n]]
                B = [g[q][i] for q in G.parS[n]]
                if ka == "sum":
                    return sp.Add(*B) - sp.Add(*A)
                return sp.Mul(*[1 - a for a in A]) - sp.Mul(*[1 - b for b in B])
            ag = [sp.cancel(sp.together(agg_on(i))) for i in range(len(P) - 1)]
            # zeros of the aggregate strictly inside pieces -> new breakpoints
            new = []
            for i, a in enumerate(ag):
                num = sp.fraction(a)[0]
                if S in num.free_symbols:
                    for r in set(sp.Poly(num, S).real_roots()):
                        if _lt(P[i], r) and _lt(r, P[i + 1]):
                            new.append((i, r))
            if new:
                byp = {}
                for i, r in new:
                    byp.setdefault(i, [])
                    if not any(_alg_equal(r, q) for q in byp[i]):
                        byp[i].append(r)
                P2, idx = [P[0]], []
                for i in range(len(P) - 1):
                    for r in sorted(byp.get(i, []), key=_num):
                        P2.append(r)
                        idx.append(i)
                    P2.append(P[i + 1])
                    idx.append(i)
                g = {v: [lst[j] for j in idx] for v, lst in g.items()}
                agg = {v: [lst[j] for j in idx] for v, lst in agg.items()}
                ag = [ag[j] for j in idx]
                P = P2
            # influence, branch fixed by the sign of the aggregate inside the piece
            gn = []
            for i, a in enumerate(ag):
                q = _rat_between(P[i], P[i + 1])
                sgn = sp.sign(a.subs(S, q))
                gn.append(sp.cancel(_sym_inf(ki, p, w, a, 1 if sgn >= 0 else -1)))
            g[n], agg[n] = gn, ag
        self.P, self.g, self.agg = P, g, agg

    # ---- evaluation
    def piece(self, s):
        s = R(s)
        for i in range(len(self.P) - 1):
            if not _lt(s, self.P[i]) and not _lt(self.P[i + 1], s):
                return i
        raise ValueError(s)

    def value(self, v, s):
        return sp.nsimplify(self.g[v][self.piece(s)].subs(S, R(s)))

    def one_sided_derivs(self, v, i):
        """(left, right) derivative of g_v at breakpoint P[i] (exact)."""
        left = sp.diff(self.g[v][i - 1], S).subs(S, self.P[i]) if i > 0 else None
        right = sp.diff(self.g[v][i], S).subs(S, self.P[i]) if i < len(self.P) - 1 else None
        return (sp.nsimplify(left) if left is not None else None,
                sp.nsimplify(right) if right is not None else None)

    def kinks(self, v):
        """Interior breakpoints where g_v is not differentiable, with (left, right) derivatives."""
        out = []
        for i in range(1, len(self.P) - 1):
            l, r = self.one_sided_derivs(v, i)
            if not _alg_equal(sp.simplify(l), sp.simplify(r)):
                out.append((self.P[i], l, r))
        return out

    # ---- sign structure of a piecewise rational function given as list of pieces
    def _sign_sequence(self, pieces):
        """Signs of a continuous piecewise-rational function on [0,1]:
        list of (lo, hi, sign) over maximal open intervals between its zeros (sign in {-1,0,1});
        and the list of its zeros (exact)."""
        cells, zeros = [], []
        for i, f in enumerate(pieces):
            lo, hi = self.P[i], self.P[i + 1]
            f = sp.cancel(sp.together(f))
            if f == 0:
                cells.append((lo, hi, 0))
                continue
            num = sp.fraction(f)[0]
            rts = []
            if S in num.free_symbols:
                for r in set(sp.Poly(num, S).real_roots()):
                    if _lt(lo, r) and _lt(r, hi):
                        if not any(_alg_equal(r, q) for q in rts):
                            rts.append(r)
            rts = sorted(rts, key=_num)
            zeros += rts
            pts = [lo] + rts + [hi]
            for a, b in zip(pts[:-1], pts[1:]):
                q = _rat_between(a, b)
                cells.append((a, b, int(sp.sign(f.subs(S, q)))))
        return cells, zeros

    def delta_pieces(self, u, v):
        return [sp.cancel(a - b) for a, b in zip(self.g[u], self.g[v])]

    def sign_pattern(self, u, v=None):
        """Compressed strict-sign sequence of g_u - g_v (or g_u if v is None) on [0,1]."""
        pieces = self.g[u] if v is None else self.delta_pieces(u, v)
        cells, zeros = self._sign_sequence(pieces)
        comp = []
        for _, _, sg in cells:
            if sg != 0 and (not comp or comp[-1] != sg):
                comp.append(sg)
        # values at breakpoints and at 0, 1 are limits of adjacent cells (continuity), so the
        # compressed sequence over open cells is the full strict-sign sequence.
        return comp, cells, zeros

    def derivative_pattern(self, u, v=None):
        """Compressed strict-sign sequence of (g_u - g_v)' over the open pieces."""
        pieces = self.g[u] if v is None else self.delta_pieces(u, v)
        dp = [sp.diff(f, S) for f in pieces]
        comp, cells = [], []
        for i, f in enumerate(dp):
            lo, hi = self.P[i], self.P[i + 1]
            f = sp.cancel(sp.together(f))
            if f == 0:
                cells.append((lo, hi, 0))
                continue
            num = sp.fraction(f)[0]
            rts = []
            if S in num.free_symbols:
                for r in set(sp.Poly(num, S).real_roots()):
                    if _lt(lo, r) and _lt(r, hi) and not any(_alg_equal(r, q) for q in rts):
                        rts.append(r)
            pts = [lo] + sorted(rts, key=_num) + [hi]
            for a, b in zip(pts[:-1], pts[1:]):
                cells.append((a, b, int(sp.sign(f.subs(S, _rat_between(a, b))))))
        for _, _, sg in cells:
            if sg != 0 and (not comp or comp[-1] != sg):
                comp.append(sg)
        return comp, cells

    def derivative_zero_free(self, u, v=None):
        """True iff the derivative of g_u (or g_u - g_v) is nonzero wherever it exists on [0,1]:
        no zero inside any piece, and at no breakpoint/endpoint are the existing one-sided
        derivatives all zero (if they are, the derivative exists there and is 0)."""
        pieces = self.g[u] if v is None else self.delta_pieces(u, v)
        dp = [sp.cancel(sp.together(sp.diff(f, S))) for f in pieces]
        m = len(dp)
        for i, f in enumerate(dp):
            if f == 0:
                return False
            num = sp.fraction(f)[0]
            if S in num.free_symbols:
                for r in set(sp.Poly(num, S).real_roots()):
                    if _lt(self.P[i], r) and _lt(r, self.P[i + 1]):
                        return False
        for j in range(m + 1):
            sides = []
            if j > 0:
                sides.append(sp.simplify(dp[j - 1].subs(S, self.P[j])))
            if j < m:
                sides.append(sp.simplify(dp[j].subs(S, self.P[j])))
            if all(sd == 0 for sd in sides):
                return False
        return True


def has_strong_pattern(comp):
    """True iff a compressed strict-sign sequence contains +,-,+ or -,+,- (i.e. >= 3 blocks)."""
    return len(comp) >= 3


def non_monotone(comp_deriv):
    """A continuous piecewise-C^1 function is non-monotone iff its derivative takes both signs."""
    return (1 in comp_deriv) and (-1 in comp_deriv)


# =============================================================================================
# 2. interval enclosures of curves and one-sided derivatives (all five semantics)
# =============================================================================================
iv.dps = 40


class AD:
    """Forward-mode AD over mpmath intervals: v encloses g(J), d encloses all one-sided g'(s), s in J."""
    __slots__ = ("v", "d")

    def __init__(self, v, d):
        self.v, self.d = v, d

    @staticmethod
    def c(x):
        return x if isinstance(x, AD) else AD(iv.mpf(x) if not isinstance(x, iv.mpf) else x, iv.mpf(0))

    def __add__(self, o):
        o = AD.c(o)
        return AD(self.v + o.v, self.d + o.d)

    __radd__ = __add__

    def __sub__(self, o):
        o = AD.c(o)
        return AD(self.v - o.v, self.d - o.d)

    def __rsub__(self, o):
        return AD.c(o) - self

    def __neg__(self):
        return AD(-self.v, -self.d)

    def __mul__(self, o):
        o = AD.c(o)
        return AD(self.v * o.v, self.d * o.v + self.v * o.d)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = AD.c(o)
        return AD(self.v / o.v, (self.d * o.v - self.v * o.d) / (o.v * o.v))

    def __rtruediv__(self, o):
        return AD.c(o) / self

    def __pow__(self, k):
        assert isinstance(k, int) and k >= 1
        return AD(self.v**k, k * self.v ** (k - 1) * self.d if k > 1 else self.d)


def ad_exp(u):
    e = iv.exp(u.v)
    return AD(e, e * u.d)


def hull(xs):
    return iv.mpf([min(x.a for x in xs), max(x.b for x in xs)])


def _restrict(a, side):
    """Part of the interval a.v on side '+' (>=0) or '-' (<=0), keeping the derivative enclosure."""
    if side == "+":
        return AD(iv.mpf([max(a.v.a, 0), a.v.b]), a.d)
    return AD(iv.mpf([a.v.a, min(a.v.b, 0)]), a.d)


def _inf_branch(kind, p, w, a, side):
    if kind == "linear":
        return w + (1 - w) * a if side == "+" else w + w * a
    if kind == "pmax":
        return w + (1 - w) * a**p / (1 + a**p) if side == "+" else w / (1 + (-a) ** p)
    raise ValueError(kind)


def inf_ad(kind, p, w, a, force=None, flags=None, node=None):
    if kind == "euler":
        return 1 - (1 - w * w) / (1 + w * ad_exp(a))
    if force is not None:                       # analytic continuation of one branch
        return _inf_branch(kind, p, w, a, force)
    sides = []
    if a.v.b >= 0:
        sides.append("+")
    if a.v.a <= 0:
        sides.append("-")
    outs = [_inf_branch(kind, p, w, _restrict(a, sd), sd) for sd in sides]
    if len(outs) == 1:
        return outs[0]
    if flags is not None:
        flags.append(("influence", node))
    return AD(hull([o.v for o in outs]), hull([o.d for o in outs]))


def top_ad(cands, force=None, flags=None, node=None):
    """max over candidate ADs; hull over candidates that can attain the max on J."""
    if force is not None:
        return cands[force]
    m_lo = max(c.v.a for c in cands)
    live = [c for c in cands if c.v.b >= m_lo]
    if len(live) > 1 and flags is not None:
        flags.append(("top", node))
    return AD(iv.mpf([m_lo, max(c.v.b for c in live)]), hull([c.d for c in live]))


def enclose(G: L.QBAG, sem, x, J, tau=None, force=None, flags=None):
    """Enclosures {v: AD} over s in J (J = (lo, hi) as strings/numbers or an iv.mpf).

    force: dict with keys (v,'inf') -> '+'/'-', (v,'sup')/(v,'att') -> index into
    [0-candidate] + parents (Top), to evaluate the analytic continuation of one branch.
    flags: list that receives the nodes where a branch hull was taken (non-analytic points
    possibly inside J). If flags stays empty, every g_v is real-analytic on J."""
    ka, (ki, p) = L.AGG[sem], L.INF[sem]
    force = force or {}
    tau = {**G.tau, **(tau or {})}
    J = J if isinstance(J, iv.mpf) else iv.mpf([str(J[0]), str(J[1])])
    s = AD(J, iv.mpf(1))
    sig = {}
    zero = AD.c(0)
    for n in G.order:
        w = s if n == x else AD.c(iv.mpf(str(tau[n])))
        A = [sig[q] for q in G.parA[n]]
        B = [sig[q] for q in G.parS[n]]
        if ka == "sum":
            a = zero
            for b in B:
                a = a + b
            for c in A:
                a = a - c
        elif ka == "product":
            pa, pb = AD.c(1), AD.c(1)
            for c in A:
                pa = pa * (1 - c)
            for b in B:
                pb = pb * (1 - b)
            a = pa - pb
        else:  # top
            a = top_ad([zero] + B, force.get((n, "sup")), flags, (n, "sup")) - \
                top_ad([zero] + A, force.get((n, "att")), flags, (n, "att"))
        sig[n] = inf_ad(ki, p, w, a, force.get((n, "inf")), flags, n)
    return sig


def _split(J, k=2):
    lo, hi = J
    pts = [lo + (hi - lo) * mp.mpf(i) / k for i in range(k + 1)]
    return list(zip(pts[:-1], pts[1:]))


def certify_derivative_sign(G, sem, x, fn, J, want, max_depth=30, force=None, min_width=None):
    """Bisection certificate that every one-sided derivative of fn(sig) has sign `want` (+1/-1)
    for all s in J. fn maps the dict of ADs to an AD (e.g. lambda g: g['t'] - g['t2']).
    Returns (ok, n_boxes, unresolved_boxes)."""
    stack = [(mp.mpf(str(J[0])), mp.mpf(str(J[1])), 0)]
    n, bad = 0, []
    while stack:
        lo, hi, dep = stack.pop()
        n += 1
        d = fn(enclose(G, sem, x, iv.mpf([lo, hi]), force=force)).d
        if (want > 0 and d.a > 0) or (want < 0 and d.b < 0):
            continue
        if dep >= max_depth or (min_width is not None and hi - lo < min_width):
            bad.append((lo, hi, d))
            continue
        mid = (lo + hi) / 2
        stack += [(lo, mid, dep + 1), (mid, hi, dep + 1)]
    return (not bad), n, bad


def certify_value_sign(G, sem, x, fn, J, want, max_depth=30, force=None):
    """Bisection certificate that fn(sig) has strict sign `want` on all of J (value, not derivative)."""
    stack = [(mp.mpf(str(J[0])), mp.mpf(str(J[1])), 0)]
    n, bad = 0, []
    while stack:
        lo, hi, dep = stack.pop()
        n += 1
        v = fn(enclose(G, sem, x, iv.mpf([lo, hi]), force=force)).v
        if (want > 0 and v.a > 0) or (want < 0 and v.b < 0):
            continue
        if dep >= max_depth:
            bad.append((lo, hi, v))
            continue
        mid = (lo + hi) / 2
        stack += [(lo, mid, dep + 1), (mid, hi, dep + 1)]
    return (not bad), n, bad


def analytic_on(G, sem, x, J, tau=None):
    """True if no branch hull is needed on J, i.e. all curves are real-analytic on J."""
    flags = []
    enclose(G, sem, x, J, tau=tau, flags=flags)
    return not flags, flags


# =============================================================================================
# 3. sign utilities
# =============================================================================================
def zigzag_from_values(ys):
    """Finite-sequence zigzag lemma (constructive): given values y_0..y_m at increasing points,
    return (i, j, k) with i<j<k and (y_j - y_i)(y_k - y_j) < 0, or None if the sequence is monotone."""
    nz = [(i, ys[i + 1] - ys[i]) for i in range(len(ys) - 1) if ys[i + 1] != ys[i]]
    for (i, d1), (j, d2) in zip(nz[:-1], nz[1:]):
        if (d1 > 0) != (d2 > 0):
            return i, i + 1, j + 1   # y_{i+1} = y_j since all differences between are zero
    return None


def ctrb_interval(G, sem, x, t, s, h="1e-12"):
    """Rigorous enclosure of Ctrb at s: (analytic-near-s flag, derivative enclosure on [s-h, s+h])."""
    lo = max(mp.mpf(str(s)) - mp.mpf(h), mp.mpf(0))
    hi = min(mp.mpf(str(s)) + mp.mpf(h), mp.mpf(1))
    flags = []
    sig = enclose(G, sem, x, iv.mpf([lo, hi]), flags=flags)
    return (not flags), sig[t].d


def kink_points_mp(G, sem, x, grid=4001, dps=50):
    """Locate candidate kink points numerically (switch of influence branch or Top maximiser),
    refined by bisection in mpmath. Returns list of (s, node, kind)."""
    import numpy as np
    ka, (ki, p) = L.AGG[sem], L.INF[sem]
    xs = np.linspace(0, 1, grid)
    sig = G.sweep(sem, x, xs)
    out = []
    def mp_curves(s):
        return G.fs_mp(sem, x, s, dps=dps)
    for n in G.order:
        if n == x:
            continue
        A, B = G.parA[n], G.parS[n]
        funcs = []
        if ka in ("sum", "product") and ki in ("linear", "pmax"):
            if ka == "sum":
                f = lambda S_, n=n: sum(S_[q] for q in G.parS[n]) - sum(S_[q] for q in G.parA[n])
            else:
                f = lambda S_, n=n: (mp.fprod([1 - S_[q] for q in G.parA[n]]) -
                                     mp.fprod([1 - S_[q] for q in G.parS[n]]))
            funcs.append(("agg0", f))
        if ka == "top":
            for rel, par in (("sup", B), ("att", A)):
                cand = [None] + list(par)
                for i in range(len(cand)):
                    for j in range(i + 1, len(cand)):
                        ci, cj = cand[i], cand[j]
                        f = (lambda S_, ci=ci, cj=cj:
                             (S_[ci] if ci else mp.mpf(0)) - (S_[cj] if cj else mp.mpf(0)))
                        funcs.append((f"top-{rel}:{ci}~{cj}", f))
        for name, f in funcs:
            vals = [float(f({k: mp.mpf(float(v[i])) for k, v in sig.items()})) for i in range(len(xs))]
            for i in range(len(xs) - 1):
                if vals[i] == 0 or vals[i] * vals[i + 1] < 0:
                    a, b = mp.mpf(xs[i]), mp.mpf(xs[i + 1])
                    fa = f(mp_curves(a))
                    if fa == 0:
                        out.append((a, n, name))
                        continue
                    for _ in range(170):
                        m = (a + b) / 2
                        fm = f(mp_curves(m))
                        if (fm > 0) == (fa > 0):
                            a, fa = m, fm
                        else:
                            b = m
                    out.append(((a + b) / 2, n, name))
    return out


def certify_top_switch(G, sem, x, fn, node, rel, i_left, i_right, K, base_force=None):
    """Rigorous certificate for a Top-maximiser switch inside K = (lo, hi).

    At `node`, relation rel in {'sup','att'}, the candidates are [0] + parents (index 0 is the
    constant 0). Checks, with interval arithmetic on all of K:
      (1) every curve other than through the forced node is analytic on K (no hull flags);
      (2) D := cand[i_left] - cand[i_right] has a strictly signed derivative on K and opposite
          strict signs at the two endpoints of K, so it has exactly one zero z in K, and the other
          candidates stay strictly below both on K; hence cand[i_left] is the maximiser on
          [lo, z] and cand[i_right] on [z, hi];
      (3) the derivative of fn(sig) evaluated with the left branch forced, and with the right
          branch forced, is strictly signed on K.
    Returns a dict with the derivative enclosures (left branch, right branch) and z's bracket."""
    base_force = dict(base_force or {})
    lo, hi = mp.mpf(str(K[0])), mp.mpf(str(K[1]))
    JK = iv.mpf([lo, hi])
    par = G.parS[node] if rel == "sup" else G.parA[node]
    cand_names = [None] + list(par)

    def cand(sig, i):
        return AD.c(0) if cand_names[i] is None else sig[cand_names[i]]

    out = {}
    for side, idx in (("left", i_left), ("right", i_right)):
        flags = []
        sig = enclose(G, sem, x, JK, force={**base_force, (node, rel): idx}, flags=flags)
        out[side + "_flags"] = flags
        out[side + "_deriv"] = fn(sig).d
    sig = enclose(G, sem, x, JK, force={**base_force, (node, rel): i_left})
    D = cand(sig, i_left) - cand(sig, i_right)
    out["D_deriv"] = D.d
    mins = min(cand(sig, i_left).v.a, cand(sig, i_right).v.a)
    others = [cand(sig, j).v.b for j in range(len(cand_names)) if j not in (i_left, i_right)]
    out["others_below"] = all(o < mins for o in others)
    Dl = cand(enclose(G, sem, x, iv.mpf([lo, lo]), force=base_force), i_left) - \
        cand(enclose(G, sem, x, iv.mpf([lo, lo]), force=base_force), i_right)
    Dr = cand(enclose(G, sem, x, iv.mpf([hi, hi]), force=base_force), i_left) - \
        cand(enclose(G, sem, x, iv.mpf([hi, hi]), force=base_force), i_right)
    out["D_left"], out["D_right"] = Dl.v, Dr.v
    out["unique_switch"] = ((D.d.a > 0 or D.d.b < 0) and
                            ((Dl.v.a > 0 and Dr.v.b < 0) or (Dl.v.b < 0 and Dr.v.a > 0)))
    out["left_is_max_left"] = Dl.v.a > 0   # cand[i_left] > cand[i_right] at lo
    return out
