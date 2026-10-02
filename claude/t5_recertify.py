"""T5: bulk re-certification of every witness record (T1-T4), and a cross-check that every witness id
cited in nme-supp/proposals/proposals.tex is certified.  [Added by Claude, task T5]

Certification is the README standard: mpmath at 60 digits *and* QBAF-Py, both margins > 0, via
`nmelib.certify_*`. The five records with contrived semantics are re-checked with the helpers that
produced them (CE1-CE4: `t2_c2_helpers`, mpmath + QBAF-Py custom functions, CE2 mpmath + exact
rationals; SUM-asym: `t4_d1_helpers`).

Usage:  python t5_recertify.py            (writes nme-supp/proposals/recertification.json)
"""
from __future__ import annotations

import json
import re
import sys
import time
from fractions import Fraction
from pathlib import Path

import nmelib as nl

HERE = Path(__file__).resolve().parent
FINDINGS = HERE.parent.parent / "nme-supp" / "findings"
PROPOSALS = HERE.parent.parent / "nme-supp" / "proposals"
FILES = ["T1_witnesses.json", "T2_witnesses.json", "T3_witnesses.json",
         "T4_D1_witnesses.json", "T4_D2_witnesses.json", "T4_D3_witnesses.json"]
CERT = {"NM": nl.certify_nm, "weakPNM": nl.certify_weak_pnm, "strongPNM": nl.certify_strong_pnm}


def load_records():
    out = []
    for f in FILES:
        for r in json.load(open(FINDINGS / f, encoding="utf-8")):
            out.append((f, r))
    return out


def graph(r):
    g = r["graph"]
    return nl.QBAG(dict(g["tau"]), [tuple(e) for e in g["att"]], [tuple(e) for e in g["sup"]])


def custom_sem(r):
    s = r["semantics"]
    for k in ("CE1", "CE2", "CE3", "CE4", "SUM-asym"):
        if s.startswith(k):
            return k
    return None


def certify_record(r):
    G, pts = graph(r), [float(p) for p in r["points"]]
    cs = custom_sem(r)
    if cs is None:
        f = CERT[r["effect"]]
        args = (G, r["semantics"], r["x"], r["t"]) + ((r["t2"],) if r["effect"] != "NM" else ())
        c = f(*args, pts)
        return float(c["margin_mp"]), float(c["margin_qbafpy"]), "nmelib.certify_" + r["effect"]
    assert r["effect"] == "NM", r["id"]
    if cs == "SUM-asym":
        import t4_d1_helpers as d1
        c = d1.certify_nm_custom(G, cs, r["x"], r["t"], pts)
        return float(c["margin_mp"]), float(c["margin_qbafpy"]), "t4_d1_helpers.certify_nm_custom"
    import t2_c2_helpers as c2
    c = c2.certify_nm_any(G, cs, r["x"], r["t"], pts)
    if cs != "CE2":
        return float(c["margin_mp"]), float(c["margin_qbafpy"]), "t2_c2_helpers.certify_nm_any"
    # CE2 is not modular, so QBAF-Py cannot run it. Second certificate: exact rational aggregates
    # (iota_e(tau(t), .) is strictly increasing for 0 < tau(t) < 1, so their order is that of sigma(t)).
    A = [c2.ce2_aggregates_exact(G, r["x"], Fraction(str(s)))[r["t"]] for s in pts]
    a, b, cc = A
    m_exact = min(b - a, b - cc) if b > a else min(a - b, cc - b)
    assert 0 < Fraction(str(G.tau[r["t"]])) < 1
    return float(c["margin_mp"]), float(m_exact), "t2_c2_helpers (mpmath) + exact rational aggregates"


def recertify_all(verbose=True):
    rows, t0 = [], time.time()
    for f, r in load_records():
        mp_, lib, how = certify_record(r)
        old = r.get("margin_mp")
        dev = abs(mp_ - old) if old is not None else None
        rows.append({"id": r["id"], "file": f, "semantics": r["semantics"][:16], "effect": r["effect"],
                     "n_args": len(r["graph"]["tau"]), "margin_mp": mp_, "margin_qbafpy": lib,
                     "stored_margin_mp": old, "abs_dev_from_stored": dev,
                     "certified": mp_ > 0 and lib > 0, "flag_below_1e-6": min(mp_, lib) < 1e-6,
                     "method": how})
    secs = time.time() - t0
    if verbose:
        bad = [x for x in rows if not x["certified"]]
        print(f"{len(rows)} records re-certified in {secs:.0f} s; not certified: {len(bad)}")
    return rows, secs


def cited_ids(tex_path=PROPOSALS / "proposals.tex"):
    """Witness ids cited in the '%% Witnesses:' lines of proposals.tex."""
    ids = []
    for line in open(tex_path, encoding="utf-8"):
        if line.startswith("%% Witnesses:"):
            ids += [w for w in re.split(r"[,\s]+", line.split(":", 1)[1].strip()) if w and w != "none"]
    return ids


def check_cited(rows, tex_path=PROPOSALS / "proposals.tex"):
    by_id = {x["id"]: x for x in rows}
    ids = cited_ids(tex_path)
    missing = [i for i in ids if i not in by_id]
    uncert = [i for i in ids if i in by_id and not by_id[i]["certified"]]
    return ids, missing, uncert


def summary(rows, secs, cited=None):
    by_file = {}
    for x in rows:
        d = by_file.setdefault(x["file"], {"records": 0, "certified": 0, "min_margin": 1e9, "max_abs_dev": 0.0})
        d["records"] += 1
        d["certified"] += x["certified"]
        d["min_margin"] = min(d["min_margin"], x["margin_mp"], x["margin_qbafpy"])
        if x["abs_dev_from_stored"] is not None:
            d["max_abs_dev"] = max(d["max_abs_dev"], x["abs_dev_from_stored"])
    out = {"date": time.strftime("%Y-%m-%d"), "seconds": round(secs, 1), "records": len(rows),
           "certified": sum(x["certified"] for x in rows),
           "flagged_below_1e-6": [x["id"] for x in rows if x["flag_below_1e-6"]],
           "by_file": by_file, "rows": rows}
    if cited is not None:
        ids, missing, uncert = cited
        out["cited_in_proposals"] = {"n": len(ids), "unique": len(set(ids)), "missing": missing,
                                     "not_certified": uncert}
    return out


if __name__ == "__main__":
    rows, secs = recertify_all()
    cited = check_cited(rows) if (PROPOSALS / "proposals.tex").exists() else None
    s = summary(rows, secs, cited)
    PROPOSALS.mkdir(exist_ok=True)
    json.dump(s, open(PROPOSALS / "recertification.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: v for k, v in s.items() if k != "rows"}, indent=1))
    sys.exit(0 if s["certified"] == s["records"] else 1)
