"""T6 critic: figures of the draft and of the proposals.  [Claude, T6 critic]

Parses every TikZ QBAG (\\argnode labels and +/- edges) in the snapshot's main.tex and in
proposals.tex, recomputes every printed FS label at the printed IS (exact rationals or
60-digit intervals, t6_critic_lib), and searches and certifies the effects the captions claim.
"""
import os, re
import numpy as np
from t6_critic_lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "supp", "overleaf-snapshot", "main.tex")
PROP = os.path.join(HERE, "supp", "proposals", "history", "proposals_R1.tex")  # the version the critic reviewed

ARG = {r"\argtt": "t'", r"\argt": "t", r"\argx": "x", r"\arga": "a", r"\argb": "b", r"\argc": "c",
       r"\argd": "d", r"\arge": "e", r"\argy": "y", r"\argz": "z", r"\argu": "u", r"\args": "s"}

# label of the graph subfloat -> (semantics, claimed effects)
FIGS = {
    # main.tex
    "fig:graph-intro": ("DFQuAD", "NM(t') strong"),
    "fig:graph-construction": ("DFQuAD", "strong"),
    "fig:graph-attack-only-dfquad": ("DFQuAD", "NM"),
    "fig:graph-support-only-dfquad": ("DFQuAD", "weak not-strong"),
    "fig:graph-tree-like-dfquad": ("DFQuAD", "weak strong"),
    "fig:graph-attack-only-qe": ("QuadraticEnergy", "NM"),
    "fig:graph-attack-only-sd-dfquad": ("SquaredDFQuAD", "NM"),
    "fig:graph-attack-only-eb": ("EulerBased", "NM"),
    "fig:graph-attack-only-ebt": ("EulerBasedTop", "NM"),
    "fig:graph-support-only-qe": ("QuadraticEnergy", "weak strong"),
    "fig:graph-support-only-sddfquad": ("SquaredDFQuAD", "weak strong"),
    "fig:graph-support-only-eb": ("EulerBased", "weak strong"),
    "fig:graph-support-only-ebt": ("EulerBasedTop", "weak strong"),
    # proposals.tex
    "fig:graph-support-only-qe-alt": ("QuadraticEnergy", "weak strong"),
    "fig:graph-attack-only-multitree-qe": ("QuadraticEnergy", "weak strong"),
    "fig:graph-attack-only-multitree-sddfquad": ("SquaredDFQuAD", "weak strong"),
    "fig:graph-attack-only-multitree-eb": ("EulerBased", "weak strong"),
    "fig:graph-attack-only-multitree-ebt": ("EulerBasedTop", "weak strong"),
    "fig:graph-nm-min-3-dfquad": ("DFQuAD", "NM"),
    "fig:graph-nm-min-3-sddfquad": ("SquaredDFQuAD", "NM"),
    "fig:graph-nm-min-3-ebt": ("EulerBasedTop", "NM"),
    "fig:graph-nm-min-qe4": ("QuadraticEnergy", "NM"),
    "fig:graph-nm-min-eb4": ("EulerBased", "NM"),
    "fig:graph-nm-min-eb5": ("EulerBased", "NM"),
    "fig:graph-nm-qe-fig4": ("QuadraticEnergy", "NM"),
    "fig:graph-p32-construction": ("DFQuAD", ""),
}


def parse_tikz(src):
    """{label: (tau, att, sup, fs_labels, is_labels)} for every tikzpicture preceded by a \\label{fig:graph-...}."""
    out = {}
    for m in re.finditer(r"\\label\{(fig:graph-[^}]*)\}\s*\\begin\{tikzpicture\}(.*?)\\end\{tikzpicture\}", src, re.S):
        lab, body = m.group(1), m.group(2)
        ids, isl, fsl = {}, {}, {}
        for nm in re.finditer(r"\\node\[[^\]]*\]\s*\((\w+)\)\s*at\s*\([^)]*\)\s*\{\\argnode\{(\\\w+)\}\{(.*?)\}\{(.*?)\}\}", body):
            tid, a, i, f = nm.groups()
            name = ARG[a]
            ids[tid] = name
            strip = lambda z: re.sub(r"\\textcolor\{orange\}\{([^}]*)\}", r"\1", z).strip()
            isl[name], fsl[name] = strip(i), strip(f)
        att, sup = [], []
        for em in re.finditer(r"\((\w+)\)\s*edge\s*node\[[^\]]*\]\s*\{([+-])\}\s*\((\w+)\)", body):
            u, sgn, v = em.groups()
            (sup if sgn == "+" else att).append((ids[u], ids[v]))
        out[lab] = (isl, fsl, att, sup)
    return out


def _f(v):
    return float(v.mid) if hasattr(v, "mid") else float(v)


def check_labels(lab, isl, fsl, att, sup, sem):
    """Compare printed FS labels with values at the printed IS. Returns list of mismatches."""
    tau = {}
    for a, z in isl.items():
        try:
            tau[a] = Fr(z)
        except Exception:
            tau[a] = None
    if any(v is None for v in tau.values()):
        sym = [a for a, v in tau.items() if v is None]
        tau = {a: (v if v is not None else Fr(0)) for a, v in tau.items()}
    else:
        sym = []
    g = G(tau, att, sup)
    vals = fs(g, sem, None, None)
    bad = []
    for a, z in fsl.items():
        if a in sym:
            continue
        try:
            printed = Fr(z)
        except Exception:
            bad.append((a, z, "unparsable")); continue
        nd = len(z.split(".")[1]) if "." in z else 0
        val = _f(vals[a].v)
        if abs(round(val, nd) - float(printed)) > 1e-12 and abs(val - float(printed)) > 0.5 * 10 ** -nd + 1e-12:
            bad.append((a, z, round(val, nd + 3)))
    return g, bad


def search_effects(g, sem, n=4001):
    """Grid search for NM on t / t', weak PNM and strong PNM for (x, t, t'); certify the best points."""
    xs = np.linspace(0, 1, n)
    sig = sweep(g, sem, "x", xs)
    res = {}

    def turn(y):
        i_max, i_min = int(np.argmax(y)), int(np.argmin(y))
        best = None
        for i in (i_max, i_min):
            if 0 < i < len(y) - 1:
                l = int(np.argmin(y[:i])) if i == i_max else int(np.argmax(y[:i]))
                r = i + 1 + (int(np.argmin(y[i + 1:])) if i == i_max else int(np.argmax(y[i + 1:])))
                m = min(abs(y[i] - y[l]), abs(y[i] - y[r]))
                if best is None or m > best[0]:
                    best = (m, (l, i, r))
        return best

    for who in ("t", "t'"):
        if who in sig:
            b = turn(sig[who])
            if b and b[0] > 1e-12:
                pts = [Fr(str(round(xs[k], 6))) for k in b[1]]
                v = [fs(g, sem, "x", p)[who].v for p in pts]
                res[f"NM({who})"] = (turn_margin(v, sem not in RATIONAL), [float(p) for p in pts])
    if "t" in sig and "t'" in sig:
        d = sig["t"] - sig["t'"]
        b = turn(d)
        if b and b[0] > 1e-12:
            pts = [Fr(str(round(xs[k], 6))) for k in b[1]]
            v = [fs(g, sem, "x", p) for p in pts]
            res["weak"] = (turn_margin([z["t"].v - z["t'"].v for z in v], sem not in RATIONAL), [float(p) for p in pts])
        best = None
        for sgn in (1, -1):
            pos_ = np.where(sgn * d > 1e-13)[0]
            neg = np.where(-sgn * d > 1e-13)[0]
            for j in neg:
                L = pos_[pos_ < j]; R = pos_[pos_ > j]
                if len(L) and len(R):
                    l = L[np.argmax(sgn * d[L])]; r = R[np.argmax(sgn * d[R])]
                    m = min(sgn * d[l], -sgn * d[j], sgn * d[r])
                    if best is None or m > best[0]:
                        best = (m, (l, j, r))
        if best:
            pts = [Fr(str(round(xs[k], 6))) for k in best[1]]
            v = [fs(g, sem, "x", p) for p in pts]
            res["strong"] = (strong_margin([z["t"].v - z["t'"].v for z in v], sem not in RATIONAL), [float(p) for p in pts])
    return {k: (float(m.a) if hasattr(m, "a") else float(m), p) for k, (m, p) in res.items()}


def run(verbose=True):
    rows = []
    for path, src_name in ((MAIN, "main.tex"), (PROP, "proposals.tex")):
        figs = parse_tikz(open(path, encoding="utf-8").read())
        for lab, (isl, fsl, att, sup) in figs.items():
            if lab not in FIGS:
                rows.append((src_name, lab, "no semantics assigned", None, None)); continue
            sem, claims = FIGS[lab]
            g, bad = check_labels(lab, isl, fsl, att, sup, sem)
            topo = g.topology()
            eff = search_effects(g, sem) if lab != "fig:graph-p32-construction" else {}
            rows.append((src_name, lab, sem, bad, eff, topo, len(g.args), claims))
            if verbose:
                tp = "".join(k[0].upper() for k, v in topo.items() if v)
                print(f"{src_name:13s} {lab:42s} {SHORT[sem]:9s} n={len(g.args)} topo={tp:4s} "
                      f"labels {'OK' if not bad else 'MISMATCH ' + str(bad)}")
                print(f"{'':14s} claims: {claims:18s} found: " +
                      ", ".join(f"{k} {m:.3g} at {p}" for k, (m, p) in eff.items()))
    return rows


if __name__ == "__main__":
    run()
