"""T6 critic: randomized and exact checks of the propositions in proposals.tex.  [Claude, T6 critic]

Each check targets one claim; most are random tests with my own evaluator (t6_critic_lib),
plus exact (sympy / rational) checks of the closed forms quoted in the text.
"""
import itertools, math, random
from fractions import Fraction as Fr
import numpy as np
import sympy as sp
import mpmath as mp
from t6_critic_lib import *

XS = np.linspace(0, 1, 2001)


def sign_changes(d, tol=1e-12):
    s = np.sign(np.where(np.abs(d) > tol, d, 0))
    s = s[s != 0]
    return int(np.sum(s[1:] != s[:-1])) if len(s) else 0


def is_monotone(y, tol=1e-12):
    dy = np.diff(y)
    return bool(np.all(dy >= -tol) or np.all(dy <= tol))


def random_support_only(rng, n):
    return random_dag(n, rng, kind="support", p_edge=rng.choice([0.3, 0.5, 0.8]))


# ---------------------------------------------------------------- P21 / prop:dfquad-support-no-strong
def check_P21(trials=4000, seed=21):
    """Support-only DFQuAD: (a) 1 - f_z(s) = c_z (1-s)^{k_z} exactly (k_z = #paths x->z);
    (b) Delta = f_t - f_t' changes strict sign at most once, for every pair (t, t')."""
    rng = random.Random(seed)
    closed_bad = sc_bad = pairs = 0
    maxk = 0
    for _ in range(trials):
        g = random_support_only(rng, rng.randint(3, 9))
        C = g.path_counts()
        # (a) exact closed form at three rational points
        for z in g.args:
            k = C["x"][z]
            maxk = max(maxk, k)
            vals = []
            for s in (Fr(1, 7), Fr(1, 3), Fr(5, 6)):
                vals.append((1 - fs(g, "DFQuAD", "x", s)[z].v) / (1 - s) ** k)
            if not (vals[0] == vals[1] == vals[2] and 0 <= vals[0] <= 1):
                closed_bad += 1
        # (b) sign changes on a grid (also rand. IS of x's ancestors is covered by tau)
        sig = sweep(g, "DFQuAD", "x", XS)
        for t, t2 in itertools.permutations(g.args, 2):
            pairs += 1
            if sign_changes(sig[t] - sig[t2]) > 1:
                sc_bad += 1
    return {"graphs": trials, "pairs": pairs, "closed_form_failures": closed_bad,
            "pairs_with_>1_sign_change": sc_bad, "max_paths_k": maxk}


def check_P21_fig5():
    s = sp.symbols("s")
    ft = 1 - sp.Rational(1, 2) * (1 - s)
    ft2 = 1 - sp.Rational(675, 1000) * (1 - s) ** 2
    rev = sp.solve(sp.Eq(ft, ft2), s)
    swap = sp.solve(sp.Eq(sp.diff(ft, s), sp.diff(ft2, s)), s)
    g = G({"x": Fr(1, 2), "t": Fr(1, 2), "t'": Fr(1, 10), "a": Fr(1, 4)}, [],
          [("x", "t"), ("x", "t'"), ("x", "a"), ("a", "t'")])
    ok = all(fs(g, "DFQuAD", "x", q)["t"].v == ft.subs(s, q) and fs(g, "DFQuAD", "x", q)["t'"].v == ft2.subs(s, q)
             for q in (sp.Rational(0), sp.Rational(1, 3), sp.Rational(7, 27), sp.Rational(1)))
    return {"closed forms match evaluator": ok, "ranking reverses at": rev, "contributions swap at": swap}


# ---------------------------------------------------------------- P23 / prop:dfquad-onepolarity-multitree
def check_P23(trials=3000, seed=23):
    """Attack-only or support-only multitrees under DFQuAD: every f_y affine in s (exact second
    differences at rational points); also a negative control: bipolar multitrees are not always affine."""
    rng = random.Random(seed)
    bad = n_args = 0
    ctrl_nonaffine = 0
    for i in range(trials):
        kind = "attack" if i % 2 else "support"
        g = random_dag(rng.randint(3, 10), rng, kind=kind, multitree=True, p_edge=0.5)
        assert g.topology()["multitree"]
        pts = [Fr(0), Fr(2, 9), Fr(1, 2), Fr(5, 7), Fr(1)]
        vals = [fs(g, "DFQuAD", "x", q) for q in pts]
        for z in g.args:
            n_args += 1
            ys = [v[z].v for v in vals]
            slopes = {(ys[j + 1] - ys[j]) / (pts[j + 1] - pts[j]) for j in range(4)}
            if len(slopes) > 1:
                bad += 1
        gb = random_dag(rng.randint(4, 8), rng, kind="bipolar", multitree=True, p_edge=0.6)
        vb = [fs(gb, "DFQuAD", "x", q) for q in pts]
        for z in gb.args:
            ys = [v[z].v for v in vb]
            if len({(ys[j + 1] - ys[j]) / (pts[j + 1] - pts[j]) for j in range(4)}) > 1:
                ctrl_nonaffine += 1
                break
    return {"graphs": trials, "argument curves": n_args, "non-affine": bad,
            "control: bipolar multitrees with a non-affine curve": ctrl_nonaffine}


# ---------------------------------------------------------------- P12 / Prop 3.2
def check_P12():
    q = sp.symbols("q")
    f = sp.Rational(1, 4) * (1 - q) * (sp.Rational(3, 10) + sp.Rational(7, 10) * q) ** 2
    crit = sp.solve(sp.diff(f, q), q)
    g = G({"x": Fr(1, 2), "a": Fr(7, 10), "b": Fr(7, 10), "c": Fr(1), "d": Fr(1, 2), "t": Fr(1, 2)},
          [("x", "a"), ("x", "b"), ("x", "d"), ("d", "c"), ("a", "t"), ("b", "t"), ("c", "t")], [])
    agree = all(fs(g, "DFQuAD", "x", Fr(z))["t"].v == f.subs(q, sp.Rational(z)) for z in ("0", "1/3", "11/21", "1"))
    r = [0, sp.Rational(11, 21), 1]
    rows = {}
    for name, sstar in (("r'", sp.Rational(11, 21)), ("f(r')", f.subs(q, sp.Rational(11, 21))), ("0.03", sp.Rational(3, 100))):
        rows[name] = [float(f.subs(q, z) - sstar) for z in r]
    # Figure 3 as printed: tau(t) = 0.2
    g2 = G({**g.tau, "t": Fr(1, 5)}, g.att, g.sup)
    mx = max(float(fs(g2, "DFQuAD", "x", Fr(k, 1000))["t"].v) for k in range(1001))
    # P19: t' isolated with IS 0.04 at 0, 0.52, 1
    p19 = [float(f.subs(q, z)) - 0.04 for z in (0, sp.Rational(52, 100), 1)]
    return {"f matches evaluator": agree, "critical points": crit, "f(11/21)": f.subs(q, sp.Rational(11, 21)),
            "f(0)": f.subs(q, 0), "diffs at r,r',r''": rows, "Fig3 as printed: max FS(t)": mx,
            "P19 FS(t)-0.04 at 0,0.52,1": p19}


def check_P12_ii(trials=600, seed=12):
    """Prop 3.2(ii) is a theorem about regular functions; as a sanity check, every strong witness
    found by grid search on random graphs also has a weak one (sign change of Ctrb_t - Ctrb_t')."""
    rng = random.Random(seed)
    strong = weak_too = 0
    for _ in range(trials):
        g = random_dag(rng.randint(3, 7), rng)
        for sem in SEMS:
            sig = sweep(g, sem, "x", XS)
            for t, t2 in itertools.permutations([a for a in g.args if a != "x"], 2):
                d = sig[t] - sig[t2]
                if sign_changes(d, 1e-9) >= 2:
                    strong += 1
                    if not is_monotone(d, 1e-13):
                        weak_too += 1
    return {"strong (grid)": strong, "of which Delta not monotone": weak_too}


# ---------------------------------------------------------------- P16/P34 polarity-monotone, P38 mt-shape
def check_polarity(trials=1500, seed=34):
    rng = random.Random(seed)
    viol = curves = 0
    for _ in range(trials):
        g = random_dag(rng.randint(3, 9), rng, p_edge=0.5)
        P = g.path_parities()
        for sem in SEMS:
            sig = sweep(g, sem, "x", XS)
            for z in g.args:
                par = P["x"][z]
                if len(par) == 1:
                    curves += 1
                    dy = np.diff(sig[z])
                    if (0 in par and np.any(dy < -1e-12)) or (1 in par and np.any(dy > 1e-12)):
                        viol += 1
    return {"single-polarity curves": curves, "violations": viol}


def check_mt_shape(trials=1500, seed=38):
    """In multitrees, a non-monotone Delta (weak PNM) needs: x reaches both, neither topic on the
    other's path, and equal attack parity after the split."""
    rng = random.Random(seed)
    viol = found = 0
    for _ in range(trials):
        g = random_dag(rng.randint(3, 9), rng, p_edge=0.55, multitree=True)
        C = g.path_counts(); P = g.path_parities()
        for sem in SEMS:
            sig = sweep(g, sem, "x", XS)
            for t, t2 in itertools.combinations(g.args, 2):
                d = sig[t] - sig[t2]
                if is_monotone(d, 1e-12):
                    continue
                found += 1
                reach = C["x"][t] and C["x"][t2]
                on_path = C[t][t2] or C[t2][t]
                # last common argument b of the two paths: common ancestor-or-self on both paths with max depth
                common = [b for b in g.args if C["x"][b] and C[b][t] and C[b][t2]]
                b = max(common, key=lambda z: g.order.index(z)) if common else None
                par_ok = b is not None and P[b][t] == P[b][t2]
                if not (reach and not on_path and par_ok):
                    viol += 1
    return {"non-monotone Delta found": found, "violations of the shape conditions": viol}


# ---------------------------------------------------------------- P36 qe-fig4, depth2, nm-min-size
def check_qe_fig4(trials=20000, seed=36):
    rng = random.Random(seed)
    h = lambda z: z * z / (1 + z * z)
    hp = lambda z: 2 * z / (1 + z * z) ** 2
    dis = n_pos = 0
    margins = []
    for _ in range(trials):
        ta, tb, tc, td, tt = [rng.random() if rng.random() < 0.85 else rng.choice([0.0, 1.0]) for _ in range(5)]
        g = G({"x": 0.5, "a": ta, "b": tb, "c": tc, "d": td, "t": tt},
              [("x", "a"), ("x", "b"), ("x", "d"), ("d", "c"), ("a", "t"), ("b", "t"), ("c", "t")], [])
        y = sweep(g, "QuadraticEnergy", "x", XS)["t"]
        nm = not is_monotone(y, 1e-13)
        if tt > 0 and tc * td > 0:
            th = (ta + tb) / (tc * td)
            zs = np.linspace(td / 2, td, 4001)
            m, M = hp(zs).min(), hp(zs).max()
            crit = m < th < M
            margins.append(min(abs(th - m), abs(th - M)))
        else:
            crit = False
        n_pos += crit
        if nm != crit and (not margins or margins[-1] > 1e-3):
            dis += 1
    return {"random IS": trials, "criterion true": n_pos, "disagreements (away from boundary)": dis}


def check_depth2(trials=3000, seed=361):
    """Prop depth2: QE, all x->t paths of length 2, x the only parent of every intermediate."""
    rng = random.Random(seed)
    viol = tested = 0
    for _ in range(trials):
        k = rng.randint(1, 4)
        M = [f"m{i}" for i in range(k)]
        ex = [f"e{i}" for i in range(rng.randint(0, 3))]   # extra parents of t (not reachable from x)
        tau = {"x": 0.5, "t": rng.random(), **{m: rng.random() for m in M}, **{e: rng.random() for e in ex}}
        att, sup = [], []
        for m in M:
            (att if rng.random() < 0.5 else sup).append(("x", m))
            (att if rng.random() < 0.5 else sup).append((m, "t"))
        for e in ex:
            (att if rng.random() < 0.5 else sup).append((e, "t"))
            if rng.random() < 0.5:   # parents of x are allowed (not reachable from x)
                (att if rng.random() < 0.5 else sup).append((e, "x"))
        g = G(tau, att, sup)
        tested += 1
        if not is_monotone(sweep(g, "QuadraticEnergy", "x", XS)["t"], 1e-13):
            viol += 1
    return {"random L2P graphs": tested, "non-monotone": viol}


def enum_ao4_shapes():
    """Attack-only DAGs on x, a, b, t (x a source, every argument an ancestor of t, x->t paths of both
    parities), up to swapping a and b. Returns the list of edge sets."""
    nodes = ["x", "a", "b", "t"]
    shapes = set()
    for order in itertools.permutations(["a", "b"]):
        topo = ["x", *order, "t"]
        pairs = [(topo[i], topo[j]) for i in range(4) for j in range(i + 1, 4)]
        for mask in range(1 << len(pairs)):
            E = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
            g = G({n: 0.5 for n in nodes}, E, [])
            C = g.path_counts(); P = g.path_parities()
            if not all(C[n]["t"] for n in nodes):
                continue
            if P["x"]["t"] != {0, 1}:
                continue
            key = frozenset(E)
            sw = frozenset((({"a": "b", "b": "a"}.get(u, u)), {"a": "b", "b": "a"}.get(v, v)) for u, v in E)
            shapes.add(min(key, sw, key=lambda s: sorted(s)))
    return [sorted(s) for s in shapes]


def secant_poly_check(E, L):
    """Lemma S (T4_D1 3.4): P_G(lambda) = sum over x->t paths sgn * prod of lambda over internal args;
    sign-definite on the vertices of [0, L]^k implies f_t monotone."""
    g = G({n: 0.5 for n in ["x", "a", "b", "t"]}, E, [])
    paths = []
    def dfs(u, path):
        if u == "t":
            paths.append(path); return
        for (p, v) in E:
            if p == u:
                dfs(v, path + [v])
    dfs("x", ["x"])
    vals = []
    for la, lb in itertools.product([0, L], repeat=2):
        lam = {"a": la, "b": lb}
        tot = 0
        for p in paths:
            sgn = (-1) ** (len(p) - 1)   # attack-only: parity = length
            prod = 1
            for v in p[1:-1]:
                prod *= lam[v]
            tot += sgn * prod
        vals.append(tot)
    return min(vals) >= 0 or max(vals) <= 0, paths


def check_nm_min_size():
    shapes = enum_ao4_shapes()
    res = []
    for E in shapes:
        definite, paths = secant_poly_check(E, Fr(1, 4))
        res.append((E, definite))
    # also a numerical screen under EB with random IS on each shape
    rng = random.Random(4)
    hits = 0
    for E in shapes:
        for _ in range(3000):
            g = G({"x": 0.5, "a": rng.random(), "b": rng.random(), "t": rng.random()}, E, [])
            if not is_monotone(sweep(g, "EulerBased", "x", XS)["t"], 1e-14):
                hits += 1
    # 3-argument QE/EB: x->t and x->y->t with mixed polarity, random IS
    three = 0
    for sem in ("QuadraticEnergy", "EulerBased"):
        for _ in range(4000):
            sx, sy = rng.choice("+-"), rng.choice("+-")
            se = rng.choice("+-")
            if (sx == "-") == ((sy == "-") ^ (se == "-")):
                continue  # need mixed parity
            att = [e for e, sg in ((("x", "t"), sx), (("x", "y"), sy), (("y", "t"), se)) if sg == "-"]
            sup = [e for e, sg in ((("x", "t"), sx), (("x", "y"), sy), (("y", "t"), se)) if sg == "+"]
            g = G({"x": 0.5, "y": rng.random(), "t": rng.random()}, att, sup)
            if not is_monotone(sweep(g, sem, "x", XS)["t"], 1e-14):
                three += 1
    return {"attack-only 4-arg shapes (x source, all ancestors of t, both parities)": len(shapes),
            "sign-definite secant polynomial (L=1/4)": sum(d for _, d in res),
            "EB random-IS screen hits": hits, "3-arg QE/EB NM hits": three, "shapes": res}


# ---------------------------------------------------------------- P38 eb6
def check_eb6(trials=20000, seed=38):
    rng = random.Random(seed)
    dis_weak = strong_eb = df_bad = 0
    for _ in range(trials):
        w, w2, p, q = [rng.random() for _ in range(4)]
        g = G({"x": 0.5, "t": w, "t'": w2, "a": p, "b": q}, [("a", "t"), ("b", "t'")], [("x", "t"), ("x", "t'")])
        for sem in ("EulerBased", "EulerBasedTop"):
            sig = sweep(g, sem, "x", XS)
            d = sig["t"] - sig["t'"]
            if sign_changes(d, 1e-12) >= 2:
                strong_eb += 1
            if sem == "EulerBased":
                K, K2 = 1 - w * w, 1 - w2 * w2
                c, c2 = w * math.exp(-p), w2 * math.exp(-q)
                L = lambda z: math.sqrt(K * c) * (1 + c2 * z) - math.sqrt(K2 * c2) * (1 + c * z)
                crit = L(1) * L(math.e) < 0
                weak = not is_monotone(d, 1e-14)
                if crit != weak and min(abs(L(1)), abs(L(math.e))) > 1e-6:
                    dis_weak += 1
        if abs(w - w2) > 1e-3:
            for sem in ("DFQuAD", "SquaredDFQuAD", "QuadraticEnergy"):
                d = (lambda s: s["t"] - s["t'"])(sweep(g, sem, "x", XS))
                if is_monotone(d, 1e-15):
                    df_bad += 1
    return {"random IS": trials, "EB criterion disagreements": dis_weak, "EB/EBT strong found": strong_eb,
            "DFQuAD/SD/QE: tau(t)!=tau(t') but Delta monotone": df_bad}


# ---------------------------------------------------------------- P39 depth bounds
def check_P39():
    e = mp.e
    F = lambda w: (1 - w * w) * w * (e - 1 / e) / ((1 + w / e) * (1 + w * e))
    wmax = mp.findroot(lambda w: mp.diff(F, w), 0.39)
    # exact check that iota_w(1) - iota_w(-1) is the claimed expression
    w, a = sp.symbols("w a", positive=True)
    io = 1 - (1 - w ** 2) / (1 + w * sp.exp(a))
    expr = sp.simplify(io.subs(a, 1) - io.subs(a, -1) - (1 - w ** 2) * w * (sp.E - 1 / sp.E) / ((1 + w / sp.E) * (1 + w * sp.E)))
    # (iii) sketch's example pairs: turn of f_u - f_v
    qe = G({"x": 0.5, "u": 0.96, "v": 0.0}, [("x", "u"), ("x", "v")], [("u", "v")])
    eb = G({"x": 0.5, "u": 0.13, "v": 0.64}, [], [("x", "u"), ("x", "v")])
    dq = sweep(qe, "QuadraticEnergy", "x", XS); de = sweep(eb, "EulerBased", "x", XS)
    tq = dq["u"] - dq["v"]; te = de["u"] - de["v"]
    def turn(y):
        i = int(np.argmax(y)); j = int(np.argmin(y))
        pk = min(y[i] - y[:i + 1].min(), y[i] - y[i:].min()) if 0 < i < len(y) - 1 else 0
        vl = min(y[:j + 1].max() - y[j], y[j:].max() - y[j]) if 0 < j < len(y) - 1 else 0
        return ("peak", pk) if pk >= vl else ("valley", vl)
    # SD: range of the 1-Max influence over aggregates in [-1,1] is exactly 1/2 for every w
    sd = max(abs(((1 + w_) / 2 - w_ / 2) - 0.5) for w_ in np.linspace(0, 1, 101))
    return {"EBT: max_w (iota(1)-iota(-1))": (float(F(wmax)), float(wmax)), "formula identity": expr,
            "QE example f_u-f_v": turn(tq), "EB example f_u-f_v": turn(te), "SD range-1/2": sd}


# ---------------------------------------------------------------- P35 counterexamples
def check_P35():
    ie = lambda w, a: 1 - (1 - w * w) / (1 + w * mp.e ** a)
    with mp.workdps(40):
        # CE1: x, y support t; aggregation N - 2 max(0, N-1)^2; tau(y)=1, tau(t)=0.5
        ce1 = [ie(mp.mpf("0.5"), (1 + s) - 2 * max(0, s) ** 2) for s in (mp.mpf(0), mp.mpf("0.25"), mp.mpf(1))]
        # CE2: x -> y -> t (supports), e(z) = tau(z)(1 - 2g(1-g)), g = clip(A,0,1), sigma = iota_e(tau, A)
        def ce2(s):
            ex = s                      # A_x = 0, g = 0
            Ay = ex; gy = min(1, max(0, Ay)); ey = 1 * (1 - 2 * gy * (1 - gy))
            At = ey
            return ie(mp.mpf("0.5"), At)
        ce2v = [ce2(mp.mpf(s)) for s in ("0", "0.5", "1")]
    # CE3: p supports t; aggregation 1 if supported; influence w + a*4w(1-w)^2
    ce3 = [w + 4 * w * (1 - w) ** 2 for w in (Fr(1, 4), Fr(1, 2), Fr(3, 4))]
    ce3_range = max(w + 4 * w * (1 - w) ** 2 for w in np.linspace(0, 1, 100001))
    # CE2 under the outgoing reading, condition (iv): y's only outgoing edge supports x;
    # increasing tau(y) must not decrease sigma(x).  Random test on chains/fans.
    rng = random.Random(35)
    viol = 0
    def ce2_eval(tau, att, sup):
        order = G(tau, att, sup).order
        e, sg = {}, {}
        for z in order:
            A = sum(e[u] for u, v in sup if v == z) - sum(e[u] for u, v in att if v == z)
            g_ = min(1.0, max(0.0, A))
            e[z] = tau[z] * (1 - 2 * g_ * (1 - g_))
            sg[z] = float(ie(mp.mpf(tau[z]), mp.mpf(A)))
        return sg
    for _ in range(3000):
        n = rng.randint(3, 6)
        g = random_dag(n, rng)
        # pick an edge (y, z) where it is y's only outgoing edge
        outs = {}
        for u, v in g.att + g.sup:
            outs.setdefault(u, []).append(v)
        cand = [(u, vs[0]) for u, vs in outs.items() if len(vs) == 1]
        if not cand:
            continue
        y, z = rng.choice(cand)
        a1, a2 = sorted([rng.random(), rng.random()])
        s1 = ce2_eval({**g.tau, y: a1}, g.att, g.sup)[z]
        s2 = ce2_eval({**g.tau, y: a2}, g.att, g.sup)[z]
        if (y, z) in g.sup and s2 < s1 - 1e-12: viol += 1
        if (y, z) in g.att and s2 > s1 + 1e-12: viol += 1
    return {"CE1 FS(t) at 0, .25, 1": [float(v) for v in ce1], "CE2 FS(t) at 0, .5, 1": [float(v) for v in ce2v],
            "CE3 FS(t) at 1/4, 1/2, 3/4": ce3, "CE3 influence max on [0,1]": ce3_range,
            "CE2 (iii)/(iv) random violations": viol}


if __name__ == "__main__":
    import json, sys
    for name, fn in [("P12", check_P12), ("P21 Fig 5", check_P21_fig5), ("P21", check_P21), ("P23", check_P23),
                     ("P12(ii) sanity", check_P12_ii), ("polarity-monotone", check_polarity), ("mt-shape", check_mt_shape),
                     ("qe-fig4", check_qe_fig4), ("depth2", check_depth2), ("nm-min-size", check_nm_min_size),
                     ("eb6", check_eb6), ("P39", check_P39), ("P35", check_P35)]:
        print(name, "->", fn(), flush=True)
