"""T6 worker: checks behind the T6 revision of nme-supp/proposals/proposals.tex.  [Written by Claude, task T6 (worker)]

Every number that the revision changed or moved is recomputed here, and the new arguments of the
revision (P35: the principle-based proof of Prop 4.1; P36: the short proof that EB needs five
arguments for an attack-only nonmonotonic effect) get exhaustive or random tests.

Evaluators:
* t6_critic_lib (the T6 critic's code, written from the draft's formulas, not from nmelib): exact
  rationals for QE, DFQuAD and SD-DFQuAD, 60-digit intervals for EB and EBT, exact contributions
  by forward-mode differentiation;
* nmelib.certify_* via t5_recertify.certify_record (mpmath at 60 digits and QBAF-Py);
* for the critic's findings quoted next to the TO CHECK notes of P21 and P23, a third, minimal
  exact DFQuAD evaluator written here (`dfquad_exact`), independent of both.

Run:  python t6_worker_checks.py   (writes nme-supp/findings/T6_worker_checks.json; about 3 minutes)
"""
from __future__ import annotations

import itertools
import json
import random
import re
import subprocess
import time
from fractions import Fraction as Fr
from pathlib import Path

import mpmath as mp
import numpy as np
import sympy as sp

from t6_critic_lib import G, SEMS, SHORT, RATIONAL, Kink, certify, ctrb, fs, sweep
from t6_critic_figs import parse_tikz
import t5_recertify as t5

HERE = Path(__file__).resolve().parent
SUPP = HERE.parent.parent / "nme-supp"
PROP = SUPP / "proposals" / "proposals.tex"
FIND = SUPP / "findings"
BEFORE_T6 = "da7ea10"          # last commit before the T6 worker (proposals.tex as reviewed by the critic)
XS = np.linspace(0, 1, 2001)


def is_monotone(y, tol=1e-12):
    d = np.diff(y)
    return bool(np.all(d >= -tol) or np.all(d <= tol))


def records():
    out = {}
    for f in sorted(FIND.glob("T*_witnesses.json")):
        for r in json.load(open(f, encoding="utf-8")):
            out.setdefault(r["id"], r)
    return out


def proposals_text(rev=None):
    if rev is None:
        return PROP.read_text(encoding="utf-8")
    return subprocess.run(["git", "show", f"{rev}:proposals/proposals.tex"], cwd=SUPP, capture_output=True,
                          text=True, encoding="utf-8", check=True).stdout


def balanced(s, i):
    """s[i] == '{': return the index after the matching '}'."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return j + 1
    raise ValueError("unbalanced")


def kc_and_to_check(s):
    s = "\n".join(l for l in s.splitlines() if not l.lstrip().startswith("%"))     # LaTeX text only, no comments
    kc = [s[m.start():balanced(s, m.end() - 1)] for m in re.finditer(r"\\KC\{", s)]
    tc = [s[m.start():balanced(s, m.end() - 1)] for m in re.finditer(r"\\textcolor\{red\}\{", s)]
    return kc, tc


# ------------------------------------------------------------------ 0. KC's text and the TO CHECK notes
def check_kc_unchanged():
    old, new = proposals_text(BEFORE_T6), proposals_text()
    kc0, tc0 = kc_and_to_check(old)
    kc1, tc1 = kc_and_to_check(new)
    return {"KC spans before/after": (len(kc0), len(kc1)), "KC spans identical": kc0 == kc1,
            "red TO CHECK before/after": (len(tc0), len(tc1)), "TO CHECK notes identical": tc0 == tc1}


# ------------------------------------------------------------------ 1. every witness cited in proposals.tex
def cited_ids(s):
    ids = []
    for line in s.splitlines():
        if line.startswith("%% Witnesses:"):
            ids += [w.strip() for w in line.split(":", 1)[1].split(",") if w.strip() and w.strip() != "none"]
    return sorted(set(ids))


def check_cited():
    recs = records()
    ids = cited_ids(proposals_text())
    rows, missing = [], [i for i in ids if i not in recs]
    for i in ids:
        if i not in recs:
            continue
        r = recs[i]
        row = {"id": i, "semantics": r["semantics"], "effect": r["effect"], "stored": r["margin_mp"]}
        if r["semantics"] in SEMS:
            row["critic_lib"], row["mode"] = certify(r)
        m_mp, m_lib, how = t5.certify_record(r)
        row.update(nmelib_mp=m_mp, nmelib_qbafpy_or_exact=m_lib, method=how)
        vals = [v for k, v in row.items() if k in ("critic_lib", "nmelib_mp", "nmelib_qbafpy_or_exact")]
        row["certified"] = all(v > 0 for v in vals)
        # CE2's second certificate is a margin of exact *aggregates* (t5_recertify), not of final strengths
        same_quantity = [v for k, v in row.items() if k in ("critic_lib", "nmelib_mp")
                         or (k == "nmelib_qbafpy_or_exact" and "aggregates" not in how)]
        row["max_dev_from_stored"] = max(abs(v - r["margin_mp"]) for v in same_quantity)
        rows.append(row)
    small = sorted(rows, key=lambda r: min(r.get("critic_lib", 1), r["nmelib_mp"]))[:5]
    return {"cited ids": len(ids), "missing": missing, "all certified": all(r["certified"] for r in rows),
            "max |margin - stored| (any evaluator)": max(r["max_dev_from_stored"] for r in rows),
            "smallest cited margins": [(r["id"], r["nmelib_mp"]) for r in small], "rows": rows}


# ------------------------------------------------------------------ 2. P33 remark (moved from P11): kinks
def check_kinks():
    main = parse_tikz((SUPP / "overleaf-snapshot" / "main.tex").read_text(encoding="utf-8"))
    def graph(label):
        isl, _, att, sup = main[label]
        return G({a: Fr(v) for a, v in isl.items()}, att, sup)
    out = {}
    # Fig 10 (EBT): x and b attack a; locate the tie sigma(x) = sigma(b) by bisection in 60-digit arithmetic
    g = graph("fig:graph-attack-only-ebt")
    out["Fig 10 attackers of a"] = sorted(g.parA["a"])
    lo, hi = Fr(47, 100), Fr(49, 100)
    def gap(s):
        v = fs(g, "EulerBasedTop", "x", s)
        d = v["x"].v - v["b"].v
        return float(d.mid)
    for _ in range(40):
        mid = (lo + hi) / 2
        if (gap(lo) < 0) == (gap(mid) < 0):
            lo = mid
        else:
            hi = mid
    out["Fig 10 tie at s"] = float(lo)
    left = [float(ctrb(g, "EulerBasedTop", "x", "t", lo - Fr(k, 10**5)).mid) for k in (1, 10, 100, 1000)]
    right = [float(ctrb(g, "EulerBasedTop", "x", "t", hi + Fr(k, 10**5)).mid) for k in (1, 10, 100, 1000)]
    out["Fig 10 Ctrb left of the tie"] = left
    out["Fig 10 Ctrb right of the tie"] = right
    # sign on all of [0,1] away from the tie (grid, exact intervals): never 0
    signs = set()
    for k in range(0, 1001, 5):
        s = Fr(k, 1000)
        try:
            c = ctrb(g, "EulerBasedTop", "x", "t", s)
            signs.add((s < lo, 1 if c.a > 0 else -1 if c.b < 0 else 0))
        except Kink:
            pass
    out["Fig 10 Ctrb sign (left of tie?, sign) on a 201-point grid"] = sorted(signs)
    # Fig 6 (DFQuAD): Delta' exact
    g6 = graph("fig:graph-tree-like-dfquad")
    d = {}
    for s in ("0", "1/5", "2/5", "79/100", "81/100", "9/10", "1"):
        d[s] = str(ctrb(g6, "DFQuAD", "x", "t", Fr(s)) - ctrb(g6, "DFQuAD", "x", "t'", Fr(s)))
    try:
        ctrb(g6, "DFQuAD", "x", "t", Fr(4, 5))
        d["4/5"] = "exists"
    except Kink:
        d["4/5"] = "kink (no contribution)"
    out["Fig 6 Delta' (exact)"] = d
    # K1 under SD-DFQuAD (backs "SD-DFQuAD" in the remark): one-sided contributions at s = 1/2
    r = records()["T2C1-K1-SDDFQuAD-NM-kink"]
    gk = G.from_record(r)
    eps = Fr(1, 10**12)
    out["K1 SD-DFQuAD Ctrb at 1/2 -/+ 1e-12"] = [float(ctrb(gk, "SquaredDFQuAD", r["x"], r["t"], Fr(1, 2) - eps)),
                                                  float(ctrb(gk, "SquaredDFQuAD", r["x"], r["t"], Fr(1, 2) + eps))]
    out["K1 SD-DFQuAD expected"] = [-5 / 968, 65 / 484]
    return out


# ------------------------------------------------------------------ 3. P12: the example and the shortened (ii)
def check_P12(trials=500, seed=12):
    q = sp.symbols("q")
    f = sp.Rational(1, 4) * (1 - q) * (sp.Rational(3, 10) + sp.Rational(7, 10) * q) ** 2
    g = G({"x": Fr(1, 2), "a": Fr(7, 10), "b": Fr(7, 10), "c": Fr(1), "d": Fr(1, 2), "t": Fr(1, 2)},
          [("x", "a"), ("x", "b"), ("x", "d"), ("d", "c"), ("a", "t"), ("b", "t"), ("c", "t")], [])
    agree = all(fs(g, "DFQuAD", "x", Fr(z))["t"].v == f.subs(q, sp.Rational(z)) for z in ("0", "1/7", "11/21", "3/4", "1"))
    crit = [c for c in sp.solve(sp.diff(f, q), q) if 0 <= c <= 1]
    rows = {}
    for name, sstar in (("s*=r'=11/21", sp.Rational(11, 21)), ("s*=f(r')", f.subs(q, sp.Rational(11, 21))),
                        ("s*=0.03", sp.Rational(3, 100))):
        rows[name] = [round(float(f.subs(q, z) - sstar), 4) for z in (0, sp.Rational(11, 21), 1)]
    # Prop 3.2(ii), as now proved via df-equivalence: every strong effect found on random graphs has
    # contribution differences of both strict signs (exact contributions, kinks skipped)
    rng = random.Random(seed)
    strong = both = 0
    from t6_critic_lib import random_dag
    for _ in range(trials):
        gg = random_dag(rng.randint(3, 7), rng)
        for sem in SEMS:
            sig = sweep(gg, sem, "x", XS)
            for t, t2 in itertools.permutations([a for a in gg.args if a != "x"], 2):
                dd = sig[t] - sig[t2]
                s_ = np.sign(np.where(np.abs(dd) > 1e-9, dd, 0)); s_ = s_[s_ != 0]
                if len(s_) == 0 or int(np.sum(s_[1:] != s_[:-1])) < 2:
                    continue
                strong += 1
                der = np.diff(dd)
                signs = set()
                for k in (int(np.argmax(der)), int(np.argmin(der))):
                    s = Fr(2 * k + 1, 2 * (len(XS) - 1))          # midpoint of the grid cell
                    try:
                        c = ctrb(gg, sem, "x", t, s) - ctrb(gg, sem, "x", t2, s)
                    except Kink:
                        continue
                    v = float(c.mid) if hasattr(c, "mid") else float(c)
                    signs.add(np.sign(v))
                both += signs >= {1.0, -1.0}
    return {"f(q) agrees with the DFQuAD evaluator (exact)": agree, "turning point in [0,1]": crit,
            "f(0), f(11/21), f(1)": [f.subs(q, 0), f.subs(q, sp.Rational(11, 21)), f.subs(q, 1)],
            "f(q) - s* at r, r', r''": rows,
            "strong effects found (grid) / with Ctrb differences of both signs (exact)": (strong, both)}


# ------------------------------------------------------------------ 4. P16/P17/P35: principle-based Prop 4.1
def random_cp_dag(rng, n, p_edge):
    """Random consistent-polarity DAG: a potential pi(v) = +-1; u -> v supports iff pi(u) = pi(v)."""
    names = ["x"] + [f"a{i}" for i in range(1, n)]
    rng.shuffle(names)
    pi = {v: rng.choice([1, -1]) for v in names}
    att, sup = [], []
    for i, j in itertools.combinations(range(n), 2):
        if rng.random() < p_edge:
            (sup if pi[names[i]] == pi[names[j]] else att).append((names[i], names[j]))
    tau = {v: round(rng.random(), 2) for v in names}
    return G(tau, att, sup)


def check_principle_based(trials=1200, seed=35):
    rng = random.Random(seed)
    n_curves = viol = viol_self = 0
    ce3_other = ce3_self = 0
    for _ in range(trials):
        g = random_cp_dag(rng, rng.randint(3, 8), rng.choice([0.3, 0.5, 0.8]))
        assert g.topology()["consistent_polarity"]
        for x in g.args:
            for sem in SEMS:
                sig = sweep(g, sem, x, XS)
                for t in g.args:
                    n_curves += 1
                    if not is_monotone(sig[t], 1e-12):
                        viol += 1
                        viol_self += t == x
            # CE3: FS = tau + [has a supporter] * 4 tau (1 - tau)^2; contributor x
            for t in g.args:
                tau_t = XS if t == x else np.full_like(XS, float(g.tau[t]))
                y = tau_t + (1.0 if g.parS[t] else 0.0) * 4 * tau_t * (1 - tau_t) ** 2
                if not is_monotone(y, 1e-12):
                    if t == x:
                        ce3_self += 1
                    else:
                        ce3_other += 1
    # CE3: conditions (iii)/(iv) and (i)/(ii) hold trivially; sources keep their IS (aggregate 0)
    ce3 = [w + 4 * w * (1 - w) ** 2 for w in (Fr(1, 4), Fr(1, 2), Fr(3, 4))]
    ce3_max = max(w + 4 * w * (1 - w) ** 2 for w in np.linspace(0, 1, 100001))
    # CE2: x -> y -> t (supports), tau(y) = 1, tau(t) = 1/2; exact aggregates of t, then iota_e
    def ce2(s):
        e_x = s
        g_y = min(Fr(1), max(Fr(0), e_x))
        e_y = 1 * (1 - 2 * g_y * (1 - g_y))
        return e_y
    A = [ce2(Fr(s)) for s in ("0", "1/2", "1")]
    with mp.workdps(40):
        ie = lambda w, a: 1 - (1 - w * w) / (1 + w * mp.e ** a)
        ce2v = [float(ie(mp.mpf("0.5"), mp.mpf(a.numerator) / a.denominator)) for a in A]
    return {"five semantics: FS curves on random consistent-polarity DAGs (all x, t incl. x = t)": n_curves,
            "five semantics: non-monotone curves": viol, "of which x = t": viol_self,
            "CE3: non-monotone curves with t != x / t = x": (ce3_other, ce3_self),
            "CE3 FS(t) at 1/4, 1/2, 3/4 (exact)": [str(v) for v in ce3], "CE3 influence max on [0,1]": ce3_max,
            "CE2 aggregate of t at 0, 1/2, 1 (exact)": [str(a) for a in A], "CE2 FS(t) at 0, 1/2, 1": ce2v}


# ------------------------------------------------------------------ 5. P18 and P43: QE on the Fig 4 topology
def check_qe_fig4topo(trials=20000, seed=18):
    prop = parse_tikz(proposals_text())
    isl, fsl, att, sup = prop["fig:graph-nm-qe-fig4"]
    g = G({a: Fr(v) for a, v in isl.items()}, att, sup)
    y = sweep(g, "QuadraticEnergy", "x", np.linspace(0, 1, 200001))["t"]
    k = int(np.argmax(y))
    s_peak = Fr(k, 200000)
    v0, vp, v1 = (fs(g, "QuadraticEnergy", "x", s)["t"].v for s in (Fr(0), s_peak, Fr(1)))
    drawn = {"IS": {a: str(v) for a, v in isl.items()}, "FS(t) at 0, peak, 1": [float(v0), float(vp), float(v1)],
             "peak at s": float(s_peak), "rise = fall (exact lower bound)": float(min(vp - v0, vp - v1)),
             "rises then falls": vp > v0 and vp > v1}
    best = certify(records()["T4D3-QE-fig4topo-NM-max"])
    # random IS: no larger effect (EVIDENCE only; DE found 4.69e-3)
    rng = random.Random(seed)
    xs = np.linspace(0, 1, 401)
    top = 0.0
    for _ in range(trials):
        tau = {"x": 0.5, "a": rng.random(), "b": rng.random(), "c": rng.random(), "d": rng.random(), "t": rng.random()}
        gg = G(tau, att, sup)
        yy = sweep(gg, "QuadraticEnergy", "x", xs)["t"]
        rise = np.max(yy - np.minimum.accumulate(yy)); fall = np.max(np.maximum.accumulate(yy) - yy)
        top = max(top, min(rise, fall))
    # T4_D3 Prop F4(b) (for INDEX.md only): bound 3sqrt3/8 * 1/8 * (3sqrt3/8 - 1/2), sup psi at d = 1 (grid)
    hp = lambda z: 2 * z / (1 + z * z) ** 2
    ds = np.linspace(1e-6, 1, 20001)
    psi = np.array([d * (hp(np.linspace(d / 2, d, 801)).max() - hp(np.linspace(d / 2, d, 801)).min()) for d in ds])
    m = 3 * np.sqrt(3) / 8
    return {"drawn figure (preview Fig 21)": drawn, "DE optimum T4D3-QE-fig4topo-NM-max": best,
            f"largest depth in {trials} random IS (401-point grid)": top,
            "F4(b): argmax psi, psi(1), bound": (float(ds[int(np.argmax(psi))]), float(psi[-1]), m / 8 * (m - 0.5))}


# ------------------------------------------------------------------ 6. P25/P39: the table of depths
TABLE = {  # row -> ids in Table 1 order (QE, DFQuAD, SD-DFQuAD, EB, EBT)
    "Nonmon., general": ["T4D3-QE-gen-NM-n6", "T4D3-DFQuAD-gen-NM-n5", "T4D3-SD-DFQuAD-gen-NM-n6", "T4D1-EB-DIR-NM-n6",
                         "T4D3-EBT-gen-NM-n6"],
    "Nonmon., attack-only": ["T4D3-QE-AO-NM-n6", "T4D3-DFQuAD-AO-NM-n6", "T4D3-SD-DFQuAD-AO-NM-n3", "T4D3-EB-AO-NM-n6",
                             "T4D3-EBT-AO-NM-n3"],
    "Strong, general": ["T4D3-QE-gen-strong-n5", "T4D3-DFQuAD-gen-strong-n5", "T4D3-SD-DFQuAD-gen-strong-n5",
                        "T4D3-EB-gen-strong-n5", "T4D3-EBT-gen-strong-n5"],
    "Nonmon., Figure": ["T4D3-QE-fig4topo-NM-max", "T4D3-DFQuAD-fig4topo-NM-exact", "T4D3-SD-DFQuAD-fig4topo-NM-max",
                        "T4D3-EB-fig4topo-NM-max", "T4D3-EBT-fig4topo-NM-max"],
}


def parse_cell(c):
    c = c.strip().strip("$").replace(" ", "")
    m = re.fullmatch(r"([0-9.]+)\\cdot10\^\{(-?\d+)\}", c)
    return float(m.group(1)) * 10 ** int(m.group(2)) if m else float(c)


def sig3(v):
    return float(f"{v:.3g}")


def check_depth_table():
    s = proposals_text()
    recs = records()
    out, ok = {}, True
    for row, ids in TABLE.items():
        line = next(l for l in s.splitlines() if l.startswith(row))
        printed = [parse_cell(c.replace(r"\\", "")) for c in line.split("&")[1:]]
        rows = []
        for pid, pv in zip(ids, printed):
            r = recs[pid]
            m, mode = certify(r)
            n = len(r["graph"]["tau"])
            good = m > 0 and abs(sig3(m) - pv) <= 1e-12 * max(1, pv) + 1e-15
            ok &= good
            rows.append((SHORT[r["semantics"]], pid, n, m, pv, good))
        out[row] = rows
    # the bounds of the last row (Prop depth-bounds) and the "one to three orders" of P25
    e = mp.e
    F = lambda w: (1 - w * w) * w * (e - 1 / e) / ((1 + w / e) * (1 + w * e))
    wmax = mp.findroot(lambda w: mp.diff(F, w), 0.39)
    gen = {k: certify(recs[i])[0] for k, i in zip(["QE", "DFQuAD", "SD", "EB", "EBT"], TABLE["Nonmon., general"])}
    ao = {k: certify(recs[i])[0] for k, i in zip(["QE", "DFQuAD", "SD", "EB", "EBT"], TABLE["Nonmon., attack-only"])}
    orders = {f"{c} {k}": float(mp.log10(d["DFQuAD"] / d[k])) for c, d in (("general", gen), ("attack-only", ao))
              for k in ("EB", "EBT")}
    out["every printed value = certified margin to 3 significant digits"] = ok
    out["EBT bound: max_w (iota(1) - iota(-1)) and argmax"] = (float(F(wmax)), float(wmax))
    out["orders of magnitude below DFQuAD (P25: one to three)"] = orders
    return out


# ------------------------------------------------------------------ 7. P36: EB attack-only needs five arguments
def all_ao4_graphs():
    """All attack-only DAGs on the labelled arguments x, p, q, t (every edge set compatible with some order)."""
    nodes = ["x", "p", "q", "t"]
    seen = set()
    for order in itertools.permutations(nodes):
        pairs = [(order[i], order[j]) for i in range(4) for j in range(i + 1, 4)]
        for mask in range(1 << 6):
            E = frozenset(pairs[i] for i in range(6) if mask >> i & 1)
            seen.add(E)
    return [sorted(E) for E in seen]


def paths(E, a, b):
    out = []
    def dfs(u, path):
        if u == b:
            out.append(path); return
        for (s, v) in E:
            if s == u and v not in path:
                dfs(v, path + [v])
    dfs(a, [a])
    return out


def check_eb_ao4(trials=1500, seed=36):
    graphs = all_ao4_graphs()
    both, caseA, caseB, other = 0, 0, 0, []
    forms = set()
    lam = sp.symbols("l_p l_q")
    for E in graphs:
        P = paths(E, "x", "t")
        if {len(p) % 2 for p in P} != {0, 1}:        # node count parity: len(p) - 1 edges
            continue
        both += 1
        if ("x", "t") in E:
            caseA += 1
            others = [p for p in P if len(p) > 2]
            bound = sum(Fr(1, 4) ** (len(p) - 2) for p in others)
            assert len(others) <= 3 and bound <= Fr(9, 16), (E, bound)
        else:
            odd = [p for p in P if (len(p) - 1) % 2 == 1]
            if not (len(odd) == 1 and len(odd[0]) == 4):
                other.append(E); continue
            caseB += 1
            a, b = odd[0][1], odd[0][2]
            L = {a: lam[0], b: lam[1]}
            poly = sum((-1) ** (len(p) - 1) * sp.Mul(*[L[v] for v in p[1:-1]]) for p in P)
            forms.add(str(sp.factor(poly)))
    # numerical screen under EB: random IS on every graph with both parities
    rng = random.Random(seed)
    hits = tested = 0
    for E in graphs:
        P = paths(E, "x", "t")
        if {len(p) % 2 for p in P} != {0, 1}:
            continue
        for _ in range(trials):
            g = G({v: rng.random() for v in "xpqt"}, list(E), [])
            tested += 1
            if not is_monotone(sweep(g, "EulerBased", "x", XS)["t"], 1e-14):
                hits += 1
    # the Lipschitz constant of the Euler-based influence in the aggregate: (1 - w^2) y / (1 + y)^2 <= 1/4
    w = np.linspace(0, 1, 1001)[:, None]; a = np.linspace(-20, 20, 4001)[None, :]
    y = w * np.exp(a)
    slope = ((1 - w * w) * y / (1 + y) ** 2).max()
    five = certify(records()["T4D1-EB-AO-NM-n5"])
    return {"attack-only DAGs on 4 labelled arguments": len(graphs), "with x->t paths of both parities": both,
            "case 'x attacks t' (other paths <= 3, sum <= 9/16)": caseA, "case 'odd path x->a->b->t'": caseB,
            "neither case": len(other), "secant sums in the second case": sorted(forms),
            "EB random-IS screen: curves / non-monotone": (tested, hits),
            "max d iota_e / d alpha": float(slope), "5-argument EB witness (T4D1-EB-AO-NM-n5)": five}


# ------------------------------------------------------------------ 8. P36: the asymmetric influence example
def check_sum_asym():
    r = records()["T4D1-SUMasym-L2P-NM-n4"]
    gr = r["graph"]
    g = G({a: Fr(str(v)) for a, v in gr["tau"].items()}, gr["att"], gr["sup"])
    def ev(s):
        sig = {}
        for a in g.order:
            w = s if a == "x" else g.tau[a]
            al = sum((sig[u] for u in g.parS[a]), Fr(0)) - sum((sig[u] for u in g.parA[a]), Fr(0))
            m1 = max(Fr(0), -al); m2 = max(Fr(0), al) ** 2            # h(z) = z/(1+z) below 0, z^2/(1+z^2) above
            sig[a] = w - w * m1 / (1 + m1) + (1 - w) * m2 / (1 + m2)
        return sig["t"]
    vals = [ev(Fr(s)) for s in ("0", "7/20", "1")]
    shape = {"att": gr["att"], "sup": gr["sup"], "tau": gr["tau"]}
    return {"graph": shape, "FS(t) at 0, 0.35, 1 (exact)": [str(v) for v in vals],
            "as decimals": [round(float(v), 4) for v in vals], "margin": float(min(vals[0] - vals[1], vals[2] - vals[1])),
            "stored margin": r["margin_mp"]}


# ------------------------------------------------------------------ 9. the critic's findings quoted next to TO CHECK (P21, P23)
def dfquad_exact(tau, att, sup, x, s):
    """Minimal exact DFQuAD (product aggregation, Linear(1) influence); independent of both libraries."""
    order, done = [], set()
    nodes = list(tau)
    while len(order) < len(nodes):
        for v in nodes:
            if v not in done and all(u in done for (u, w) in att + sup if w == v):
                order.append(v); done.add(v)
    sig = {}
    for v in order:
        w = s if v == x else tau[v]
        pa = Fr(1)
        for (u, z) in att:
            if z == v:
                pa *= 1 - sig[u]
        ps = Fr(1)
        for (u, z) in sup:
            if z == v:
                ps *= 1 - sig[u]
        al = pa - ps
        sig[v] = w + (1 - w) * al if al >= 0 else w + w * al
    return sig


def check_P21_P23_quotes(n_so=400, n_mt=400, seed=2123):
    rng = random.Random(seed)
    # P21: 1 - f_z(s) = c_z (1-s)^{k_z} on support-only DAGs (exact at 4 points), k_z = number of paths x -> z
    bad_closed = n_pairs = bad_pairs = 0
    pts = [Fr(0), Fr(1, 3), Fr(1, 2), Fr(4, 5)]
    for _ in range(n_so):
        n = rng.randint(3, 7)
        names = ["x"] + [f"a{i}" for i in range(1, n)]
        sup = [(names[i], names[j]) for i, j in itertools.combinations(range(n), 2) if rng.random() < 0.5]
        tau = {v: Fr(rng.randint(0, 100), 100) for v in names}
        vals = [dfquad_exact(tau, [], sup, "x", s) for s in pts]
        for z in names:
            k = len(paths(sup, "x", z)) if z != "x" else 1
            c = None
            for s, v in zip(pts, vals):
                lhs, base = 1 - v[z], (1 - s) ** k
                if base == 0:
                    continue
                c = lhs / base if c is None else c
                bad_closed += lhs != c * base
        ys = np.linspace(0, 1, 401)
        sw = [dfquad_exact({**tau}, [], sup, "x", Fr(i, 400)) for i in range(401)]
        for t, t2 in itertools.permutations(names[1:], 2):
            n_pairs += 1
            d = np.array([float(v[t] - v[t2]) for v in sw])
            sg = np.sign(np.where(np.abs(d) > 1e-12, d, 0)); sg = sg[sg != 0]
            bad_pairs += len(sg) > 0 and int(np.sum(sg[1:] != sg[:-1])) > 1
    # P23: attack-only / support-only multitrees: every f_z affine (exact second differences at 5 points)
    non_affine = curves = 0
    for _ in range(n_mt):
        n = rng.randint(3, 8)
        names = ["x"] + [f"a{i}" for i in range(1, n)]
        E = []
        for j in range(1, n):                       # a random forest-like multitree: each new node gets <= 2 parents
            for i in rng.sample(range(j), min(j, rng.choice([1, 1, 2]))):
                cand = E + [(names[i], names[j])]
                if all(len(paths(cand, u, v)) <= 1 for u in names[:j + 1] for v in names[:j + 1] if u != v):
                    E = cand
        kind = rng.choice(["att", "sup"])
        tau = {v: Fr(rng.randint(0, 100), 100) for v in names}
        pts5 = [Fr(i, 4) for i in range(5)]
        vals = [dfquad_exact(tau, E if kind == "att" else [], E if kind == "sup" else [], "x", s) for s in pts5]
        for z in names:
            curves += 1
            y = [v[z] for v in vals]
            non_affine += any(y[i] - 2 * y[i + 1] + y[i + 2] != 0 for i in range(3))
    return {"P21: support-only DAGs": n_so, "closed-form mismatches": bad_closed,
            "topic pairs": n_pairs, "pairs whose difference changes strict sign twice": bad_pairs,
            "P23: attack-only/support-only multitrees": n_mt, "FS curves": curves, "non-affine curves": non_affine}


CHECKS = [("0. KC text and TO CHECK notes unchanged", check_kc_unchanged),
          ("1. every cited witness, two evaluators", check_cited),
          ("2. P33 remark (kinks)", check_kinks),
          ("3. P12 example and (ii)", check_P12),
          ("4. P16/P17/P35 principle-based Prop 4.1", check_principle_based),
          ("5. P18/P43 QE on the Fig 4 topology", check_qe_fig4topo),
          ("6. P25/P39 table of depths", check_depth_table),
          ("7. P36 EB attack-only lower bound", check_eb_ao4),
          ("8. P36 asymmetric influence example", check_sum_asym),
          ("9. critic's findings next to TO CHECK (P21, P23)", check_P21_P23_quotes)]


def main():
    out = {}
    for name, fn in CHECKS:
        t0 = time.time()
        res = fn()
        out[name] = res
        show = {k: v for k, v in res.items() if k != "rows"} if isinstance(res, dict) else res
        print(f"== {name}  ({time.time() - t0:.0f} s)")
        for k, v in show.items():
            print(f"   {k}: {v}")
    json.dump(out, open(FIND / "T6_worker_checks.json", "w", encoding="utf-8"), indent=1, default=str)
    return out


if __name__ == "__main__":
    main()
