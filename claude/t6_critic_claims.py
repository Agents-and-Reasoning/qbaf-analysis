"""T6 critic: the numerical claims in the appendix of the draft and in the proposals.  [Claude, T6 critic]

Contributions (Def. 3.1) are computed exactly (rationals) or enclosed (60-digit intervals) by
forward-mode differentiation in t6_critic_lib, not by finite differences.
"""
import os
from fractions import Fraction as Fr
import mpmath as mp
from t6_critic_lib import *
from t6_critic_figs import parse_tikz, MAIN, PROP, FIGS

_main = parse_tikz(open(MAIN, encoding="utf-8").read())
_prop = parse_tikz(open(PROP, encoding="utf-8").read())


def graph_of(label, src="main", tau_override=None):
    isl, fsl, att, sup = (_main if src == "main" else _prop)[label]
    tau = {a: Fr(v) for a, v in isl.items() if v != "s^*"}
    tau.update(tau_override or {})
    return G(tau, att, sup)


def f(v):
    return float(v.mid) if hasattr(v, "mid") else float(v)


def ctrb_pair(g, sem, s, t="t", t2="t'"):
    out = []
    for who in (t, t2):
        if who not in g.tau:
            continue
        try:
            out.append(f(ctrb(g, sem, "x", who, Fr(str(s)))))
        except Kink as e:
            out.append(f"kink ({e})")
    return out


def contribution_claims():
    """'set G<-tau(x)=a, then G<-tau(x)=b' items: NM needs Ctrb_t of opposite signs at a and b;
    weak PNM needs Ctrb_t - Ctrb_t' of opposite signs."""
    items = [
        # (where, figure label, src, semantics, effect, a, b)
        ("draft App. Prop 4.3 QE", "fig:graph-attack-only-qe", "main", "QuadraticEnergy", "NM", 0.1, 0.6),
        ("draft App. Prop 4.3 DFQuAD", "fig:graph-attack-only-dfquad", "main", "DFQuAD", "NM", 0.2, 0.6),
        ("draft App. Prop 4.3 SD", "fig:graph-attack-only-sd-dfquad", "main", "SquaredDFQuAD", "NM", 0.6, 0.1),
        ("draft App. Prop 4.3 EB", "fig:graph-attack-only-eb", "main", "EulerBased", "NM", 0.8, 0.2),
        ("draft App. Prop 4.3 EBT", "fig:graph-attack-only-ebt", "main", "EulerBasedTop", "NM", 0.6, 0.1),
        ("draft App. Prop 4.5 DFQuAD", "fig:graph-support-only-dfquad", "main", "DFQuAD", "weak", 0, 0.9),
        ("draft App. Prop 4.6 DFQuAD", "fig:graph-tree-like-dfquad", "main", "DFQuAD", "weak", 0.1, 0.9),
        ("P27 QE (Fig 11)", "fig:graph-support-only-qe", "main", "QuadraticEnergy", "weak", 0.9, 0.2),
        ("P27 SD (Fig 12)", "fig:graph-support-only-sddfquad", "main", "SquaredDFQuAD", "weak", 0.1, 0.9),
        ("P27 EB (new Fig 13)", "fig:graph-support-only-eb", "prop", "EulerBased", "weak", 0.1, 0.9),
        ("P27 EBT (Fig 14)", "fig:graph-support-only-ebt", "main", "EulerBasedTop", "weak", 0.7, 0.8),
        ("P28 QE AOMT", "fig:graph-attack-only-multitree-qe", "prop", "QuadraticEnergy", "weak", 0.8, 0.1),
        ("P28 SD AOMT", "fig:graph-attack-only-multitree-sddfquad", "prop", "SquaredDFQuAD", "weak", 0.1, 0.9),
        ("P28 EB AOMT", "fig:graph-attack-only-multitree-eb", "prop", "EulerBased", "weak", 0.9, 0.1),
        ("P28 EB AOMT under EBT", "fig:graph-attack-only-multitree-eb", "prop", "EulerBasedTop", "weak", 0.9, 0.1),
        ("P28 EBT AOMT", "fig:graph-attack-only-multitree-ebt", "prop", "EulerBasedTop", "weak", 0.1, 0.5),
        ("P29 (comment) QE alt", "fig:graph-support-only-qe-alt", "prop", "QuadraticEnergy", "weak", 0.9, 0.3),
    ]
    rows = []
    for where, lab, src, sem, eff, a, b in items:
        g = graph_of(lab, src)
        ca, cb = ctrb_pair(g, sem, a), ctrb_pair(g, sem, b)
        if any(isinstance(z, str) for z in ca + cb):
            ok = "kink"
        elif eff == "NM":
            ok = ca[0] * cb[0] < 0
        else:
            ok = (ca[0] - ca[1]) * (cb[0] - cb[1]) < 0
        rows.append((where, sem, eff, a, b, ca, cb, ok))
    return rows


def strong_claims():
    """Three-point strong items: printed Delta = FS(t) - FS(t') at the three points."""
    items = [
        ("P27 QE (Fig 11)", "fig:graph-support-only-qe", "main", "QuadraticEnergy", (0, 0.5, 1), (-0.0010, 0.0019, -0.016)),
        ("P27 SD (Fig 12)", "fig:graph-support-only-sddfquad", "main", "SquaredDFQuAD", (0, 0.7, 1), (0.018, -0.0032, 0.0029)),
        ("P27 EB (new Fig 13)", "fig:graph-support-only-eb", "prop", "EulerBased", (0, 0.6, 1), (0.0013, -0.0012, 0.0011)),
        ("P27 EBT (Fig 14)", "fig:graph-support-only-ebt", "main", "EulerBasedTop", (0, 0.7, 1), (0.010, -0.012, 0.027)),
        ("P28 QE AOMT", "fig:graph-attack-only-multitree-qe", "prop", "QuadraticEnergy", (0, 0.4, 1), (-0.030, 0.030, -0.034)),
        ("P28 DFQuAD Fig 6", "fig:graph-tree-like-dfquad", "main", "DFQuAD", (0, 0.8, 1), (0.020, -0.060, 0.080)),
        ("P28 SD AOMT", "fig:graph-attack-only-multitree-sddfquad", "prop", "SquaredDFQuAD", (0, 0.4, 1), (0.0032, -0.0031, 0.0032)),
        ("P28 EB AOMT", "fig:graph-attack-only-multitree-eb", "prop", "EulerBased", (0, 0.4, 1), (-4.2e-4, 3.3e-4, -3.4e-4)),
        ("P28 EB AOMT under EBT", "fig:graph-attack-only-multitree-eb", "prop", "EulerBasedTop", (0, 0.4, 1), (-4.2e-4, 3.3e-4, -3.4e-4)),
        ("P28 EBT AOMT", "fig:graph-attack-only-multitree-ebt", "prop", "EulerBasedTop", (0, 0.46, 1), (0.0045, -0.0045, 0.0045)),
        ("P29 QE alt", "fig:graph-support-only-qe-alt", "prop", "QuadraticEnergy", (0, 0.5, 1), (-0.020, 0.011, -0.016)),
    ]
    rows = []
    for where, lab, src, sem, pts, printed in items:
        g = graph_of(lab, src)
        ds = []
        for s in pts:
            v = fs(g, sem, "x", Fr(str(s)))
            ds.append(f(v["t"].v - v["t'"].v))
        sig = all((d > 0) == (p > 0) for d, p in zip(ds, printed))
        alt = ds[0] * ds[1] < 0 and ds[1] * ds[2] < 0
        # does each printed value round correctly (to its significant digits)?
        def rounds(p, d):
            sp = f"{abs(p):.2g}" if abs(p) >= 1e-3 else f"{abs(p):.2g}"
            return abs(d - p) <= 0.51 * 10 ** (mp.floor(mp.log10(abs(p))) - (len(str(abs(p)).replace('0.', '').lstrip('0')) - 1))
        rows.append((where, sem, pts, [float(f"{d:.4g}") for d in ds], printed, sig and alt))
    return rows


if __name__ == "__main__":
    print("== contributions ('set a, then b')")
    for r in contribution_claims():
        where, sem, eff, a, b, ca, cb, ok = r
        fmt = lambda c: "[" + ", ".join(f"{z:+.4g}" if not isinstance(z, str) else z for z in c) + "]"
        print(f"{where:28s} {SHORT[sem]:9s} {eff:5s} s={a}: Ctrb(t),Ctrb(t')={fmt(ca)}  s={b}: {fmt(cb)}  -> {ok}")
    print("== strong three-point items (Delta = FS(t) - FS(t'))")
    for r in strong_claims():
        print(f"{r[0]:24s} {SHORT[r[1]]:9s} pts={r[2]} computed={r[3]} printed={r[4]} alternate&signs={r[5]}")
