# `claude/`: Claude's research for the paper

From 2026-10-01, Claude (Anthropic's AI assistant, working with Kristijonas Čyras) audited the authors' notebook,
proved and checked the paper's results, searched for counter-examples, and proposed text for the paper. The paper
itself is written by the authors in Overleaf; every change Claude made to it is marked there in orange.

## In use

* `supp/overleaf-snapshot/main.tex`: the current paper source (Overleaf, 2026-10-30), with Claude's changes in
  orange (`\claude{...}`, `\textcolor{orange}{...}`, old text in `% OLD (Claude):` comments). Claude edits this
  file; KC uploads it to Overleaf. The `% Claude:` comments cite full proofs in Overleaf's
  `main_claude_augmented.tex`, which is the R4 preview (`archive/proposals/preview/main.tex` at commit `6091844`).
* `supp/findings/`: the results per task, with status labels (PROVED / CERTIFIED / EVIDENCE / CONJECTURE /
  REFUTED), statements and proofs (`*.md`), the certified witnesses (`*_witnesses.json`), the justification of every
  cell of Table 1 (`T3_table1.tex`), and the figures (`fig/`).
* The notebooks below, which compute everything in the findings. They share `nmelib.py` (QBAGs, the five
  semantics, effect search and certification); the T2 to T4 notebooks have their own helper scripts (`t2_*`, `t3_*`,
  `t4_*`), and the large searches keep their data in `t3_data/` and `t4_data/`.

| Notebook | Topic | Findings |
|---|---|---|
| `T1_audit.ipynb` | audit of the authors' notebook; every journal figure reproduced | `T1_audit.md` |
| `T2_C1.ipynb` | Definition 3.1 and Proposition 3.2 | `T2_C1.md` |
| `T2_C2.ipynb` | Proposition 4.1 and Lemma 4.2 (consistent polarity, multitrees: no nonmonotonic effects) | `T2_C2.md` |
| `T3_B1.ipynb` | support-only DFQuAD, multitree chains, EB attack-only multitrees | `T3_B1.md` |
| `T3_B2a.ipynb` | weak pseudo-nonmonotonic effects: minimal sizes and best witnesses per Table 1 cell | `T3_B2a.md` |
| `T3_B2b.ipynb` | strong pseudo-nonmonotonic effects per Table 1 cell | `T3_B2b.md` |
| `T3_B3.ipynb` | Table 1 completed; appendix figures, TikZ and proof text | `T3_B3.md` |
| `T4_D1.ipynb` | nonmonotonic effects under sum-aggregation semantics | `T4_D1.md` |
| `T4_D2.ipynb` | closed-form criteria for QE and EB | `T4_D2.md` |
| `T4_D3.ipynb` | effect sizes | `T4_D3.md` |

Figure and proposition numbers in these files refer to the authors' draft of 2026-10-01.

## `archive/`: no longer in use

* `proposals/`: the orange LaTeX proposals (revisions R1 to R5) and `apply_proposals.py`, which applied them to the
  draft of 2026-10-01 and built `preview/`. Superseded: Claude now edits `main.tex` directly.
* `proposal-notebooks/`: the notebooks that built and checked the proposals: R1 (figures), R2 (checks of the clean
  version), T5 (re-certification before the proposals were written), T6 (an independent critic and a worker).
* `plan/`: the task plan with its status table, the conventions, the numbering map between the drafts, the log of
  every session, and `lean_formalisation.md`, a summary of the Lean formalisation (branch `claude/lean` of
  `Agents-and-Reasoning/Lean-QBAFs`).
* `costs/`: the compute cost of every Claude session (`COSTS.md`).
* `first-writeup/`: Claude's supplementary write-up of 2026-09-20 on the first draft
  (`nonmonotonic_semantics.tex/.pdf`) and its scripts; the T4 notebooks generalise and correct it.

## Paths and re-running

The notebooks keep the outputs of their last run. Their code uses the layout before this folder was tidied up on
2026-10-30, and they read the authors' draft of 2026-10-01, which is no longer in `supp/overleaf-snapshot/`. To
re-run a notebook, check out commit `e1eef41`, the last one with that layout, and run it from `claude/` (kernel:
Python with QBAF-Py, numpy, mpmath, sympy, pandas, matplotlib):

```sh
git switch --detach e1eef41
```

In documents written before the tidy-up, `nme-supp/...` means `claude/supp/...` (`supp/proposals`, `supp/plan`,
`supp/costs` and the scripts of the first write-up are now in `archive/`), and `nme-nb/...` means the repository
root.
