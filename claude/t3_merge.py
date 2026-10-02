"""Merge T3 agent witness files into findings/T3_witnesses.json and validate the schema (orchestrator).  [Written by Claude]

Usage: python t3_merge.py T3_B1_witnesses.json T3_B2a_witnesses.json T3_B2b_witnesses.json T3_orch_witnesses.json
"""
import json, sys, collections, pathlib

ROOT = pathlib.Path(r"C:\Users\kcyra\Desktop\git\Research")
F = ROOT / "nme-supp" / "findings"
srcs = sys.argv[1:] or ["T3_B1_witnesses.json", "T3_B2a_witnesses.json", "T3_B2b_witnesses.json"]
REQ = ["id", "semantics", "effect", "graph", "x", "t", "t2", "points", "margin_mp", "margin_qbafpy",
       "topology", "paper_ref", "notes", "n_args", "x_reaches_both", "also_strong", "nice", "cells", "agent"]
SEMS = {"QuadraticEnergy", "DFQuAD", "SquaredDFQuAD", "EulerBased", "EulerBasedTop"}
merged, problems = [], []
for s in srcs:
    p = F / s
    if not p.exists():
        problems.append(f"missing file {s}")
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("witnesses", list(d.values()))
    print(f"{s}: {len(d)} records")
    for r in d:
        miss = [k for k in REQ if k not in r]
        if miss:
            problems.append(f"{r.get('id')}: missing {miss}")
        if r.get("semantics") not in SEMS:
            problems.append(f"{r.get('id')}: semantics {r.get('semantics')}")
        if r.get("effect") not in ("NM", "weakPNM", "strongPNM"):
            problems.append(f"{r.get('id')}: effect {r.get('effect')}")
        if not (min(r.get("margin_mp") or 0, r.get("margin_qbafpy") or 0) > 0):
            problems.append(f"{r.get('id')}: non-positive margin")
        r.setdefault("source_file", s)
        merged.append(r)
ids = collections.Counter(r["id"] for r in merged)
problems += [f"duplicate id {i} x{c}" for i, c in ids.items() if c > 1]
print(f"merged: {len(merged)} records; problems: {len(problems)}")
for p in problems[:50]:
    print("  ", p)
if "--write" in sys.argv[0:] or True:
    out = F / "T3_witnesses.json"
    out.write_text(json.dumps(merged, indent=1), encoding="utf-8")
    print("wrote", out)
