"""T6 critic: Table 1 against the re-certified witness pool, with my own topology predicates.  [Claude, T6 critic]
A tick needs a witness (certified by t6_critic_recertify) whose graph lies in the row's class; a cross needs a proof."""
import glob, json, os
from t6_critic_lib import *
HERE = os.path.dirname(os.path.abspath(__file__))
rows = {r["id"]: r for r in json.load(open(os.path.join(HERE, "t6_data_recertify.json")))["rows"]}
recs = {}
for f in glob.glob(os.path.join(HERE, "..", "..", "nme-supp", "findings", "*witnesses.json")):
    for r in json.load(open(f, encoding="utf-8")):
        recs.setdefault(r["id"], r)
CLASSES = ["gen", "AO", "SO", "CP", "MT", "AOMT", "SOMT"]
def classes(t):
    c = {"gen"}
    if t["attack_only"]: c.add("AO")
    if t["support_only"]: c.add("SO")
    if t["consistent_polarity"]: c.add("CP")
    if t["multitree"]: c.add("MT")
    if t["multitree"] and t["attack_only"]: c.add("AOMT")
    if t["multitree"] and t["support_only"]: c.add("SOMT")
    return c
best = {}
for rid, r in recs.items():
    if rows.get(rid, {}).get("status") != "certified":
        continue
    eff = {"NM": "NM", "weakPNM": "weak", "strongPNM": "strong"}[r["effect"]]
    for c in classes(G.from_record(r).topology()):
        k = (eff, c, r["semantics"])
        m = rows[rid]["mine"]
        if k not in best or m > best[k][0]:
            best[k] = (m, rid)
# strong witnesses also witness weak (Prop 3.2(ii)); NM witnesses give strong ones by the construction (Prop 3.2(i))
# Table 1 as proposed (P3): ticks
X = "x"; T = "v"
table = {"NM": dict(gen="vvvvv", AO="vvvvv", SO="xxxxx", CP="xxxxx", MT="xxxxx", AOMT="xxxxx", SOMT="xxxxx"),
         "weak": dict(gen="vvvvv", AO="vvvvv", SO="vvvvv", CP="vvvvv", MT="vvvvv", AOMT="vxvvv", SOMT="vxvvv"),
         "strong": dict(gen="vvvvv", AO="vvvvv", SO="vxvvv", CP="vvvvv", MT="vvvvv", AOMT="vxvvv", SOMT="vxvvv")}
SEMORD = ["QuadraticEnergy", "DFQuAD", "SquaredDFQuAD", "EulerBased", "EulerBasedTop"]
problems = []
for eff, rowsd in table.items():
    for c, marks in rowsd.items():
        for sem, mk in zip(SEMORD, marks):
            w = best.get((eff, c, sem))
            if mk == "v":
                if not w:
                    # weak may be covered by a strong witness (Prop 3.2(ii)); strong in gen/AO by Prop 3.2(i) from NM
                    alt = best.get(("strong", c, sem)) if eff == "weak" else best.get(("NM", c, sem)) if eff == "strong" and c in ("gen", "AO") else None
                    problems.append((eff, c, sem, "tick without direct witness", alt))
            else:
                if w:
                    problems.append((eff, c, sem, "CROSS BUT WITNESS FOUND", w))
print("cells:", sum(len(m) for d in table.values() for m in d.values()), " problems:", problems)
for eff in table:
    print(eff, {c: [f"{best[(eff,c,s)][0]:.1e}" if (eff,c,s) in best else "-" for s in SEMORD] for c in CLASSES})
