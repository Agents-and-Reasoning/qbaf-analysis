"""T4 / D3 build: polish the search optima, certify them, add the closed-form families, write the witness file.
[Written by Claude, task T4, agent D3]

Usage (from nme-nb/claude):  python t4_d3_build.py            (writes t4_data/d3/build.json and the witness JSON)

Steps
  1. NM: for every (row in {gen, AO}, semantics, n), the top DE records of the searches are polished
     (Nelder-Mead on a 2001-point grid of tau(x)), the witness points are refined continuously, and the result is
     certified with nmelib (mpmath 60 digits and QBAF-Py). The best certified record per cell is kept.
  2. PNM (weak / strong): the same for the two-topic searches (own runs, n <= 6) and for T3/B2a's weak searches (n = 5, 6).
  3. Closed-form families (DFQuAD tent, DFQuAD attack-only family, Fig 4 topology optimum, QE/EB amplification).
  4. The journal Fig 4 topology (first-draft Fig 2), redone with DE for all five semantics.
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nmelib as L  # noqa: E402
import t4_d3_helpers as H  # noqa: E402
import t3_b2a_helpers as B  # noqa: E402

DATA = H.DATA
FINE = np.linspace(0, 1, 4001)


# ----------------------------------------------------------------------------- generic polish + certify
def _shape(kind, n, edges):
    e = tuple(tuple(x) for x in edges)
    return H.NMShape(n, e) if kind == "nm" else B.Shape(n, e)


def _curve_rows(S, kind, sem, effect, T, s):
    if kind == "nm":
        return S.sigma_t(sem, T, s)
    return S.delta(sem, T, s)


def _qbag(S, kind, tau, ndigits=None):
    if kind == "nm":
        return S.qbag(tau, ndigits=ndigits)
    G = S.qbag(tau, as_str=(ndigits == 2))
    if ndigits is None:
        return G
    return G


def analyse(kind, n, edges, sem, effect, tau, do_polish=True, nd_points=None):
    """Polish (optional), refine points, certify. Returns a dict (all floats JSON-safe)."""
    S = _shape(kind, n, edges)
    tau = [float(v) for v in tau]
    if do_polish:
        tau_p, _ = H.polish(S, sem, effect, tau, n=2001)
        tau = [float(v) for v in tau_p]
    T = np.asarray(tau)[None, :]
    y = _curve_rows(S, kind, sem, effect, T, FINE)[0]
    if effect == "strongPNM":
        pts, dgrid, sign = H.triple_strong(y, FINE)
        kos = sign
    else:
        pts, dgrid, kind_turn = H.triple_nm(y, FINE)
        kos = kind_turn
    curve = lambda u: float(_curve_rows(S, kind, sem, effect, T, np.array([u]))[0, 0])
    if nd_points is None:
        pts_c = H.continuous_points(curve, pts, effect, kos)
    else:
        pts_c = tuple(round(p, nd_points) for p in pts)
    G = _qbag(S, kind, tau)
    if kind == "nm":
        cert = L.certify_nm(G, sem, "x", "t", list(pts_c))
    elif effect == "weakPNM":
        cert = L.certify_weak_pnm(G, sem, "x", "t", "t'", list(pts_c))
    else:
        cert = L.certify_strong_pnm(G, sem, "x", "t", "t'", list(pts_c))
    out = {"kind": kind, "n": n, "edges": [list(x) for x in S.edges], "sem": sem, "effect": effect, "tau": tau,
           "points": [float(p) for p in pts_c], "depth_grid4001": float(dgrid),
           "margin_mp": float(cert["margin_mp"]), "margin_qbafpy": float(cert["margin_qbafpy"]),
           "certified": bool(cert["certified"]), "turn": kos if isinstance(kos, str) else float(kos)}
    # shape descriptors of the curve(s)
    if kind == "nm":
        out["osc_t"] = float(y.max() - y.min())
        out["rel_depth"] = float(cert["margin_mp"] / out["osc_t"]) if out["osc_t"] > 0 else None
        out["turning_points"] = int(_n_turns(y))
        out["sigma_t_at_points"] = [float(curve(p)) for p in pts_c]
    else:
        a, b = S.topics(sem, T, FINE)
        out["osc_t"] = float(a[0].max() - a[0].min())
        out["osc_t2"] = float(b[0].max() - b[0].min())
        out["osc_delta"] = float(y.max() - y.min())
        out["nm_on_topic"] = bool(H.depth_nm(a[0][None, :])[0] > 1e-12 or H.depth_nm(b[0][None, :])[0] > 1e-12)
        out["sign_changes"] = int(np.sum(np.diff(np.sign(y[np.abs(y) > 1e-14])) != 0))
        out["delta_at_points"] = [float(curve(p)) for p in pts_c]
    out["topology"] = {k: bool(v) for k, v in G.topology().items()}
    return out


def _n_turns(y, tol=1e-13):
    d = np.diff(y)
    d = d[np.abs(d) > tol]
    return int(np.sum(np.diff(np.sign(d)) != 0))


def nice_version(kind, n, edges, sem, effect, tau, max_rounds=60):
    """2-decimal IS by rounding and coordinate hill climbing on the 0.01 grid (grid depth on a 101-point grid of
    tau(x), points on the 0.01 grid), then certification at 2-decimal points."""
    S = _shape(kind, n, edges)
    grid = H.GRID101
    k = n - 1

    def score(X):
        Y = _curve_rows(S, kind, sem, effect, X, grid)
        return (H.depth_strong(Y) if effect == "strongPNM" else H.depth_nm(Y))

    t = np.clip(np.round(np.asarray(tau, float), 2), 0, 1)
    best = float(score(t[None, :])[0])
    steps = [0.01, 0.02, 0.05]
    for _ in range(max_rounds):
        cands = []
        for i in range(k):
            for st in steps:
                for sg in (-1, 1):
                    c = t.copy()
                    c[i] = min(1.0, max(0.0, round(c[i] + sg * st, 2)))
                    cands.append(c)
        C = np.array(cands)
        sc = score(C)
        j = int(np.argmax(sc))
        if sc[j] > best + 1e-15:
            best, t = float(sc[j]), C[j]
        else:
            break
    t = [float(f"{v:.2f}") for v in t]
    a = analyse(kind, n, edges, sem, effect, t, do_polish=False, nd_points=2)
    # points from the 101 grid (2 decimals)
    Y = _curve_rows(S, kind, sem, effect, np.asarray(t)[None, :], grid)[0]
    pts = (H.triple_strong(Y, grid)[0] if effect == "strongPNM" else H.triple_nm(Y, grid)[0])
    pts = [round(p, 2) for p in pts]
    G = S.qbag(t, ndigits=2) if kind == "nm" else S.qbag(t, as_str=True)
    if kind == "nm":
        cert = L.certify_nm(G, sem, "x", "t", pts)
    elif effect == "weakPNM":
        cert = L.certify_weak_pnm(G, sem, "x", "t", "t'", pts)
    else:
        cert = L.certify_strong_pnm(G, sem, "x", "t", "t'", pts)
    a.update(points=pts, margin_mp=float(cert["margin_mp"]), margin_qbafpy=float(cert["margin_qbafpy"]),
             certified=bool(cert["certified"]), nice=True)
    return a


# ----------------------------------------------------------------------------- loading search results
def load_search(pattern):
    out = []
    for f in sorted(glob.glob(os.path.join(DATA, pattern))):
        d = H.load_json(f)
        for r in d["de"]:
            r = dict(r)
            r["n"] = d["n"]
            r["file"] = os.path.basename(f)
            r["effect"] = d["effect"]
            r["task"] = d["task"]
            out.append(r)
    return out


def top_candidates(recs, row, sem, n, k=3):
    rs = [r for r in recs if r["sem"] == sem and row in r["rows"] and r["n"] == n and r["depth"] > 1e-12]
    rs.sort(key=lambda r: -r["depth"])
    seen, out = set(), []
    for r in rs:
        key = tuple(map(tuple, r["edges"]))
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
        if len(out) >= k:
            break
    return out


_CACHE = {}


def best_certified(kind, effect, cands):
    best = None
    for r in cands:
        key = (kind, effect, r["sem"], tuple(map(tuple, r["edges"])), tuple(round(v, 12) for v in r["tau"]))
        if key not in _CACHE:
            _CACHE[key] = analyse(kind, r["n"], r["edges"], r["sem"], effect, r["tau"])
        a = dict(_CACHE[key])
        a["source"] = r.get("file", "")
        a["search_depth101"] = r["depth"]
        if a["certified"] and (best is None or min(a["margin_mp"], a["margin_qbafpy"]) >
                               min(best["margin_mp"], best["margin_qbafpy"])):
            best = a
    return best


# ----------------------------------------------------------------------------- B2a weak records (n = 5, 6)
def load_b2a(n):
    recs = []
    for f in glob.glob(os.path.join(HERE, "t3_data", "b2a", f"n{n}_*.json")):
        d = json.load(open(f))
        for r in d.get("results", []):
            if not isinstance(r, dict) or "edges" not in r:
                continue
            recs.append({"edges": r["edges"], "rows": r.get("classes", []), "sem": r["sem"], "depth": r.get("margin", -1),
                         "tau": r["tau"], "n": n, "file": "t3:" + os.path.basename(f)})
    return recs


# ----------------------------------------------------------------------------- families (closed forms)
def fam_dfquad_tent():
    """DFQuAD, 5 arguments: x+u, x+v, x-a, a-u, a-v, u+t, v-t; IS a=u=1, v=t=0. sigma_t = 1 - |2s - 1|."""
    G = L.QBAG({"x": "0.5", "a": "1", "u": "1", "v": "0", "t": "0"},
               att=[("x", "a"), ("a", "u"), ("a", "v"), ("v", "t")], sup=[("x", "u"), ("x", "v"), ("u", "t")])
    return G


def fam_dfquad_ao(k):
    """DFQuAD attack-only family, n = k + 3: x attacks c and a_1..a_k, c attacks every a_i, every a_i attacks t; all IS 1.
    sigma_t(s) = (1 - s(1-s))^k, depth 1 - (3/4)^k at (0, 1/2, 1)."""
    tau = {"x": "0.5", "c": "1", "t": "1"}
    att = [("x", "c")]
    for i in range(1, k + 1):
        a = f"a{i}"
        tau[a] = "1"
        att += [("x", a), ("c", a), (a, "t")]
    return L.QBAG(tau, att, [])


def fam_dfquad_extreme_pnm():
    """DFQuAD, 6 arguments: the tent t plus t' (IS 1) attacked by t. Delta = 2 sigma_t - 1 = -1, 1, -1 at s = 0, 1/2, 1."""
    return L.QBAG({"x": "0.5", "a": "1", "u": "1", "v": "0", "t": "0", "t'": "1"},
                  att=[("x", "a"), ("a", "u"), ("a", "v"), ("v", "t"), ("t", "t'")],
                  sup=[("x", "u"), ("x", "v"), ("u", "t")])


# 3-argument weak-PNM bases for the amplification construction (T3/B2a witnesses QE-n3-001 and EB-n3-023; u = t, v = t')
BASE_QE = ({"x": "0.5", "u": "0.96", "v": "0"}, [("x", "u"), ("x", "v")], [("u", "v")], [0.0, 0.54, 1.0])
BASE_EB = ({"x": "0.5", "u": "0.13", "v": "0.64"}, [], [("x", "u"), ("x", "v")], [0.0, 0.55, 1.0])


def fam_fig4(sem_tau=None):
    tau = {"x": "0.5", "d": "1", "b": "0", "a": "1", "c": "1", "t": "1"}
    if sem_tau:
        tau.update(sem_tau)
    return L.QBAG(tau, att=[("x", "d"), ("x", "b"), ("x", "a"), ("d", "c"), ("b", "t"), ("a", "t"), ("c", "t")])


FIG4_FREE = ["d", "b", "a", "c", "t"]
FIG4_ATT = [("x", "d"), ("x", "b"), ("x", "a"), ("d", "c"), ("b", "t"), ("a", "t"), ("c", "t")]
OLD_TABLE = {"DFQuAD": 1.66e-1, "SquaredDFQuAD": 4.03e-3, "QuadraticEnergy": 2.78e-3, "EulerBasedTop": 2.17e-3,
             "EulerBased": 2.00e-5}


def fig4_de(sem, restarts=8, seed=0, maxiter=400, popsize=20):
    """DE over the 5 free IS of the Fig 4 topology (grid 201), then Nelder-Mead polish (grid 2001)."""
    from scipy.optimize import differential_evolution, minimize
    G = L.QBAG({k: 0.5 for k in ["x"] + FIG4_FREE}, att=FIG4_ATT)
    grid = H.GRID201

    def obj(X, grid=grid):
        X = np.atleast_2d(X.T) if X.ndim == 2 else X[None, :]
        tau = {k: X[:, i:i + 1] for i, k in enumerate(FIG4_FREE)}
        y = np.broadcast_to(G.sweep(sem, "x", grid, tau=tau)["t"], (X.shape[0], len(grid)))
        m = H.depth_nm(y)
        return -H.signed_objective(m, y)

    runs = []
    for r in range(restarts):
        res = differential_evolution(obj, [(0, 1)] * 5, seed=seed + r, maxiter=maxiter, popsize=popsize, tol=0,
                                     vectorized=True, updating="deferred", polish=False, mutation=(0.5, 1),
                                     recombination=0.7)
        runs.append((float(-res.fun), res.x.tolist()))
    runs.sort(key=lambda z: -z[0])
    fine = np.linspace(0, 1, 2001)
    f = lambda t: float(obj(np.clip(np.asarray(t), 0, 1)[:, None], grid=fine)[0])
    res = minimize(f, np.asarray(runs[0][1]), method="Nelder-Mead",
                   options={"maxiter": 4000, "xatol": 1e-11, "fatol": 1e-15, "adaptive": True})
    tau = np.clip(res.x, 0, 1).tolist()
    if -f(tau) < runs[0][0] - 1e-12:
        tau = runs[0][1]
    return {"sem": sem, "restarts": [z[0] for z in runs], "tau": dict(zip(FIG4_FREE, tau)), "depth_fine": -f(tau)}


def fig4_certify(sem, tau):
    G = L.QBAG({"x": "0.5", **{k: repr(float(v)) for k, v in tau.items()}}, att=FIG4_ATT)
    y = G.sweep(sem, "x", FINE)["t"]
    pts, d, kind = H.triple_nm(y, FINE)
    curve = lambda u: float(G.sweep(sem, "x", np.array([u]))["t"][0])
    pts = H.continuous_points(curve, pts, "NM", kind)
    c = L.certify_nm(G, sem, "x", "t", list(pts))
    return G, pts, c, kind, float(y.max() - y.min())


# ----------------------------------------------------------------------------- amplification (sum aggregation)
def amplified(sem, base, k, w_top):
    """Lemma A construction: base = (tau dict of a 3-argument QBAG x, u, v with u, v topics, att, sup, points, peak?).
    k copies of u (supporters of T) and of v (attackers of T), constant arguments shifting the aggregate by -k*c."""
    tau0, att0, sup0, pts = base
    G0 = L.QBAG(dict(tau0), att0, sup0)
    D = [float(G0.fs_mp(sem, "x", p)["u"] - G0.fs_mp(sem, "x", p)["v"]) for p in pts]
    peak = D[1] > max(D[0], D[2])
    lo = max(D[0], D[2]) if peak else min(D[0], D[2])
    c = (D[1] + lo) / 2
    tau = dict(tau0)
    att, sup = list(att0), list(sup0)
    for i in range(k):
        ui, vi = (f"u{i}", f"v{i}") if i else ("u", "v")
        if i:
            tau[ui], tau[vi] = tau0["u"], tau0["v"]
            att += [(p, ui) for p, q in att0 if q == "u"] + [(p, vi) for p, q in att0 if q == "v"]
            sup += [(p, ui) for p, q in sup0 if q == "u"] + [(p, vi) for p, q in sup0 if q == "v"]
        # T is supported by the u copies and attacked by the v copies if the base has a peak, else the reverse
        if peak:
            sup.append((ui, "T")); att.append((vi, "T"))
        else:
            att.append((ui, "T")); sup.append((vi, "T"))
    C = k * abs(c)
    m = int(math.ceil(C)) if C > 0 else 0
    for j in range(m):
        tau[f"k{j}"] = repr(C / m)
        # aggregate of T is k*Delta - k*c (peak) or -k*Delta + k*c (valley): constants supply the shift
        shift_negative = (c > 0) if peak else (c < 0)
        (att if shift_negative else sup).append((f"k{j}", "T"))
    tau["T"] = repr(w_top)
    return L.QBAG(tau, att, sup), pts


def main():
    t0 = time.time()
    out = {"nm": {}, "pnm": {}, "families": {}, "fig4": {}, "built": time.strftime("%Y-%m-%d %H:%M")}
    # ---- NM
    nm_recs = load_search("nm_n*_*.json")
    for row in ("gen", "AO"):
        for sem in H.SEMS:
            for n in (3, 4, 5, 6):
                c = top_candidates(nm_recs, row, sem, n, k=2)
                if not c:
                    continue
                b = best_certified("nm", "NM", c)
                if b:
                    out["nm"][f"{row}|{sem}|{n}"] = b
                    print(f"NM {row:3s} {H.SHORT[sem]:9s} n={n} depth {b['margin_mp']:.6g} (qbafpy {b['margin_qbafpy']:.6g})"
                          f" [{time.time() - t0:.0f}s]", flush=True)
    H.save_json(out, os.path.join(DATA, "build.json"))
    # ---- PNM (own runs)
    for effect, pat in (("strongPNM", "strong_n*.json"), ("weakPNM", "weak_n*.json")):
        recs = load_search(pat)
        if effect == "weakPNM":
            for n in (5, 6):
                recs += load_b2a(n)
        for row in ("gen", "AO", "SO", "CP", "MT", "AOMT", "SOMT"):
            for sem in H.SEMS:
                for n in (3, 4, 5, 6):
                    c = top_candidates(recs, row, sem, n, k=1)
                    if not c:
                        continue
                    b = best_certified("pnm", effect, c)
                    if b:
                        out["pnm"][f"{effect}|{row}|{sem}|{n}"] = b
                        print(f"{effect} {row:4s} {H.SHORT[sem]:9s} n={n} depth {b['margin_mp']:.6g}"
                              f" [{time.time() - t0:.0f}s]", flush=True)
        H.save_json(out, os.path.join(DATA, "build.json"))
    # ---- Fig 4 topology
    for sem in H.SEMS:
        r = fig4_de(sem)
        G, pts, c, kind, osc = fig4_certify(sem, r["tau"])
        r.update(points=[float(p) for p in pts], margin_mp=float(c["margin_mp"]), margin_qbafpy=float(c["margin_qbafpy"]),
                 certified=bool(c["certified"]), turn=kind, osc_t=osc, old=OLD_TABLE[sem])
        out["fig4"][sem] = r
        print(f"Fig4 {H.SHORT[sem]:9s} depth {r['margin_mp']:.6g} (old {OLD_TABLE[sem]:.3g}) restarts "
              f"{[round(v, 6) for v in r['restarts']]}", flush=True)
    H.save_json(out, os.path.join(DATA, "build.json"))
    print(f"done {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
