"""T3/B2b: pick, polish and certify witnesses from the cached search results.  [Added by Claude]

For each shape-search file (t3_data/b2b/<tag>.json) and each exhaustive file (exh_*.json):
  * minimal n with a found witness (grid margin > NOISE), and at that n the best raw and best nice shape;
  * the best raw shape and the best nice shape over all n.
Raw candidates are polished with Nelder-Mead (2001-point grid); nice candidates with the 2-decimal
hill-climb (starting from the DE nice optimum and from the rounded raw optimum). Every candidate is
certified with nmelib.certify_strong_pnm (mpmath 60 digits + QBAF-Py).
Writes t3_data/b2b/selected.json (list of candidate records).

usage: python t3_b2b_select.py [tag ...]   (default: all shape files and exhaustive files present)
"""
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nmelib as L  # noqa: E402
import t3_b2b_helpers as H  # noqa: E402

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t3_data", "b2b")


def shape_from_key(key):
    k, edges, t, t2, sources = json.loads(key)
    return H.Shape(k, [tuple(e) for e in edges], t, t2,
                   [frozenset(tuple(p) for p in s) for s in sources])


def finish(G, sem, nice, src, kind, extra=None):
    m, pts = H.refine_points(G, sem, "x", "t", "t'", nice=nice)
    if not (m > H.NOISE):
        return None
    pts = H.round_pts(pts) if nice else [round(p, 4) for p in pts]
    cert = H.certify(G, sem, "x", "t", "t'", pts)
    rec = {"source": src, "kind": kind, "sem": sem, "n": len(G.args),
           "tau": {a: float(v) for a, v in G.tau.items()},
           "att": [list(e) for e in G.att], "sup": [list(e) for e in G.sup],
           "points": pts, "margin_grid": m, "margin_mp": cert["margin_mp"],
           "margin_qbafpy": cert["margin_qbafpy"], "certified": bool(cert["certified"]),
           "topology": G.topology()}
    rec.update(extra or {})
    return rec


def polish_shape(s, sem, tau_raw, tau_nice, src):
    out = []
    G = s.qbag()
    free = s.free()
    if tau_raw is not None:
        m, tau = H.raw_polish(G, sem, "x", "t", "t'", free, tau_raw)
        Gr = s.qbag({**{"x": 0.5}, **tau})
        r = finish(Gr, sem, False, src, "raw", {"desc": s.describe()})
        if r:
            out.append(r)
    starts = [v for v in (tau_nice, tau_raw) if v is not None]
    best = (-1, None)
    for i, st in enumerate(starts):
        m, tau = H.nice_polish(G, sem, "x", "t", "t'", free, st, seed=i)
        if m > best[0]:
            best = (m, tau)
    if best[0] > H.NOISE:
        Gn = s.qbag({**{"x": 0.5}, **best[1]})
        r = finish(Gn, sem, True, src, "nice", {"desc": s.describe()})
        if r:
            out.append(r)
    return out


def from_shapes(path):
    d = H.load_json(path)
    sem = d["sem"]
    tag = os.path.basename(path)[:-5]
    recs = d["shapes"]
    found = [r for r in recs if max(r["margin_best"], r["rand_best"]) > H.NOISE]
    found_nice = [r for r in recs if r["nice_best"] > H.NOISE]
    picks = {}
    if found:
        nmin = min(r["n"] for r in found)
        atmin = [r for r in found if r["n"] == nmin]
        picks["minn_raw"] = max(atmin, key=lambda r: r["margin_best"])
        picks["best_raw"] = max(found, key=lambda r: r["margin_best"])
        nn = [r for r in atmin if r["nice_best"] > H.NOISE]
        if nn:
            picks["minn_nice"] = max(nn, key=lambda r: r["nice_best"])
        # top-3 shapes at minimal n by raw margin (often a nicer one hides there)
        for i, r in enumerate(sorted(atmin, key=lambda r: -r["margin_best"])[:3]):
            picks[f"minn_top{i}"] = r
    if found_nice:
        picks["best_nice"] = max(found_nice, key=lambda r: r["nice_best"])
    out, done = [], set()
    for kind, r in picks.items():
        if r["key"] in done:
            continue
        done.add(r["key"])
        s = shape_from_key(r["key"])
        tau_raw = r["margin_tau"] if r["margin_best"] > H.NOISE else None
        tau_nice = r["nice_tau"] if r["nice_best"] > H.NOISE else None
        for c in polish_shape(s, sem, tau_raw, tau_nice, f"{tag}:{kind}"):
            out.append(c)
    return out


def from_exhaustive(path, top=3):
    d = H.load_json(path)
    sem = d["sem"]
    out = []
    for i, r in enumerate(d["top"][:top]):
        tau = {"x": 0.5}
        att, sup = [], []
        prev = "x"
        na = [f"a{j + 1}" for j in range(len(d["A"]) - 1)] + ["t"]
        for nm, p, v in zip(na, d["A"], r["tauA"]):
            tau[nm] = v
            (att if p == "a" else sup).append((prev, nm))
            prev = nm
        prev = "x"
        nb = [f"b{j + 1}" for j in range(len(d["B"]) - 1)] + ["t'"]
        for nm, p, v in zip(nb, d["B"], r["tauB"]):
            tau[nm] = v
            (att if p == "a" else sup).append((prev, nm))
            prev = nm
        G = L.QBAG(tau, att=att, sup=sup)
        c = finish(G, sem, True, f"{os.path.basename(path)[:-5]}:top{i}", "nice",
                   {"pairs_tested": d["pairs_tested"], "pairs_positive": d["pairs_positive"]})
        if c:
            out.append(c)
    return out


def main(tags):
    files = sorted(glob.glob(os.path.join(DATA, "*_shapes_*.json")))
    exh = sorted(glob.glob(os.path.join(DATA, "exh_*.json")))
    if tags:
        files = [f for f in files if any(t in f for t in tags)]
        exh = [f for f in exh if any(t in f for t in tags)]
    path = os.path.join(DATA, "selected.json")
    allrec = H.load_json(path) if os.path.exists(path) else []
    for f in files + exh:
        src = os.path.basename(f)[:-5]
        allrec = [r for r in allrec if not r["source"].startswith(src + ":")]
        new = from_shapes(f) if f in files else from_exhaustive(f)
        for r in new:
            print(f"{r['source']:40s} {r['kind']:4s} n={r['n']} grid={r['margin_grid']:.3e} "
                  f"mp={r['margin_mp']:.3e} qbafpy={r['margin_qbafpy']:.3e} cert={r['certified']} "
                  f"pts={r['points']}", flush=True)
        allrec += new
        H.save_json(allrec, path)


if __name__ == "__main__":
    main(sys.argv[1:])
