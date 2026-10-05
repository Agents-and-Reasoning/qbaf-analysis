"""Helpers for task T4, agent D3 (magnitudes of NM / weak PNM / strong PNM).  [Written by Claude, task T4, agent D3]

Imports nmelib (reference, not edited) and the T3 helpers (shape enumeration for two topics, batched evaluators,
margins). New here:

  * Depth functionals on curves (grid versions; the exact definitions are in findings/T4_D3.md, Sec. 1):
      depth_nm(Y)      = sup_{s1<s2<s3} min(|Y2-Y1|, |Y2-Y3|) over turning triples (Y2 above both or below both)
                       = min(max rise, max fall)   (Lemma D1)
      depth_weak(D)    = depth_nm(D) with D = sigma(t) - sigma(t')
      depth_strong(D)  = sup_{s1<s2<s3} min(e*D1, -e*D2, e*D3), e in {+1,-1}
    These are exactly the largest margins that nmelib.certify_nm / certify_weak_pnm / certify_strong_pnm can report.
  * NM shapes: signed reduced DAG shapes with contributor x (node 0) and one topic t (node 1), up to isomorphism,
    restricted to shapes with x->t paths of both parities (necessary for NM, T2_C2).
  * Batched evaluator of sigma(t) for NM shapes.
  * Search: random screening + vectorised differential evolution (no worker processes inside; the drivers use at most 2).
  * Refinement of the optimum (Nelder-Mead on a fine grid, then continuous witness points) and certification.
"""
from __future__ import annotations

import itertools
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402
from t3_b2a_helpers import (_agg, _inf, _reach, is_acyclic, path_parities, topo_order,  # noqa: E402
                            classes_of, Shape as Shape2)

SEMS = L.SEMANTICS
SHORT = {"QuadraticEnergy": "QE", "DFQuAD": "DFQuAD", "SquaredDFQuAD": "SD-DFQuAD",
         "EulerBased": "EB", "EulerBasedTop": "EBT"}
LONG = {v: k for k, v in SHORT.items()}
DATA = os.path.join(HERE, "t4_data", "d3")
FINDINGS = os.path.normpath(os.path.join(HERE, "..", "..", "nme-supp", "findings"))


# ============================================================================ depth functionals
def depth_nm(Y):
    """Grid NM depth of each row of Y (..., G): max over interior i of
    max(min(Y_i - min_{j<i} Y_j, Y_i - min_{j>i} Y_j), min(max_{j<i} Y_j - Y_i, max_{j>i} Y_j - Y_i)).
    Signed: > 0 iff the grid shows a turning triple. Same as t3_b2a_helpers.weak_margin, for any leading shape."""
    Y = np.asarray(Y, dtype=float)
    pmin = np.minimum.accumulate(Y, axis=-1)
    pmax = np.maximum.accumulate(Y, axis=-1)
    smin = np.flip(np.minimum.accumulate(np.flip(Y, -1), axis=-1), -1)
    smax = np.flip(np.maximum.accumulate(np.flip(Y, -1), axis=-1), -1)
    Yi = Y[..., 1:-1]
    peak = np.minimum(Yi - pmin[..., :-2], Yi - smin[..., 2:])
    vall = np.minimum(pmax[..., :-2] - Yi, smax[..., 2:] - Yi)
    return np.maximum(peak, vall).max(axis=-1)


depth_weak = depth_nm


def depth_strong(D):
    """Grid strong-PNM depth: max over i<j<k, e in {+1,-1} of min(e D_i, -e D_j, e D_k). Signed."""
    D = np.asarray(D, dtype=float)
    best = None
    for e in (1.0, -1.0):
        y = e * D
        lm = np.maximum.accumulate(y, axis=-1)
        rm = np.flip(np.maximum.accumulate(np.flip(y, -1), axis=-1), -1)
        m = np.minimum(np.minimum(lm[..., :-2], -y[..., 1:-1]), rm[..., 2:]).max(-1)
        best = m if best is None else np.maximum(best, m)
    return best


def rise_fall(Y):
    """(max rise, max fall) of each row: sup_{i<j} (Y_j - Y_i) and sup_{i<j} (Y_i - Y_j) (both >= 0 on a grid
    with >= 2 points... can be negative if strictly monotone; clipped at 0)."""
    Y = np.asarray(Y, dtype=float)
    pmin = np.minimum.accumulate(Y, axis=-1)
    pmax = np.maximum.accumulate(Y, axis=-1)
    rise = (Y[..., 1:] - pmin[..., :-1]).max(-1)
    fall = (pmax[..., :-1] - Y[..., 1:]).max(-1)
    return np.maximum(rise, 0.0), np.maximum(fall, 0.0)


def total_variation(Y):
    return np.abs(np.diff(Y, axis=-1)).sum(-1)


def triple_nm(y, s):
    """Best grid turning triple (s1, s2, s3), depth, kind ('peak'/'valley') for a single curve y (G,)."""
    y = np.asarray(y, dtype=float)
    pmin = np.minimum.accumulate(y)
    pmax = np.maximum.accumulate(y)
    smin = np.minimum.accumulate(y[::-1])[::-1]
    smax = np.maximum.accumulate(y[::-1])[::-1]
    yi = y[1:-1]
    peak = np.minimum(yi - pmin[:-2], yi - smin[2:])
    vall = np.minimum(pmax[:-2] - yi, smax[2:] - yi)
    m = np.maximum(peak, vall)
    i = int(np.argmax(m)) + 1
    if peak[i - 1] >= vall[i - 1]:
        l = int(np.argmin(y[:i])); r = i + 1 + int(np.argmin(y[i + 1:])); kind = "peak"
    else:
        l = int(np.argmax(y[:i])); r = i + 1 + int(np.argmax(y[i + 1:])); kind = "valley"
    return (float(s[l]), float(s[i]), float(s[r])), float(m[i - 1]), kind


def triple_strong(d, s):
    """Best grid strong triple and depth for a single curve d (G,)."""
    best = (-np.inf, None, None)
    for e in (1.0, -1.0):
        y = e * np.asarray(d, dtype=float)
        lm = np.maximum.accumulate(y)
        rm = np.maximum.accumulate(y[::-1])[::-1]
        m = np.minimum(np.minimum(lm[:-2], -y[1:-1]), rm[2:])
        j = int(np.argmax(m)) + 1
        if m[j - 1] > best[0]:
            i = int(np.argmax(y[:j])); k = j + 1 + int(np.argmax(y[j + 1:]))
            best = (float(m[j - 1]), (float(s[i]), float(s[j]), float(s[k])), e)
    return best[1], best[0], best[2]


# ============================================================================ NM shapes (one topic)
# Signed shape: (n, edges), edges sorted tuple of (u, v, p), p = 1 attack, 0 support. Node 0 = x, 1 = t.

def nm_canon(n, edges, signed=True):
    others = list(range(2, n))
    best = None
    for perm in itertools.permutations(others):
        m = {0: 0, 1: 1}
        for a, b in zip(others, perm):
            m[a] = b
        if signed:
            e = tuple(sorted((m[u], m[v], p) for u, v, p in edges))
        else:
            e = tuple(sorted((m[u], m[v]) for u, v in edges))
        if best is None or e < best:
            best = e
    return best


def _nm_reduced_ok(n, d_nodes, edges):
    """(R1)-(R3) for the D-part: every D node is reachable from x and is t or an ancestor of t."""
    R = _reach(n, edges)
    for v in d_nodes:
        if v not in R[0]:
            return False
        if v != 1 and 1 not in R[v]:
            return False
    return True


def nm_unsigned_dparts(d):
    """Unsigned D-parts on {0} u {1..d} (0 = x, 1 = t), up to iso (perms of 2..d)."""
    n = d + 1
    D = list(range(1, d + 1))
    pairs = list(itertools.combinations(D, 2))
    seen, out = set(), []
    for xmask in range(1, 2 ** d):
        xe = [(0, D[i]) for i in range(d) if xmask >> i & 1]
        for ori in itertools.product((0, 1, 2), repeat=len(pairs)):
            e = list(xe)
            for (a, b), o in zip(pairs, ori):
                if o == 1:
                    e.append((a, b))
                elif o == 2:
                    e.append((b, a))
            if not is_acyclic(n, e) or not _nm_reduced_ok(n, D, e):
                continue
            c = nm_canon(n, e, signed=False)
            if c in seen:
                continue
            seen.add(c)
            out.append(c)
    return out


def nm_unsigned_shapes(n):
    """Unsigned reduced NM shapes with n nodes: D-part {0..d} plus k = n-1-d constant sources, each with a
    nonempty target set in D = {1..d}. Up to iso."""
    out, seen = [], set()
    for d in range(1, n):
        k = n - 1 - d
        D = list(range(1, d + 1))
        targets = [tuple(D[i] for i in range(d) if m >> i & 1) for m in range(1, 2 ** d)]
        for dp in nm_unsigned_dparts(d):
            for combo in itertools.combinations_with_replacement(range(len(targets)), k):
                e = list(dp)
                for j, ti in enumerate(combo):
                    c = d + 1 + j
                    e += [(c, v) for v in targets[ti]]
                cf = nm_canon(n, e, signed=False)
                if cf in seen:
                    continue
                seen.add(cf)
                out.append(cf)
    return out


def nm_signed_shapes(n, kind="bipolar", mixed_parity=True):
    """Signed reduced NM shapes with n nodes. kind: 'attack' (all edges attacks) or 'bipolar' (all signings).
    mixed_parity: keep only shapes with x->t paths of both parities (T2_C2: otherwise no NM)."""
    out, seen = [], set()
    for ue in nm_unsigned_shapes(n):
        E = len(ue)
        sigs = [(1,) * E] if kind == "attack" else itertools.product((0, 1), repeat=E)
        for sg in sigs:
            e = [(u, v, p) for (u, v), p in zip(ue, sg)]
            if mixed_parity:
                c = path_parities(n, e)[0][1]
                if c[0] == 0 or c[1] == 0:
                    continue
            cf = nm_canon(n, e, signed=True)
            if cf in seen:
                continue
            seen.add(cf)
            out.append(cf)
    return out


class NMShape:
    """Compiled signed one-topic shape: batched sigma(t) for IS of nodes 1..n-1 and a grid of tau(x)."""

    def __init__(self, n, edges):
        self.n, self.edges = n, tuple(tuple(e) for e in edges)
        self.order = topo_order(n, self.edges)
        self.parA = {v: [u for u, w, p in self.edges if w == v and p == 1] for v in range(n)}
        self.parS = {v: [u for u, w, p in self.edges if w == v and p == 0] for v in range(n)}
        self.k = n - 1

    def names(self):
        nm = {0: "x", 1: "t"}
        for i, v in enumerate(range(2, self.n)):
            nm[v] = "abcdefghijklmnopqrs"[i]
        return nm

    def edge_str(self):
        nm = self.names()
        return ", ".join(f"{nm[u]}{'-' if p else '+'}{nm[v]}" for u, v, p in self.edges)

    def is_attack_only(self):
        return all(p == 1 for *_, p in self.edges)

    def qbag(self, tau_vec, ndigits=None, x_tau="0.5"):
        nm = self.names()
        tau = {nm[0]: x_tau}
        for v in range(1, self.n):
            val = float(tau_vec[v - 1])
            tau[nm[v]] = (f"{val:.{ndigits}f}" if ndigits is not None else repr(val))
        att = [(nm[u], nm[v]) for u, v, p in self.edges if p == 1]
        sup = [(nm[u], nm[v]) for u, v, p in self.edges if p == 0]
        return L.QBAG(tau, att, sup)

    def sigma_all(self, sem, T, s):
        kind_a = L.AGG[sem]
        kind_i, p = L.INF[sem]
        B, G = T.shape[0], s.shape[0]
        sig = [None] * self.n
        for v in self.order:
            if v == 0:
                sig[0] = np.broadcast_to(s[None, :], (B, G))
                continue
            w = T[:, v - 1:v]
            A = [sig[u] for u in self.parA[v]]
            S = [sig[u] for u in self.parS[v]]
            if not A and not S:
                sig[v] = np.broadcast_to(w, (B, G))
                continue
            sig[v] = _inf(kind_i, p, w, _agg(kind_a, A, S))
        return sig

    def sigma_t(self, sem, T, s):
        return np.broadcast_to(self.sigma_all(sem, T, s)[1], (T.shape[0], s.shape[0]))


# ============================================================================ objectives and search
GRID101 = np.linspace(0.0, 1.0, 101)
GRID201 = np.linspace(0.0, 1.0, 201)


def signed_objective(m, Y):
    """Depth when positive; otherwise depth / range(Y) in [-1, 0] (scale-free closeness to a witness); -1 for
    (numerically) constant curves."""
    rg = Y.max(axis=-1) - Y.min(axis=-1)
    rel = np.where(rg > 1e-12, m / np.maximum(rg, 1e-300), -1.0)
    return np.where(m > 0, m, np.clip(rel, -1.0, 0.0))


def make_curve_fn(shape, sem, effect):
    """Return f(T, s) -> curve rows (B, G): sigma(t) for NM, Delta for weak/strong (two-topic Shape2)."""
    if effect == "NM":
        return lambda T, s: shape.sigma_t(sem, T, s)
    return lambda T, s: shape.delta(sem, T, s)


def depth_fn(effect):
    return depth_strong if effect == "strongPNM" else depth_nm


def objective_rows(shape, sem, effect, T, grid):
    Y = make_curve_fn(shape, sem, effect)(T, grid)
    m = depth_fn(effect)(Y)
    return signed_objective(m, Y), m


def random_taus(rng, B, k):
    """Uniform on [0,1]^k, half of the rows with each coordinate set to 0 or 1 w.p. 0.2 (extremes matter)."""
    T = rng.random((B, k))
    half = B // 2
    mask = rng.random((half, k)) < 0.2
    T[:half][mask] = rng.integers(0, 2, size=mask.sum())
    return T


def de_maximise(shape, sem, effect, k, rng, grid=GRID101, n_random=1000, de_runs=2, maxiter=200, popsize=15,
                init_points=None):
    """Random screen + vectorised DE (scipy) on the signed objective. Returns dict(best depth, tau, ...)."""
    from scipy.optimize import differential_evolution
    T = random_taus(rng, n_random, k)
    if init_points is not None and len(init_points):
        T = np.vstack([np.asarray(init_points, dtype=float), T])
    o, m = objective_rows(shape, sem, effect, T, grid)
    j = int(np.argmax(o))
    best = {"obj": float(o[j]), "depth_grid": float(m[j]), "tau": T[j].tolist(), "stage": "random",
            "n_random": int(len(T)), "de_runs": 0, "de_nfev": 0}
    order = np.argsort(-o)
    npop = popsize * k
    for r in range(de_runs):
        init = np.vstack([T[order[:max(2, npop // 3)]], rng.random((npop - max(2, npop // 3), k))])

        def f(X):
            X2 = np.atleast_2d(X.T) if X.ndim == 2 else X[None, :]
            return -objective_rows(shape, sem, effect, X2, grid)[0]

        res = differential_evolution(f, [(0.0, 1.0)] * k, init=init, maxiter=maxiter, tol=0, atol=0,
                                     mutation=(0.5, 1.0), recombination=0.7, polish=False,
                                     vectorized=True, updating="deferred", seed=int(rng.integers(2**31)))
        best["de_runs"] += 1
        best["de_nfev"] += int(res.nfev)
        if -res.fun > best["obj"]:
            best.update(obj=float(-res.fun), tau=[float(v) for v in res.x], stage="de")
    o, m = objective_rows(shape, sem, effect, np.asarray(best["tau"])[None, :], grid)
    best["depth_grid"] = float(m[0])
    return best


def polish(shape, sem, effect, tau0, n=2001, maxiter=3000):
    """Nelder-Mead (bounded by clipping) on the fine-grid depth, from tau0. Returns (tau, depth_fine)."""
    from scipy.optimize import minimize
    grid = np.linspace(0, 1, n)
    k = len(tau0)

    def f(t):
        t = np.clip(t, 0, 1)
        return -float(objective_rows(shape, sem, effect, t[None, :], grid)[1][0])

    t0 = np.asarray(tau0, dtype=float)
    res = minimize(f, t0, method="Nelder-Mead",
                   options={"maxiter": maxiter, "xatol": 1e-10, "fatol": 1e-14, "adaptive": True})
    t = np.clip(res.x, 0, 1)
    if -f(t) < -f(t0):
        t = t0
    return t.tolist(), -f(t)


def continuous_points(curve, pts, effect, kind_or_sign):
    """Refine grid witness points (s1, s2, s3) by bounded 1-D optimisation of the curve near each point.
    curve: scalar function s -> value. For NM/weak: peak -> maximise at s2, minimise at s1, s3 (valley: reverse).
    For strong with sign e: maximise e*curve at s1, s3, minimise at s2. Endpoints 0/1 stay if optimal there."""
    from scipy.optimize import minimize_scalar
    s1, s2, s3 = pts
    if effect == "strongPNM":
        e = kind_or_sign
        want = [("max", e), ("min", e), ("max", e)]
    else:
        e = 1.0 if kind_or_sign == "peak" else -1.0
        want = [("min", e), ("max", e), ("min", e)]
    out = []
    h = 0.002
    bounds = [(0.0, (s1 + s2) / 2), ((s1 + s2) / 2, (s2 + s3) / 2), ((s2 + s3) / 2, 1.0)]
    for (mode, e_), s0, (lo, hi) in zip(want, (s1, s2, s3), bounds):
        lo2, hi2 = max(lo, s0 - h), min(hi, s0 + h)
        sgn = -1.0 if mode == "max" else 1.0
        g = lambda u: sgn * e_ * curve(u)
        cands = [s0, lo2, hi2]
        if hi2 - lo2 > 1e-12:
            r = minimize_scalar(g, bounds=(lo2, hi2), method="bounded", options={"xatol": 1e-13})
            cands.append(float(r.x))
        out.append(min(cands, key=g))
    return tuple(float(v) for v in out)


# ============================================================================ certification
def certify_nm_rec(G, sem, pts, x="x", t="t"):
    c = L.certify_nm(G, sem, x, t, list(pts))
    return c


def round_pts(pts, nd=None):
    return [float(f"{p:.{nd}f}") if nd is not None else float(p) for p in pts]


def topo_flags(G):
    return {k: bool(v) for k, v in G.topology().items()}


def save_json(obj, path):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1)
    os.replace(tmp, path)


def load_json(path):
    with open(path) as f:
        return json.load(f)


# ============================================================================ closed forms (Sec. 4 of the findings)
def ebt_range_bound(attack_only=False):
    """max over w in [0,1] of the range of iota_w(alpha) for alpha in [-1, 1] (or [-1, 0] if attack_only), EB influence.
    Returns (bound, argmax w) from a dense grid + golden refinement (the exact formula is in the findings)."""
    from scipy.optimize import minimize_scalar
    hi = 0.0 if attack_only else 1.0
    f = lambda w: -((1 - w * w) / (1 + w * math.exp(-1)) - (1 - w * w) / (1 + w * math.exp(hi)))
    r = minimize_scalar(f, bounds=(0, 1), method="bounded", options={"xatol": 1e-14})
    return -r.fun, r.x


# ============================================================================ rigorous enclosures (Sec. 4 of the findings)
def qe_fig4_psi_bound(n_boxes=20000):
    """Upper bound on psi(d) = d * osc_{z in [d/2, d]} h'(z) over d in [0, 1], h(z) = z^2/(1+z^2), by interval arithmetic
    (mpmath.iv) on n_boxes boxes. h' is increasing on [0, 1/sqrt3] and decreasing after, so on an interval [p, q] its
    maximum is h'(1/sqrt3) if p <= 1/sqrt3 <= q, else at the endpoint nearer to 1/sqrt3, and its minimum is at p or q.
    Returns (bound, argmax box)."""
    import mpmath as mp
    iv = mp.iv
    iv.dps = 30
    hp = lambda z: 2 * z / (1 + z * z) ** 2
    zs = iv.sqrt(iv.mpf(1) / 3)
    best, arg = None, None
    for j in range(n_boxes):
        lo = iv.mpf(j) / n_boxes
        hi = iv.mpf(j + 1) / n_boxes
        p, q = lo / 2, hi                               # [d/2, d] is contained in [p, q] for d in [lo, hi]
        if p.b <= zs.a and zs.b <= q.a:
            mx = hp(zs)
        elif q.b <= zs.a:
            mx = hp(q)
        elif p.a >= zs.b:
            mx = hp(p)
        else:                                           # undecided: enclose by the global maximum
            mx = hp(zs)
        mn_p, mn_q = hp(p), hp(q)
        mn = mn_p if mn_p.a <= mn_q.a else mn_q
        val = hi * (mx - mn)
        ub = float(val.b) if hasattr(val, "b") else float(val)
        if best is None or ub > best:
            best, arg = ub, (j / n_boxes, (j + 1) / n_boxes)
    return best, arg


def ebt_caps():
    """EBT: range bounds rho*(row) and the NM caps of Prop. U(c) (findings Sec. 4), by dense evaluation + refinement."""
    import mpmath as mp
    mp.mp.dps = 30
    e = mp.e
    rho = {"gen": lambda w: (1 - w**2) * (1 / (1 + w / e) - 1 / (1 + w * e)),
           "AO": lambda w: (1 - w**2) * (1 / (1 + w / e) - 1 / (1 + w)),
           "SO": lambda w: (1 - w**2) * (1 / (1 + w) - 1 / (1 + w * e))}

    def Lgen(w):
        return (1 - w**2) / 4 if w * e >= 1 else (1 - w**2) * w * e / (1 + w * e) ** 2

    def LAO(w):
        return w * (1 - w) / (1 + w)

    def gmax(f, n=4000):
        ws = [mp.mpf(i) / n for i in range(n + 1)]
        vs = [f(w) for w in ws]
        i = max(range(n + 1), key=lambda k: vs[k])
        a, b = ws[max(0, i - 1)], ws[min(n, i + 1)]
        for _ in range(80):                              # golden-section refinement on the bracketing cell
            m1, m2 = a + (b - a) * 0.382, a + (b - a) * 0.618
            if f(m1) < f(m2):
                a = m1
            else:
                b = m2
        w = (a + b) / 2
        return max(f(w), vs[i]), w

    out = {k: gmax(v) for k, v in rho.items()}
    rs = out["gen"][0]
    r = rs
    for _ in range(100):                                 # post-fixed point of T(r) = max_w min(rho(w), L(w)(1+r))
        r2 = gmax(lambda w: min(rho["gen"](w), Lgen(w) * (1 + r)), 2000)[0]
        if abs(r2 - r) < mp.mpf("1e-15"):
            r = r2
            break
        r = r2
    cap_gen = gmax(lambda w: min(rho["gen"](w), 2 * r * Lgen(w)))
    cap_ao = gmax(lambda w: min(rho["AO"](w), out["AO"][0] * LAO(w)))
    return {"rho": {k: (float(v[0]), float(v[1])) for k, v in out.items()}, "r_star": float(r),
            "L_gen_max": float(gmax(Lgen)[0]), "L_AO_max": float(gmax(LAO)[0]),
            "nm_cap_gen": float(cap_gen[0]), "nm_cap_AO": float(cap_ao[0])}


def qe_ao_amplification(levels=7, M=3.0, grid_n=20001):
    """Scalar recursion of the QE attack-only 'contrast squaring' construction (findings Prop. A(b)): base = the
    4-argument witness x-t, x-a, x-b, a-t, b-t (all IS 1); level l+1 = an argument with IS 1 attacked by k_l copies
    of the level-l argument, k_l = round(M / min value). Returns per level: (n, best final k, depth)."""
    s = np.linspace(0, 1, grid_n)
    cur = 1 / (1 + (s + 2 / (1 + s**2)) ** 2)
    n_used = 4
    rows = []
    for lev in range(levels):
        best = max(((float(depth_nm((1 / (1 + (k * cur) ** 2))[None, :])[0]), k) for k in range(1, 3000)),
                   key=lambda z: z[0])
        rows.append({"levels": lev, "k_final": best[1], "depth": best[0], "n": n_used + best[1]})
        k = max(1, int(round(M / cur.min())))
        cur = 1 / (1 + (k * cur) ** 2)
        n_used += k
    return rows
