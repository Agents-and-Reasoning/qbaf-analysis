"""Figures for revision R1 of the proposals (user feedback of 2026-10-04).  [Added by Claude]

* P12 (Prop 3.2(i)): why the draft's choice tau'(t') := r' fails, on Figure 4 plus an isolated t'.
* P18 (after Prop 4.3): the minimal-size nonmonotonic examples, drawn as graphs with plots.

Every curve and value goes through nmelib (numpy sweep for curves, mpmath at 60 digits and QBAF-Py for the
certificates). TikZ comes from t3_b3_helpers.tikz (the paper's style: IS and FS at tau(x) = 0.5).

    python r1_figures.py      # writes all PDFs, the TikZ file and the check file
"""
from __future__ import annotations

import json
import os
import shutil
import sys

import mpmath as mp
import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402
import t3_b3_helpers as H  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
FIND = os.path.join(ROOT, "nme-supp", "findings")
FIG = os.path.join(FIND, "fig")
UPLOAD = os.path.join(ROOT, "nme-supp", "proposals", "figures")
TEX_OUT = os.path.join(FIND, "R1_figures.tex")
CHECKS_OUT = os.path.join(FIND, "R1_checks.json")

NAMES = {"x": r"\argx", "t": r"\argt", "t'": r"\argtt", "a": r"\arga", "b": r"\argb", "c": r"\argc",
         "d": r"\argd"}
SHORT = H.SHORT


def load(ids):
    recs = {}
    for f in ("T2_witnesses.json", "T4_D1_witnesses.json", "T4_D2_witnesses.json"):
        for r in json.load(open(os.path.join(FIND, f), encoding="utf-8")):
            recs[r["id"]] = r
    return {i: recs[i] for i in ids}


# ----------------------------------------------------------------------------- P18 examples
# id -> (layout, edge-label positions, file stem)
P18 = {
    "T4D1-DFQuAD-AO-NM-n3": ({"x": (0, 4), "a": (2.5, 2), "t": (0, 0)},
                             {("x", "t"): "left", ("x", "a"): "right", ("a", "t"): "right"}, "R1_NM3_DFQuAD"),
    "T4D1-SD-DFQuAD-AO-NM-n3": ({"x": (0, 4), "a": (2.5, 2), "t": (0, 0)},
                                {("x", "t"): "left", ("x", "a"): "right", ("a", "t"): "right"}, "R1_NM3_SD-DFQuAD"),
    "T4D1-EBT-AO-NM-n3": ({"x": (0, 4), "a": (2.5, 2), "t": (0, 0)},
                          {("x", "t"): "left", ("x", "a"): "right", ("a", "t"): "right"}, "R1_NM3_EBT"),
    "T4D1-QE-AO-NM-n4": ({"x": (2, 4), "a": (0, 2), "b": (4, 2), "t": (2, 0)},
                         {("x", "a"): "left", ("x", "b"): "right", ("x", "t"): "right", ("a", "t"): "left",
                          ("b", "t"): "right"}, "R1_NM4_QE"),
    "T4D1-EB-L2-NM-n4": ({"x": (2, 4), "a": (0, 2), "b": (4, 2), "t": (2, 0)},
                         {("x", "a"): "left", ("x", "b"): "right", ("a", "t"): "left", ("b", "t"): "right"},
                         "R1_NM4_EB"),
    "T4D1-EB-AO-NM-n5": ({"x": (2, 6), "a": (0, 3), "b": (4, 4.5), "c": (4, 2), "t": (2, 0)},
                         {("x", "a"): "left", ("x", "b"): "right", ("b", "c"): "right", ("c", "a"): "above",
                          ("c", "t"): "right", ("a", "t"): "left"}, "R1_NM5_EB_AO"),
    "T4D2-QE-AO-NM-p12-best": ({"t": (4, 2), "c": (0, 2), "d": (0, 4), "a": (4, 4), "b": (2, 4), "x": (2, 6)},
                               {("a", "t"): "left", ("b", "t"): "left", ("c", "t"): "above", ("d", "c"): "left",
                                ("x", "a"): "left", ("x", "b"): "left", ("x", "d"): "left"}, "R1_NM_QE_fig4topo"),
}


def qbag(rec):
    return H.qbag(rec)


def plot_nm(G, sem, pts, path, decimals=3):  # small figure: readable text at 0.42\columnwidth
    """The paper's NM plot (black FS of t over IS of x, cf. the authors' plot_example), plus the three witness
    points. The y-axis is scaled to the curve, without an offset, so that small effects are visible."""
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FormatStrFormatter
    xs = np.linspace(0, 1, 2001)
    y = G.sweep(sem, "x", xs)["t"]
    pv = G.sweep(sem, "x", np.array(pts, float))["t"]
    fig, ax = plt.subplots(figsize=(3.6, 2.7))
    ax.plot(xs, y, color="black")
    ax.plot(pts, pv, "o", color="black", markersize=5, markerfacecolor="white", zorder=3)
    ax.set_xlabel("IS of x")
    ax.set_ylabel("FS of t")
    ax.yaxis.set_major_formatter(FormatStrFormatter(f"%.{decimals}f"))
    pad = 0.08 * (y.max() - y.min())
    ax.set_ylim(y.min() - pad, y.max() + pad)
    fig.savefig(path, format="pdf", bbox_inches="tight")
    plt.close(fig)


def p18_examples(write=True):
    recs = load(list(P18))
    out = []
    for rid, (layout, lpos, stem) in P18.items():
        r = recs[rid]
        G, sem = qbag(r), r["semantics"]
        cert = L.certify_nm(G, sem, "x", "t", r["points"])
        tz, labs = H.tikz(G, sem, layout, NAMES, s=0.5, label_pos=lpos,
                          fs_dec=4 if r["margin_mp"] < 1e-3 else (3 if r["margin_mp"] < 0.03 else 2))
        dec = 5 if r["margin_mp"] < 1e-3 else (4 if r["margin_mp"] < 1e-2 else 3)
        if write:
            plot_nm(G, sem, r["points"], os.path.join(FIG, stem + ".pdf"), decimals=dec)
        out.append({"id": rid, "semantics": SHORT[sem], "stem": stem, "n_args": len(G.args),
                    "tau": r["graph"]["tau"], "points": r["points"], "fs_at_points": cert["fs_mp"],
                    "margin_mp": cert["margin_mp"], "margin_qbafpy": cert["margin_qbafpy"],
                    "certified": cert["certified"], "topology": G.topology(), "tikz": tz})
    return out


# ----------------------------------------------------------------------------- P12: the construction of Prop 3.2(i)
def fig4_plus(sstar):
    """Figure 4 (attack-only, DFQuAD) plus an isolated argument t' with IS s*."""
    return L.QBAG(tau={"x": 0.5, "a": 0.7, "b": 0.7, "c": 1.0, "d": 0.5, "t": 0.5, "t'": sstar},
                  att=[("x", "a"), ("x", "b"), ("x", "d"), ("d", "c"), ("a", "t"), ("b", "t"), ("c", "t")])


def p12_exact():
    """Exact FS of t in Figure 4 under DFQuAD, as a function of s = IS of x, and the three choices of s*."""
    s = sp.symbols("s")
    f = sp.Rational(1, 4) * (1 - s) * (sp.Rational(3, 10) + sp.Rational(7, 10) * s) ** 2
    crit = sp.solve(sp.diff(f, s), s)
    r1 = sp.Rational(11, 21)
    assert r1 in crit
    peak = f.subs(s, r1)
    vals = {"f(0)": f.subs(s, 0), "f(11/21)": peak, "f(1)": f.subs(s, 1)}
    # the formula agrees with nmelib (60 digits) on a grid
    G = fig4_plus(0.03)
    dev = max(abs(G.fs_mp("DFQuAD", "x", q, dps=60)["t"] - mp.mpf(str(sp.N(f.subs(s, sp.nsimplify(q)), 70))))
              for q in ["0", "0.1", "0.25", "0.5", "0.52", "0.75", "1"])
    choices = {
        "draft: s* = r' = 11/21": r1,
        "s* = f(r') = 10/189": peak,
        "Figure 3: s* = 0.03": sp.Rational(3, 100),
    }
    rows = []
    for name, sstar in choices.items():
        d = f - sstar                         # FS(t) - FS(t') as a function of s
        at = [d.subs(s, q) for q in (0, r1, 1)]
        rows.append({"choice": name, "s_star": str(sstar), "s_star_float": float(sstar),
                     "delta_at_r_rp_rpp": [str(v) for v in at], "delta_float": [float(v) for v in at],
                     "max_delta_on_[0,1]": float(sp.N(peak - sstar)),
                     "strong_effect_at_these_points": bool((at[0] < 0 < at[1] and at[2] < 0) or
                                                          (at[0] > 0 > at[1] and at[2] > 0))})
    return {"f": str(sp.factor(f)), "critical_points": [str(c) for c in crit], "r": "0", "r'": "11/21", "r''": "1",
            "values": {k: str(v) for k, v in vals.items()},
            "values_float": {k: float(v) for k, v in vals.items()},
            "max_abs_dev_formula_vs_nmelib": float(dev), "choices": rows}


def p12_plots(write=True):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FormatStrFormatter
    G = fig4_plus(0.03)
    xs = np.linspace(0, 1, 2001)
    y = G.sweep("DFQuAD", "x", xs)["t"]
    r1, peak = 11 / 21, 10 / 189
    lines = [(11 / 21, "-.", "tab:red", r"FS of t' if its IS is $r' = 11/21$ (draft)"),
             (peak, "--", "tab:blue", r"FS of t' if its IS is $f(r') = 10/189$"),
             (0.03, ":", "tab:green", r"FS of t' if its IS is $0.03$ (Figure 3)")]
    pts = [(0, 0.0225, "r"), (r1, peak, "r'"), (1, 0.0, "r''")]
    out = {}
    for name, ylim in (("R1_P32_choices_full", (0, 0.56)), ("R1_P32_choices_zoom", (-0.002, 0.062))):
        fig, ax = plt.subplots(figsize=(4.4, 3.4))
        ax.plot(xs, y, color="black", label="FS of t, given IS of x")
        for v, ls, col, lab in lines:
            if ylim[0] <= v <= ylim[1]:
                ax.axhline(v, linestyle=ls, color=col, linewidth=1.4, label=lab)
        if name.endswith("zoom"):
            for px, py, lab in pts:
                ax.plot([px], [py], "o", color="black", markersize=5, markerfacecolor="white", zorder=3)
                ax.annotate(lab, (px, py), textcoords="offset points",
                            xytext=(6 if px < 1 else -16, 6), fontsize=10)
            ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
        ax.set_ylim(*ylim)
        ax.set_xlabel("IS of x")
        ax.set_ylabel("FS of t, respectively t'")
        ax.legend(loc="lower center" if name.endswith("zoom") else "center right", fontsize=7.5)
        path = os.path.join(FIG, name + ".pdf")
        if write:
            fig.savefig(path, format="pdf", bbox_inches="tight")
        plt.close(fig)
        out[name] = path
    # certificates for the three choices (nmelib, mpmath 60 digits and QBAF-Py), roles of t and t' as in Def 3.1
    certs = {}
    for sstar in (0.03, 0.04):
        c = L.certify_strong_pnm(fig4_plus(sstar), "DFQuAD", "x", "t'", "t", [0.0, 0.52, 1.0])
        certs[f"s*={sstar}"] = c
    return out, certs


def p12_tikz():
    """Figure 4's graph and labels (IS:FS at tau(x) = 0.5) plus the isolated t' with IS s*."""
    G = fig4_plus(0.03)
    layout = {"t": (4, 2), "c": (0, 2), "d": (0, 4), "a": (4, 4), "b": (2, 4), "x": (2, 6), "t'": (6.5, 2)}
    lpos = {("a", "t"): "left", ("b", "t"): "left", ("c", "t"): "above", ("d", "c"): "left", ("x", "a"): "left",
            ("x", "b"): "left", ("x", "d"): "left"}
    tz, _ = H.tikz(G, "DFQuAD", layout, NAMES, s=0.5, label_pos=lpos)
    # t' carries the symbolic IS s* (its FS equals its IS, for every IS of x)
    tz = "\n".join(ln if "(tt)" not in ln or "node[unanode]" not in ln else
                   ln.split("{\\argnode")[0] + "{\\argnode{\\argtt}{s^*}{s^*}};" for ln in tz.splitlines())
    return tz


def main(write=True):
    os.makedirs(FIG, exist_ok=True)
    ex = p18_examples(write)
    exact = p12_exact()
    plots, certs = p12_plots(write)
    tz12 = p12_tikz()
    if write:
        with open(TEX_OUT, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("% TikZ for revision R1 (generated by nme-nb/claude/r1_figures.py; IS and FS at tau(x) = 0.5)\n\n")
            fh.write("% P12: Figure 4 plus an isolated t' with IS s*\n" + tz12 + "\n\n")
            for e in ex:
                fh.write(f"% {e['id']} ({e['semantics']}, {e['n_args']} arguments)\n{e['tikz']}\n\n")
        json.dump({"p12_exact": exact, "p12_certificates": certs,
                   "p18_examples": [{k: v for k, v in e.items() if k != "tikz"} for e in ex]},
                  open(CHECKS_OUT, "w", encoding="utf-8"), indent=1, default=str)
        os.makedirs(UPLOAD, exist_ok=True)
        stems = [e["stem"] for e in ex] + list(plots)
        for st in stems:
            shutil.copy2(os.path.join(FIG, st + ".pdf"), os.path.join(UPLOAD, st + ".pdf"))
    return ex, exact, plots, certs, tz12


if __name__ == "__main__":
    ex, exact, plots, certs, tz12 = main()
    for e in ex:
        print(e["id"], e["semantics"], e["n_args"], "margins", e["margin_mp"], e["margin_qbafpy"], e["certified"])
    print(json.dumps(exact, indent=1))
    print({k: (v["margin_mp"], v["margin_qbafpy"], v["certified"]) for k, v in certs.items()})
