"""Build and execute T3_B2b.ipynb (task T3, agent B2b).  [Added by Claude]
usage: python t3_b2b_build_nb.py   (writes and executes nme-nb/claude/T3_B2b.ipynb in place)
"""
import os
import sys

import nbformat as nbf
from nbclient import NotebookClient

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from t3_b2b_nb_cells import CELLS  # noqa: E402

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"name": "nme", "display_name": "Python (nme)", "language": "python"}
for kind, src in CELLS:
    nb.cells.append(nbf.v4.new_markdown_cell(src) if kind == "md" else nbf.v4.new_code_cell(src))
path = os.path.join(HERE, "T3_B2b.ipynb")
client = NotebookClient(nb, timeout=3600, kernel_name="nme", resources={"metadata": {"path": HERE}})
client.execute()
nbf.write(nb, path)
errs = [c for c in nb.cells if c.cell_type == "code" and any(o.get("output_type") == "error"
                                                            for o in c.get("outputs", []))]
print("written", path, "code cells", sum(c.cell_type == "code" for c in nb.cells), "errors", len(errs))
