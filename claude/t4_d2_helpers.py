"""Helpers for T4, agent D2 (closed-form criteria; generalisations of Props 12 and 14).  [Claude, T4/D2]

Imports nmelib (not modified). Sections:
  * vectorised detectors on batches of curves (turn depth, alternation depth),
  * Prop 12 (QE, attack-only, Fig 2 / journal Fig 4 topology): exact criterion, graph builder,
  * layered attack-only depth-3 class (generalisation of Prop 12),
  * the journal Fig 6 / Prop 14 fork topology (x supports t, t'; a attacks t; b attacks t') for all 5 semantics,
  * certification wrappers and witness records.
"""
from __future__ import annotations

import json
import math
from fractions import Fraction as Fr

import mpmath as mp
import numpy as np

import nmelib as nl
from nmelib import QBAG

SQ3 = math.sqrt(3.0)
HPMAX = 3 * SQ3 / 8          # max_{z>=0} h'(z) for h(z)=z^2/(1+z^2), attained at z=1/sqrt(3)
ZPEAK = 1 / SQ3


# ----------------------------------------------------------------------------- QE building blocks
def h2(z):
    z = np.maximum(0.0, z)
    return z * z / (1 + z * z)


def h2p(z):
    """h'(z) = 2z/(1+z^2)^2 for z>=0 (0 for z<0)."""
    z = np.maximum(0.0, z)
    return 2 * z / (1 + z * z) ** 2


def h2p_fr(z: Fr) -> Fr:
    return 2 * z / (1 + z * z) ** 2


# ----------------------------------------------------------------------------- vectorised detectors
def turn_depth(Y):
    """Y: (..., G) curves. Returns the largest d such that some s1<s2<s3 have Y(s2) at least d above
    both Y(s1), Y(s3) or at least d below both (the derivative-free 'turn'; 0 if monotone up to ties)."""
    Y = np.asarray(Y, dtype=float)
    Lmin = np.minimum.accumulate(Y, axis=-1)
    Lmax = np.maximum.accumulate(Y, axis=-1)
    Rmin = np.flip(np.minimum.accumulate(np.flip(Y, -1), axis=-1), -1)
    Rmax = np.flip(np.maximum.accumulate(np.flip(Y, -1), axis=-1), -1)
    # exclude j itself: shift so that L*(j) uses [:j], R*(j) uses [j+1:]
    Lmin_s = np.concatenate([np.full(Y.shape[:-1] + (1,), np.inf), Lmin[..., :-1]], -1)
    Lmax_s = np.concatenate([np.full(Y.shape[:-1] + (1,), -np.inf), Lmax[..., :-1]], -1)
    Rmin_s = np.concatenate([Rmin[..., 1:], np.full(Y.shape[:-1] + (1,), np.inf)], -1)
    Rmax_s = np.concatenate([Rmax[..., 1:], np.full(Y.shape[:-1] + (1,), -np.inf)], -1)
    peak = np.minimum(Y - Lmin_s, Y - Rmin_s)
    vall = np.minimum(Lmax_s - Y, Rmax_s - Y)
    d = np.maximum(peak, vall)
    d = np.where(np.isfinite(d), d, -np.inf)
    return np.maximum(d.max(axis=-1), 0.0)


def alt_depth(D):
    """D: (..., G). Largest m such that D has a pattern +,-,+ or -,+,- with all |values| >= m at s1<s2<s3 (0 if none)."""
    D = np.asarray(D, dtype=float)
    out = np.zeros(D.shape[:-1])
    for sg in (1.0, -1.0):
        E = sg * D
        Lmax = np.maximum.accumulate(E, axis=-1)
        Rmax = np.flip(np.maximum.accumulate(np.flip(E, -1), axis=-1), -1)
        Lmax_s = np.concatenate([np.full(E.shape[:-1] + (1,), -np.inf), Lmax[..., :-1]], -1)
        Rmax_s = np.concatenate([Rmax[..., 1:], np.full(E.shape[:-1] + (1,), -np.inf)], -1)
        m = np.minimum(np.minimum(Lmax_s, Rmax_s), -E)
        out = np.maximum(out, np.where(np.isfinite(m), m, -np.inf).max(axis=-1))
    return np.maximum(out, 0.0)


def seq_turn_depth(v):
    """turn depth of a finite sequence (exact for mp values)."""
    best = 0
    for j in range(1, len(v) - 1):
        l, r = v[:j], v[j + 1:]
        best = max(best, min(v[j] - min(l), v[j] - min(r)), min(max(l) - v[j], max(r) - v[j]))
    return best


def seq_alt_depth(v):
    best = 0
    n = len(v)
    for j in range(1, n - 1):
        for sg in (1, -1):
            l = max(sg * a for a in v[:j])
            r = max(sg * a for a in v[j + 1:])
            best = max(best, min(l, r, -sg * v[j]))
    return best


# ----------------------------------------------------------------------------- Prop 12 (QE, attack-only Fig 2 topology)
P12_ATT = [("x", "d"), ("x", "b"), ("x", "a"), ("d", "c"), ("b", "t"), ("a", "t"), ("c", "t")]


def p12_graph(ta, tb, tc, td, tt, tx=0.5):
    return QBAG({"x": tx, "a": ta, "b": tb, "c": tc, "d": td, "t": tt}, att=P12_ATT)


def p12_range(td):
    """Image of h' on [td/2, td] (floats)."""
    lo_pt, hi_pt = h2p(td / 2), h2p(td)
    m = min(lo_pt, hi_pt)
    M = HPMAX if (td / 2 <= ZPEAK <= td) else max(lo_pt, hi_pt)
    return m, M


def p12_criterion_exact(ta, tb, tc, td, tt):
    """Exact classification (rational inputs via str -> Fraction). Returns (status, info):
    status in {'NM', 'noNM'}; info has 'reason' and 'boundary' (theta equals an endpoint of the image).
    Corrected statement (Prop 12'): NM iff tau_t>0, tau_c*tau_d>0 and theta in int h'([td/2, td])."""
    ta, tb, tc, td, tt = (Fr(str(v)) for v in (ta, tb, tc, td, tt))
    if tt == 0:
        return "noNM", {"reason": "tau_t=0", "boundary": False}
    if tc * td == 0:
        return "noNM", {"reason": "tau_c*tau_d=0", "boundary": False}
    th = (ta + tb) / (tc * td)
    a, b = h2p_fr(td / 2), h2p_fr(td)
    m = min(a, b)
    peak_inside = 3 * td * td >= 1 and 3 * (td / 2) ** 2 <= 1       # 1/sqrt3 in [td/2, td]
    if peak_inside:
        # compare th with 3 sqrt3/8 exactly: th < 3sqrt3/8 <=> th^2 < 27/64 (th >= 0)
        below_M = th * th < Fr(27, 64)
        eq_M = th * th == Fr(27, 64)
    else:
        M = max(a, b)
        below_M, eq_M = th < M, th == M
    inside = (th > m) and below_M
    boundary = (th == m) or eq_M
    return ("NM" if inside else "noNM"), {"reason": "theta in interior" if inside else "theta outside interior",
                                          "boundary": boundary, "theta": float(th), "m": float(m),
                                          "peak_inside": bool(peak_inside)}


def p12_exact_depth(ta, tb, tc, td, tt, dps=40):
    """Exact (mp) turn depth of s -> sigma(t) on [0,1]: sigma(t) is monotone between the critical points of
    Psi(u) (u=h(s)), which are the roots of G(u)=A in [0,1/2]; evaluate sigma(t) at {0, roots, 1}."""
    with mp.workdps(dps):
        ta, tb, tc, td, tt = (mp.mpf(str(v)) for v in (ta, tb, tc, td, tt))
        A = ta + tb
        hp = lambda z: 2 * z / (1 + z * z) ** 2
        g = lambda u: tc * td * hp(td * (1 - u)) - A
        # g is unimodal in u (h' unimodal, peak at td(1-u)=1/sqrt3): split [0,1/2] at the peak, and each
        # monotone piece has at most one root (found by bisection).
        brk = [mp.mpf(0), mp.mpf(1) / 2]
        if td > 0:
            up = 1 - 1 / (mp.sqrt(3) * td)
            if 0 < up < mp.mpf(1) / 2:
                brk = [mp.mpf(0), up, mp.mpf(1) / 2]
        roots = []
        for u0, u1 in zip(brk[:-1], brk[1:]):
            g0, g1 = g(u0), g(u1)
            if g0 * g1 < 0:
                lo, hi = u0, u1
                for _ in range(200):
                    mid = (lo + hi) / 2
                    if g(mid) * g0 > 0:
                        lo = mid
                    else:
                        hi = mid
                roots.append((lo + hi) / 2)
        pts_u = sorted(set([mp.mpf(0)] + roots + brk[1:-1] + [mp.mpf(1) / 2]))

        def sig_t(u):
            Sig = A * (1 - u) + tc * (1 - (td * (1 - u)) ** 2 / (1 + (td * (1 - u)) ** 2))
            return tt * (1 - Sig ** 2 / (1 + Sig ** 2))

        vals = [sig_t(u) for u in pts_u]
        # s-values: u = h(s) -> s = sqrt(u/(1-u))
        s_pts = [mp.sqrt(u / (1 - u)) for u in pts_u]
        return float(seq_turn_depth(vals)), [float(v) for v in s_pts], len(roots)


def p12_batch_curves(T, n=2001):
    """T: array (B,5) of (ta,tb,tc,td,tt). Returns sigma(t) curves (B,n) via nmelib.sweep (QE)."""
    G = p12_graph(0.5, 0.5, 0.5, 0.5, 0.5)
    xs = np.linspace(0, 1, n)
    tau = {k: T[:, i:i + 1] for i, k in enumerate(["a", "b", "c", "d", "t"])}
    return xs, G.sweep("QuadraticEnergy", "x", xs, tau=tau)["t"]


# ----------------------------------------------------------------------------- certification wrappers
def certify(G, sem, effect, x, t, t2, pts, dps=60):
    pts = [float(p) for p in pts]
    if effect == "NM":
        return nl.certify_nm(G, sem, x, t, pts, dps=dps)
    if effect == "weakPNM":
        return nl.certify_weak_pnm(G, sem, x, t, t2, pts, dps=dps)
    if effect == "strongPNM":
        return nl.certify_strong_pnm(G, sem, x, t, t2, pts, dps=dps)
    raise ValueError(effect)


def p12_sweep(T, n=2001, tol=1e-12, batch=400):
    """Numerical NM detection for parameter rows T (B,5) on an n-point grid (nmelib QE sweep).
    Returns turn depths (B,)."""
    out = np.empty(len(T))
    for i in range(0, len(T), batch):
        _, Y = p12_batch_curves(T[i:i + batch], n=n)
        out[i:i + batch] = turn_depth(Y)
    return out


def p12_grids(seed=12):
    """The three parameter sets of the Prop 12 check: full grid, uniform random, near-boundary random."""
    g = np.round(np.linspace(0, 1, 11), 10)
    gc = np.array([0, 0.25, 0.5, 0.75, 1.0])
    gt = np.array([0, 0.5, 1.0])
    grid = np.array([(a, b, c, d, t) for a in g for b in g for c in gc for d in g for t in gt])
    rng = np.random.default_rng(seed)
    rnd = np.round(rng.random((5000, 5)), 4)
    # near-boundary: choose td, tc, then theta within +-1e-3 (relative) of m or M, and split A=theta*tc*td into ta,tb
    nb = []
    while len(nb) < 2000:
        td, tc, tt = rng.uniform(0.05, 1), rng.uniform(0.05, 1), rng.uniform(0.05, 1)
        m, M = p12_range(td)
        target = m if rng.random() < 0.5 else M
        th = target * (1 + rng.uniform(-1e-3, 1e-3))
        A = th * tc * td
        if A > 2:
            continue
        ta = rng.uniform(max(0, A - 1), min(1, A))
        nb.append((ta, A - ta, tc, td, tt))
    return grid, rnd, np.array(nb)


# ----------------------------------------------------------------------------- Fig 6 / Prop 14 fork topology
# x supports t and t2; a attacks t; b attacks t2.  w=tau(t), w2=tau(t2), p=tau(a), q=tau(b), s=sigma(x).
# For all five semantics the aggregate of t is s-p (one supporter, one attacker: sum, product and top agree).
T2 = "t'"
F6_ATT = [("a", "t"), ("b", T2)]
F6_SUP = [("x", "t"), ("x", T2)]
SEMS = ["QuadraticEnergy", "DFQuAD", "SquaredDFQuAD", "EulerBased", "EulerBasedTop"]
SHORT = {"QuadraticEnergy": "QE", "DFQuAD": "DFQuAD", "SquaredDFQuAD": "SD-DFQuAD", "EulerBased": "EB",
         "EulerBasedTop": "EBT"}


def f6_graph(w, w2, p, q, tx=0.5):
    return QBAG({"x": tx, "a": p, "b": q, "t": w, T2: w2}, att=F6_ATT, sup=F6_SUP)


def f6_batch_curves(sem, T, n=2001):
    """T: (B,4) rows (w, w2, p, q). Returns xs, sigma(t), sigma(t2) of shape (B,n)."""
    G = f6_graph(0.5, 0.5, 0.5, 0.5)
    xs = np.linspace(0, 1, n)
    tau = {"t": T[:, 0:1], T2: T[:, 1:2], "a": T[:, 2:3], "b": T[:, 3:4]}
    sig = G.sweep(sem, "x", xs, tau=tau)
    return xs, sig["t"], sig[T2]


def f6_sweep(sem, T, n=2001, batch=400):
    """numerical weak (turn) depth and strong (alternation) depth of Delta = sigma(t)-sigma(t2)."""
    wd, sd = np.empty(len(T)), np.empty(len(T))
    for i in range(0, len(T), batch):
        _, A, B = f6_batch_curves(sem, T[i:i + batch], n)
        D = A - B
        wd[i:i + batch], sd[i:i + batch] = turn_depth(D), alt_depth(D)
    return wd, sd


# --- closed-form local maps (mpmath) ------------------------------------------------------------
def _k(sem, z):
    """k = h_p on z >= 0: DFQuAD z, SD z/(1+z), QE z^2/(1+z^2)."""
    if sem == "DFQuAD":
        return z
    if sem == "SquaredDFQuAD":
        return z / (1 + z)
    if sem == "QuadraticEnergy":
        return z * z / (1 + z * z)
    raise ValueError(sem)


def f6_sigma_mp(sem, w, p, s):
    """sigma(t) = iota_w(s-p) in closed form (mp)."""
    a = s - p
    if sem in ("EulerBased", "EulerBasedTop"):
        return 1 - (1 - w * w) / (1 + w * mp.e ** a)
    if a <= 0:
        return w * (1 - _k(sem, -a))
    return w + (1 - w) * _k(sem, a)


def f6_delta_mp(sem, w, w2, p, q, s):
    return f6_sigma_mp(sem, w, p, s) - f6_sigma_mp(sem, w2, q, s)


# --- EB / EBT: closed form ---------------------------------------------------------------------
def eb_params(w, w2, p, q, mpm=mp):
    K, K2 = 1 - w * w, 1 - w2 * w2
    c, c2 = w * mpm.e ** (-p), w2 * mpm.e ** (-q)
    al, be = mpm.sqrt(K * c), mpm.sqrt(K2 * c2)
    L = lambda zz: al * (1 + c2 * zz) - be * (1 + c * zz)
    return K, K2, c, c2, al, be, L


def eb_criterion(w, w2, p, q, s0=0, s1=1, dps=40):
    """Weak PNM iff L(e^{s0}) L(e^{s1}) < 0, L(z) = alpha(1+c2 z) - beta(1+c z). Strong PNM never.
    Returns dict with the decision, z*, s*."""
    with mp.workdps(dps):
        w, w2, p, q = (mp.mpf(str(v)) for v in (w, w2, p, q))
        K, K2, c, c2, al, be, L = eb_params(w, w2, p, q)
        z0, z1 = mp.e ** mp.mpf(s0), mp.e ** mp.mpf(s1)
        prod = L(z0) * L(z1)
        slope = al * c2 - be * c
        zstar = (be - al) / slope if slope != 0 else None
        sstar = mp.log(zstar) if (zstar is not None and zstar > 0) else None
        return {"weak": bool(prod < 0), "L0": float(L(z0)), "L1": float(L(z1)),
                "zstar": None if zstar is None else float(zstar), "sstar": None if sstar is None else float(sstar),
                "strong": False}


# --- R-points: breakpoints and interior turning points, so that Delta is monotone between them ---
def _pmul(a, b):
    out = [mp.mpf(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def _padd(a, b):
    n = max(len(a), len(b))
    a = list(a) + [mp.mpf(0)] * (n - len(a))
    b = list(b) + [mp.mpf(0)] * (n - len(b))
    return [x + y for x, y in zip(a, b)]


def qe_piece_poly(kap1, kap2, p, q, sg1, sg2):
    """Coefficients (low -> high) of the numerator of Delta'(s) on a piece where s-p has sign sg1 and s-q has
    sign sg2:  kap1*|s-p|*(1+(s-q)^2)^2 - kap2*|s-q|*(1+(s-p)^2)^2  (degree <= 5)."""
    one = mp.mpf(1)
    lin_p = [sg1 * (-p), sg1 * one]
    lin_q = [sg2 * (-q), sg2 * one]
    sq_p = _padd([one], _pmul([-p, one], [-p, one]))
    sq_q = _padd([one], _pmul([-q, one], [-q, one]))
    t1 = _pmul([kap1], _pmul(lin_p, _pmul(sq_q, sq_q)))
    t2 = _pmul([-kap2], _pmul(lin_q, _pmul(sq_p, sq_p)))
    return _padd(t1, t2)


def _peval(cs, x):
    return mp.polyval(list(reversed(cs)), x)


def real_roots_in(cs, lo, hi):
    """Real roots in the open interval (lo, hi) of the polynomial with coefficients cs (low -> high), found by
    isolating sign changes on the subdivision given by the roots of the derivative (recursive Rolle bracketing),
    then bisection. Exact up to the working precision; multiple roots without sign change are skipped
    (they are not turning points)."""
    cs = list(cs)
    while len(cs) > 1 and cs[-1] == 0:
        cs.pop()
    if len(cs) <= 1:
        return []
    if len(cs) == 2:
        r = -cs[0] / cs[1]
        return [r] if lo < r < hi else []
    dcs = [i * cs[i] for i in range(1, len(cs))]
    crit = real_roots_in(dcs, lo, hi)
    nodes = [lo] + crit + [hi]
    out = []
    for a, b in zip(nodes[:-1], nodes[1:]):
        fa, fb = _peval(cs, a), _peval(cs, b)
        if fa == 0 and a != lo:
            if not out or out[-1] != a:
                out.append(a)
            continue
        if fa * fb < 0:
            x0, x1 = a, b
            for _ in range(mp.mp.prec + 20):
                m = (x0 + x1) / 2
                fm = _peval(cs, m)
                if fm == 0:
                    x0 = x1 = m
                    break
                if (fm > 0) == (fa > 0):
                    x0 = m
                else:
                    x1 = m
            out.append((x0 + x1) / 2)
    return [r for r in out if lo < r < hi]


TIE = mp.mpf("1e-30")      # tie tolerance for values at irrational points (dps >= 40); see T4_D2.md, Sec. 4


def _fr(v):
    return v if isinstance(v, Fr) else Fr(str(v))


def _mpf(v):
    return mp.mpf(v.numerator) / v.denominator if isinstance(v, Fr) else mp.mpf(v)


def f6_sigma_fr(sem, w, p, s):
    """sigma(t) = iota_w(s-p) in exact rational arithmetic (DFQuAD, SD-DFQuAD, QE; rational inputs)."""
    a = s - p
    if a <= 0:
        return w * (1 - _k(sem, -a))
    return w + (1 - w) * _k(sem, a)


def f6_delta_fr(sem, w, w2, p, q, s):
    return f6_sigma_fr(sem, w, p, s) - f6_sigma_fr(sem, w2, q, s)


def f6_pieces(w, w2, p, q):
    """Pieces [lo, hi] of [0,1] cut at p, q (Fractions) with (sg1, sg2, kap1, kap2): on the piece,
    sigma_t'(s) = kap1 k'(|s-p|), sigma_t2'(s) = kap2 k'(|s-q|)."""
    w, w2, p, q = map(_fr, (w, w2, p, q))
    brk = sorted(set([Fr(0), Fr(1)] + [v for v in (p, q) if 0 < v < 1]))
    out = []
    for lo, hi in zip(brk[:-1], brk[1:]):
        mid = (lo + hi) / 2
        sg1 = 1 if mid > p else -1
        sg2 = 1 if mid > q else -1
        out.append((lo, hi, sg1, sg2, (1 - w) if sg1 > 0 else w, (1 - w2) if sg2 > 0 else w2))
    return out


def sd_g2(s, p, q, sg1, sg2, k1, k2):
    """SD-DFQuAD: sign(Delta') = sign(k1 (1+|s-q|)^2 - k2 (1+|s-p|)^2) (exact for rational s)."""
    return k1 * (1 + sg2 * (s - q)) ** 2 - k2 * (1 + sg1 * (s - p)) ** 2


def qe_poly_fr(p, q, sg1, sg2, k1, k2):
    """Coefficients (low -> high, Fractions) of N(s) = k1 |s-p| (1+(s-q)^2)^2 - k2 |s-q| (1+(s-p)^2)^2."""
    def mul(a, b):
        out = [Fr(0)] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                out[i + j] += x * y
        return out

    def add(a, b):
        n = max(len(a), len(b))
        a = list(a) + [Fr(0)] * (n - len(a))
        b = list(b) + [Fr(0)] * (n - len(b))
        return [x + y for x, y in zip(a, b)]
    sqp = add([Fr(1)], mul([-p, Fr(1)], [-p, Fr(1)]))
    sqq = add([Fr(1)], mul([-q, Fr(1)], [-q, Fr(1)]))
    t1 = mul([k1 * sg1], mul([-p, Fr(1)], mul(sqq, sqq)))
    t2 = mul([-k2 * sg2], mul([-q, Fr(1)], mul(sqp, sqp)))
    return add(t1, t2)


def _pev_fr(cs, x):
    v = Fr(0)
    for c in reversed(cs):
        v = v * x + c
    return v


def _sgn(v):
    return (v > 0) - (v < 0)


def f6_R_points(sem, w, w2, p, q, dps=40):
    """Sorted points 0 = r0 < ... < rk = 1 such that Delta is monotone on each [r_i, r_{i+1}]
    (breakpoints p, q as Fractions; interior sign changes of Delta' as mp numbers), together with the set of
    strict signs that Delta' takes on (0,1) (decided exactly at rational points for DFQuAD/SD/QE)."""
    with mp.workdps(dps):
        if sem in ("EulerBased", "EulerBasedTop"):
            wv, w2v, pv, qv = (mp.mpf(str(v)) for v in (w, w2, p, q))
            K, K2, c, c2, al, be, L = eb_params(wv, w2v, pv, qv)
            pts = [Fr(0), Fr(1)]
            slope = al * c2 - be * c
            if slope != 0:
                zs = (be - al) / slope
                if 1 < zs < mp.e:
                    pts.insert(1, mp.log(zs))
            signs = {_sgn(L(mp.mpf(1))), _sgn(L(mp.e))} - {0}
            if len(pts) == 3:
                signs = {1, -1}
            return pts, signs
        pts, signs = [], set()
        pf, qf = _fr(p), _fr(q)
        for lo, hi, sg1, sg2, k1, k2 in f6_pieces(w, w2, p, q):
            pts.append(lo)
            if sem == "DFQuAD":
                signs.add(_sgn(k1 - k2))                      # Delta' = k1 - k2 on the piece
                continue
            if sem == "SquaredDFQuAD":
                g0, g1 = sd_g2(lo, pf, qf, sg1, sg2, k1, k2), sd_g2(hi, pf, qf, sg1, sg2, k1, k2)
                # sign(Delta') = sign of the affine G(s) = sqrt(k1)(1+|s-q|) - sqrt(k2)(1+|s-p|); G and g have
                # the same sign at every point, so the signs at the endpoints decide everything
                signs |= {_sgn(g0), _sgn(g1)}
                if _sgn(g0) * _sgn(g1) < 0:
                    sk1, sk2 = mp.sqrt(_mpf(k1)), mp.sqrt(_mpf(k2))
                    pm, qm, lm, hm = (_mpf(v) for v in (pf, qf, lo, hi))
                    G = lambda s: sk1 * (1 + sg2 * (s - qm)) - sk2 * (1 + sg1 * (s - pm))
                    a0, a1 = G(lm), G(hm)
                    pts.append(lm + (hm - lm) * a0 / (a0 - a1))
                continue
            if sem == "QuadraticEnergy":
                cs = qe_poly_fr(pf, qf, sg1, sg2, k1, k2)
                csm = [_mpf(c) for c in cs]
                lm, hm = _mpf(lo), _mpf(hi)
                eps = mp.mpf(10) ** (-(dps // 2))
                rts = [r for r in real_roots_in(csm, lm, hm) if lm + eps < r < hm - eps]
                pts += rts
                # exact signs at rational sample points strictly between consecutive roots
                nodes = [lo] + [Fr(mp.nstr(r, dps - 5)) for r in rts] + [hi]
                for a, b in zip(nodes[:-1], nodes[1:]):
                    signs.add(_sgn(_pev_fr(cs, (a + b) / 2)))
                continue
            raise ValueError(sem)
        pts.append(Fr(1))
        return sorted(pts, key=_mpf), signs - {0}


def _best_turn(v, tol=0):
    best, tri = 0, None
    for j in range(1, len(v) - 1):
        il = min(range(j), key=lambda i: v[i]); ir = min(range(j + 1, len(v)), key=lambda i: v[i])
        d = min(v[j] - v[il], v[j] - v[ir])
        if d > best:
            best, tri = d, (il, j, ir)
        il = max(range(j), key=lambda i: v[i]); ir = max(range(j + 1, len(v)), key=lambda i: v[i])
        d = min(v[il] - v[j], v[ir] - v[j])
        if d > best:
            best, tri = d, (il, j, ir)
    return (best, tri) if best > tol else (0, None)


def _best_alt(v, tol=0):
    best, tri = 0, None
    for j in range(1, len(v) - 1):
        for sg in (1, -1):
            il = max(range(j), key=lambda i: sg * v[i]); ir = max(range(j + 1, len(v)), key=lambda i: sg * v[i])
            d = min(sg * v[il], sg * v[ir], -sg * v[j])
            if d > best:
                best, tri = d, (il, j, ir)
    return (best, tri) if best > tol else (0, None)


def f6_exact(sem, w, w2, p, q, dps=40):
    """Exact weak (turn) and strong (alternation) depths of Delta on [0,1] via Lemma M (T4_D2.md): Delta is
    monotone between consecutive R-points, so both depths are attained on R. Values at rational R-points are
    exact (Fractions) for DFQuAD/SD/QE; values at irrational R-points are computed at `dps` digits and
    differences below TIE are treated as ties."""
    with mp.workdps(dps):
        pts, signs = f6_R_points(sem, w, w2, p, q, dps=dps)
        wv, w2v, pv, qv = (mp.mpf(str(v)) for v in (w, w2, p, q))
        vals = []
        for s in pts:
            if isinstance(s, Fr) and sem not in ("EulerBased", "EulerBasedTop"):
                vals.append(_mpf(f6_delta_fr(sem, _fr(w), _fr(w2), _fr(p), _fr(q), s)))
            else:
                vals.append(f6_delta_mp(sem, wv, w2v, pv, qv, _mpf(s)))
        tdep, ttri = _best_turn(vals, TIE)
        adep, atri = _best_alt(vals, TIE)
        return {"pts": [float(v) for v in pts], "vals": [float(v) for v in vals], "deriv_signs": sorted(signs),
                "weak_depth": float(tdep), "strong_depth": float(adep),
                "weak_triple": None if ttri is None else [float(pts[i]) for i in ttri],
                "strong_triple": None if atri is None else [float(pts[i]) for i in atri]}


# --- explicit criteria per semantics (Fig 6 topology) -------------------------------------------
def dfquad_values(w, w2, p, q):
    """Exact (Fraction) values of Delta at 0, p, q, 1 and the three slopes (DFQuAD)."""
    w, w2, p, q = (Fr(str(v)) for v in (w, w2, p, q))

    def sig(ww, pp, s):
        return ww * (1 - (pp - s)) if s <= pp else ww + (1 - ww) * (s - pp)

    D = lambda s: sig(w, p, s) - sig(w2, q, s)
    mu = (1 - w) - w2 if p < q else (w - (1 - w2) if p > q else None)
    return {"D0": D(Fr(0)), "Dp": D(p), "Dq": D(q), "D1": D(Fr(1)), "m1": w - w2, "mu": mu, "m3": w2 - w,
            "r1": min(p, q), "r2": max(p, q)}


def dfquad_criterion(w, w2, p, q):
    """Prop DF6 (exact, rational arithmetic)."""
    v = dfquad_values(w, w2, p, q)
    r1, r2 = v["r1"], v["r2"]
    slopes = []
    if r1 > 0:
        slopes.append(v["m1"])
    if r2 > r1:
        slopes.append(v["mu"])
    if r2 < 1:
        slopes.append(v["m3"])
    weak = any(a > 0 for a in slopes) and any(a < 0 for a in slopes)
    if v["m1"] < 0:
        strong = v["D0"] > 0 and v["D1"] > 0 and min(v["Dp"], v["Dq"]) < 0
    elif v["m1"] > 0:
        strong = v["D0"] < 0 and v["D1"] < 0 and max(v["Dp"], v["Dq"]) > 0
    else:
        strong = False
    return {"weak": bool(weak), "strong": bool(strong), **{k: (float(x) if x is not None else None) for k, x in v.items()}}


def sd_criterion(w, w2, p, q, dps=40):
    """Prop SD6: weak iff Delta' takes both strict signs (sign of an affine function on each piece, decided exactly
    at the rational piece endpoints); strong iff the values of Delta at R = {0, p, q, 1, zeros of the affine sign
    functions} contain a strict alternating triple (Lemma M)."""
    ex = f6_exact("SquaredDFQuAD", w, w2, p, q, dps=dps)
    return {"weak": set(ex["deriv_signs"]) == {-1, 1}, "strong": ex["strong_depth"] > 0, "exact": ex}


def f6_criterion(sem, w, w2, p, q):
    """Decision (weak, strong) from the closed-form / exact criterion of each semantics."""
    if sem in ("EulerBased", "EulerBasedTop"):
        c = eb_criterion(w, w2, p, q)
        return c["weak"], False
    if sem == "DFQuAD":
        c = dfquad_criterion(w, w2, p, q)
        return c["weak"], c["strong"]
    if sem == "SquaredDFQuAD":
        c = sd_criterion(w, w2, p, q)
        return c["weak"], c["strong"]
    ex = f6_exact(sem, w, w2, p, q)
    return set(ex["deriv_signs"]) == {-1, 1}, ex["strong_depth"] > 0


# ----------------------------------------------------------------------------- layered attack-only class (Thm L)
# spec = {"tt": tau(t), "Y": {y: tau}, "At": [y attacking t], "C": {c: (tau_c, [D(c) subset of Y])},
#         "alpha": float (shared external attack on every y) or dict y -> alpha_y, "gamma": {c: g}, "kappa": k,
#         "P": total attack on x (0 = x is a source)}
def layered_graph(spec, tx=0.5):
    tau = {"x": tx, "t": spec["tt"]}
    att = []
    for y, ty in spec["Y"].items():
        tau[y] = ty
        att.append(("x", y))
    for y in spec["At"]:
        att.append((y, "t"))
    for c, (tc, D) in spec["C"].items():
        tau[c] = tc
        att += [(y, c) for y in D] + [(c, "t")]
    al = spec.get("alpha", 0)
    if isinstance(al, dict):
        for y, a in al.items():
            if a > 0:
                tau["e_" + y] = a
                att.append(("e_" + y, y))
    elif al > 0:
        tau["e"] = al
        att += [("e", y) for y in spec["Y"]]
    for c, g in spec.get("gamma", {}).items():
        if g > 0:
            tau["g_" + c] = g
            att.append(("g_" + c, c))
    if spec.get("kappa", 0) > 0:
        tau["k"] = spec["kappa"]
        att.append(("k", "t"))
    if spec.get("P", 0) > 0:
        tau["px"] = spec["P"]
        att.append(("px", "x"))
    return QBAG(tau, att=att)


def layered_G(spec, u):
    """G(u) = sum_c tau_c delta_c h'(delta_c (1-u) + gamma_c)  (numpy, u array)."""
    out = np.zeros_like(u, dtype=float)
    for c, (tc, D) in spec["C"].items():
        dc = sum(spec["Y"][y] for y in D)
        out += tc * dc * h2p(dc * (1 - u) + spec.get("gamma", {}).get(c, 0.0))
    return out


def layered_criterion(spec, n=20001):
    """Theorem L (equal external attack alpha on the children of x). Returns (NM?, margin) where
    margin = min(A - min G, max G - A) over U = [h(alpha), h(s1+alpha)], s1 = 1/(1+P^2)."""
    al = spec.get("alpha", 0)
    assert not isinstance(al, dict) or len(set(al.values())) <= 1
    if isinstance(al, dict):
        al = next(iter(al.values()), 0)
    P = spec.get("P", 0)
    s1 = 1 / (1 + P * P)
    u0, u1 = float(h2(al)), float(h2(s1 + al))
    u = np.linspace(u0, u1, n)
    Gv = layered_G(spec, u)
    # refine the extrema with a local dense grid
    lo, hi = Gv.min(), Gv.max()
    for idx in (int(np.argmin(Gv)), int(np.argmax(Gv))):
        a, b = u[max(idx - 1, 0)], u[min(idx + 1, n - 1)]
        uu = np.linspace(a, b, 2001)
        gg = layered_G(spec, uu)
        lo, hi = min(lo, gg.min()), max(hi, gg.max())
    A = sum(spec["Y"][y] for y in spec["At"])
    margin = min(A - lo, hi - A)
    return bool(spec["tt"] > 0 and margin > 0), float(margin), (float(lo), float(hi), A)


def layered_numeric(spec, n=2001):
    G = layered_graph(spec)
    xs = np.linspace(0, 1, n)
    y = G.sweep("QuadraticEnergy", "x", xs)["t"]
    return float(turn_depth(y[None])[0]), xs, y


def random_layered(rng, equal_alpha=True, small_A=False):
    nY, nC = int(rng.integers(1, 5)), int(rng.integers(1, 4))
    Y = {f"y{i}": float(np.round(rng.random(), 3)) for i in range(nY)}
    names = list(Y)
    C = {}
    for j in range(nC):
        k = int(rng.integers(1, nY + 1))
        D = sorted(rng.choice(names, size=k, replace=False).tolist())
        C[f"c{j}"] = (float(np.round(rng.random(), 3)), D)
    used = set(y for _, D in C.values() for y in D)
    At = [y for y in names if (y not in used) or rng.random() < 0.5]
    if small_A:
        f = rng.random() * 0.5
        for y in At:
            Y[y] = float(np.round(Y[y] * f, 3))
    spec = {"tt": float(np.round(rng.uniform(0.05, 1), 3)), "Y": Y, "At": At, "C": C}
    if equal_alpha:
        spec["alpha"] = float(np.round(rng.random(), 3)) if rng.random() < 0.5 else 0.0
    else:
        spec["alpha"] = {y: (float(np.round(rng.random(), 3)) if rng.random() < 0.6 else 0.0) for y in names}
    spec["gamma"] = {c: float(np.round(rng.random(), 3)) for c in C if rng.random() < 0.3}
    spec["kappa"] = float(np.round(rng.random(), 3)) if rng.random() < 0.3 else 0.0
    spec["P"] = float(np.round(rng.random(), 3)) if rng.random() < 0.3 else 0.0
    return spec


def p12_exact(ta, tb, tc, td, tt, dps=40):
    """Prop 12 topology: sign-changing roots of Psi' (as s-values), and the optimal turn triple and depth (Lemma M)."""
    with mp.workdps(dps):
        ta, tb, tc, td, tt = (mp.mpf(str(v)) for v in (ta, tb, tc, td, tt))
        A = ta + tb
        hp = lambda z: 2 * z / (1 + z * z) ** 2
        h = lambda z: z * z / (1 + z * z)
        g = lambda u: tc * td * hp(td * (1 - u)) - A
        brk = [mp.mpf(0), mp.mpf(1) / 2]
        if td > 0:
            up = 1 - 1 / (mp.sqrt(3) * td)
            if 0 < up < mp.mpf(1) / 2:
                brk = [mp.mpf(0), up, mp.mpf(1) / 2]
        roots = []
        for u0, u1 in zip(brk[:-1], brk[1:]):
            g0, g1 = g(u0), g(u1)
            if g0 * g1 < 0:
                lo, hi = u0, u1
                for _ in range(200):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if g(mid) * g0 > 0 else (lo, mid)
                roots.append((lo + hi) / 2)
        pts_u = [mp.mpf(0)] + roots + [mp.mpf(1) / 2]
        st = lambda u: tt * (1 - h(A * (1 - u) + tc * (1 - h(td * (1 - u)))))
        vals = [st(u) for u in pts_u]
        dep, tri = _best_turn(vals)
        s_of = lambda u: mp.sqrt(u / (1 - u))
        return {"roots_s": [float(s_of(u)) for u in roots], "depth": float(dep),
                "triple": None if tri is None else [float(s_of(pts_u[i])) for i in tri]}


def layered_exact_depth(spec, dps=40, n=200001):
    """Theorem L class (equal offsets): exact turn depth of sigma(t) via Lemma M. The sign changes of G - A on U are
    bracketed on an n-point float grid and refined by bisection in mp; sigma(t) is evaluated in mp at
    {endpoints of U} + roots."""
    al = spec.get("alpha", 0)
    al = next(iter(al.values()), 0) if isinstance(al, dict) else al
    P = spec.get("P", 0)
    s1 = 1 / (1 + P * P)
    u0, u1 = float(h2(al)), float(h2(s1 + al))
    A = sum(spec["Y"][y] for y in spec["At"])
    u = np.linspace(u0, u1, n)
    gv = layered_G(spec, u) - A
    idx = np.where(np.sign(gv[:-1]) * np.sign(gv[1:]) < 0)[0]
    with mp.workdps(dps):
        hp = lambda z: 2 * z / (1 + z * z) ** 2
        h = lambda z: z * z / (1 + z * z)
        Y = {k: mp.mpf(str(v)) for k, v in spec["Y"].items()}
        Cs = [(mp.mpf(str(tc)), sum(Y[y] for y in D), mp.mpf(str(spec.get("gamma", {}).get(c, 0.0))))
              for c, (tc, D) in spec["C"].items()]
        Am, ka, tt = mp.mpf(str(A)), mp.mpf(str(spec.get("kappa", 0.0))), mp.mpf(str(spec["tt"]))
        G = lambda uu: sum(tc * dc * hp(dc * (1 - uu) + gc) for tc, dc, gc in Cs) - Am
        Psi = lambda uu: Am * (1 - uu) + sum(tc * (1 - h(dc * (1 - uu) + gc)) for tc, dc, gc in Cs) + ka
        roots = []
        for i in idx:
            lo, hi = mp.mpf(u[i]), mp.mpf(u[i + 1])
            glo = G(lo)
            for _ in range(120):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if G(mid) * glo > 0 else (lo, mid)
            roots.append((lo + hi) / 2)
        pts = [mp.mpf(u0)] + roots + [mp.mpf(u1)]
        vals = [tt * (1 - h(Psi(v))) for v in pts]
        return float(_best_turn(vals)[0])


def lfail_exact_depth(spec, dps=50):
    """Prop L-fail graph (x->a->t, x->d->c->t, extra attack alpha_d on d): F = dSigma/ds is positive at 0 and
    negative at 1; locate its first sign change s0 (mp) and return (s0, turn depth of sigma(t) at (0, s0, 1))."""
    with mp.workdps(dps):
        ta, td, ad = (mp.mpf(str(spec["Y"]["a"])), mp.mpf(str(spec["Y"]["d"])), mp.mpf(str(spec["alpha"]["d"])))
        tc, tt = mp.mpf(str(spec["C"]["c"][0])), mp.mpf(str(spec["tt"]))
        h = lambda z: z * z / (1 + z * z)
        hp = lambda z: 2 * z / (1 + z * z) ** 2
        F = lambda s: -ta * hp(s) + tc * td * hp(td * (1 - h(s + ad))) * hp(s + ad)
        st = lambda s: tt * (1 - h(ta * (1 - h(s)) + tc * (1 - h(td * (1 - h(s + ad))))))
        xs = [mp.mpf(i) / 4000 for i in range(4001)]
        k = next(i for i in range(4000) if F(xs[i]) > 0 and F(xs[i + 1]) <= 0)
        lo, hi = xs[k], xs[k + 1]
        for _ in range(150):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if F(m) > 0 else (lo, m)
        s0 = (lo + hi) / 2
        return float(s0), float(min(st(0) - st(s0), st(1) - st(s0)))


# ----------------------------------------------------------------------------- witness records
def _nice(v):
    return abs(round(float(v), 2) - float(v)) < 1e-12


def reaches(G, u, v):
    return (u, v) in G.path_parities()


def make_record(rid, sem, effect, G, x, t, t2, pts, cert, paper_ref, notes, cells, also_strong=None):
    pts = [float(p) for p in pts]
    rec = {"id": rid, "semantics": sem, "effect": effect,
           "graph": {"tau": {k: float(v) for k, v in G.tau.items()}, "att": [list(e) for e in G.att],
                     "sup": [list(e) for e in G.sup]},
           "x": x, "t": t, "t2": t2, "points": pts,
           "margin_mp": float(cert["margin_mp"]), "margin_qbafpy": float(cert["margin_qbafpy"]),
           "topology": G.topology(), "paper_ref": paper_ref, "notes": notes, "n_args": len(G.args),
           "x_reaches_both": (reaches(G, x, t) and reaches(G, x, t2)) if t2 else None,
           "also_strong": also_strong if effect == "weakPNM" else None,
           "nice": all(_nice(v) for v in list(G.tau.values()) + pts), "cells": cells, "agent": "D2"}
    if rec["margin_mp"] < 1e-6:
        rec["notes"] += " [margin < 1e-6: flagged]"
    elif rec["margin_mp"] < 1e-4:
        rec["notes"] += " [margin < 1e-4]"
    return rec
