# `claude/supp/`: Claude's findings and proposals for the journal draft

This folder is a copy of KC's private repository `kcyras/qbag-nonmonotonic-effects` at commit `17861fa`
(2026-10-05; KC deleted that repository on 2026-10-06, so this folder is now the only copy), made after the paper's proposals went into Overleaf. It holds what the notebooks in `claude/` read
and write, so that this repository is self-contained:

* `findings/`: results per task (T1–T4, R1, R2, T6) with status labels (PROVED / CERTIFIED / EVIDENCE /
  CONJECTURE / REFUTED), proofs and notes (`*.md`), the certified witnesses (`*_witnesses.json`), the
  justification of all 105 cells of Table 1 (`T3_table1.tex`) and the figures (`fig/`).
* `proposals/`: the changes to the paper, now in Overleaf. `INDEX.md` (one row per block, what to check first),
  `REVIEW.md` (the T6 critic's independent review), `CHANGELOG.md` (T6, R2, Overleaf sync), `proposals.tex` with
  `apply_proposals.py` (applies the blocks to the draft of 2026-10-01 and builds `preview/`), and `preview/main.pdf`
  (equal to Overleaf's `main.tex` as of 2026-10-05).
* `overleaf-snapshot/`: the authors' draft of 2026-10-01 (`main.tex`, the base of all blocks, read by the notebooks)
  and KC's Overleaf download after the upload (`2026-10-05/main.tex`).
* `plan/`: the plan, conventions, the numbering map between the drafts, and a log of every Claude session.
  `plan/lean_formalisation.md` summarises the Lean formalisation of the paper (branch `claude/lean` of
  `Agents-and-Reasoning/Lean-QBAFs`).
* `costs/`: the compute cost of every Claude session (the Disclaimer's figure comes from `COSTS.md`).
* The files at this level: Claude's supplementary write-up of 20 September 2026 (`nonmonotonic_semantics.tex/.pdf`)
  and its scripts. The T4 notebooks generalise and correct it. Its original README follows below.

**Paths.** These documents were written with two sibling folders. When they mention `nme-supp/...`, read `claude/supp/...`
in this repository. When they mention `nme-nb/...`, read the repository root. The code in `claude/` uses `claude/supp/`
and runs from a clone of this repository alone. Run the notebooks from `claude/` (kernel `nme`: Python with QBAF-Py,
numpy, mpmath, sympy, pandas, matplotlib). After the copy, all 15 notebooks were re-executed that way in a fresh clone,
with 0 errors (`findings/standalone_rerun.json`). Every computed value reproduces. Two notebooks read files that later
steps extended, so a re-run today shows the later state: T3_B3 (`T3_witnesses.json`) and T5 (today's `proposals.tex`).
The T6 notebooks read the versions they checked from `proposals/history/`. The committed notebooks keep their original
outputs.

---

# (Pseudo-)Nonmonotonic effects beyond DF-QuAD

Supplementary analysis for *"Some Observations about Nonmonotonic and Pseudo-Nonmonotonic
Effects in Quantitative Bipolar Argumentation"* (Kampik, Ganguly & Naudot).

Extends the paper's results from DF-QuAD to `SquaredDFQuAD`, `QuadraticEnergy` (QE),
`EulerBased` and `EulerBasedTop`.

## Build the write-up

```sh
pdflatex nonmonotonic_semantics.tex && pdflatex nonmonotonic_semantics.tex
```

Needs `lmodern`, `microtype`, `booktabs`, `listings`, `hyperref`, `amsthm`.
Appendix A pulls in `fast.py`, `validate.py` and `witnesses_lib.py` via
`\lstinputlisting`, so build from this directory.

## Reproduce the numbers

```sh
python -m pip install "QBAF-Py[Visualizer] @ git+https://github.com/TimKam/Quantitative-Bipolar-Argumentation.git"

python figures.py          # paper's Figs. 1-4 reproduce the reported final strengths
python validate.py         # differential test vs. QBAF-Py  -> max err 2.2e-16
python run_fig.py          # Table 2, per figure
python sweep.py            # Table 2, randomised witness search  (slow, ~5 min)
python depth2b.py          # Prop. 8 (depth-2 cancellation), empirical check
python qe_attack.py        # Prop. 10 (QE attack-only criterion) vs. numerics
python euler_multitree.py  # Prop. 12 (Euler multitree criterion) vs. numerics
python amplitude.py        # Table 3 (reversal magnitudes)
python witnesses_lib.py    # the three headline witnesses, via QBAF-Py directly
```

`qbag.py` is a scalar reference implementation; `fast.py` is the vectorised one used for
all sweeps. Only `validate.py` and `witnesses_lib.py` require QBAF-Py to be installed.

## Results

| | DF-QuAD | SquaredDFQuAD | QE | EulerBased | EulerBasedTop |
|---|---|---|---|---|---|
| Prop. 3.3 — NM, attack-only | Y | Y | **Y** | Y | Y |
| Prop. 3.5 — PNM, support-only | Y | Y | **Y** | Y | Y |
| Prop. 3.6 — PNM, multitree-like | Y | Y | **Y** | Y | Y |

New results in the write-up:

- **Prop. 4** — mixed path polarity is *necessary* for nonmonotonic effects under every
  modular semantics with sign-consistent aggregation and monotone influence. Proves the
  paper's §3 informal claim directly; explains why Props. 3.5/3.6 can only be about
  *pseudo*-nonmonotonic effects.
- **Prop. 8** — impossibility: sum aggregation + separable (i.e. *p*-max) influence admits
  **no** nonmonotonic effect in depth-2 fan-out QBAGs. The paper's Fig. 1 has no QE analogue.
  Verified: 0/3000 hits for QE vs. 1333/3000 for DF-QuAD on identical inputs.
- **Prop. 10** — closed-form iff-criterion for QE on the Fig. 2 attack-only topology.
  Witness: τ(d)=0.5, τ(a)=τ(b)=0.15, τ(c)=1.0, τ(t)=0.5.
- **Prop. 12** — **footnote 4 resolved negatively.** Euler-based pseudo-nonmonotonic effects
  *do* occur in multitree-like QBAGs, iff `e^-2 < τ(t)² · e^-(τ(a)+τ(b)) < 1`.
  Witness: τ(a)=0.8, τ(b)=0.1, τ(t)=τ(t')=0.6; predicted crossing τ(x)*=0.9608, observed 0.9605.
- **§8** — reversal magnitudes span four orders of magnitude (DF-QuAD 1.7e-1 down to
  EulerBased 2.0e-5), which qualifies the "practical challenge" framing of the conclusion.

## Caveats

- Fig. 1's edge polarities are not fully legible in the source PDF; reconstructed as
  t' ← {+a, +b, −c} and t ← {−a, −b, +c}, the unique assignment (up to renaming a,b,c)
  matching the stated final strengths and Fig. 1b.
- Table 3 magnitudes are lower bounds from 25k samples, not proven maxima.
- Negative cells in Table 2 are "no witness found in 4×10⁴ samples", except the QE/Fig. 1
  cell, which is a theorem (Prop. 8).

## Corollary 5 stress test

`test_cor5.py` and `test_cor5b.py` search for counterexamples to Cor. 5 (no nonmonotonic
effect in multitree-like or support-only QBAGs). 4,000 random multitree-like bipolar QBAGs,
4,000 random support-only QBAGs of arbitrary topology, and 9,258 (graph, target) pairs with
≥2 same-polarity paths — the general hypothesis of Prop. 4. Zero hits, all five semantics.

Note this does **not** contradict the corollary above it (Cor. 2): Cor. 2 is about
*pseudo*-nonmonotonic effects, Cor. 5 about *genuine* ones. See Remarks 6 and 7 in the
write-up, the second of which shows Cor. 5 makes the draft's Prop. 3.2 construction
inapplicable to Props. 3.5/3.6 (its domain is empty there), so the Fig. 3 and Fig. 4
witnesses are load-bearing.
