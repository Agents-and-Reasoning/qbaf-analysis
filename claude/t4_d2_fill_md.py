"""Fill the witness tables and numbers into nme-supp/findings/T4_D2.md from T4_D2_witnesses.json.  [Claude, T4/D2]"""
import json

W = json.load(open("../../nme-supp/findings/T4_D2_witnesses.json"))
N = json.load(open("t4_data/d2/negatives.json"))
by = {r["id"]: r for r in W}
md_path = "../../nme-supp/findings/T4_D2.md"
md = open(md_path, encoding="utf-8").read()


def taus(r, keys):
    return ", ".join(f"{k} {r['graph']['tau'][k]:g}" for k in keys if k in r["graph"]["tau"])


def row(r, keys):
    pts = ", ".join(f"{p:g}" for p in r["points"])
    return (f"| `{r['id']}` | {r['effect']} | {taus(r, keys)} | ({pts}) | {r['margin_mp']:.4g} | {r['margin_qbafpy']:.4g} | "
            f"{r['n_args']} | {'yes' if r['nice'] else 'no'} |")


head = "| id | effect | IS | points | margin mp | margin QBAF-Py | args | nice |\n|---|---|---|---|---|---|---|---|"
p12 = [r for r in W if r["id"].startswith("T4D2-QE-AO-NM-p12")]
tab_p12 = head + "\n" + "\n".join(row(r, ["a", "b", "c", "d", "t"]) for r in p12)
negs12 = [n for n in N if n["id"].startswith("neg-QE-P12")]
tab_p12 += "\n\nNegative examples (no NM; exact turn depth 0 by Lemma M, sweep finds nothing):\n" + "\n".join(
    f"* `{n['id']}`: " + (f"IS (a,b,c,d,t) = {tuple(n['tau'])}, `certify_nm` at (0,0.47,1): margin {n['margin_mp_at_(0,.47,1)']:.3g}"
                          if "tau" in n else n["what"]) + f"; exact depth {n['exact_turn_depth']:g}." for n in negs12)
md = md.replace("«TABLE-P12»", tab_p12)

L = [r for r in W if r["id"].startswith("T4D2-QE-AO-NM-L")]
tab_l = head + "\n" + "\n".join(row(r, sorted(r["graph"]["tau"])) for r in L)
negL = [n for n in N if n["id"].startswith("neg-QE-L")]
tab_l += "\n\nNegative: " + "; ".join(f"`{n['id']}` (criterion margin {n['criterion_margin']:.3g} < 0, sweep depth on 200,001 points {n['sweep_depth_200001']:g})" for n in negL) + "."
md = md.replace("«TABLE-L»", tab_l)

G6 = [r for r in W if "-MT-" in r["id"]]
tab_g = head.replace("| IS |", "| IS (t, t', a, b) |") + "\n" + "\n".join(
    row(r, ["t", "t'", "a", "b", "u", "v"]).replace(f"| {r['effect']} |", f"| {r['semantics']} {r['effect']}{' (+strong)' if r.get('also_strong') else ''} |") for r in G6)
negG = [n for n in N if "semantics" in n]
tab_g += "\n\nNegative examples (criterion, exact depths by Lemma M, sweep on 20,001 points, `certify_*` margins at the given points):\n\n"
tab_g += "| id | semantics | IS (t,t',a,b) | criterion weak/strong | exact depths weak/strong | sweep depths | certify margins weak/strong at pts |\n|---|---|---|---|---|---|---|\n"
tkey = lambda n: [k for k in n if k.startswith("tau")][0]
tab_g += "\n".join(f"| `{n['id']}` | {n['semantics']} | {tuple(n[tkey(n)])} | "
                   f"{n['criterion'][0]}/{n['criterion'][1]} | {n['exact_depths'][0]:.3g}/{n['exact_depths'][1]:.3g} | "
                   f"{n['sweep_depths_20001'][0]:.2g}/{n['sweep_depths_20001'][1]:.2g} | "
                   f"{n['certify_margins_at_pts'][0]:.3g}/{n['certify_margins_at_pts'][1]:.3g} at {tuple(n['pts'])} |" for n in negG)
md = md.replace("«TABLE-G6»", tab_g)

get = lambda i: by[i]["margin_mp"]
md = md.replace("«NW»", str(len(W)))
mn = min(W, key=lambda r: r["margin_mp"])
md = md.replace("«MINM»", f"{mn['margin_mp']:.3g} (`{mn['id']}`)")
md = md.replace("«EBW»", f"{get('T4D2-EB-MT-weak-G6best'):.4g}")
md = md.replace("«COR15»", f"margin {get('T4D2-EB-MT-weak-cor15'):.3g} at (0, 0.96, 1)")
md = md.replace("«DFS»", f"{get('T4D2-DFQuAD-MT-strong-G6best'):.4g} (IS {taus(by['T4D2-DFQuAD-MT-strong-G6best'], ['t', chr(116) + chr(39), 'a', 'b'])})")
md = md.replace("«SDS»", f"{get('T4D2-SD-DFQuAD-MT-strong-G6best'):.4g} (IS {taus(by['T4D2-SD-DFQuAD-MT-strong-G6best'], ['t', chr(116) + chr(39), 'a', 'b'])})")
md = md.replace("«QEW»", f"{get('T4D2-QE-MT-weak-G6best'):.4g}")
md = md.replace("«QES»", f"{get('T4D2-QE-MT-strong-G6best'):.4g} (IS {taus(by['T4D2-QE-MT-strong-G6best'], ['t', chr(116) + chr(39), 'a', 'b'])})")
md = md.replace("«LFAIL»", f"`T4D2-QE-AO-NM-L-fail`, margin {get('T4D2-QE-AO-NM-L-fail'):.3g}")
md = md.replace("«XPAR»", f"`T4D2-EB-MT-weak-xparents`, margin {get('T4D2-EB-MT-weak-xparents'):.3g}")
open(md_path, "w", encoding="utf-8").write(md)
left = [t for t in ("«", "»") if t in md]
print("filled; leftover markers:", md.count("«"))
