# Lean formalisation of the NME paper

Written by Claude (Anthropic) for the authors · work done 2026-10-05 to 2026-10-07 (sessions L0–L9) · this summary
2026-10-14

## Outcome

51 statements, named by the paper's LaTeX labels, are proved in Lean 4 with Mathlib, on Lean's standard axioms only
(no `sorry`, no `native_decide`). They cover nearly every result of the paper (list below) and all 24 figure QBAGs,
under the five semantics. Formalising found no false statement, but some gaps in proofs and statements, which the
proposals fix (below).

**Decision (KC and Tim, 2026-10-14).** The Lean layer is kept as it is; no further Lean work is planned. The authors
have not checked the Lean statements against the paper line by line. Their fidelity is supported by the agreement
with the Python computations: Lean's semantics reproduce QBAF-py's final strengths on 224 of 224 test cases, and the
figures' printed values and effects check exactly. The authors verify the paper's results and proofs themselves.

## Where it is

- Branch `claude/lean` of `Agents-and-Reasoning/Lean-QBAFs`, folder `QBAFs/NME/` (about 11,000 hand-written lines in
  30 files, plus generated example files). Report: `QBAFs/NME/README.md`; all results: `QBAFs/NME/Statements.lean`.
- Build: `lake build QBAFs.NME` (Lean and Mathlib v4.34.1). Tests: `python -m pytest test/test_nme_regression.py`.
- The layer does not use Tim's files (`QBAFs/QBAF.lean`, `QBAFs/Semantics.lean`, a one-step semantics on v4.13.0-rc3).
  Those do not build on v4.34.1, so on the branch only the NME layer builds.

## What was built

- **Definitions** mirroring Sections 2 and 3: QBAGs with a real-valued τ separate from the graph; paths, polarity
  and the topology predicates; modular semantics and the five semantics; final strengths (the iteration, which on
  acyclic QBAGs reaches the unique fixed point); contributions as one-sided derivatives within [0, 1]; the three
  effects and their derivative-free (turn) forms; Principle 1; the depth D(f).
- **Explicit hypotheses.** Where a proof uses a fact its statement does not list (for example that final strengths
  lie in [0, 1]), the Lean theorem takes it as a hypothesis, proved for each semantics it is applied to.
- **Examples.** The 24 figure QBAGs, generated from the paper's TikZ code. Under DFQuAD, QE and SD-DFQuAD Lean
  computes the exact rational final strengths; under EB and EBT, certified rational bounds about 10⁻¹² wide. It
  checks every printed value, the topology claims, and the claimed effects as defined, with contributions.
- **Regression tests** (tests, not proofs): on the 194 certified witnesses of task T3 and the 30 figure effects,
  Lean's values agree with QBAF-py.

## Results covered

- Effects and their forms: `def:nonmonotonic-effect`, `lem:turn`, `prop:df-equivalence`, `prop:nonmon-psnonmon`
  (i) and (ii), `rem:kinks`.
- Monotonicity and no-effect results: `lem:five-semantics`, `principle:monotonicity`, `prop:five-monotonicity`,
  `prop:polarity-monotone`, `prop:no-nmn-consistent-polarity`, `lemma:no-nmn-multitree`, `prop:principle-based`,
  `prop:monotonicity-counterexamples`, `prop:incoming-R`.
- Existence results: `prop:nonmon-attackonly`, `cor:pnm-attackonly`, `prop:pnonmon-supportonly`,
  `prop:pnonmon-multitree`, the one-polarity multitree-like cells of `table:effects-overview`.
- DFQuAD results: `lemma:dfquad-onepolarity`, `prop:dfquad-support-no-strong`, `prop:dfquad-onepolarity-multitree`,
  and the criterion after the proof of `prop:eb6`.
- Analytic results: `prop:qe-fig4`, `prop:eb6`, `prop:mt-shape`, `rem:nm-min-size` (upper and lower bounds),
  `prop:depth2` with its example, `prop:depth-bounds` (all parts).

Most are proved as stated; where the Lean form differs (an added hypothesis, a stronger or more general version), the
table in `QBAFs/NME/README.md` says how. **Not in Lean:** the QE examples after `prop:depth2` (the paper gives no IS
values), Table `table:depths` (search results), and the search claims, intuitions and plots.

## What "proved in Lean" certifies

Lean's kernel has checked each proof, so an error in a proof cannot get through. What is certified is the Lean
statement, not the English one: whether the definitions and statements say what the paper says needs a human reader,
and has not been done in full (see the decision above). The trust base is Lean's kernel and Mathlib's definitions.

## Findings for the paper

No statement was false. The gaps found, all fixed in the proposals (`claude/supp/proposals/`):

- **R3** (in Overleaf since 2026-10-06): Section 2 says that a semantics maps IS to FS in [0, 1], which the proofs of
  `prop:nonmon-psnonmon`(i), `prop:principle-based` and `prop:depth2` use; `prop:polarity-monotone` reads its
  hypotheses on [0, 1]; the proof of `prop:depth2` says why u ≥ 0; `prop:depth-bounds` uses sup and inf, and its
  proof treats t = x; the corollary of Section 4.2 gets the label `cor:pnm-attackonly`.
- **R4**: `rem:kinks` names SD-DFQuAD without an example; the QBAG of `fig:tree-like-dfquad` serves.
- **R5**: `prop:mt-shape` states the stronger result its proof gives (same polarity in every multitree-like QBAG);
  `prop:depth-bounds`(iii) gets a full proof in place of the sketch; strong-effect examples under SD-DFQuAD and QE
  follow `prop:eb6`, which the main text after Fig. 6 cites for them.
- The orange sentence after KC's red TO CHECK note at the start of the appendix lists what Lean checks (block P44,
  up to date in R5).
