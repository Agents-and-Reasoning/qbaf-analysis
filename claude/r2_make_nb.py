"""Builds and executes R2_checks.ipynb (kernel nme).  [Written by Claude, revision R2]"""
import nbformat as nbf
from nbclient import NotebookClient

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell


def run(fn, hide=()):
    hide = repr(tuple(hide))
    return code(f"res = r.{fn}()\nfor k, v in res.items():\n    if k not in {hide}:\n        print(f'{{k}}: {{v}}')")


cells = [
    md("**Notebook by Claude (revision R2).** Checks behind the clean version of `nme-supp/proposals` that KC asked for "
       "on 2026-10-05: proposals applied in place (the old text kept as `% OLD (P<k>): ...` comments in "
       "`preview/main.tex`), ${\\cal R}(x)$ fixed as the set of outgoing edges, KC's red TO CHECK notes merged into "
       "one, and small fixes to the draft (log: `nme-supp/proposals/CHANGELOG.md`, section R2). Code in "
       "`r2_checks.py`; results also in `nme-supp/findings/R2_checks.json`. Run `apply_proposals.py` first, so that "
       "`preview/main.tex` is current.\n\n"
       "*Overleaf sync (2026-10-05, re-run).* KC uploaded `preview/main.tex` to Overleaf and then edited it there "
       "(KC added as an author; two edits in the Disclaimer). Block P51 of `proposals.tex` mirrors these edits "
       "verbatim (kind `overleaf`). The snapshot in §1 is still the authors' draft of 2026-10-01, the base of all "
       "blocks; §5 checks that `preview/main.tex` equals KC's Overleaf download."),
    code("import r2_checks as r"),
    md("## 1. Marking\nThe Overleaf snapshot and `preview/main.tex` are compared character by character, with comments "
       "removed. Every inserted character must lie in `\\claude{...}`, `\\textcolor{orange}{...}`, `{\\color{orange} "
       "...}`, `\\KC{...}`, a red TO CHECK note, a footnote that holds only `\\claude{...}`, or a float whose caption "
       "starts with `\\claude{Claude}`; lone braces and the like are alignment artefacts and are ignored. Every piece "
       "of the snapshot that the preview drops must be kept in an `% OLD` comment (or, for KC's moved paragraph, in "
       "the `\\KC` span). Both lists must be empty. Differences inside the authors' own Overleaf edits (P51) are "
       "counted apart and not checked: they are KC's text, not Claude's."),
    run("check_marking"),
    md("## 2. Figures 9 and 10 of the draft (EB, EBT, attack-only)\nThe captions now say how much the FS of t rises and "
       "falls back (the plots are scaled to the curve, so the effect is visible, but the scale is easy to miss): a "
       "200,001-point grid (nmelib, numpy), then the three points in mpmath (60 digits) and QBAF-Py."),
    run("check_figs_9_10"),
    md("## 3. Proposition `incoming-R`(ii) (P48)\nThe example: EB with a penalty when the supports add up to more than 1 "
       "(CE1 of `findings/T2_C2.md` §6.3), recomputed with its own mpmath code; the record `T2C2-CE1` (certified in T2 "
       "with mpmath and QBAF-Py) for comparison."),
    run("check_incoming_R"),
    md("## 4. Every witness cited in `proposals.tex`\n`t6_worker_checks.check_cited` (the T6 critic's exact/interval code "
       "and `nmelib`, mpmath + QBAF-Py) on the R2 version; R2 adds `T2C2-CE1` to the citations."),
    run("check_cited"),
    md("## 5. Overleaf\n`preview/main.tex` must equal the newest Overleaf download, `nme-supp/overleaf-snapshot/<date>/main.tex` "
       "(line endings aside), so that a later revision can again be uploaded as a whole `main.tex`."),
    run("check_overleaf"),
    md("## Save"),
    code("import json\nout = {name: fn() for name, fn in r.CHECKS}\n"
         "json.dump(out, open(r.FIND / 'R2_checks.json', 'w', encoding='utf-8'), indent=1, default=str)\n"
         "print('saved', r.FIND / 'R2_checks.json')"),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "nme", "display_name": "Python (nme)", "language": "python"}})
NotebookClient(nb, timeout=3600, kernel_name="nme", resources={"metadata": {"path": "."}}).execute()
nbf.write(nb, "R2_checks.ipynb")
errs = [o for c in nb.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "error"]
print("code cells:", sum(c.cell_type == "code" for c in nb.cells), "errors:", len(errs))
