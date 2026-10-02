"""Build and execute T5_recertify.ipynb (task T5).  [Added by Claude]

    python t5_make_nb.py
"""
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("""**Notebook by Claude (task T5).** Proposals only: the authors decide.

T5 collects the results of T1-T4 into orange LaTeX proposals (`nme-supp/proposals/proposals.tex`, index in
`nme-supp/proposals/INDEX.md`). Before writing them, every witness was re-certified and every T* notebook was
re-run headless. This notebook documents those checks:

1. re-certification of all 732 witness records of T1-T4 (`t5_recertify.py`: `nmelib.certify_*`, mpmath at 60 digits
   and QBAF-Py; the five records with contrived semantics through the helpers that produced them);
2. the witness ids cited in the `%% Witnesses:` lines of `proposals.tex` all exist and are certified;
3. `apply_proposals.py` parses all blocks and resolves every anchor uniquely against the snapshot (no compile here);
4. the headless re-runs of the ten T* notebooks (results recorded in `nme-supp/proposals/notebook_reruns.json`).""")

code("""import json, sys
from pathlib import Path
import pandas as pd
import t5_recertify as R
rows, secs = R.recertify_all()
df = pd.DataFrame(rows)
print(f"{len(df)} records in {secs:.1f} s; certified: {df.certified.sum()}; "
      f"max |margin_mp - stored| = {df.abs_dev_from_stored.max():.1e}")
df.groupby('file').agg(records=('id', 'size'), certified=('certified', 'sum'),
                       min_margin_mp=('margin_mp', 'min'), min_margin_qbafpy=('margin_qbafpy', 'min'))""")

md("""Margins below $10^{-4}$ (all positive in both certificates; none is below $10^{-6}$). The smallest ones are the
structural EB attack-only multitree records of T3 (deep branches, flagged there) and the T1/T2 records of the draft's
EB figures.""")

code("""small = df[df[['margin_mp', 'margin_qbafpy']].min(axis=1) < 1e-4][['id', 'semantics', 'effect', 'n_args', 'margin_mp', 'margin_qbafpy']]
small.sort_values('margin_mp')""")

md("""The five records with contrived semantics (counterexamples CE1-CE4 of T2_C2 and SUM-asym of T4_D1):""")

code("""df[df.method != 'nmelib.certify_' + df.effect][['id', 'semantics', 'margin_mp', 'margin_qbafpy', 'method']]""")

md("""**Witnesses cited in the proposals.** Each block of `proposals.tex` lists the witnesses it relies on.""")

code("""ids, missing, uncert = R.check_cited(rows)
print(f"{len(ids)} citations, {len(set(ids))} distinct ids; missing: {missing}; not certified: {uncert}")
df[df.id.isin(set(ids))].groupby('file').size()""")

md("""**Anchors.** `apply_proposals.py` (in `nme-supp/proposals/`) checks that every anchor occurs exactly once in the
snapshot's `main.tex`, that edits do not overlap, that blocks follow the order of `main.tex`, and that every part
carries an orange marking. The compile and the PDF check are run from the command line (`--compile`).""")

code("""sys.path.insert(0, str(R.PROPOSALS))
import apply_proposals as A
blocks = A.parse(R.PROPOSALS / 'proposals.tex')
text = open(A.SNAPSHOT / 'main.tex', encoding='utf-8').read()
out, report = A.build(blocks, text)
print(f"{len(blocks)} blocks, {sum(len(b.parts) for b in blocks)} parts; merged source has "
      f"{out.count(chr(10)) + 1} lines (snapshot: {text.count(chr(10)) + 1})")
pd.DataFrame([{'id': b.pid, 'status': b.status, 'kind': b.kind, 'parts': len(b.parts),
               'line': next(r['main_tex_line'] for r in report if r['id'] == b.pid)} for b in blocks])""")

md("""**Headless re-runs of the T* notebooks** (into scratch copies, kernel `nme`, cwd `nme-nb/claude`). The notebooks
regenerate their witness files and figures as a side effect. The orchestrator compared them with the committed
versions: T1 and T3 files byte-identical; T2 records identical by id (the file's record order depends on which T2
notebook ran last); T4 witness margins equal up to 2.2e-16 (QBAF-Py float noise); figure PDFs identical apart from
their creation dates. The committed versions were then restored.""")

code("""pd.DataFrame(json.load(open(R.PROPOSALS / 'notebook_reruns.json')))""")

md("""All checks pass: 732/732 witnesses certified, every cited id certified, every anchor unique, ten notebooks
with 0 errors. The preview build (`apply_proposals.py --compile`) is described in `nme-supp/proposals/INDEX.md`.""")

nb = nbf.v4.new_notebook(cells=cells)
nb.metadata["kernelspec"] = {"name": "nme", "display_name": "Python (nme)", "language": "python"}
NotebookClient(nb, timeout=1200, kernel_name="nme", resources={"metadata": {"path": str(HERE)}}).execute()
nbf.write(nb, HERE / "T5_recertify.ipynb")
errs = sum(o.get("output_type") == "error" for c in nb.cells if c.cell_type == "code" for o in c.outputs)
print("T5_recertify.ipynb written;", sum(c.cell_type == "code" for c in nb.cells), "code cells,", errs, "errors")
