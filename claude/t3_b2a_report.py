"""T3 / B2a: print the markdown tables for findings/T3_B2a.md from the witness JSON and summary.json. [Claude]"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t3_b2a_helpers as H  # noqa: E402

W = json.load(open(os.path.join(HERE, "..", "..", "nme-supp", "findings", "T3_B2a_witnesses.json")))
SUM = json.load(open(os.path.join(HERE, "t3_data", "b2a", "summary.json")))
SEMS = ["QE", "DFQuAD", "SD-DFQuAD", "EB", "EBT"]
T1 = {
    'gen': {'QE': (3.9e-2, 4), 'DFQuAD': (3.0e-1, 6), 'SD-DFQuAD': (6.5e-2, 4), 'EB': (1.6e-2, 4), 'EBT': (3.5e-2, 5)},
    'AO': {'QE': (2.1e-2, 8), 'DFQuAD': (7.9e-2, 6), 'SD-DFQuAD': (1.7e-2, 4), 'EB': (4.5e-3, 4), 'EBT': (3.4e-2, 4)},
    'SO': {'QE': (3.7e-3, 6), 'DFQuAD': (1.2e-1, 5), 'SD-DFQuAD': (7.8e-3, 5), 'EB': (1.6e-2, 4), 'EBT': (2.4e-2, 5)},
    'CP': {'QE': (3.9e-2, 4), 'DFQuAD': (1.2e-1, 5), 'SD-DFQuAD': (6.5e-2, 4), 'EB': (1.6e-2, 4), 'EBT': (3.5e-2, 5)},
    'MT': {'QE': (3.9e-2, 4), 'DFQuAD': (8.0e-2, 5), 'SD-DFQuAD': (6.5e-2, 4), 'EB': (4.5e-3, 4), 'EBT': (3.5e-2, 5)},
    'AOMT': {'QE': (1.9e-2, 5), 'SD-DFQuAD': (1.7e-2, 4), 'EB': (4.5e-3, 4), 'EBT': (3.4e-2, 4)},
    'SOMT': {'QE': (3.7e-3, 6), 'SD-DFQuAD': (7.8e-3, 5), 'EB': (1.5e-3, 4), 'EBT': (2.4e-2, 5)}}

sel = {}
for w in W:
    for s in w["selected_for"]:
        kind, row, sem, var = s.split("/")
        sel[(row, sem, var, kind)] = w


def mg(w):
    return min(w["margin_mp"], w["margin_qbafpy"])


def gstr(w):
    g = w["graph"]
    return ", ".join([f"{a}−{b}" for a, b in g["att"]] + [f"{a}+{b}" for a, b in g["sup"]])


def tstr(w):
    return ", ".join(f"{k}={v:g}" for k, v in w["graph"]["tau"].items() if k != w["x"])


def short(w):
    return w["id"].replace("T3B2a-", "")


def lower_bound(row, sem, var, nmin):
    if nmin == 3:
        return "3 (trivial)"
    return "PROVED (Prop N3)"


def per_cell(var):
    print(f"\n| row | sem | n_min | lower bound | minimal: id, margin | best (n ≤ 6): id, n, margin | simple (1-dec.): id, n, margin | T1 (margin, n) | gain |")
    print("|---|---|---|---|---|---|---|---|---|")
    for row in H.ROWS:
        for sem in SEMS:
            if row in ("AOMT", "SOMT") and sem == "DFQuAD":
                print(f"| {row} | {sem} | — | none: PROVED (T1 C1) | | | | ✗ | |")
                continue
            mn = sel.get((row, sem, var, "minimal"))
            be = sel.get((row, sem, var, "best"))
            si = [sel.get((row, sem, var, k)) for k in ("simple", "simple+1")]
            si = [z for z in si if z]
            sb = max(si, key=mg) if si else None
            t1 = T1.get(row, {}).get(sem)
            gain = f"{mg(be) / t1[0]:.1f}×" if (be and t1) else ""
            st = lambda z: " (strong)" if z and z["also_strong"] else ""
            print(f"| {row} | {sem} | {mn['n_args'] if mn else '?'} | {lower_bound(row, sem, var, mn['n_args']) if mn else ''} | "
                  f"{short(mn)}, {mg(mn):.3g}{st(mn)} | {short(be)}, n{be['n_args']}, {mg(be):.3g}{st(be)} | "
                  f"{(short(sb) + ', n' + str(sb['n_args']) + ', ' + format(mg(sb), '.3g')) if sb else '—'} | "
                  f"{(format(t1[0], '.2g') + ', n' + str(t1[1])) if t1 else ''} | {gain} |")


def witness_list():
    print("\n| id | sem | n | graph (− attack, + support) | IS (τ(x) varies) | points | margin (mp / QBAF-Py) | incomp | strong | rows backed |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for w in W:
        rows = ",".join(c.split("/")[1] for c in w["cells"])
        print(f"| {short(w)} | {H.SHORT[w['semantics']]} | {w['n_args']} | {gstr(w)} | {tstr(w)} | {tuple(w['points'])} | "
              f"{w['margin_mp']:.4g} / {w['margin_qbafpy']:.4g} | {'yes' if w['t_t2_incomparable'] else 'no (t→t′)'} | "
              f"{'yes' if w['also_strong'] else 'no'} | {rows} |")


def evidence():
    S = SUM["summary"]
    print("\n| row | sem | topics | n=3 | n=4 | n=5 | n=6 |")
    print("|---|---|---|---|---|---|---|")
    for row in H.ROWS:
        for sem in H.SEMS:
            for var in ("any", "incomp"):
                cells = []
                for n in (3, 4, 5, 6):
                    k = f"{row}|{sem}|{var}|{n}"
                    if k in S:
                        v = S[k]
                        cells.append(f"{v['positive']}/{v['shapes']}" + (f" ({v['best']:.2g})" if v['positive'] else ""))
                    elif k in SUM["screen"]:
                        v = SUM["screen"][k]
                        cells.append(f"scr {v['positive']}/{v['shapes']}")
                    else:
                        cells.append("—")
                print(f"| {row} | {H.SHORT[sem]} | {var} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("all", "cells"):
        print("### topics: any"); per_cell("any")
        print("\n### topics: incomparable"); per_cell("incomp")
    if what in ("all", "witnesses"):
        witness_list()
    if what in ("all", "evidence"):
        evidence()


def negatives():
    """Full-mode (row, sem, topics, n) with no witness: counts."""
    S = SUM["summary"]
    print("\n| row | sem | topics | n | shapes | random IS samples | DE runs | DE evaluations | status |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k in sorted(S, key=lambda k: (H.ROWS.index(k.split('|')[0]), k.split('|')[1], k.split('|')[2], int(k.split('|')[3]))):
        row, sem, var, n = k.split("|")
        v = S[k]
        if v["positive"] == 0:
            st = ("PROVED (T1 C1)" if sem == "DFQuAD" and row in ("AOMT", "SOMT") else
                  "PROVED (Prop N3)" if n == "3" else "EVIDENCE")
            print(f"| {row} | {H.SHORT[sem]} | {var} | {n} | {v['shapes']} | {v['random_samples']:,} | "
                  f"{v.get('de_runs', '')} | {v['de_evals']:,} | {st} |")


def saturation():
    """Best grid margin per n (full and screen data), per (row, sem), topics any."""
    S, SC = SUM["summary"], SUM["screen"]
    print("\n| row | sem | n=3 | n=4 | n=5 | n=6 |")
    print("|---|---|---|---|---|---|")
    for row in H.ROWS:
        for sem in H.SEMS:
            c = []
            for n in (3, 4, 5, 6):
                k = f"{row}|{sem}|any|{n}"
                vals = ([S[k]["best"]] if k in S else []) + ([SC[k]["best"]] if k in SC else [])
                b = max(vals) if vals else None
                c.append("—" if b is None else ("none" if b <= 1e-7 else f"{b:.3g}"))
            print(f"| {row} | {H.SHORT[sem]} | " + " | ".join(c) + " |")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("neg", "sat"):
    (negatives if sys.argv[1] == "neg" else saturation)()
