"""T3 / agent B3: compile check of T3_B3_snippets.tex against a COPY of the Overleaf snapshot.  [Added by Claude]

Usage: python t3_b3_compile_check.py <outdir outside both repos>
Copies the snapshot to <outdir>, inserts every snippet block at its anchor (S9, the optional Fig 11
replacement, is inserted as an extra figure with labels suffixed -alt), copies the B3 figure PDFs, and runs
pdflatex/bibtex with the README's jobname trick. The snapshot itself is never modified.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t3_b3_helpers as H  # noqa: E402


def blocks(path):
    txt = open(path, encoding="utf-8").read()
    parts = re.split(r"^%% ---- (S\d+):.*$", txt, flags=re.M)
    out = {}
    for i in range(1, len(parts), 2):
        body = parts[i + 1]
        body = re.sub(r"^%% Location:.*\n", "", body, count=1, flags=re.M)
        out[parts[i]] = body.strip("\n")
    return out


def replace_env(src, anchor, begin, end, new):
    """Replace the environment (begin..end) that contains `anchor` by `new`."""
    i = src.index(anchor)
    a = src.rindex(begin, 0, i)
    b = src.index(end, i) + len(end)
    return src[:a] + new + src[b:]


def apply(src, S):
    # S1 table
    src = replace_env(src, "\\label{table:effects-overview}", "\\begin{table}", "\\end{table}", S["S1"])
    # S2 after the restatable Prop 4.5
    i = src.index("\\label{prop:pnonmon-supportonly}")
    j = src.index("\\end{restatable}", i) + len("\\end{restatable}")
    src = src[:j] + "\n" + S["S2"] + "\n" + src[j:]
    # S3 after Fig 6
    i = src.index("\\label{fig:tree-like-dfquad}")
    j = src.index("\\end{figure}", i) + len("\\end{figure}")
    src = src[:j] + "\n" + S["S3"] + "\n" + src[j:]
    # S4, S5: replace the appendix proofs
    for key, macro in (("S4", "\\propnonmonsupportonly*"), ("S5", "\\proppnonmonmultitree*")):
        a = src.index(macro)
        b = src.index("\\end{proof}", a) + len("\\end{proof}")
        src = src[:a] + S[key] + src[b:]
    # S6: replace Fig 13
    body6 = S["S6"]
    src = replace_env(src, "\\label{fig:support-only-eb}", "\\begin{figure}", "\\end{figure}",
                      body6[body6.index("\\begin{figure}"):])
    # S7: Fig 12 typo
    old = "{\\argnode{\\argtt}{0.524}{683}};"
    assert old in src
    line7 = [ln for ln in S["S7"].splitlines() if not ln.lstrip().startswith("%")][0]
    a = src.index(old)
    a0 = src.rindex("\n", 0, a) + 1
    b0 = src.index("\n", a)
    src = src[:a0] + line7 + src[b0:]
    # S8 (+ S9 as an extra figure with -alt labels)
    anchor = "%%%% Attack-only multitree-like: QE, SD-DFQuAD, EB, EBT"
    s9 = S["S9"]
    s9 = s9[s9.index("\\begin{figure}"):].replace("fig:support-only-qe}", "fig:support-only-qe-alt}") \
        .replace("{fig:graph-support-only-qe}", "{fig:graph-support-only-qe-alt}") \
        .replace("{fig:support-only-qe-plot}", "{fig:support-only-qe-alt-plot}")
    src = src.replace(anchor, anchor + "\n" + S["S8"] + "\n%\n" + s9)
    return src


def run(outdir):
    if os.path.exists(outdir):
        shutil.rmtree(outdir)
    shutil.copytree(H.SNAP, outdir, ignore=shutil.ignore_patterns("build"))
    S = blocks(os.path.join(H.FIND, "T3_B3_snippets.tex"))
    src = open(os.path.join(outdir, "main.tex"), encoding="utf-8").read()
    src = apply(src, S)
    open(os.path.join(outdir, "main.tex"), "w", encoding="utf-8").write(src)
    for f in os.listdir(H.FIG):
        if f.startswith("T3B3_") and not f.endswith("_delta.pdf"):
            shutil.copy(os.path.join(H.FIG, f), outdir)
    os.makedirs(os.path.join(outdir, "build"), exist_ok=True)
    tex = ["pdflatex", "-interaction=nonstopmode", "-output-directory=build", "-jobname=main",
           "\\PassOptionsToPackage{dvipsnames}{xcolor}\\input{main}"]
    logs = []
    for k in range(3):
        p = subprocess.run(tex, cwd=outdir, capture_output=True, text=True, errors="replace")
        logs.append(p.stdout)
        if k == 0:
            subprocess.run(["bibtex", "main"], cwd=os.path.join(outdir, "build"), capture_output=True, text=True,
                           env={**os.environ, "BIBINPUTS": "..;", "BSTINPUTS": "..;"})
    log = open(os.path.join(outdir, "build", "main.log"), encoding="latin-1").read()
    errors = re.findall(r"^! .*$", log, flags=re.M)
    undef = sorted(set(re.findall(r"Reference `([^']+)' on page \d+ undefined", log)))
    return {"pdf": os.path.join(outdir, "build", "main.pdf"), "errors": errors, "undefined_refs": undef}


if __name__ == "__main__":
    r = run(sys.argv[1])
    print(r)
