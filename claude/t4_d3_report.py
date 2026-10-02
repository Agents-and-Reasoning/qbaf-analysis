"""T4 / D3: figure and witness-record helpers (used by T4_D3.ipynb).  [Written by Claude, task T4, agent D3]"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402
import t3_b2a_helpers as B  # noqa: E402
from t4_d3_helpers import SHORT, NMShape, depth_strong, triple_nm  # noqa: E402

# dataviz reference palette, slots 1-5 (validated with validate_palette.js: CVD and normal-vision checks pass; contrast
# relief by markers + direct labels + the tables in the findings)
SEM_COLOR = {"DFQuAD": "#2a78d6", "QuadraticEnergy": "#eb6834", "SquaredDFQuAD": "#1baf7a", "EulerBasedTop": "#eda100",
             "EulerBased": "#e87ba4"}
SEM_MARK = {"DFQuAD": "o", "QuadraticEnergy": "s", "SquaredDFQuAD": "^", "EulerBasedTop": "D", "EulerBased": "v"}
SEM_ORDER = ["DFQuAD", "QuadraticEnergy", "SquaredDFQuAD", "EulerBasedTop", "EulerBased"]


def best_nm(build, row, sem):
    c = [v for k, v in build["nm"].items() if k.startswith(f"{row}|{sem}|")]
    return max(c, key=lambda r: r["margin_mp"]) if c else None


def _series_panel(ax, table, title, ylabel=True, labels=True):
    ends = []
    for sem in SEM_ORDER:
        pts = sorted((n, v) for (s, n), v in table.items() if s == sem and v > 0)
        if not pts:
            continue
        ns, vs, run = [], [], 0.0
        for n, v in pts:                       # running maximum over n' <= n
            run = max(run, v)
            ns.append(n)
            vs.append(run)
        ax.plot(ns, vs, marker=SEM_MARK[sem], color=SEM_COLOR[sem], linewidth=1.6, markersize=6,
                markeredgecolor="white", markeredgewidth=0.8, label=SHORT[sem])
        ends.append([np.log10(vs[-1]), ns[-1], vs[-1], SHORT[sem]])
    if labels and ends:                         # direct labels at the line ends, de-overlapped in log10 units
        ends.sort()
        gap = 0.16
        ys = [e[0] for e in ends]
        for i in range(1, len(ys)):
            ys[i] = max(ys[i], ys[i - 1] + gap)
        for (ly, n_, v_, lab), y_ in zip(ends, ys):
            ax.annotate(lab, (n_, v_), xytext=(n_ + 0.12, 10 ** y_), textcoords="data", va="center", fontsize=7.5,
                        color="#333333")
    ax.set_yscale("log")
    ax.set_xticks([3, 4, 5, 6])
    ax.set_xlim(2.8, 7.1)
    ax.set_xlabel("number of arguments n")
    if ylabel:
        ax.set_ylabel("largest depth found, n' <= n")
    ax.set_title(title, fontsize=9.5)
    ax.grid(True, which="major", axis="y", color="#e6e6e6", linewidth=0.6)
    for sp_ in ("top", "right"):
        ax.spines[sp_].set_visible(False)


def magnitude_figure(build, nm_gen, nm_ao, path):
    """Top: NM depth vs n (general, attack-only) and strong-PNM depth vs n (row gen, x reaches both topics).
    Bottom: the arg-max NM curves (general QBAGs), one panel per semantics, paper style (black curve, 'IS of x')."""
    import matplotlib.pyplot as plt
    strong = {}
    for k, r in build["pnm"].items():
        eff, row, sem, n = k.split("|")
        if eff == "strongPNM" and row == "gen":
            strong[(sem, int(n))] = max(strong.get((sem, int(n)), 0.0), min(r["margin_mp"], r["margin_qbafpy"]))
    fig = plt.figure(figsize=(12.0, 7.2))
    gs = fig.add_gridspec(2, 15, height_ratios=[1.15, 1.0], hspace=0.62, wspace=2.4)
    ax1 = fig.add_subplot(gs[0, 0:5])
    ax2 = fig.add_subplot(gs[0, 5:10], sharey=ax1)
    ax3 = fig.add_subplot(gs[0, 10:15], sharey=ax1)
    _series_panel(ax1, nm_gen, "(a) NM, general QBAGs")
    _series_panel(ax2, nm_ao, "(b) NM, attack-only QBAGs", ylabel=False)
    _series_panel(ax3, strong, "(c) strong PNM, general (x reaches t and t')", ylabel=False)
    ax1.set_ylim(3e-5, 2.0)
    ax1.legend(loc="lower left", fontsize=7.5, frameon=False, ncol=2)
    xs = np.linspace(0, 1, 1001)
    for i, sem in enumerate(SEM_ORDER):
        ax = fig.add_subplot(gs[1, 3 * i:3 * i + 3])
        r = best_nm(build, "gen", sem)
        S = NMShape(r["n"], tuple(map(tuple, r["edges"])))
        y = S.sigma_t(sem, np.asarray(r["tau"])[None, :], xs)[0]
        ax.plot(xs, y, color="black", linewidth=1.3)
        pv = S.sigma_t(sem, np.asarray(r["tau"])[None, :], np.asarray(r["points"]))[0]
        ax.plot(r["points"], pv, "o", color=SEM_COLOR[sem], markersize=5, markeredgecolor="black", markeredgewidth=0.5)
        ax.set_title(f"({chr(100 + i)}) {SHORT[sem]}, n={r['n']}" + chr(10) + f"depth {r['margin_mp']:.3g}",
                     fontsize=8.5)
        ax.set_xlabel("IS of x", fontsize=8)
        if i == 0:
            ax.set_ylabel("FS of t, given IS of x", fontsize=8)
        ax.tick_params(labelsize=7)
        lo, hi = float(y.min()), float(y.max())
        pad = 0.08 * (hi - lo)
        ax.set_ylim(lo - pad, hi + pad)
        for sp_ in ("top", "right"):
            ax.spines[sp_].set_visible(False)
    fig.savefig(path, format="pdf", bbox_inches="tight")
    return fig


def paper_nm_plot(build, sem, path, row="gen"):
    """Paper style (the authors' plot_example): black curve 'FS of t, given IS of x', x-axis 'IS of x'."""
    import matplotlib.pyplot as plt
    r = best_nm(build, row, sem)
    S = NMShape(r["n"], tuple(map(tuple, r["edges"])))
    xs = np.linspace(0, 1, 1001)
    y = S.sigma_t(sem, np.asarray(r["tau"])[None, :], xs)[0]
    fig, ax = plt.subplots()
    ax.plot(xs, y, color="black")
    ax.set_xlabel("IS of x")
    ax.set_ylabel("FS of t")
    ax.legend(["FS of t, given IS of x"], loc="best")
    fig.savefig(path, format="pdf", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------- witness records
def _rec(wid, sem, effect, G, x, t, t2, pts, cert, paper_ref, notes, cells, nice=False, also_strong=None,
         x_reaches_both=None):
    tau = {k: (0.5 if k == x else float(v)) for k, v in G.tau.items()}
    return {"id": wid, "semantics": sem, "effect": effect,
            "graph": {"tau": tau, "att": [list(e) for e in G.att], "sup": [list(e) for e in G.sup]},
            "x": x, "t": t, "t2": t2, "points": [float(p) for p in pts],
            "margin_mp": float(cert["margin_mp"]), "margin_qbafpy": float(cert["margin_qbafpy"]),
            "topology": {k: bool(v) for k, v in G.topology().items()}, "paper_ref": paper_ref, "notes": notes,
            "n_args": len(G.args), "x_reaches_both": x_reaches_both, "also_strong": also_strong, "nice": nice,
            "cells": cells, "agent": "D3"}


def _ok(c):
    assert c["certified"], c
    return c


def witness_records(build):
    """All reported witnesses, re-certified (mpmath 60 digits + QBAF-Py)."""
    import t4_d3_build as Bd
    out = []
    for key in sorted(build["nm"]):
        row, sem, n = key.split("|")
        r = build["nm"][key]
        S = NMShape(r["n"], tuple(map(tuple, r["edges"])))
        G = S.qbag(r["tau"])
        c = _ok(L.certify_nm(G, sem, "x", "t", r["points"]))
        cells = ["NM/gen/" + sem] + (["NM/AO/" + sem] if G.is_attack_only() else [])
        out.append(_rec(f"T4D3-{SHORT[sem]}-{row}-NM-n{n}", sem, "NM", G, "x", "t", None, r["points"], c,
                        "Discussion (magnitudes); journal Prop 4.3",
                        f"Arg-max of the NM depth over the reduced {'attack-only' if row == 'AO' else 'general'} shapes "
                        f"with n={n} (DE + Nelder-Mead; source {r.get('source', '')}). Depth = margin. "
                        f"osc(sigma_t)={r['osc_t']:.6g}, relative depth {r['rel_depth']:.4f}, {r['turn']}.", cells))
    seen = {}
    for key in sorted(build["pnm"]):
        eff, row, sem, n = key.split("|")
        r = build["pnm"][key]
        sig = (eff, sem, tuple(map(tuple, r["edges"])), tuple(round(v, 12) for v in r["tau"]))
        if sig in seen:
            seen[sig]["cells"].append(f"{eff}/{row}/{sem}")
            continue
        S = B.Shape(r["n"], tuple(map(tuple, r["edges"])))
        G = S.qbag(r["tau"], as_str=False)
        f = L.certify_strong_pnm if eff == "strongPNM" else L.certify_weak_pnm
        c = _ok(f(G, sem, "x", "t", "t'", r["points"]))
        also = None
        if eff == "weakPNM":
            d = S.delta(sem, np.asarray(r["tau"])[None, :], np.linspace(0, 1, 2001))
            also = bool(depth_strong(d)[0] > 1e-12)
        rec = _rec(f"T4D3-{SHORT[sem]}-{row}-{'strong' if eff == 'strongPNM' else 'weak'}-n{n}", sem, eff, G, "x", "t",
                   "t'", r["points"], c, "Discussion (magnitudes); Table 1",
                   f"Arg-max of the {eff} depth in row {row} with n={n} (source {r.get('source', '')}). "
                   f"NM on a topic: {r.get('nm_on_topic')}.", [f"{eff}/{row}/{sem}"], also_strong=also,
                   x_reaches_both=True)
        seen[sig] = rec
        out.append(rec)
    for sem, r in build["fig4"].items():
        G, pts, c, kind, osc = Bd.fig4_certify(sem, r["tau"])
        _ok(c)
        out.append(_rec(f"T4D3-{SHORT[sem]}-fig4topo-NM-max", sem, "NM", G, "x", "t", None, pts, c,
                        "journal Fig 4 topology (first-draft Fig 2); earlier write-up Table 3",
                        f"DE optimum of the NM depth on the fixed attack-only topology (earlier table: {r['old']:.3g}).",
                        ["NM/gen/" + sem, "NM/AO/" + sem]))
    G = Bd.fam_dfquad_tent()
    out.append(_rec("T4D3-DFQuAD-gen-NM-tent-n5", "DFQuAD", "NM", G, "x", "t", None, [0, 0.5, 1],
                    _ok(L.certify_nm(G, "DFQuAD", "x", "t", [0, 0.5, 1])), "Discussion (magnitudes)",
                    "sigma(t) = 1-|2s-1|: depth 1, the largest possible value (closed form).", ["NM/gen/DFQuAD"], nice=True))
    for k in (1, 2, 3, 4):
        G = Bd.fam_dfquad_ao(k)
        out.append(_rec(f"T4D3-DFQuAD-AO-NM-family-k{k}", "DFQuAD", "NM", G, "x", "t", None, [0, 0.5, 1],
                        _ok(L.certify_nm(G, "DFQuAD", "x", "t", [0, 0.5, 1])), "Discussion (magnitudes)",
                        f"Attack-only family: sigma(t) = (1-s(1-s))^{k}, depth 1-(3/4)^{k} (closed form).",
                        ["NM/gen/DFQuAD", "NM/AO/DFQuAD"], nice=True))
    G = Bd.fam_fig4()
    out.append(_rec("T4D3-DFQuAD-fig4topo-NM-exact", "DFQuAD", "NM", G, "x", "t", None, [0, 0.5, 1],
                    _ok(L.certify_nm(G, "DFQuAD", "x", "t", [0, 0.5, 1])), "journal Fig 4 topology",
                    "Attains the proved supremum 1/4 on this topology (Prop F4(a)).", ["NM/gen/DFQuAD", "NM/AO/DFQuAD"],
                    nice=True))
    G = Bd.fam_dfquad_extreme_pnm()
    for eff, f in (("strongPNM", L.certify_strong_pnm), ("weakPNM", L.certify_weak_pnm)):
        out.append(_rec(f"T4D3-DFQuAD-gen-{'strong' if eff == 'strongPNM' else 'weak'}-extreme-n6", "DFQuAD", eff, G,
                        "x", "t", "t'", [0, 0.5, 1], _ok(f(G, "DFQuAD", "x", "t", "t'", [0, 0.5, 1])),
                        "Discussion (magnitudes)",
                        "Tent t plus t' attacked by t (IS 1): Delta = -1, 1, -1. Strong depth 1 and weak depth 2, the "
                        "largest possible values.", [f"{eff}/gen/DFQuAD"], nice=True, x_reaches_both=True,
                        also_strong=True if eff == "weakPNM" else None))
    grid = np.linspace(0, 1, 2001)
    for sem, base, w, k in (("QuadraticEnergy", Bd.BASE_QE, 0.0, 8), ("EulerBased", Bd.BASE_EB, 0.1, 16)):
        G, _ = Bd.amplified(sem, base, k, w)
        y = G.sweep(sem, "x", grid)["T"]
        p, dd, kind = triple_nm(y, grid)
        out.append(_rec(f"T4D3-{SHORT[sem]}-gen-NM-amplified-k{k}", sem, "NM", G, "x", "T", None, p,
                        _ok(L.certify_nm(G, sem, "x", "T", list(p))), "Discussion (magnitudes)",
                        f"Prop A(a) instance: k={k} copies of the topics of a 3-argument weak-PNM witness, constant "
                        f"shift, tau(T)={w}.", ["NM/gen/" + sem]))
    return out


def t3_best(effect="strongPNM", recertify=True):
    """Best T3 witness per (row, semantics) for an effect (findings/T3_witnesses.json), re-certified with nmelib.
    Returns {(row, sem_long): (margin, n_args, id, points)}; margin = min(mpmath, QBAF-Py) of the live re-certification."""
    import json
    from t4_d3_helpers import LONG, FINDINGS
    W = json.load(open(os.path.join(FINDINGS, "T3_witnesses.json"), encoding="utf-8"))
    best = {}
    for w in W:
        if w["effect"] != effect:
            continue
        for c in w.get("cells", []):
            eff, row, sem = c.split("/")
            if eff != effect:
                continue
            sem = LONG.get(sem, sem)
            m = min(w["margin_mp"], w["margin_qbafpy"])
            if (row, sem) not in best or m > best[(row, sem)][0]:
                best[(row, sem)] = (m, w["n_args"], w["id"], w)
    out = {}
    for k, (m, n, wid, w) in best.items():
        if recertify:
            g = w["graph"]
            G = L.QBAG({a: str(v) for a, v in g["tau"].items()}, [tuple(e) for e in g["att"]], [tuple(e) for e in g["sup"]])
            f = L.certify_strong_pnm if effect == "strongPNM" else L.certify_weak_pnm
            c = f(G, k[1], w["x"], w["t"], w["t2"], w["points"])
            assert c["certified"], wid
            m = min(c["margin_mp"], c["margin_qbafpy"])
        out[k] = (m, n, wid)
    return out
