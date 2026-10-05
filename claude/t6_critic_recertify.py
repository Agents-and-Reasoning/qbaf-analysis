"""T6 critic: re-certify every witness record of findings/T1-T4 with t6_critic_lib (exact
rationals for QE/DFQuAD/SD-DFQuAD, 60-digit intervals for EB/EBT), compare with the stored
margins and topology flags, and list the witnesses cited in proposals.tex.  [Claude, T6 critic]"""
import glob, json, re, sys, os
from t6_critic_lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
FIND = os.path.join(HERE, "supp", "findings")
PROP = os.path.join(HERE, "supp", "proposals", "history", "proposals_R1.tex")  # the version the critic reviewed

def load_all():
    recs = {}
    for f in sorted(glob.glob(os.path.join(FIND, "*witnesses.json"))):
        for r in json.load(open(f, encoding="utf-8")):
            recs.setdefault(r["id"], []).append((os.path.basename(f), r))
    return recs

def cited_ids():
    txt = open(PROP, encoding="utf-8").read()
    ids = []
    for line in txt.splitlines():
        if line.startswith("%% Witnesses:"):
            for w in line.split(":", 1)[1].split(","):
                w = w.strip()
                if w and w != "none":
                    ids.append(w)
    return ids

def run():
    recs = load_all()
    out = {"n_ids": len(recs), "rows": []}
    for rid, lst in sorted(recs.items()):
        f, r = lst[0]
        row = {"id": rid, "file": f, "sem": r["semantics"], "effect": r["effect"],
               "stored": r.get("margin_mp")}
        if r["semantics"] not in SEMS:
            row["status"] = "custom semantics (skipped here)"
            out["rows"].append(row); continue
        try:
            m, mode = certify(r)
        except Exception as e:  # noqa
            row["status"] = f"error {type(e).__name__}: {e}"
            out["rows"].append(row); continue
        row.update(mine=m, mode=mode, status="certified" if m > 0 else "NOT CERTIFIED")
        topo = G.from_record(r).topology()
        st = r.get("topology") or {}
        row["topo_mismatch"] = {k: (st[k], topo[k]) for k in topo if k in st and st[k] != topo[k]}
        if "n_args" in r:
            row["n_args_ok"] = r["n_args"] == len(r["graph"]["tau"])
        # duplicates across files must agree
        row["dup_files"] = [ff for ff, _ in lst[1:]]
        row["dup_consistent"] = all(json.dumps(rr["graph"], sort_keys=True) == json.dumps(r["graph"], sort_keys=True)
                                    and rr["points"] == r["points"] for _, rr in lst[1:])
        out["rows"].append(row)
    out["cited"] = sorted(set(cited_ids()))
    return out

if __name__ == "__main__":
    out = run()
    rows = out["rows"]
    bad = [r for r in rows if r["status"] not in ("certified",) and not r["status"].startswith("custom")]
    print("records:", len(rows), " certified:", sum(r["status"] == "certified" for r in rows),
          " custom:", sum(r["status"].startswith("custom") for r in rows), " problems:", len(bad))
    for r in bad: print("  PROBLEM", r["id"], r["status"], r.get("mine"))
    dm = [abs(r["mine"] - r["stored"]) for r in rows if r.get("mine") is not None and r.get("stored") is not None]
    print("max |my margin - stored margin_mp|:", max(dm))
    big = [(r["id"], r["mine"], r["stored"]) for r in rows if r.get("mine") is not None and r.get("stored") is not None and abs(r["mine"] - r["stored"]) > 1e-9]
    print("records with margin differing by > 1e-9:", len(big), big[:10])
    tm = [(r["id"], r["topo_mismatch"]) for r in rows if r.get("topo_mismatch")]
    print("topology flag mismatches:", len(tm), tm[:10])
    print("n_args mismatches:", [r["id"] for r in rows if r.get("n_args_ok") is False])
    print("inconsistent duplicates:", [r["id"] for r in rows if r.get("dup_consistent") is False])
    cited = out["cited"]; byid = {r["id"]: r for r in rows}
    missing = [c for c in cited if c not in byid]
    print("cited ids:", len(cited), " missing:", missing)
    cm = [(c, byid[c]["status"], byid[c].get("mine")) for c in cited if c in byid]
    print("cited not certified:", [c for c in cm if c[1] != "certified"])
    small = sorted([(c[2], c[0]) for c in cm if c[2] is not None])[:8]
    print("smallest cited margins:", small)
    json.dump(out, open(os.path.join(HERE, "t6_data_recertify.json"), "w"), indent=1, default=str)
