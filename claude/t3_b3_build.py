"""T3 / agent B3: figures, TikZ, witness records, Table 1 check, LaTeX snippets.  [Added by Claude]

Run: python t3_b3_build.py   (about 1-2 min). Writes
  nme-supp/findings/fig/T3B3_*.pdf, nme-supp/findings/T3_B3_witnesses.json,
  nme-supp/findings/T3_table1.tex, nme-supp/findings/T3_B3_snippets.tex,
  nme-nb/claude/t3_data/b3/build.json (all numbers used by the notebook and the findings file).
"""
from __future__ import annotations

import json
import os
import sys
from decimal import ROUND_HALF_UP, Decimal

import matplotlib

matplotlib.use("Agg")
import mpmath as mp  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402
import t3_b3_helpers as H  # noqa: E402

os.makedirs(H.DATA, exist_ok=True)
os.makedirs(H.FIG, exist_ok=True)

# ----------------------------------------------------------------------------- graphs
TWO_CHAINS = {"x": (2, 6), "a": (0, 3), "b": (4, 3), "t": (0, 0), "t'": (4, 0)}
TWO_CHAINS_POS = {("x", "a"): "left", ("a", "t"): "left", ("x", "b"): "right", ("b", "t'"): "right"}

# QE attack-only multitree found by t3_b3_refine.py (job QE_AOMT_6b, exhaustive 0.05 grid; best 1-decimal IS)
QE_AOMT_GRAPH = {"tau": {"x": 0.5, "k": 0.6, "a": 1.0, "b": 0.8, "t": 0.8, "t'": 0.9},
                 "att": [["x", "a"], ["a", "t"], ["x", "b"], ["b", "t'"], ["k", "a"]], "sup": []}

FIGS = [
    # ---- new figures
    dict(key="F13new", status="new (replaces Fig 13)", label="fig:support-only-eb", topo="SOMT",
         source="T3B2b-EB-SOMT-strong-n5-nice", sems=["EulerBased"], pdf="T3B3_SOMT_EB.pdf",
         rename={"a1": "a", "b1": "b"}, layout=TWO_CHAINS, label_pos=TWO_CHAINS_POS, fs_dec=3,
         caption="Weak and strong pseudo-nonmonotonic effect in a support-only multitree-like QBAG, given EB semantics."),
    dict(key="AOMT-QE", status="new", label="fig:attack-only-multitree-qe", topo="AOMT",
         source=QE_AOMT_GRAPH, source_note="t3_b3_refine.py job QE_AOMT_6b", sems=["QuadraticEnergy"],
         pdf="T3B3_AOMT_QE.pdf", rename={"k": "c"},
         layout={"k": (0, 6), "x": (3, 6), "a": (0, 3), "b": (4, 3), "t": (0, 0), "t'": (4, 0)},
         label_pos={("x", "a"): "above", ("k", "a"): "left", ("a", "t"): "left", ("x", "b"): "right",
                    ("b", "t'"): "right"}, fs_dec=2,
         caption="Weak and strong pseudo-nonmonotonic effect in an attack-only multitree-like QBAG, given QE semantics."),
    dict(key="AOMT-SD", status="new", label="fig:attack-only-multitree-sddfquad", topo="AOMT",
         source="T3B2b-SD-AOMT-strong-n6-nice", sems=["SquaredDFQuAD"], pdf="T3B3_AOMT_SD-DFQuAD.pdf",
         rename={"c1": "a", "c2": "b", "z1": "c"},
         layout={"z1": (0, 6), "x": (3, 6), "c1": (0, 3), "c2": (4, 3), "t": (0, 0), "t'": (4, 0)},
         label_pos={("x", "c1"): "above", ("z1", "c1"): "left", ("c1", "t"): "left", ("x", "c2"): "right",
                    ("c2", "t'"): "right"}, fs_dec=3,
         caption="Weak and strong pseudo-nonmonotonic effect in an attack-only multitree-like QBAG, given SD-DFQuAD semantics."),
    dict(key="AOMT-EB", status="new", label="fig:attack-only-multitree-eb", topo="AOMT",
         source="T3B2b-EB-AOMT-strong-n5-nice", sems=["EulerBased", "EulerBasedTop"], pdf="T3B3_AOMT_EB.pdf",
         rename={}, layout=TWO_CHAINS, label_pos=TWO_CHAINS_POS, fs_dec=3,
         caption=("Weak and strong pseudo-nonmonotonic effect in an attack-only multitree-like QBAG, given EB "
                  "semantics. (No argument has more than one attacker, so EBT assigns the same final strengths.)")),
    dict(key="AOMT-EBT", status="new", label="fig:attack-only-multitree-ebt", topo="AOMT",
         source="T3B2b-EBT-AOMT-strong-n6-nice", sems=["EulerBasedTop"], pdf="T3B3_AOMT_EBT.pdf",
         rename={"c1": "a", "c2": "b", "z1": "c"},
         layout={"z1": (2, 1.5), "x": (2, 6), "c1": (0, 3), "c2": (4, 3), "t": (0, 0), "t'": (4, 0)},
         label_pos={("x", "c1"): "left", ("z1", "c1"): "above", ("c1", "t"): "left", ("x", "c2"): "right",
                    ("c2", "t'"): "above", ("z1", "t'"): "above"}, fs_dec=3,
         caption="Weak and strong pseudo-nonmonotonic effect in an attack-only multitree-like QBAG, given EBT semantics."),
    dict(key="F11opt", status="optional replacement of Fig 11", label="fig:support-only-qe-alt", topo="SOMT",
         source="T3B2b-QE-SOMT-strong-n5-1dec", sems=["QuadraticEnergy"], pdf="T3B3_SOMT_QE_optional.pdf",
         rename={}, layout=TWO_CHAINS, label_pos=TWO_CHAINS_POS, fs_dec=2,
         caption="Weak and strong pseudo-nonmonotonic effect in a support-only multitree-like QBAG, given QE semantics."),
    # ---- reused figures (analysed only: points for the appendix text, Ctrb check)
    dict(key="Fig11", status="reused", label="fig:support-only-qe", topo="SOMT", source="T1-Fig11-strongPNM",
         sems=["QuadraticEnergy"]),
    dict(key="Fig12", status="reused (fix label 683 -> 0.683)", label="fig:support-only-sddfquad", topo="SOMT",
         source="T1-Fig12-strongPNM", sems=["SquaredDFQuAD"]),
    dict(key="Fig14", status="reused", label="fig:support-only-ebt", topo="SOMT", source="T1-Fig14-strongPNM",
         sems=["EulerBasedTop"]),
    dict(key="Fig5", status="reused (weak only)", label="fig:support-only-dfquad", topo="SO",
         source="T1-Fig5-weakPNM", sems=["DFQuAD"], weak_only=True),
    dict(key="Fig6", status="reused", label="fig:tree-like-dfquad", topo="MT", source="T1-Fig6-strongPNM",
         sems=["DFQuAD"]),
]


WID = {"F13new": "Fig13new-EB-SOMT", "AOMT-QE": "AOMT-QE", "AOMT-SD": "AOMT-SD-DFQuAD", "AOMT-EB": "AOMT-EB",
       "AOMT-EBT": "AOMT-EBT", "F11opt": "Fig11opt-QE-SOMT", "Fig11": "Fig11-QE", "Fig12": "Fig12-SD-DFQuAD",
       "Fig14": "Fig14-EBT", "Fig5": "Fig5-DFQuAD", "Fig6": "Fig6-DFQuAD"}
OWN_SEM = {"F13new": "EB", "AOMT-QE": "QE", "AOMT-SD": "SD-DFQuAD", "AOMT-EB": "EB", "AOMT-EBT": "EBT",
           "F11opt": "QE", "Fig11": "QE", "Fig12": "SD-DFQuAD", "Fig14": "EBT", "Fig5": "DFQuAD", "Fig6": "DFQuAD"}


def wid(key, sem_short, kind):
    """Witness id of a B3 figure record (kind = weak | strong)."""
    stem = WID[key] if OWN_SEM[key] == sem_short else f"{WID[key]}-under-{sem_short}"
    return f"T3B3-{stem}-{kind}"


def get_graph(spec, W):
    src = spec["source"]
    if isinstance(src, dict):
        return L.QBAG(tau=dict(src["tau"]), att=[tuple(e) for e in src["att"]], sup=[tuple(e) for e in src["sup"]])
    return H.qbag(W[src])


# ----------------------------------------------------------------------------- points
def nice_points(G, sem, kind, step=0.01, keep=0.9, x="x", t="t", t2="t'"):
    """(0, s, 1) with s of 1 decimal if within `keep` of the best 2-decimal s; else best 2-decimal s;
    else the best grid triple. Returns (grid margin, points)."""
    xs = np.round(np.arange(0, 1 + step / 2, step), 10)
    sig = G.sweep(sem, x, xs)
    d = sig[t] - sig[t2]
    cands = []
    for j in range(1, len(xs) - 1):
        if kind == "strong":
            if np.sign(d[0]) == np.sign(d[-1]) != 0:
                sg = np.sign(d[0])
                m = min(sg * d[0], sg * d[-1], -sg * d[j])
            else:
                m = -np.inf
        else:
            m = max(min(d[j] - d[0], d[j] - d[-1]), min(d[0] - d[j], d[-1] - d[j]))
        cands.append((m, xs[j]))
    best = max(cands)
    one = [c for c in cands if abs(round(c[1] * 10) - c[1] * 10) < 1e-9]
    b1 = max(one)
    if best[0] > 0 and b1[0] >= keep * best[0]:
        return float(b1[0]), (0.0, round(float(b1[1]), 1), 1.0)
    if best[0] > 0:
        return float(best[0]), (0.0, round(float(best[1]), 2), 1.0)
    fn = H.best_strong if kind == "strong" else H.best_weak
    r = fn(d, xs)
    return float(r[0]), tuple(round(float(xs[i]), 2) for i in r[1])


def ctrb_points(G, sem, cands=None):
    """Two 1-decimal values of tau(x) where Ctrb_t(x) - Ctrb_t'(x) has opposite signs (Def 3.1, weak),
    in mpmath (one-sided quotients, step 1e-30) and QBAF-Py. Returns (s_neg, s_pos, values)."""
    cands = cands or [round(0.1 * i, 1) for i in range(1, 10)]
    vals = {}
    for s in cands:
        lt, rt = L.ctrb_mp(G, sem, "x", "t", s)
        lt2, rt2 = L.ctrb_mp(G, sem, "x", "t'", s)
        left, right = float(lt - lt2), float(rt - rt2)
        qp = float(L.qbafpy_ctrb(G, sem, "x", "t", s) - L.qbafpy_ctrb(G, sem, "x", "t'", s))
        smooth = abs(left - right) <= 1e-9 * max(1.0, abs(left))
        vals[s] = {"mp": right, "mp_left": left, "qbafpy": qp, "smooth": smooth}
    ok = {s: v for s, v in vals.items() if v["smooth"] and np.sign(v["mp"]) == np.sign(v["qbafpy"])}
    neg = min(ok, key=lambda s: ok[s]["mp"])
    pos = max(ok, key=lambda s: ok[s]["mp"])
    assert ok[neg]["mp"] < 0 < ok[pos]["mp"], vals
    return neg, pos, vals


def q(v, dec):
    return str(Decimal(mp.nstr(mp.mpf(v), 40)).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP))


# ----------------------------------------------------------------------------- analysis of one figure
def analyse(spec, W, plots=True):
    G = get_graph(spec, W)
    out = {"key": spec["key"], "status": spec["status"], "label": spec["label"], "topo": spec["topo"],
           "source": spec["source"] if isinstance(spec["source"], str) else spec.get("source_note"),
           "graph": {"tau": G.tau, "att": [list(e) for e in G.att], "sup": [list(e) for e in G.sup]},
           "n_args": len(G.args), "topology": G.topology(), "rows": H.rows_of(G),
           "x_reaches_both": H.reaches(G, "x", "t") and H.reaches(G, "x", "t'"),
           "nice_is": all(abs(round(v * 100) - v * 100) < 1e-9 for k, v in G.tau.items() if k != "x"),
           "per_sem": {}}
    for sem in spec["sems"]:
        r = {}
        for kind in (["weak"] if spec.get("weak_only") else ["weak", "strong"]):
            gm, pts = nice_points(G, sem, kind)
            c = H.certify(G, sem, "x", "t", "t'", pts, "weakPNM" if kind == "weak" else "strongPNM")
            assert c["certified"], (spec["key"], sem, kind, c)
            r[kind] = {"points": list(pts), "grid_margin": gm, "margin_mp": c["margin_mp"],
                       "margin_qbafpy": c["margin_qbafpy"], "delta_mp": c["delta_mp"]}
        r["zeros"] = H.sign_changes(G, sem)
        neg, pos, vals = ctrb_points(G, sem)
        r["ctrb"] = {"s_neg": neg, "s_pos": pos, "values": {str(k): v for k, v in vals.items()}}
        labs = H.fs_labels(G, sem, 0.5)
        r["fs_at_0.5"] = {n: [float(a), float(b)] for n, (a, b) in labs.items()}
        out["per_sem"][sem] = r
    if "pdf" in spec:
        sem0 = spec["sems"][0]
        names = {n: "\\arg" + spec["rename"].get(n, n).replace("'", "t") if n not in ("t'",) else "\\argtt"
                 for n in G.args}
        names = {n: ("\\argtt" if n == "t'" else "\\arg" + spec["rename"].get(n, n)) for n in G.args}
        node_ids = {n: ("tt" if n == "t'" else spec["rename"].get(n, n)) for n in G.args}
        rn = lambda n: spec["rename"].get(n, n)  # noqa: E731
        layout = {n: spec["layout"].get(n, spec["layout"].get(rn(n))) for n in G.args}
        lp = {(u, v): spec["label_pos"].get((u, v), spec["label_pos"].get((rn(u), rn(v)), "left"))
              for (u, v) in G.att + G.sup}
        tz, labs = H.tikz(G, sem0, layout, names, s=0.5, fs_dec=spec["fs_dec"], label_pos=lp, node_ids=node_ids)
        # rounding check: the printed label is the correctly rounded mpmath value and QBAF-Py agrees
        out["tikz"] = tz
        out["fs_labels"] = {n: q(labs[n][0], spec["fs_dec"]) for n in G.args}
        out["fs_label_check"] = all(q(labs[n][0], spec["fs_dec"]) == q(labs[n][1], spec["fs_dec"]) for n in G.args)
        if len(spec["sems"]) > 1:
            xs = np.linspace(0, 1, 1001)
            a = G.sweep(spec["sems"][0], "x", xs)
            b = G.sweep(spec["sems"][1], "x", xs)
            out["max_diff_between_sems"] = float(max(np.max(np.abs(a[n] - b[n])) for n in G.args))
        out["pdf"] = spec["pdf"]
        if plots:
            H.plot_paper(G, sem0, os.path.join(H.FIG, spec["pdf"]))
            H.plot_delta(G, sem0, os.path.join(H.FIG, spec["pdf"].replace(".pdf", "_delta.pdf")),
                         pts=out["per_sem"][sem0]["strong"]["points"])
    return out


# ----------------------------------------------------------------------------- witness records
def witness_records(results):
    recs = []
    for r in results:
        for sem, v in r["per_sem"].items():
            G = L.QBAG(tau=dict(r["graph"]["tau"]), att=[tuple(e) for e in r["graph"]["att"]],
                       sup=[tuple(e) for e in r["graph"]["sup"]])
            for kind in ("weak", "strong"):
                if kind not in v:
                    continue
                eff = "weakPNM" if kind == "weak" else "strongPNM"
                pts = v[kind]["points"]
                nice = r["nice_is"] and all(abs(round(p * 100) - p * 100) < 1e-9 for p in pts)
                notes = (f"B3 figure witness ({r['status']}; {r['label']}). Same QBAG as {r['source']}. "
                         f"Points chosen for the appendix text: (0, s, 1) with s of 1 decimal where the margin "
                         f"stays within 90% of the best 2-decimal s. Delta(mp) = {', '.join(v[kind]['delta_mp'])}. "
                         f"Delta changes sign at tau(x) ~ {', '.join(f'{z:.3f}' for z in v['zeros'])}.")
                if kind == "weak":
                    c = v["ctrb"]
                    notes += (f" Def 3.1 (weak): Ctrb_t - Ctrb_t' = {c['values'][str(c['s_neg'])]['mp']:.4g} at "
                              f"{c['s_neg']}, {c['values'][str(c['s_pos'])]['mp']:.4g} at {c['s_pos']} (mpmath; "
                              f"QBAF-Py {c['values'][str(c['s_neg'])]['qbafpy']:.4g}, "
                              f"{c['values'][str(c['s_pos'])]['qbafpy']:.4g}).")
                m = min(v[kind]["margin_mp"], v[kind]["margin_qbafpy"])
                if m < 1e-4:
                    notes += " Margin below 1e-4."
                rec = {"id": wid(r["key"], H.SHORT[sem], kind), "semantics": sem, "effect": eff,
                       "graph": r["graph"], "x": "x", "t": "t", "t2": "t'", "points": pts,
                       "margin_mp": v[kind]["margin_mp"], "margin_qbafpy": v[kind]["margin_qbafpy"],
                       "topology": r["topology"], "paper_ref": f"{r['label']} ({r['status']})", "notes": notes,
                       "n_args": r["n_args"], "x_reaches_both": r["x_reaches_both"],
                       "also_strong": ("strong" in v) if kind == "weak" else None, "nice": nice,
                       "cells": [f"{eff}/{row}/{H.SHORT[sem]}" for row in r["rows"]], "agent": "B3"}
                if kind == "weak":
                    rec["ctrb_check"] = {str(c["s_neg"]): c["values"][str(c["s_neg"])],
                                         str(c["s_pos"]): c["values"][str(c["s_pos"])]}
                recs.append(rec)
    return recs


# ----------------------------------------------------------------------------- Table 1
SRC = {  # theorem sources for the x cells
    "T2C2-SO": "T2\\_C2 \\S4, Cor.~cor:support-only (support-only $\\Rightarrow$ no NM; modular semantics with H1--H4, all five satisfy them, \\S5 L4)",
    "T2C2-CP": "T2\\_C2 \\S4, Cor.~cor:consistent (= Prop.~4.1 with explicit hypotheses H1--H4; all five semantics, \\S5 L4)",
    "T2C2-MT": "T2\\_C2 \\S4, Cor.~cor:multitree (= Lemma~4.2; multitree $\\Rightarrow$ consistent polarity)",
    "T1C1": "T1\\_audit \\S4 C1 (Prop.~prop:dfquad-affine: DFQuAD FS affine in $\\tau(x)$ in one-polarity multitrees); re-checked T3\\_B1 \\S1.1 (NB-1f)",
    "T1C2": "T1\\_audit \\S4 C2 (Prop.~prop:dfquad-support-no-strong); sharpened in T3\\_B1 \\S1.2 Thm.~A (at most one ranking reversal)",
}
SRC_MD = {k: v.replace("\\_", "_").replace("\\S", "§").replace("$\\Rightarrow$", "⇒").replace("~", " ")
          .replace("$\\tau(x)$", "τ(x)").replace("--", "–") for k, v in SRC.items()}

NM_FIG = {"QE": ("T1-Fig7-NM", "fig:attack-only-qe"), "DFQuAD": ("T1-Fig4-NM", "fig:attack-only-dfquad"),
          "SD-DFQuAD": ("T1-Fig8-NM", "fig:attack-only-sd-dfquad"), "EB": ("T1-Fig9-NM", "fig:attack-only-eb"),
          "EBT": ("T1-Fig10-NM", "fig:attack-only-ebt")}
P32I = {"QE": ("T2C1-P32i-F7-QuadraticEnergy", "fig:attack-only-qe"),
        "DFQuAD": ("T2C1-P32i-F4-DFQuAD", "fig:attack-only-dfquad"),
        "SD-DFQuAD": ("T2C1-P32i-F8-SquaredDFQuAD", "fig:attack-only-sd-dfquad"),
        "EB": ("T2C1-P32i-F9-EulerBased", "fig:attack-only-eb"),
        "EBT": ("T2C1-P32i-F10-EulerBasedTop", "fig:attack-only-ebt")}
SOMT_FIG = {"QE": ("Fig11", "fig:support-only-qe"), "SD-DFQuAD": ("Fig12", "fig:support-only-sddfquad"),
            "EB": ("F13new", "fig:support-only-eb"), "EBT": ("Fig14", "fig:support-only-ebt")}
AOMT_FIG = {"QE": ("AOMT-QE", "fig:attack-only-multitree-qe"),
            "SD-DFQuAD": ("AOMT-SD", "fig:attack-only-multitree-sddfquad"),
            "EB": ("AOMT-EB", "fig:attack-only-multitree-eb"), "EBT": ("AOMT-EBT", "fig:attack-only-multitree-ebt")}


def findings_mark(block, row, sem):
    """(mark, status, kind, ref) from the findings."""
    if block == "NM":
        if row in ("gen", "AO"):
            return "cmark", "CERTIFIED", "fig", NM_FIG[sem]
        return "xmark", "PROVED", "thm", {"SO": "T2C2-SO", "CP": "T2C2-CP"}.get(row, "T2C2-MT")
    if sem == "DFQuAD":
        if row in ("AOMT", "SOMT"):
            return "xmark", "PROVED", "thm", "T1C1" if not (block == "strongPNM" and row == "SOMT") else "T1C1+T1C2"
        if block == "strongPNM" and row == "SO":
            return "xmark", "PROVED", "thm", "T1C2"
    return "cmark", "CERTIFIED", "wit", None


def backing_witness(block, row, sem, figres):
    """Witness (id or B3 figure key) the paper uses (or would use, with B3's figures) for a cell."""
    kind = "weak" if block == "weakPNM" else "strong"
    if row in ("gen", "AO"):
        if sem == "DFQuAD" and row == "gen":
            return f"T1-Fig1-{block}", "fig:intro", "Fig 1"
        pid, lab = P32I[sem]
        return pid, lab, "Cor 4.4 = Prop 3.2(i) applied to the NM figure"
    if sem == "DFQuAD":
        if block == "weakPNM" and row in ("SO", "CP"):
            return "T1-Fig5-weakPNM", "fig:support-only-dfquad", "Fig 5"
        return f"T1-Fig6-{block}", "fig:tree-like-dfquad", "Fig 6"
    key, lab = (AOMT_FIG if row == "AOMT" else SOMT_FIG)[sem]
    return wid(key, sem, kind), lab, "figure"


def table1(results, W):
    """All 105 cells: paper mark, findings mark, status, backing, and the mechanical checks."""
    paper = H.parse_table1()
    rows = []
    for block in H.BLOCKS:
        for row in H.ROWS:
            for sem in H.SEM_ORDER:
                pm = paper[(block, row, sem)]
                fm, status, kind, ref = findings_mark(block, row, sem)
                cell = f"{block}/{row}/{sem}"
                e = {"block": block, "row": row, "sem": sem, "paper": pm, "findings": fm, "status": status,
                     "disagree": pm != fm, "resolved": pm == "???"}
                if fm == "xmark":
                    e["theorem"] = ref
                    # consistency: no certified witness may claim an x cell
                    e["contradicting_witnesses"] = [i for i, r in W.items() if cell in H.cells_of(r)]
                else:
                    if kind == "fig":
                        bid, lab = ref
                        how = "figure"
                    else:
                        bid, lab, how = backing_witness(block, row, sem, results)
                    e.update(witness=bid, figure=lab, how=how)
                rows.append(e)
    return rows


def best_known(W):
    """Best certified witness per cell over all JSONs (stored cells for T3 records, derived otherwise)."""
    best = {}
    for i, r in W.items():
        m = min(r["margin_mp"], r["margin_qbafpy"] if r["margin_qbafpy"] is not None else r["margin_mp"])
        cells = set(H.cells_of(r)) | set(r.get("cells") or [])
        if r["effect"] == "strongPNM":
            cells |= {c.replace("strongPNM/", "weakPNM/") for c in cells if c.startswith("strongPNM/")}
        n = len(r["graph"]["tau"])
        for c in cells:
            if c not in best or m > best[c][1]:
                best[c] = (i, m, n)
    return best


def check_cells(t1rows, W, live=True):
    """Mechanical check: each cmark has a witness whose cells (stored, or derived from the predicates,
    strong => weak by Prop 3.2(ii)) include the cell, certified live with nmelib.certify_*;
    each xmark has a cited theorem and no witness claiming it."""
    problems = []
    for e in t1rows:
        cell = f"{e['block']}/{e['row']}/{e['sem']}"
        if e["findings"] == "xmark":
            if not e.get("theorem"):
                problems.append((cell, "no theorem"))
            if e["contradicting_witnesses"]:
                problems.append((cell, "witness claims an x cell", e["contradicting_witnesses"]))
            continue
        r = W.get(e["witness"])
        if r is None:
            problems.append((cell, "witness missing", e["witness"]))
            continue
        G = H.qbag(r)
        derived = set(H.cells_of(r, G))
        stored = set(r.get("cells") or [])
        if r["effect"] == "strongPNM":
            stored |= {c.replace("strongPNM/", "weakPNM/") for c in stored}
        e["cell_in_derived"] = cell in derived
        e["cell_in_stored"] = (cell in stored) if r.get("cells") else None
        if not e["cell_in_derived"] or e["cell_in_stored"] is False:
            problems.append((cell, "cell not backed by witness", e["witness"]))
        if live:
            if e["block"] == "weakPNM" and r["effect"] == "strongPNM":
                gm, pts = nice_points(G, r["semantics"], "weak", x=r["x"], t=r["t"], t2=r["t2"])
                c = H.certify(G, r["semantics"], r["x"], r["t"], r["t2"], pts, "weakPNM")
            else:
                pts = r["points"]
                c = H.certify(G, r["semantics"], r["x"], r["t"], r.get("t2"), pts, e["block"])
            e["live_points"] = list(pts)
            e["live_margin_mp"] = c["margin_mp"]
            e["live_margin_qbafpy"] = c["margin_qbafpy"]
            e["n"] = len(G.args)
            if not c["certified"]:
                problems.append((cell, "live certification failed", e["witness"]))
    return problems


# ----------------------------------------------------------------------------- LaTeX: Table 1
def mark_tex(e):
    m = "\\cmark" if e["findings"] == "cmark" else "\\xmark"
    if e["resolved"]:
        return f"\\textcolor{{orange}}{{{m}}}"
    return m


def table1_tex(t1rows):
    by = {(e["block"], e["row"], e["sem"]): e for e in t1rows}
    head = {"NM": "\\textbf{Nonmonotonic Effects}", "weakPNM": "\\textbf{(Weak) Pseudo-Nonmonotonic Effects}",
            "strongPNM": "\\textbf{Strong Pseudo-Nonmonotonic Effects}"}
    out = ["\\begin{tabular}{ |c|c|c|c|c| c| }", "\\hline",
           "\\textbf{Topology / $\\sigma$} & \\textbf{QE}  & \\textbf{DFQuAD} & \\textbf{SD-DFQuAD} & \\textbf{EB}  & \\textbf{EBT} \\\\",
           "\\hline"]
    for k, block in enumerate(H.BLOCKS):
        if k:
            out.append("\\hline")
        out += [f"\\multicolumn{{6}}{{|c|}}{{{head[block]}}} \\\\", "\\hline"]
        for row in H.ROWS:
            cells = [mark_tex(by[(block, row, s)]) for s in H.SEM_ORDER]
            changed = any(by[(block, row, s)]["resolved"] for s in H.SEM_ORDER)
            out.append(f"{H.ROW_NAME[row]} & " + " & ".join(cells) + " \\\\ \\hline" + ("  % CLAUDE: orange = resolved ???" if changed else ""))
    out += ["\\hline", "\\end{tabular}"]
    return "\n".join(out)


def fig_number_hint(lab):
    known = {"fig:intro": "1", "fig:construction": "3", "fig:attack-only-dfquad": "4", "fig:support-only-dfquad": "5",
             "fig:tree-like-dfquad": "6", "fig:attack-only-qe": "7", "fig:attack-only-sd-dfquad": "8",
             "fig:attack-only-eb": "9", "fig:attack-only-ebt": "10", "fig:support-only-qe": "11",
             "fig:support-only-sddfquad": "12", "fig:support-only-eb": "13 (new graph)",
             "fig:support-only-ebt": "14"}
    return known.get(lab, "new")


# ----------------------------------------------------------------------------- main
def main(plots=True):
    W = H.load_witnesses(files=("T1_witnesses.json", "T2_witnesses.json", "T3_witnesses.json"))
    results = [analyse(s, W, plots=plots) for s in FIGS]
    recs = witness_records(results)
    json.dump(recs, open(os.path.join(H.FIND, "T3_B3_witnesses.json"), "w", encoding="utf-8"), indent=1,
              ensure_ascii=False)
    W = H.load_witnesses()  # now including T3_B3_witnesses.json
    t1rows = table1(results, W)
    problems = check_cells(t1rows, W, live=True)
    best = best_known(W)
    for e in t1rows:
        c = f"{e['block']}/{e['row']}/{e['sem']}"
        if c in best:
            e["best_known"] = best[c]
    json.dump({"figures": results, "table1": t1rows, "problems": problems},
              open(os.path.join(H.DATA, "build.json"), "w", encoding="utf-8"), indent=1, default=str)
    return results, recs, t1rows, problems


if __name__ == "__main__":
    res, recs, t1rows, problems = main()
    print(len(recs), "witness records;", len(t1rows), "cells;", "problems:", problems)
    for r in res:
        for sem, v in r["per_sem"].items():
            print(r["key"], H.SHORT[sem], {k: (v[k]["points"], f"{min(v[k]['margin_mp'], v[k]['margin_qbafpy']):.3e}")
                                         for k in ("weak", "strong") if k in v}, "ctrb", v["ctrb"]["s_neg"], v["ctrb"]["s_pos"])
    import t3_b3_latex
    t3_b3_latex.main()
    print("wrote T3_B3_snippets.tex and T3_table1.tex")
