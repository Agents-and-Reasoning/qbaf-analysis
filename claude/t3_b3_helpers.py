"""Helpers for task T3, agent B3 (figures, TikZ, Table 1 check).  [Added by Claude]

Uses nmelib (unchanged). Everything numeric goes through nmelib's evaluators
(numpy sweep for curves, mpmath at 60 digits and QBAF-Py for certification).
"""
from __future__ import annotations

import json
import os
import re
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FIND = os.path.join(ROOT, "nme-supp", "findings")
FIG = os.path.join(FIND, "fig")
SNAP = os.path.join(ROOT, "nme-supp", "overleaf-snapshot")
DATA = os.path.join(HERE, "t3_data", "b3")

SEMS = L.SEMANTICS
SHORT = {"QuadraticEnergy": "QE", "DFQuAD": "DFQuAD", "SquaredDFQuAD": "SD-DFQuAD",
         "EulerBased": "EB", "EulerBasedTop": "EBT"}
LONG = {v: k for k, v in SHORT.items()}
SEM_ORDER = ["QE", "DFQuAD", "SD-DFQuAD", "EB", "EBT"]
ROWS = ["gen", "AO", "SO", "CP", "MT", "AOMT", "SOMT"]
ROW_NAME = {"gen": "General acyclic", "AO": "Attack-only", "SO": "Support-only",
            "CP": "Consistent polarity", "MT": "General multitree",
            "AOMT": "Attack-only multitree", "SOMT": "Support-only multitree"}
BLOCKS = ["NM", "weakPNM", "strongPNM"]


# ----------------------------------------------------------------------------- witnesses
def load_witnesses(files=("T1_witnesses.json", "T2_witnesses.json", "T3_witnesses.json",
                          "T3_B3_witnesses.json")):
    """id -> record, for every record of the five semantics (T2's CE* use toy semantics)."""
    out = {}
    for f in files:
        p = os.path.join(FIND, f)
        if not os.path.exists(p):
            continue
        for r in json.load(open(p, encoding="utf-8")):
            if r["semantics"] in SEMS:
                r = dict(r)
                r.setdefault("source_file", f)
                out[r["id"]] = r
    return out


def qbag(rec):
    g = rec["graph"]
    return L.QBAG(tau=dict(g["tau"]), att=[tuple(e) for e in g["att"]], sup=[tuple(e) for e in g["sup"]])


def reaches(G, u, v):
    if u == v:
        return True
    return (u, v) in G.path_parities()


def rows_of(G, x=None, t=None, t2=None):
    """Table 1 rows backed by a witness in G, from the nmelib predicates."""
    tp = G.topology()
    rows = ["gen"]
    if tp["attack_only"]:
        rows.append("AO")
    if tp["support_only"]:
        rows.append("SO")
    if tp["consistent_polarity"]:
        rows.append("CP")
    if tp["multitree"]:
        rows.append("MT")
        if tp["attack_only"]:
            rows.append("AOMT")
        if tp["support_only"]:
            rows.append("SOMT")
    return rows


def cells_of(rec, G=None):
    """Cells "<block>/<row>/<sem>" a record backs: derived from the predicates.
    A strong PNM witness also backs the weak cell (Prop 3.2(ii), PROVED in T2_C1)."""
    G = G or qbag(rec)
    sem = SHORT[rec["semantics"]]
    rows = rows_of(G)
    blocks = [rec["effect"]] + (["weakPNM"] if rec["effect"] == "strongPNM" else [])
    return [f"{b}/{r}/{sem}" for b in blocks for r in rows]


def certify(G, sem, x, t, t2, pts, effect, dps=60):
    if effect == "NM":
        return L.certify_nm(G, sem, x, t, list(pts), dps=dps)
    if effect == "weakPNM":
        return L.certify_weak_pnm(G, sem, x, t, t2, list(pts), dps=dps)
    return L.certify_strong_pnm(G, sem, x, t, t2, list(pts), dps=dps)


def certify_rec(rec, dps=60):
    G = qbag(rec)
    return certify(G, rec["semantics"], rec["x"], rec["t"], rec.get("t2"), rec["points"], rec["effect"], dps)


# ----------------------------------------------------------------------------- best points on a grid
def best_strong(d, xs):
    """Max over s1<s2<s3 of min(|d|) with an alternating sign pattern. Returns (margin, (i,j,k), sign)
    where sign=+1 means pattern +,-,+ of d."""
    best = (-np.inf, None, 0)
    n = len(d)
    for sgn in (1, -1):
        e = sgn * d  # want e>0, e<0, e>0
        pre = np.maximum.accumulate(e)
        pre_i = np.zeros(n, int)
        for i in range(1, n):
            pre_i[i] = i if e[i] >= e[pre_i[i - 1]] else pre_i[i - 1]
        suf = np.maximum.accumulate(e[::-1])[::-1]
        suf_i = np.zeros(n, int)
        suf_i[-1] = n - 1
        for i in range(n - 2, -1, -1):
            suf_i[i] = i if e[i] >= e[suf_i[i + 1]] else suf_i[i + 1]
        for j in range(1, n - 1):
            m = min(pre[j - 1], -e[j], suf[j + 1])
            if m > best[0]:
                best = (m, (pre_i[j - 1], j, suf_i[j + 1]), sgn)
    return best


def best_weak(d, xs):
    """Max over s1<s2<s3 of the turn margin min(|d(s2)-d(s1)|, |d(s2)-d(s3)|), s2 a strict extremum."""
    best = (-np.inf, None)
    n = len(d)
    for sgn in (1, -1):  # sgn=+1: peak at s2
        e = sgn * d
        pmin = np.minimum.accumulate(e)
        pmin_i = np.zeros(n, int)
        for i in range(1, n):
            pmin_i[i] = i if e[i] <= e[pmin_i[i - 1]] else pmin_i[i - 1]
        smin = np.minimum.accumulate(e[::-1])[::-1]
        smin_i = np.zeros(n, int)
        smin_i[-1] = n - 1
        for i in range(n - 2, -1, -1):
            smin_i[i] = i if e[i] <= e[smin_i[i + 1]] else smin_i[i + 1]
        for j in range(1, n - 1):
            m = min(e[j] - pmin[j - 1], e[j] - smin[j + 1])
            if m > best[0]:
                best = (m, (pmin_i[j - 1], j, smin_i[j + 1]))
    return best


def endpoint_strong(d):
    """Best strong triple of the form (0, s, 1) on the grid: margin, j."""
    e0, e1 = d[0], d[-1]
    if np.sign(e0) != np.sign(e1) or e0 == 0:
        return -np.inf, None
    sgn = np.sign(e0)
    j = int(np.argmax(-sgn * d[1:-1])) + 1
    return min(abs(e0), abs(e1), -sgn * d[j]), j


def endpoint_weak(d):
    best = (-np.inf, None)
    for j in range(1, len(d) - 1):
        for sgn in (1, -1):
            m = min(sgn * (d[j] - d[0]), sgn * (d[j] - d[-1]))
            if m > best[0]:
                best = (m, j)
    return best


def grid_points(G, sem, x="x", t="t", t2="t'", step=0.01, prefer_endpoints=0.9):
    """2-decimal witness points for weak and strong PNM. Uses (0, s, 1) when its margin is within
    `prefer_endpoints` of the best grid triple. Returns dict with grid margins and points."""
    xs = np.round(np.arange(0, 1 + step / 2, step), 10)
    sig = G.sweep(sem, x, xs)
    d = sig[t] - sig[t2]
    out = {}
    ms, ijk, sg = best_strong(d, xs)
    me, j = endpoint_strong(d)
    if ijk is not None and ms > 0:
        if j is not None and me >= prefer_endpoints * ms:
            out["strong"] = (float(me), (0.0, float(xs[j]), 1.0))
        else:
            out["strong"] = (float(ms), tuple(float(xs[i]) for i in ijk))
    mw, ijk = best_weak(d, xs)
    me, j = endpoint_weak(d)
    if ijk is not None and mw > 0:
        if j is not None and me >= prefer_endpoints * mw:
            out["weak"] = (float(me), (0.0, float(xs[j]), 1.0))
        else:
            out["weak"] = (float(mw), tuple(float(xs[i]) for i in ijk))
    return out


def sign_changes(G, sem, x="x", t="t", t2="t'", n=100001):
    xs = np.linspace(0, 1, n)
    sig = G.sweep(sem, x, xs)
    d = sig[t] - sig[t2]
    s = np.sign(d)
    idx = np.where(s[1:] * s[:-1] < 0)[0]
    return [float((xs[i] + xs[i + 1]) / 2) for i in idx]


def ctrb_diff(G, sem, s, x="x", t="t", t2="t'"):
    """Ctrb_t(x) - Ctrb_t'(x) at tau(x)=s: mpmath one-sided quotients (right if s<1 else left) and QBAF-Py."""
    lt, rt = L.ctrb_mp(G, sem, x, t, s)
    lt2, rt2 = L.ctrb_mp(G, sem, x, t2, s)
    mpv = (rt - rt2) if rt is not None else (lt - lt2)
    qp = L.qbafpy_ctrb(G, sem, x, t, s) - L.qbafpy_ctrb(G, sem, x, t2, s)
    return float(mpv), float(qp)


# ----------------------------------------------------------------------------- plots (paper style)
def plot_paper(G, sem, path=None, x="x", t="t", t2="t'", loc="best", ax=None, show=False):
    """Two curves as in the authors' `plot_example(qbaf, pseudo=True)` (non_monotonic_effects.ipynb,
    cell 5): black solid FS of t, black dashed FS of t', x-axis "IS of x"."""
    import matplotlib.pyplot as plt
    xs = np.linspace(0, 1, 1001)
    sig = G.sweep(sem, x, xs)
    own = ax is None
    if own:
        fig, ax = plt.subplots()
    ax.plot(xs, sig[t], color="black")
    ax.plot(xs, sig[t2], color="black", linestyle="--")
    ax.set_xlabel("IS of x")
    ax.set_ylabel("FS of t, respectively t'")
    ax.legend(["FS of t, given IS of x", "FS of t', given IS of x"], loc=loc)
    if own:
        if path:
            fig.savefig(path, format="pdf", bbox_inches="tight")
        if not show:
            plt.close(fig)
        return fig
    return ax


def plot_delta(G, sem, path=None, x="x", t="t", t2="t'", ax=None, show=False, pts=None):
    """Companion plot as in the authors' `plot_delta(qbaf)` (same notebook cell): FS of t - FS of t'."""
    import matplotlib.pyplot as plt
    xs = np.linspace(0, 1, 1001)
    sig = G.sweep(sem, x, xs)
    own = ax is None
    if own:
        fig, ax = plt.subplots()
    ax.plot(xs, sig[t] - sig[t2], color="black", label="Difference: FS of t - FS of t'")
    ax.axhline(0, color="grey", linestyle=":", linewidth=1, alpha=0.8, label="Zero line")
    if pts is not None:
        pv = G.sweep(sem, x, np.array(pts, float))
        ax.plot(pts, pv[t] - pv[t2], "o", color="black", markersize=4, label="witness points")
    ax.set_xlabel("IS of x")
    ax.set_ylabel("FS of t - FS of t'")
    ax.legend(loc="best")
    if own:
        fig.tight_layout()
        if path:
            fig.savefig(path, format="pdf", bbox_inches="tight")
        if not show:
            plt.close(fig)
        return fig
    return ax


# ----------------------------------------------------------------------------- TikZ (paper style)
def fmt(v, dec):
    """Round half away from zero in decimal (mpmath value), keep trailing zeros."""
    q = mp.mpf(10) ** dec
    r = mp.floor(mp.mpf(v) * q + mp.mpf("0.5")) / q
    return mp.nstr(r, 12, strip_zeros=False) if False else f"{float(r):.{dec}f}"


def fs_labels(G, sem, s=0.5, x="x", dps=60):
    """FS at tau(x)=s (the paper draws x with IS 0.50 and prints the FS at that IS)."""
    sig = G.fs_mp(sem, x, s, dps=dps)
    qp = L.qbafpy_fs(G, sem, x, s)
    return {n: (sig[n], qp[n]) for n in G.args}


def tikz(G, sem, layout, names, s=0.5, x="x", is_dec=2, fs_dec=2, label_pos=None, scale=0.8,
         node_ids=None, indent="    "):
    """TikZ in the paper's style: unanode nodes, \\argnode{name}{IS}{FS}, edges labelled + / -.
    layout: arg -> (X, Y); names: arg -> LaTeX macro (e.g. \\argt); label_pos: (u, v) -> left/right/above."""
    label_pos = label_pos or {}
    node_ids = node_ids or {n: ("tt" if n == "t'" else n) for n in G.args}
    labs = fs_labels(G, sem, s, x)
    lines = [f"\\begin{{tikzpicture}}[scale={scale}]"]
    for n in sorted(G.args, key=lambda a: (-layout[a][1], layout[a][0])):
        w = s if n == x else G.tau[n]
        X, Y = layout[n]
        isv = f"{float(w):.{is_dec}f}"
        fsv = fmt(labs[n][0], fs_dec)
        lines.append(f"{indent}\\node[unanode]    ({node_ids[n]})    at({X:g},{Y:g})  "
                     f"{{\\argnode{{{names[n]}}}{{{isv}}}{{{fsv}}}}};")
    lines.append(indent)
    for (u, v), sym in [(e, "-") for e in G.att] + [(e, "+") for e in G.sup]:
        pos = label_pos.get((u, v), "left")
        lines.append(f"{indent}\\path [->, line width=0.2mm]  ({node_ids[u]}) edge node[{pos}] {{{sym}}} ({node_ids[v]});")
    lines.append("\\end{tikzpicture}")
    return "\n".join(lines), labs


# ----------------------------------------------------------------------------- Table 1 of the snapshot
def parse_table1(path=None):
    """Marks of Table 1 in the snapshot: {(block,row,sem): 'cmark'|'xmark'|'???'}."""
    path = path or os.path.join(SNAP, "main.tex")
    src = open(path, encoding="utf-8").read()
    i = src.index("\\label{table:effects-overview}")
    body = src[i:src.index("\\end{tabular}", i)]
    block = None
    out = {}
    for line in body.splitlines():
        if "Nonmonotonic Effects" in line and "Pseudo" not in line:
            block = "NM"
        elif "(Weak) Pseudo" in line:
            block = "weakPNM"
        elif "Strong Pseudo" in line:
            block = "strongPNM"
        else:
            for r, nm in ROW_NAME.items():
                if line.strip().startswith(nm + " &"):
                    cells = [c.strip() for c in line.split("\\\\")[0].split("&")[1:]]
                    for sem, c in zip(SEM_ORDER, cells):
                        out[(block, r, sem)] = ("cmark" if "cmark" in c else "xmark" if "xmark" in c
                                                else "???" if "???" in c else c)
    return out
