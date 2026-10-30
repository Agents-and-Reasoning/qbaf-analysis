"""Builds and executes T6_worker.ipynb (kernel nme).  [Written by Claude, task T6 (worker)]"""
import nbformat as nbf
from nbclient import NotebookClient

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell


def run(fn, note=""):
    return code(f"res = w.{fn}()\nfor k, v in res.items():\n    if k != 'rows':\n        print(f'{{k}}: {{v}}')")


cells = [
    md("**Notebook by Claude (task T6, worker).** Checks behind the T6 revision of `nme-supp/proposals/proposals.tex` "
       "(log: `nme-supp/proposals/CHANGELOG.md`). Every number the revision changed or moved is recomputed, and the "
       "new arguments (P35: the principle-based proof of Prop 4.1; P36: the short proof that EB needs five arguments "
       "for an attack-only nonmonotonic effect) get exhaustive or random tests.\n\n"
       "Evaluators: `t6_critic_lib` (the T6 critic's code, exact rationals for QE/DFQuAD/SD-DFQuAD and 60-digit "
       "intervals for EB/EBT, exact contributions), `nmelib.certify_*` (mpmath at 60 digits and QBAF-Py), and for "
       "the critic's findings quoted next to the TO CHECK notes a minimal exact DFQuAD written in "
       "`t6_worker_checks.py`. Results are also written to `nme-supp/findings/T6_worker_checks.json`."),
    code("import t6_worker_checks as w\n"
         "w.PROP = w.HISTORY / \"proposals_T6.tex\"   # the version this notebook checked (KC's repo, commit ef22345)"),
    md("## 0. KC's text and the red TO CHECK notes\nThe `\\KC{...}` spans and the `\\textcolor{red}{TO CHECK: ...}` "
       "notes of `proposals.tex` (LaTeX text, comments ignored) are compared with the version the critic reviewed "
       "(commit `da7ea10`). They must be identical."),
    run("check_kc_unchanged"),
    md("## 1. Every witness cited in the revised `proposals.tex`\nCertified with the critic's exact/interval code and "
       "with `nmelib` (mpmath + QBAF-Py; the custom semantics CE2, CE3 and SUM-asym with their own helpers, as in "
       "T5). CE2 is not modular, so its second certificate is a margin of exact aggregates."),
    run("check_cited"),
    md("## 2. P33, Remark `rem:kinks` (moved there from P11)\nFig 10 (EBT): the contribution of x to t on both sides of "
       "the tie of a's attackers x and b. Fig 6 (DFQuAD): the exact difference of the contributions. K1 under "
       "SD-DFQuAD (`T2C1-K1-SDDFQuAD-NM-kink`) backs the remark's 'SD-DFQuAD'."),
    run("check_kinks"),
    md("## 3. P12: the example of the note for the authors, and Prop 3.2(ii) as now proved\nThe exact f(q) of Fig 4 "
       "and the nine differences of the note. Sanity check of (ii) via Prop `df-equivalence`: every strong effect "
       "found on 500 random graphs has contribution differences of both strict signs (exact contributions)."),
    run("check_P12"),
    md("## 4. P16, P17, P35: Prop 4.1 as proposed (principle-based)\nThe five semantics on random consistent-polarity "
       "DAGs, all pairs including x = t (the 'in addition' clause); CE3 (modular, satisfies the principle, sources keep "
       "their IS) is non-monotone only for x = t; the CE2 and CE3 values quoted in Prop `monotonicity-counterexamples`."),
    run("check_principle_based"),
    md("## 5. P18 and P43: QE on the topology of Fig 4\nThe drawn IS of preview Fig 21 (exact), the differential-evolution "
       "optimum of T4_D3, and 20,000 random IS (no larger effect; EVIDENCE only). Also T4_D3's proved bound F4(b), "
       "which is quoted only in INDEX.md, not in the paper."),
    run("check_qe_fig4topo"),
    md("## 6. P25 and P39: the appendix table of depths\nEach printed value is the certified margin of its witness, to "
       "three significant digits; the EBT bound of Prop `depth-bounds`; the orders of magnitude quoted in P25."),
    run("check_depth_table"),
    md("## 7. P36, Remark `nm-min-size`: EB needs five arguments for an attack-only nonmonotonic effect\nAll attack-only "
       "DAGs on four labelled arguments; those with x->t paths of both parities fall into the two cases of the proof, "
       "and the secant sums of the second case are the three printed polynomials. A random-IS screen under EB finds "
       "nothing, the slope bound 1/4 holds, and the 5-argument witness certifies."),
    run("check_eb_ao4"),
    md("## 8. P36: the example with an asymmetric influence function"),
    run("check_sum_asym"),
    md("## 9. The critic's findings quoted next to the TO CHECK notes of P21 and P23\nA smaller independent re-check with "
       "the minimal exact DFQuAD evaluator of `t6_worker_checks.py`."),
    run("check_P21_P23_quotes"),
    md("## Save"),
    code("import json\nout = {name: fn() for name, fn in w.CHECKS}\n"
         "json.dump(out, open(w.FIND / 'T6_worker_checks.json', 'w', encoding='utf-8'), indent=1, default=str)\n"
         "print('saved', w.FIND / 'T6_worker_checks.json')"),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "nme", "display_name": "Python (nme)", "language": "python"}})
NotebookClient(nb, timeout=3600, kernel_name="nme", resources={"metadata": {"path": "."}}).execute()
nbf.write(nb, "T6_worker.ipynb")
errs = [o for c in nb.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "error"]
print("code cells:", sum(c.cell_type == "code" for c in nb.cells), "errors:", len(errs))
