"""T3 / B2a: build the certified witness list from the cached search results.  [Written by Claude]

Run from nme-nb/claude:  python t3_b2a_build.py
Reads  t3_data/b2a/*_full.json, *_screen.json
Writes t3_data/b2a/summary.json   (per (row, sem, variant, n): best raw grid margin, #shapes, #positive, samples)
       t3_data/b2a/candidates.json (refined nice candidates, certified)
       ../../nme-supp/findings/T3_B2a_witnesses.json

For each cell (row, sem) and topic variant ('any': t, t' arbitrary; 'incomp': neither topic reaches the other):
  * n_min = least n with a positive grid margin;
  * "minimal": best nice witness at n_min (top-K shapes at n_min, refined);
  * "best":    best nice witness over all searched n <= 6 (top-K shapes overall, refined).
Refinement: n <= 4 -> exhaustive search over tau in the 0.01 grid (free triple and (0, s, 1));
            n >= 5 -> rounding + hill climbing on the 0.01 grid (free and (0, s, 1)).
(0, s, 1) points are preferred when their margin is >= 0.7 x the free-triple margin.
Every chosen witness is certified with nmelib (mpmath 60 digits, QBAF-Py), and checked for strong PNM.
"""
from __future__ import annotations

import glob
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t3_b2a_helpers as H  # noqa: E402

DATA = os.path.join(HERE, "t3_data", "b2a")
OUT_W = os.path.join(HERE, "..", "..", "nme-supp", "findings", "T3_B2a_witnesses.json")
THR = 1e-7
K = 4                     # shapes refined per (cell, variant, kind)
PREF = 0.7

DFQ_PROVED = {("AOMT", "DFQuAD"), ("SOMT", "DFQuAD")}


def load_all():
    files = sorted(glob.glob(os.path.join(DATA, "n*_full*.json")) + glob.glob(os.path.join(DATA, "n*_screen*.json")))
    recs, metas = [], []
    for f in files:
        d = json.load(open(f))
        metas.append((os.path.basename(f), d["meta"]))
        for r in d["results"]:
            r = dict(r)
            r["n"] = d["meta"]["n"]
            r["edges"] = tuple(tuple(e) for e in r["edges"])
            r["file"] = os.path.basename(f)
            recs.append(r)
    # extra candidates (not from the search): complete support-only DAGs K_n with all IS 0 (Remark SO-DFQuAD),
    # which random screening at n = 6 rarely samples (all-zero corner)
    for n in (5, 6):
        order = [0, 1] + list(range(3, n)) + [2]
        e = tuple(sorted((order[i], order[j], 0) for i in range(n) for j in range(i + 1, n)))
        S = H.Shape(n, e)
        for sem in ("DFQuAD", "SquaredDFQuAD"):
            m = float(H.weak_margin(S.delta(sem, np.zeros((1, n - 1)), H.GRID101))[0])
            recs.append({"edges": e, "classes": sorted(H.classes_of(n, e)), "incomp": False, "sem": sem, "obj": m,
                         "margin": m, "tau": [0.0] * (n - 1), "stage": "extra", "n_random": 0, "n_de": 0,
                         "de_evals": 0, "n": n, "file": "extra (closed-form family K_n)"})
    # one record per (shape, sem): keep the best margin
    best = {}
    for r in recs:
        k = (r["n"], r["edges"], r["sem"])
        if k not in best or r["margin"] > best[k]["margin"]:
            best[k] = r
    return list(best.values()), metas


_cache = {}
_graw = {}


def graw(r):
    """Genuine weak-PNM grid margin at the raw optimum (-1 if a topic alone is nonmonotonic there)."""
    k = (r["n"], r["edges"], r["sem"])
    if k not in _graw:
        S = H.Shape(r["n"], r["edges"])
        _graw[k] = float(H.score(S, r["sem"], np.asarray(r["tau"], float)[None, :], genuine=True)[0])
    return _graw[k]


CACHE_FILE = os.path.join(DATA, "refine_cache.json")
_disk = {}
if os.path.exists(CACHE_FILE):
    try:
        _disk = json.load(open(CACHE_FILE))
    except Exception:
        _disk = {}


def _dkey(r, genuine):
    return json.dumps([r["n"], [list(e) for e in r["edges"]], r["sem"], genuine, [round(v, 6) for v in r["tau"]]])


def save_cache():
    json.dump(_disk, open(CACHE_FILE, "w"))


def nm_flags(S, sem, tau):
    """Certified NM on t or on t' (nmelib find_nm on 2001 points + certify_nm) at the nice tau."""
    G = S.qbag(tau, as_str=True)
    out = {}
    for tt in ("t", "t'"):
        w = H.L.find_nm(G, sem, "x", tt)
        out[tt] = bool(w is not None and H.L.certify_nm(G, sem, "x", tt, w)["certified"])
    return out


def refine(r, genuine=False, simple=False):
    """Best nice witness for the record's (shape, sem): returns dict or None (cached).
    genuine=True: only IS assignments where neither sigma(t) nor sigma(t') alone is nonmonotonic (rows gen/AO)."""
    key = (r["n"], r["edges"], r["sem"], genuine, simple)
    if key in _cache:
        return _cache[key]
    dk = _dkey(r, genuine) + ("|simple" if simple else "")
    if dk in _disk:
        _cache[key] = _disk[dk]
        return _disk[dk]
    S = H.Shape(r["n"], r["edges"])
    sem = r["sem"]
    bn = H.best_simple(S, sem, genuine=genuine) if simple else H.best_nice(S, sem, raw_tau=r["tau"], genuine=genuine)
    (mf, tf), (me, te), method = bn["free"], bn["ends"], bn["method"]
    if max(mf, me) <= 1e-12:
        _cache[key] = _disk[dk] = None
        return None
    if me > 0 and me >= PREF * mf:
        tau = te
        _, _, pts, gm = H.nice_points(S, sem, te)
    else:
        tau = tf
        pts, gm, _, _ = H.nice_points(S, sem, tf)
    if pts is None or gm <= 0:
        _cache[key] = _disk[dk] = None
        return None
    cert = H.certify(S, sem, tau, pts)
    raw = H.raw_certify(r)
    nmf = nm_flags(S, sem, tau)
    out = {"n": r["n"], "edges": [list(e) for e in r["edges"]], "sem": sem, "classes": r["classes"],
           "incomp": r["incomp"], "tau": [float(f"{v:.2f}") for v in tau], "points": cert["points"],
           "margin_mp": cert["margin_mp"], "margin_qbafpy": cert["margin_qbafpy"], "certified": cert["certified"],
           "also_strong": cert["also_strong"], "strong": cert["strong"], "free_grid_margin": mf,
           "ends_grid_margin": me, "raw_margin_grid101": r["margin"], "raw_tau": r["tau"],
           "raw_cert": raw, "method": method, "nm_on_topic": nmf, "genuine_search": genuine}
    _cache[key] = _disk[dk] = out
    if len(_disk) % 20 == 0:
        save_cache()
    return out


def main():
    t0 = time.time()
    recs, metas = load_all()
    print(f"{len(recs)} (shape, sem) records from {len(metas)} files")
    # ---- summary
    summ = {}
    for r in recs:
        if "screen" in r["file"] or r["file"].startswith("extra"):
            continue            # screened shapes are counted in meta.screen_summary; extras are not search results
        for row in r["classes"]:
            for var in (["any", "incomp"] if r["incomp"] else ["any"]):
                k = f"{row}|{r['sem']}|{var}|{r['n']}"
                s = summ.setdefault(k, {"shapes": 0, "positive": 0, "best": -9.0, "de_shapes": 0,
                                        "random_samples": 0, "de_evals": 0, "de_runs": 0})
                s["shapes"] += 1
                s["positive"] += int(r["margin"] > THR)
                s["best"] = max(s["best"], r["margin"])
                s["de_shapes"] += int(r.get("n_de", 0) > 0)
                s["random_samples"] += r.get("n_random", 0)
                s["de_evals"] += r.get("de_evals", 0)
                s["de_runs"] += r.get("n_de", 0)
    screen = {}
    for f, m in metas:
        if "screen_summary" in m:
            for k, v in m["screen_summary"].items():
                kk = f"{k}|{m['n']}"
                # several screens can cover a (row, sem, topics, n) (e.g. CP and gen at n = 5): keep the denser one
                if kk not in screen or v["samples"] / max(v["shapes"], 1) > screen[kk]["samples"] / max(screen[kk]["shapes"], 1):
                    screen[kk] = dict(v, file=f)
    json.dump({"summary": summ, "screen": screen, "files": [f for f, _ in metas]},
              open(os.path.join(DATA, "summary.json"), "w"), indent=0)
    # ---- per cell
    cells = {}
    for row in H.ROWS:
        for sem in H.SEMS:
            if (row, sem) in DFQ_PROVED:
                continue
            for var in ("any", "incomp"):
                pool = [r for r in recs if row in r["classes"] and r["sem"] == sem and r["margin"] > THR
                        and (r["incomp"] or var == "any")]
                if not pool:
                    cells[f"{row}|{sem}|{var}"] = None
                    continue
                gen_ = row in ("gen", "AO")

                def pick(cand, simple):
                    """refine the top candidates (by raw margin; in gen/AO also by genuine score at the raw optimum)."""
                    top = sorted(cand, key=lambda r: -r["margin"])[:K]
                    if gen_:
                        top += sorted(cand, key=lambda r: -graw(r))[:K]
                    seen_, ref = set(), []
                    for r in top:
                        k_ = (r["n"], r["edges"])
                        if k_ in seen_:
                            continue
                        seen_.add(k_)
                        z = refine(r, genuine=gen_, simple=simple)
                        if z and z["certified"] and not any(z["nm_on_topic"].values()):
                            ref.append(z)
                    return max(ref, key=lambda z: (min(z["margin_mp"], z["margin_qbafpy"]), -z["n"])) if ref else None

                res = {}
                for n_ in sorted({r["n"] for r in pool}):
                    z = pick([r for r in pool if r["n"] == n_], False)
                    if z:
                        res["n_min"], res["minimal"] = n_, z
                        break
                if "minimal" not in res:
                    cells[f"{row}|{sem}|{var}"] = None
                    continue
                nmin = res["n_min"]
                res["simple"] = pick([r for r in pool if r["n"] == nmin], True)
                res["simple+1"] = pick([r for r in pool if r["n"] == nmin + 1], True)
                allz = [z for z in (pick(pool, False), res["minimal"], res["simple"], res["simple+1"]) if z]
                res["best"] = max(allz, key=lambda z: (min(z["margin_mp"], z["margin_qbafpy"]), -z["n"]))
                cells[f"{row}|{sem}|{var}"] = res
                b = res.get("minimal")
                print(f"{row:5s} {H.SHORT[sem]:9s} {var:6s} n_min={nmin} "
                      f"min:{b and round(min(b['margin_mp'], b['margin_qbafpy']), 5)} "
                      f"best:{res.get('best') and round(min(res['best']['margin_mp'], res['best']['margin_qbafpy']), 5)}"
                      f" (n={res.get('best') and res['best']['n']})  {time.time()-t0:.0f}s", flush=True)
    save_cache()
    json.dump(cells, open(os.path.join(DATA, "candidates.json"), "w"), indent=0)
    # ---- witness records (deduplicated)
    recs_out, seen = {}, {}
    for key, res in cells.items():
        if not res:
            continue
        row, sem, var = key.split("|")
        for kind in ("minimal", "best", "simple", "simple+1"):
            z = res.get(kind)
            if not z:
                continue
            ident = (z["n"], tuple(map(tuple, z["edges"])), sem, tuple(z["tau"]), tuple(z["points"]))
            if ident not in seen:
                S = H.Shape(z["n"], z["edges"])
                wid = f"T3B2a-{H.SHORT[sem]}-n{z['n']}-{len(seen) + 1:03d}"
                cert = {"points": z["points"], "margin_mp": z["margin_mp"], "margin_qbafpy": z["margin_qbafpy"],
                        "also_strong": z["also_strong"], "strong": z["strong"]}
                rec = H.record(S, sem, z["tau"], cert, wid, H.cells_for(set(z["classes"]), sem), paper_ref="Table 1, weak-PNM block (rows listed in cells)")
                rec["t_t2_incomparable"] = z["incomp"]
                rec["nm_on_topic"] = z["nm_on_topic"]
                rec["selected_for"] = []
                rec["raw_optimum"] = {"tau": z["raw_tau"], "grid101_margin": z["raw_margin_grid101"],
                                      "cert": z["raw_cert"]}
                rec["method"] = z["method"]
                rec["notes"] = (f"reduced shape {H.shape_str(z['n'], tuple(map(tuple, z['edges'])))}; "
                                f"tau(x)=0.5 is a placeholder (witness points are values of tau(x)). "
                                + ("Margin below 1e-4. " if min(z['margin_mp'], z['margin_qbafpy']) < 1e-4 else ""))
                seen[ident] = wid
                recs_out[wid] = rec
            recs_out[seen[ident]]["selected_for"].append(f"{kind}/{row}/{H.SHORT[sem]}/{var}")
    out = list(recs_out.values())
    json.dump(out, open(OUT_W, "w"), indent=1)
    print(f"wrote {len(out)} witness records to {OUT_W} ({time.time()-t0:.0f}s)")


if __name__ == "__main__":
    main()
