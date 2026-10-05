# T1 findings: notebook audit and reproduction of the journal figures

Written by Claude (task T1, 2026-10-01). Proposals only: the authors decide.
(Written by the `nme-researcher` agent; saved and reviewed by the orchestrating session, see Section 6.)

**Evidence.**
* `nme-nb/claude/T1_audit.ipynb`: executed, 0 errors, about 40 s from a clean kernel (`nme`). Part A covers the
  figures, Part B the notebook cells, Part C the side results. It writes the witness file.
* `nme-supp/findings/T1_witnesses.json`: 124 certified witnesses (schema of `plan/README.md`, plus a `ctrb_check`
  field). Every margin is positive in mpmath (60 digits) and in QBAF-Py. The smallest margins are 5.5e-5
  (cell 55, NM on t') and 5.7e-5 (cell 57, strong PNM). None is below 1e-6.
* `nme-nb/non_monotonic_effects.ipynb`: the fixed notebook, re-executed headless without its Colab install cell
  (kernel `nme`). Notebook metadata is unchanged.

**Conventions.** Figure, proposition and table numbers come from `overleaf-snapshot/build/main.aux`. Notebook cell
indices are 0-based over all cells of the ORIGINAL notebook (`nme-nb` commit `d9907c8`); "new idx" is the index in
the fixed notebook. Witness triples are values of τ(x). A margin is the minimum of the mpmath and QBAF-Py margins.
Status labels: PROVED, CERTIFIED, EVIDENCE, REFUTED.

**Method.**
1. Each figure's graph is transcribed from the TikZ source. Its printed FS values are compared with the semantics
   at the printed IS. The tolerance is half a unit in the last printed digit.
2. The plotted curves are extracted from the vector PDFs in the snapshot (axes calibrated with the tick labels)
   and compared with the model at every curve vertex.
3. Topology is checked with the `nmelib` predicates.
4. Each claimed effect gets a witness from a search on decimal grids (step 0.01 down to 1e-5), certified in
   mpmath and QBAF-Py. For NM and weak PNM, Ctrb itself (Def. 3.1) is also evaluated at two points, in mpmath
   (one-sided quotients, step 1e-30) and with QBAF-Py's `determine_gradient_ctrb`. The two values have opposite
   signs in every certified case.

## 1. Journal figures

Each entry gives the witness (s1, s2, s3) and its margin. "none" means no witness was found on any grid down to
step 1e-5. "-" means not applicable (no t').

| Fig | label | sem | printed FS match | plot max dev | topology (predicates) | label ok | NM | weak PNM | strong PNM | claims certified |
|---|---|---|---|---|---|---|---|---|---|---|
| Fig 1 | `fig:intro` | DFQuAD | 6/6 | 5.9e-10 | general | yes | (0.0, 0.5, 1.0) 5.0e-02 | (0.0, 0.5, 1.0) 3.0e-01 | (0.0, 0.5, 1.0) 1.0e-01 | yes |
| Fig 3 | `fig:construction` | DFQuAD | 5/7 (t: printed 0.15, computed 0.021125; d: printed 0.05, computed 0.25) | 3.2e-02 | attack_only | yes | (0.0, 0.52, 1.0) 1.2e-02 | (0.0, 0.52, 1.0) 1.2e-02 | none | NO |
| Fig 4 | `fig:attack-only-dfquad` | DFQuAD | 6/6 | 1.2e-10 | attack_only | yes | (0.0, 0.52, 1.0) 3.0e-02 | - | - | yes |
| Fig 5 | `fig:support-only-dfquad` | DFQuAD | 4/4 | 1.7e-09 | support_only, consistent_polarity | yes | none | (0.0, 0.63, 1.0) 9.3e-02 | none | yes |
| Fig 6 | `fig:tree-like-dfquad` | DFQuAD | 5/5 | 6.6e-10 | multitree, consistent_polarity | yes | none | (0.0, 0.8, 1.0) 8.0e-02 | (0.0, 0.4, 1.0) 2.0e-02 | yes |
| Fig 7 | `fig:attack-only-qe` | QE | 5/5 | 6.3e-11 | attack_only | yes | (0.0, 0.32, 1.0) 2.2e-02 | - | - | yes |
| Fig 8 | `fig:attack-only-sd-dfquad` | SD-DFQuAD | 6/6 | 3.5e-12 | attack_only | yes | (0.0, 0.36, 1.0) 1.5e-03 | - | - | yes |
| Fig 9 | `fig:attack-only-eb` | EB | 6/6 | 4.1e-13 | attack_only | yes | (0.0, 0.42, 1.0) 1.6e-04 | - | - | yes |
| Fig 10 | `fig:attack-only-ebt` | EBT | 5/5 | 2.7e-12 | attack_only | yes | (0.0, 0.48, 1.0) 1.0e-03 | - | - | yes |
| Fig 11 | `fig:support-only-qe` | QE | 6/6 | 1.4e-10 | support_only, multitree, consistent_polarity | yes | none | (0.0, 0.39, 1.0) 3.7e-03 | (0.0, 0.22, 1.0) 1.0e-03 | yes |
| Fig 12 | `fig:support-only-sddfquad` | SD-DFQuAD | 4/5 (t': printed 683, computed 0.682667) | 2.2e-10 | support_only, multitree, consistent_polarity | yes | none | (0.0, 0.49, 1.0) 7.8e-03 | (0.0, 0.31, 1.0) 2.9e-03 | yes |
| Fig 13 | `fig:support-only-eb` | EB | 1/4 (t: printed 0.75, computed 0.588897; t': printed 0.83, computed 0.195608; a: printed 0.63, computed 0.336133) | 4.3e-01 | support_only, consistent_polarity | yes | none | (0.0, 0.54, 1.0) 1.6e-02 | none | NO |
| Fig 14 | `fig:support-only-ebt` | EBT | 5/5 | 1.5e-10 | support_only, multitree, consistent_polarity | yes | none | (0.0, 0.75, 1.0) 2.4e-02 | (0.0, 0.67, 1.0) 1.0e-02 | yes |

* **Reproduced.** All 13 QBAG figures (Fig. 2 has no QBAG). Eleven plots are reproduced from their drawn graph to
  at most 1.7e-9 in data units. Fig. 3's plot is reproduced (1.2e-10) only with τ(t)=0.5 instead of the printed 0.2.
  Fig. 13's plot is reproduced (4e-10) only by the graph of notebook cell 81, not by the drawn graph.
* **Values.** Printed FS values match everywhere except Fig. 3 (t, d), Fig. 12 ("683") and Fig. 13 (all three
  non-trivial values; they are the DFQuAD values of Fig. 5).
* **Topology.** Every topology label is correct. In addition, Figs 11, 12 and 14 are multitree-like. Fig. 6 is
  multitree-like and of consistent polarity, so it also witnesses the "consistent polarity" and "general
  multitree" rows for DFQuAD.
* **Effects.** Every claimed effect is CERTIFIED for the drawn graph, with two exceptions.
  * Fig. 3: as drawn, there is no strong PNM.
  * Fig. 13: as drawn, under EB only the weak PNM holds.
* **Appendix proof points.** The pairs of τ(x) values named in the proofs of Props 4.3 (all five semantics),
  4.5 (DFQuAD) and 4.6 (DFQuAD) all give Ctrb (resp. the difference of Ctrbs) of opposite signs, identically in
  mpmath and QBAF-Py. Values: QE -0.0976 / +0.0518; DFQuAD +0.0748 / -0.0288; SD-DFQuAD -0.00259 / +0.00633;
  EB -3.6e-4 / +4.0e-4; EBT -0.00216 / +3.5e-4; Prop 4.5 -0.85 / +0.365; Prop 4.6 -0.1 / +0.7.

## 2. The authors' notebook

| orig cell | new idx | heading | graph | claim (heading) | sem ok | topology | NM(t) | weak PNM | strong PNM | journal fig | valid |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | 7 | Nonmonotonic and Pseudo-Nonmonotonic Effects | DFQuAD; 5 args; att=2 sup=4 | NM DFQuAD general | yes | general | (0.0, 0.5, 1.0) 1.2e-01 | - | - |  | yes |
| 8 | 9 | Nonmonotonic and Pseudo-Nonmonotonic Effects | DFQuAD; 6 args; att=2 sup=4 | weakPNM DFQuAD general | yes | general | (0.0, 0.5, 1.0) 1.2e-01 | (0.0, 0.5, 1.0) 1.2e-01 | (0.0, 0.5, 1.0) 2.5e-02 |  | yes |
| 10 | 11 | Nonmonotonic and Pseudo-Nonmonotonic Effects | DFQuAD; 5 args; att=2 sup=2 | weakPNM+noNM DFQuAD general | yes | multitree, consistent_polarity | none | (0.0, 0.8, 1.0) 8.0e-02 | (0.0, 0.4, 1.0) 2.0e-02 | Fig 6 | yes |
| 16 | 17 | Nonmonotonic Effects / Bipolar Graphs / QE | QE; 4 args; att=4 sup=1 | NM QE general | yes | general | (0.0, 0.28, 1.0) 1.3e-02 | - | - |  | yes |
| 18 | 19 | Nonmonotonic Effects / Bipolar Graphs / DFQuAD | DFQuAD; 5 args; att=2 sup=4 | NM DFQuAD general | yes | general | (0.0, 0.41, 1.0) 6.9e-02 | - | - |  | yes |
| 20 | 21 | Nonmonotonic Effects / Bipolar Graphs / Squared DFQuAD | SD-DFQuAD; 5 args; att=2 sup=4 | NM SD-DFQuAD general | yes | general | (0.0, 0.35, 1.0) 1.1e-02 | - | - |  | yes |
| 22 | 23 | Nonmonotonic Effects / Bipolar Graphs / Euler-based | EB; 5 args; att=2 sup=5 | NM EB general | yes | general | (0.0, 0.52, 1.0) 1.7e-03 | - | - |  | yes |
| 24 | 25 | Nonmonotonic Effects / Bipolar Graphs / Euler-based Top | EBT; 5 args; att=2 sup=5 | NM EBT general | yes | general | (0.11, 0.4, 1.0) 4.9e-04 | - | - |  | yes |
| 28 | 29 | Nonmonotonic Effects / Attack-Only Graphs / QE | QE; 5 args; att=6 sup=0 | NM QE attack_only | yes | attack_only | (0.0, 0.32, 1.0) 2.2e-02 | - | - | Fig 7 | yes |
| 30 | 31 | Nonmonotonic Effects / Attack-Only Graphs / DFQuAD | DFQuAD; 6 args; att=7 sup=0 | NM DFQuAD attack_only | yes | attack_only | (0.0, 0.52, 1.0) 3.0e-02 | - | - | Fig 4 | yes |
| 32 | 33 | Nonmonotonic Effects / Attack-Only Graphs / Squared DFQuAD | SD-DFQuAD; 6 args; att=7 sup=0 | NM SD-DFQuAD attack_only | yes | attack_only | (0.0, 0.36, 1.0) 1.5e-03 | - | - | Fig 8 | yes |
| 34 | 35 | Nonmonotonic Effects / Attack-Only Graphs / Euler-based | EB; 6 args; att=7 sup=0 | NM EB attack_only | yes | attack_only | (0.0, 0.42, 1.0) 1.6e-04 | - | - | Fig 9 | yes |
| 36 | 37 | Nonmonotonic Effects / Attack-Only Graphs / Euler-based Top | EBT; 5 args; att=6 sup=0 | NM EBT attack_only | yes | attack_only | (0.0, 0.48, 1.0) 1.0e-03 | - | - | Fig 10 | yes |
| 40 | 41 | Pseudo-Nonmonotonic Effects / Bipolar Graphs / QE | QE; 5 args; att=5 sup=2 | weakPNM QE general | yes | general | (0.0, 0.28, 1.0) 6.7e-03 | (0.0, 0.28, 1.0) 1.3e-02 | (0.0, 0.08, 1.0) 2.7e-03 |  | yes |
| 42 | 43 | Pseudo-Nonmonotonic Effects / Bipolar Graphs / DFQuAD | DFQuAD; 6 args; att=3 sup=6 | weakPNM DFQuAD general | yes | general | (0.0, 0.5, 1.0) 5.0e-02 | (0.0, 0.5, 1.0) 3.0e-01 | (0.0, 0.5, 1.0) 1.0e-01 | Fig 1 | yes |
| 44 | 45 | Pseudo-Nonmonotonic Effects / Bipolar Graphs / Squared DFQuAD | SD-DFQuAD; 6 args; att=3 sup=6 | weakPNM SD-DFQuAD general | yes | general | (0.0, 0.35, 1.0) 1.1e-02 | (0.0, 0.35, 1.0) 2.8e-02 | (0.0, 0.35, 1.0) 1.9e-03 |  | yes |
| 46 | 47 | Pseudo-Nonmonotonic Effects / Bipolar Graphs / Euler-based | EB; 6 args; att=3 sup=6; duplicate edge | weakPNM EB general | yes | general | (0.0, 0.52, 1.0) 1.4e-03 | (0.0, 0.52, 1.0) 2.3e-03 | (0.0, 0.52, 1.0) 6.9e-04 |  | yes |
| 48 | 49 | Pseudo-Nonmonotonic Effects / Bipolar Graphs / Euler-based Top | EBT; 6 args; att=3 sup=6; duplicate edge | weakPNM EBT general | yes | general | (0.11, 0.4, 1.0) 4.0e-04 | (0.11, 0.4, 1.0) 6.6e-04 | (0.0, 0.11, 0.4) 3.3e-04 |  | yes |
| 51 | 52 | Pseudo-Nonmonotonic Effects / Attack-Only Graphs / QE | QE; 8 args; att=10 sup=0 | weakPNM QE attack_only | yes | attack_only | (0.0, 0.32, 1.0) 1.8e-02 | (0.0, 0.32, 1.0) 2.1e-02 | (0.0, 0.32, 1.0) 5.1e-03 |  | yes |
| 53 | 54 | Pseudo-Nonmonotonic Effects / Attack-Only Graphs / DFQuAD | DFQuAD; 7 args; att=7 sup=0 | weakPNM DFQuAD attack_only | yes | attack_only | (0.0, 0.52, 1.0) 3.0e-02 | (0.0, 0.52, 1.0) 3.0e-02 | (0.0, 0.19, 1.0) 7.5e-03 | Fig 3 (graph; tau differs at ['t']), Fig 4 (plot only) | yes |
| 55 | 56 | Pseudo-Nonmonotonic Effects / Attack-Only Graphs / Squared DFQuAD | SD-DFQuAD; 8 args; att=10 sup=0 | weakPNM SD-DFQuAD attack_only | yes | attack_only | (0.0, 0.68, 1.0) 6.4e-04 | (0.0, 0.68, 1.0) 7.0e-04 | (0.0, 0.68, 1.0) 3.3e-04 |  | yes |
| 57 | 58 | Pseudo-Nonmonotonic Effects / Attack-Only Graphs / Euler-based | EB; 7 args; att=7 sup=0 | weakPNM EB attack_only | yes | attack_only | (0.0, 0.42, 1.0) 1.6e-04 | (0.0, 0.42, 1.0) 1.6e-04 | (0.0, 0.42, 1.0) 5.7e-05 | Fig 9 (plot only) | yes |
| 59 | 60 | Pseudo-Nonmonotonic Effects / Attack-Only Graphs / Euler-based Top | EBT; 6 args; att=6 sup=0 | weakPNM EBT attack_only | yes | attack_only | (0.0, 0.48, 1.0) 1.0e-03 | (0.0, 0.48, 1.0) 1.0e-03 | (0.0, 0.48, 1.0) 2.2e-04 | Fig 10 (plot only) | yes |
| 62 | 63 | Pseudo-Nonmonotonic Effects / Consistent-Polarity Graphs / QE | QE; 4 args; att=1 sup=2 | weakPNM QE consistent_polarity | yes | multitree, consistent_polarity | none | (0.0, 0.27, 1.0) 3.9e-02 | (0.0, 0.14, 1.0) 1.5e-02 |  | yes |
| 64 | 65 | Pseudo-Nonmonotonic Effects / Consistent-Polarity Graphs / DFQuAD | DFQuAD; 5 args; att=2 sup=2 | weakPNM DFQuAD consistent_polarity | yes | multitree, consistent_polarity | none | (0.0, 0.8, 1.0) 8.0e-02 | (0.0, 0.4, 1.0) 2.0e-02 | Fig 6 | yes |
| 66 | 67 | Pseudo-Nonmonotonic Effects / Consistent-Polarity Graphs / Squared DFQuAD | SD-DFQuAD; 4 args; att=1 sup=2 | weakPNM SD-DFQuAD consistent_polarity | yes | multitree, consistent_polarity | none | (0.0, 0.42, 1.0) 6.5e-02 | (0.0, 0.37, 1.0) 2.7e-02 |  | yes |
| 68 | 69 | Pseudo-Nonmonotonic Effects / Consistent-Polarity Graphs / Euler-based | EB; 23 args; att=2 sup=39 | weakPNM EB consistent_polarity | yes | consistent_polarity | none | (0.0, 0.55, 1.0) 8.2e-03 | (0.0, 0.23, 1.0) 2.3e-03 |  | yes |
| 70 | 71 | Pseudo-Nonmonotonic Effects / Consistent-Polarity Graphs / Euler-based Top | EBT; 5 args; att=1 sup=3 | weakPNM EBT consistent_polarity | yes | multitree, consistent_polarity | none | (0.0, 0.4, 1.0) 3.5e-02 | (0.0, 0.31, 1.0) 1.2e-02 |  | yes |
| 73 | 74 | Pseudo-Nonmonotonic Effects / Support-Only Graphs / QE | QE; 6 args; att=0 sup=5 | weakPNM QE support_only | yes | support_only, multitree, consistent_polarity | none | (0.0, 0.39, 1.0) 3.7e-03 | (0.0, 0.22, 1.0) 1.0e-03 | Fig 11 | yes |
| 75 | 76 | Pseudo-Nonmonotonic Effects / Support-Only Graphs / DFQuAD | DFQuAD; 4 args; att=0 sup=4 | weakPNM DFQuAD support_only | yes | support_only, consistent_polarity | none | (0.0, 0.63, 1.0) 9.3e-02 | none | Fig 5 | yes |
| 77 | 79 | Pseudo-Nonmonotonic Effects / Support-Only Graphs / Euler-based | EB; 5 args; att=6 sup=0 | weakPNM EB support_only | yes | attack_only | none | none | none |  | NO |
| 79 | 81 | Pseudo-Nonmonotonic Effects / Support-Only Graphs / SD-DFQuAD | SD-DFQuAD; 5 args; att=0 sup=4 | weakPNM SD-DFQuAD support_only | yes | support_only, multitree, consistent_polarity | none | (0.0, 0.49, 1.0) 7.8e-03 | (0.0, 0.31, 1.0) 2.9e-03 | Fig 12 | yes |
| 81 | 84 | Pseudo-Nonmonotonic Effects / Support-Only Graphs / Euler-based | EB; 23 args; att=0 sup=41 | weakPNM EB support_only | yes | support_only, consistent_polarity | none | (0.0, 0.59, 1.0) 1.5e-02 | (0.0, 0.21, 1.0) 3.5e-03 | Fig 13 (plot only) | yes |
| 83 | 86 | Pseudo-Nonmonotonic Effects / Support-Only Graphs / Euler-based Top | EBT; 5 args; att=0 sup=4 | weakPNM EBT support_only | yes | support_only, multitree, consistent_polarity | none | (0.0, 0.75, 1.0) 2.4e-02 | (0.0, 0.67, 1.0) 1.0e-02 | Fig 14 | yes |
| 86 | 89 | Pseudo-Nonmonotonic Effects / Multitree-Like Support-Only Graphs / QE | QE; 6 args; att=0 sup=5 | weakPNM QE support_only/multitree | yes | support_only, multitree, consistent_polarity | none | (0.0, 0.39, 1.0) 3.7e-03 | (0.0, 0.22, 1.0) 1.0e-03 | Fig 11 | yes |
| 88 | 92 | Pseudo-Nonmonotonic Effects / Multitree-Like Support-Only Graphs / DFQuAD | DFQuAD; 4 args; att=0 sup=3 | weakPNM DFQuAD support_only/multitree | yes | support_only, multitree, consistent_polarity | none | none | none |  | NO |
| 90 | 94 | Pseudo-Nonmonotonic Effects / Multitree-Like Support-Only Graphs / SD-DFQuAD | SD-DFQuAD; 5 args; att=0 sup=4 | weakPNM SD-DFQuAD support_only/multitree | yes | support_only, multitree, consistent_polarity | none | (0.0, 0.49, 1.0) 7.8e-03 | (0.0, 0.31, 1.0) 2.9e-03 | Fig 12 | yes |
| 92 | 97 | Pseudo-Nonmonotonic Effects / Multitree-Like Support-Only Graphs / Euler-based | EB; 4 args; att=0 sup=3 | weakPNM EB support_only/multitree | yes | support_only, multitree, consistent_polarity | none | (0.0, 0.56, 1.0) 1.5e-03 | none |  | yes |
| 94 | 99 | Pseudo-Nonmonotonic Effects / Multitree-Like Support-Only Graphs / Euler-based Top | EBT; 5 args; att=0 sup=4 | weakPNM EBT support_only/multitree | yes | support_only, multitree, consistent_polarity | none | (0.0, 0.75, 1.0) 2.4e-02 | (0.0, 0.67, 1.0) 1.0e-02 | Fig 14 | yes |
| 97 | 104 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / QE | QE; 6 args; att=0 sup=5 | weakPNM QE attack_only/multitree | yes | support_only, multitree, consistent_polarity | none | (0.0, 0.39, 1.0) 3.7e-03 | (0.0, 0.22, 1.0) 1.0e-03 | Fig 11 | NO |
| 99 | 107 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / DFQuAD | DFQuAD; 5 args; att=0 sup=5 | weakPNM DFQuAD attack_only/multitree | yes | support_only, consistent_polarity | none | (0.0, 0.44, 1.0) 1.2e-01 | none |  | NO |
| 101 | 110 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / SD-DFQuAD | EMPTY (filled by Claude) | | | | | | | | NO |
| 102 | 112 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / SD-DFQuAD | DFQuAD; 6 args; att=4 sup=0 | weakPNM SD-DFQuAD attack_only/multitree | NO | attack_only | (0.0, 0.37, 1.0) 7.9e-02 | (0.0, 0.37, 1.0) 7.9e-02 | (0.0, 0.37, 1.0) 1.9e-02 |  | NO |
| 103 | 114 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / SD-DFQuAD | QE; 5 args; att=4 sup=0 | weakPNM SD-DFQuAD attack_only/multitree | NO | attack_only, multitree, consistent_polarity | none | (0.0, 0.38, 1.0) 1.9e-02 | (0.0, 0.13, 1.0) 3.6e-03 |  | NO |
| 104 | 116 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / SD-DFQuAD | QE; 4 args; att=3 sup=0; kwargs {'allow_cycles': True} | weakPNM SD-DFQuAD attack_only/multitree | NO | attack_only, multitree, consistent_polarity | none | (0.0, 0.79, 1.0) 2.5e-03 | (0.0, 0.79, 1.0) 2.0e-04 |  | NO |
| 106 | 118 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / Attack-only Multi-Tree, QE | QE; 5 args; att=4 sup=0 | weakPNM QE attack_only/multitree | yes | attack_only, multitree, consistent_polarity | none | (0.0, 0.38, 1.0) 1.9e-02 | (0.0, 0.13, 1.0) 3.6e-03 |  | yes |
| 107 | 120 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / Attack-only Multi-Tree, QE | EMPTY (filled by Claude) | | | | | | | | NO |
| 108 | 122 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / Attack-only Multi-Tree, QE | DFQuAD; 8 args; att=3 sup=0 | weakPNM QE attack_only/multitree | NO | attack_only, multitree, consistent_polarity | none | none | none |  | NO |
| 109 | 124 | Pseudo-Nonmonotonic Effects / Multitree-Like Attack-Only Graphs / Attack-only Multi-Tree, QE | EMPTY (filled by Claude) | | | | | | | | NO |

The "journal fig" column records the following matches.
* An unannotated entry: the same graph and semantics up to relabelling of the arguments other than x, t, t'
  (with τ(x) ignored).
* "graph; tau differs at [...]": the same graph with different IS at the listed arguments.
* "plot only": the cell's curves reproduce the figure's PDF to below 1e-6.

The "valid" column says whether the cell backs the claim of its heading: right semantics, right topology, and the
claimed effect certified. "weakPNM+noNM" (cell 10) also requires that no NM on t or t' is found.

**Cells that do not back their heading (11 of 49):**

| orig | new idx | problem | action |
|---|---|---|---|
| 77 | 79 | Heading "Euler-based" under *Support-Only*, but the graph has only attacks. Under EB no NM, weak or strong PNM was found between t, t'. | Note added above (new 78). Code unchanged. The valid EB support-only example is cell 81. |
| 88 | 92 | DFQuAD support-only multitree. No effect; none is possible (Section 4, C1, PROVED). | Note added above (new 91). |
| 97 | 104 | "Attack-only multitree, QE": an exact copy of cell 86 (support-only). Its effects are certified, but the topology is wrong. | Note added above (new 103). The valid QE example is cell 106. |
| 99 | 107 | "Attack-only multitree, DFQuAD": only supports, and not multitree-like (x→b→t and x→t'→t). It has a weak PNM. No valid example can exist (C1). | Note added above (new 106). |
| 101 | 110 | Empty cell under "SD-DFQuAD". | **Filled**: SD-DFQuAD attack-only multitree, τ(t,t',a,x)=(1.0,0.6,0.25,0.5), Att={x→t, x→t', a→t}. Weak PNM CERTIFIED at (0, 0.36, 1), margin 1.67e-2. No strong PNM (for this graph σ(t)=σ(t') is linear in τ(x)). Note above (new 109). |
| 102 | 112 | Runs DFQuAD under the SD-DFQuAD heading. Not multitree-like and not of consistent polarity (x→t and x→c→t). It has NM, weak and strong PNM. Under SD-DFQuAD it would have NM and weak PNM, but it would still not be a multitree. | Note added above (new 111). Code unchanged. |
| 103 | 114 | A QE example under the SD-DFQuAD heading, and an exact duplicate of cell 106. Valid as QE attack-only multitree (weak 1.9e-2, strong 3.6e-3). | Note added above (new 113). |
| 104 | 116 | A QE example under the SD-DFQuAD heading. Passes `allow_cycles=True` although the graph is acyclic (identical FS without the flag, difference 0 on 101 points). Valid as QE attack-only multitree (weak 2.5e-3, strong 2.0e-4). | **Changed**: `allow_cycles=True` removed. Note above (new 115). |
| 107 | 120 | Empty cell. | **Filled**: EB, same shape, τ=(0.3,0.75,0.35,0.5). Weak PNM CERTIFIED at (0, 0.44, 1), margin 4.5e-3. No strong PNM (here σ(t)=σ(t') is linear in e^{-τ(x)}). Note with heading "Euler-based Semantics" above (new 119). |
| 108 | 122 | Runs DFQuAD under the QE heading. Attack-only multitree. No effect; none is possible (C1). | Note with heading "DFQuAD Semantics" above (new 121). |
| 109 | 124 | Empty cell. | **Filled**: EBT, same shape, τ=(0.4,0.15,0.35,0.5). Weak PNM CERTIFIED at (0, 0.35, 1), margin 3.4e-2. No strong PNM found (EVIDENCE: grids down to 1e-5). Note with heading "Euler-based Top Semantics" above (new 123). |

**Other notes added (no code change).**
* Above the Colab install cell (new 1): how to run locally (`Research/.venv`, kernel `nme`), and pointers to the
  audit.
* Above cell 81 (new 83): this graph is the one plotted in journal Fig. 13.
* Above cell 92 (new 96): a valid EB support-only multitree example (weak PNM 1.5e-3, no strong PNM found) that the
  section text (cell 84) does not mention.
* Below the section text of cell 95 (new 101): the section's claim "all five semantics" is false for DFQuAD; the
  note also gives the status of strong PNM.

In total, 15 markdown notes were added (new indices 1, 78, 83, 91, 96, 101, 103, 106, 109, 111, 113, 115, 119,
121, 123). Four code cells were changed (101→110, 104→116, 107→120, 109→124). No cell was deleted or reordered.

**Left unchanged, mentioned here only.**
* Cells 46 and 48 list the attack (c,t) twice. This is harmless: QBAF-Py stores relations as sets.
* Cell 25 is an empty `###` heading.
* Cell 12 (summary) and cell 84 (multitree support-only section) do not mention the EB multitree example (cell 92).
* Cells 86/97 and 103/106 are identical. The pairs (10, 64), (73, 86), (79, 90) and (83, 94) are the same graph
  up to τ(x).

## 3. Discrepancies for the authors (most important first)

1. **Fig. 13 (`fig:support-only-eb`) shows the wrong graph.** The drawn graph and all its printed numbers are
   copied from Fig. 5 (DFQuAD). Under EB the same graph gives σ(t)=0.589, σ(t')=0.196, σ(a)=0.336, instead of the
   printed 0.75, 0.83, 0.63. Under EB it has a weak PNM (CERTIFIED, margin 1.6e-2) but no strong PNM was found,
   while the caption claims both. The plotted curves come from notebook cell 81: an EB support-only graph with 23
   arguments, t, t', b, x plus a1..a19, which is not multitree-like. That graph has weak PNM (margin 1.5e-2) and
   strong PNM at (0, 0.21, 1) (margin 3.5e-3), both CERTIFIED. Fix: draw cell 81's graph (with "a1..a19" elided),
   or use a smaller example. Section 4, C3 has a 7-argument EB support-only multitree with a certified strong PNM
   (margin 5.4e-4); T3 may find a nicer one.
2. **Fig. 3 (`fig:construction`) has wrong labels, and as drawn it shows no strong PNM.** It prints τ(t)=0.2,
   σ(t)=0.15 and σ(d)=0.05. Under DFQuAD the drawn graph gives σ(t)=0.0211 and σ(d)=0.25. Since
   max_s σ(t)=0.0212 < τ(t')=0.03, it has no strong PNM. The plot was made with τ(t)=0.5, which is Fig. 4's graph
   plus an isolated t' (notebook cell 53). With τ(t)=0.5 the labels would read σ(t)=0.05 and σ(d)=0.25, and the
   strong PNM is CERTIFIED at (0, 0.19, 1), margin 7.5e-3. The caption should also name the semantics (DFQuAD).
3. **Table 1, DFQuAD column: all six "???" can be resolved, and two of them contradict the paper itself.**
   * Strong PNM, *consistent polarity* and *general multitree*: present. Fig. 6 is a multitree-like (hence
     consistent-polarity) DFQuAD QBAG with a strong PNM, CERTIFIED at (0, 0.4, 1) with margin 2.0e-2. Its caption
     and Prop. 4.6 already claim this.
   * Weak and strong PNM, *attack-only multitree* and *support-only multitree*: absent. PROVED in Section 4 (C1):
     under DFQuAD every final strength is affine in τ(x) in these graphs.
   * Strong PNM, *support-only*: absent. PROVED in Section 4 (C2). The sentence before Prop. 4.5 ("As we could not
     find a corresponding example for DFQuAD...") and the blue tnote can then state an impossibility result.
     Prop. 4.5 is consistent with this: it claims strong PNM for the other four semantics only.
   * Consequence: the notebook's section text "PNM exist in multitree-like attack-only graphs given all five
     semantics" (cell 95) is false for DFQuAD.
4. **Some Table 1 checkmarks had no example in the paper or in the original notebook.** Proposed status after T1:
   * Weak PNM, attack-only multitree, SD-DFQuAD / EB / EBT: now CERTIFIED by the filled cells 110 / 120 / 124
     (margins 1.7e-2 / 4.5e-3 / 3.4e-2).
   * Strong PNM, attack-only multitree: SD-DFQuAD and EBT are CERTIFIED by quick-search examples (C3, margins
     2.8e-4 and 8.5e-4). For EB no example was found. EVIDENCE only: 6 templates × 20,000 random 2-decimal IS
     assignments, an exhaustive 0.05-grid on 3 depth-1 templates, and 3,000 random attack-only multitrees with
     4-6 arguments and all (x,t,t'). For depth-1 templates (x attacks t and t' directly, other attackers constant)
     strong PNM is impossible for EB and SD-DFQuAD, because σ(t)=σ(t') reduces to a linear equation in e^{-τ(x)},
     resp. τ(x). The EB checkmark is open (T3).
   * Strong PNM, EB, general multitree and support-only multitree: the original notebook has only a weak example
     (cell 92). C3 gives a CERTIFIED strong example (margin 5.4e-4).
5. **Missing proof entries that existing material can fill.**
   * Prop. 4.5's proof has TODO for QE, SD-DFQuAD, EB and EBT. Figs 11, 12, 13 and 14 already exist; cite them,
     after fixing Fig. 13.
   * Prop. 4.6's proof has TODO (or empty entries) for QE, SD-DFQuAD, EB and EBT. Figs 11, 12 and 14 are
     multitree-like (support-only), with weak and strong PNM CERTIFIED, so they cover QE, SD-DFQuAD and EBT. The
     notebook also has bipolar multitree examples (cells 62, 66, 70; weak and strong CERTIFIED). For EB, use C3.
6. **Fig. 12:** the FS of t' is printed as "683"; it should be 0.683 (computed 0.682667). Fig. 12 also swaps the
   names a, b relative to notebook cells 79 and 90. This is harmless.
7. **Small but certified effects.** The magnitudes are tiny in several places. Fig. 9 (EB, NM): σ(t) varies by
   only 1.7e-4 over [0,1], and the margin is 1.6e-4. Cell 57 (EB, strong PNM): margin 5.7e-5. Cell 55 (SD-DFQuAD,
   NM on t'): margin 5.5e-5. All are certified, but the text may want to mention the size (cf. the magnitude study
   planned in T4).
8. **Text inconsistencies noticed in passing (minor).**
   * Section 3 says "we provide counter-examples only for DFQuAD semantics", but the appendix has all five.
   * Principle 1 (iii)/(iv) read "τ(y) ≤ τ(y)"; this should be τ(y) ≤ τ'(y).
   * The introduction uses the label "(a.iii)" twice.
   * Prop. 3.2(i)'s proof sets τ'(t')=r', which gives equality at the middle point (left to T2).

## 4. Side results (relevant to Table 1; full write-up in T3/T5)

Both proofs are derivative-free (finite induction and algebra), so they are Lean-friendly. Numerical checks are in
the audit notebook, Part C:
* 600 random multitrees of each kind: maximal second difference of all σ(n) is 5.6e-16 for attack-only and
  support-only, against 9.6e-3 for bipolar multitrees (kinks).
* 400 random support-only DAGs (51,374 triples (x,t,t')): 1-σ(n) = c·y^k holds to 2.8e-16, and Δ changes sign at
  most once on a 101-point grid.

**C1 (PROVED).**
```latex
\begin{lemma}[DFQuAD with one-polarity parents]\label{lemma:dfquad-onepolarity}
Let $G=\QBAG$ be acyclic, let $\fs$ be DFQuAD, and let $n\in\Args$ (empty products are $1$).
(i) If $\Supp(n)=\emptyset$ then $\fs(n)=\is(n)\prod_{(a,n)\in\Att}(1-\fs(a))$.
(ii) If $\Att(n)=\emptyset$ then $1-\fs(n)=(1-\is(n))\prod_{(s,n)\in\Supp}(1-\fs(s))$.
\end{lemma}
\begin{proof}
Final strengths lie in $[0,1]$, so $P:=\prod_{(a,n)\in\Att}(1-\fs(a))\in[0,1]$ and
$P':=\prod_{(s,n)\in\Supp}(1-\fs(s))\in[0,1]$. The product aggregation is $\alpha=P-P'$.
(i) $P'=1$, so $\alpha=P-1\le 0$, $\max\{0,-\alpha\}=1-P$ and $\max\{0,\alpha\}=0$. Linear(1) influence gives
$\fs(n)=\is(n)-\is(n)(1-P)=\is(n)P$.
(ii) $P=1$, so $\alpha=1-P'\ge0$ and $\fs(n)=\is(n)+(1-\is(n))(1-P')=1-(1-\is(n))P'$.
\end{proof}

\begin{proposition}\label{prop:dfquad-affine}
Let $G$ be an acyclic, multitree-like QBAG that is attack-only or support-only, let $\fs$ be DFQuAD, and let
$\argx\in\Args$. For every $n\in\Args$ the map $f_n:[0,1]\to[0,1]$, $f_n(s)=\fs_{G\leftarrow\is(\argx)=s}(n)$, is affine.
Consequently, no nonmonotonic, weak pseudo-nonmonotonic or strong pseudo-nonmonotonic effect occurs in $G$.
\end{proposition}
\begin{proof}
Since $G$ is acyclic and $\fs$ is modular, $f_n$ depends only on the initial strengths of $n$ and of its
ancestors. Call $p\in\Args$ \emph{$\argx$-dependent} if $p=\argx$ or there is a path from $\argx$ to $p$.
We show by induction along a topological order that every $f_n$ is affine.
If $n$ is not $\argx$-dependent, then $f_n$ is constant.
If $n=\argx$, then no parent of $\argx$ is $\argx$-dependent (acyclicity), so the products in the Lemma are
constants $P$, $P'$, and $f_{\argx}(s)=sP$ or $f_{\argx}(s)=1-(1-s)P'$.
Otherwise there is a path from $\argx$ to $n\neq\argx$, so some parent of $n$ is $\argx$-dependent. If two distinct
parents $p\neq q$ were $\argx$-dependent, a path from $\argx$ to $p$ extended by $(p,n)$ and a path from $\argx$ to
$q$ extended by $(q,n)$ would be two distinct paths from $\argx$ to $n$ (their last edges differ), contradicting
multitree-likeness. So exactly one parent $p$ is $\argx$-dependent, and all other parents have constant final
strength. By the Lemma, $f_n(s)=\is(n)\,C\,(1-f_p(s))$ or $f_n(s)=1-(1-\is(n))\,C'\,(1-f_p(s))$ with constants
$C,C'$. This is affine because $f_p$ is affine by the induction hypothesis.
Now let $\argt,\argtt\in\Args$. Then $f_{\argt}$ and $\Delta:=f_{\argt}-f_{\argtt}$ are affine, so
$\ctrbg{\argx}{\argt}{G\leftarrow\is(\argx)=s}=f_{\argt}'$ and the difference of the two contributions,
$\Delta'$, are constant in $s$, and neither can take both signs. For $s<s'<s''$ write $s'=\lambda s+(1-\lambda)s''$
with $\lambda\in(0,1)$. Then $\Delta(s')=\lambda\Delta(s)+(1-\lambda)\Delta(s'')$, so $\Delta(s)>0$ and
$\Delta(s'')>0$ imply $\Delta(s')>0$, and likewise with $<$. Hence the sign patterns of a strong
pseudo-nonmonotonic effect are impossible.
\end{proof}
```
The hypothesis "attack-only or support-only" cannot be dropped. Bipolar multitrees have kinks, and Fig. 6 shows a
strong PNM. The proof only uses that each argument's parents have a single polarity, so the result also holds when
every argument has only attackers or only supporters.

**C2 (PROVED).**
```latex
\begin{proposition}\label{prop:dfquad-support-no-strong}
Let $G$ be an acyclic support-only QBAG and let $\fs$ be DFQuAD. Then no strong pseudo-nonmonotonic effect occurs in $G$.
\end{proposition}
\begin{proof}
Fix $\argx,\argt,\argtt$. Put $y=1-s$ and $g_n(y)=1-\fs_{G\leftarrow\is(\argx)=1-y}(n)$ for $y\in[0,1]$.
Let $k_n$ be the number of paths from $\argx$ to $n$, counting the trivial path for $n=\argx$ (so $k_{\argx}=1$).
\emph{Claim:} $g_n(y)=c_n y^{k_n}$ for a constant $c_n\in[0,1]$, with $y^0:=1$.
We prove the claim by induction along a topological order, using Lemma~(ii).
For $n=\argx$, the parents of $\argx$ are not $\argx$-dependent, so $g_{\argx}(y)=y\,P'$ with $P'\in[0,1]$ constant.
For $n\neq\argx$, $g_n(y)=(1-\is(n))\prod_{(p,n)\in\Supp}c_py^{k_p}=c_ny^{\sum_pk_p}$, and $\sum_pk_p=k_n$
because every path from $\argx$ to $n\neq\argx$ ends with exactly one edge $(p,n)$.
This proves the claim.
Hence $\Delta:=\fs(\argt)-\fs(\argtt)=c'y^{k'}-c\,y^{k}$, with $c=c_{\argt}$, $c'=c_{\argtt}$, $k=k_{\argt}$, $k'=k_{\argtt}$.
A strong effect needs $y_1>y_2>y_3$ at which $\Delta$ is nonzero with signs $+,-,+$ or $-,+,-$, i.e.\ two sign
changes. We show that the nonzero values of $\Delta$ change sign at most once as $y$ increases, which is a
contradiction.
(a) $k=k'$. For $y>0$ the sign of $\Delta$ is that of $c'-c$. At $y=0$, $\Delta=0$ if $k\ge1$, and $\Delta=c'-c$
if $k=0$. So all nonzero values have the same sign.
(b) $k<k'$ and $k=0$. Then $\Delta=c'y^{k'}-c$ is nondecreasing on $[0,1]$.
(c) $k<k'$ and $k\ge1$. Then $\Delta(0)=0$, so every point with nonzero $\Delta$ has $y>0$. There
$\Delta=y^{k}\,(c'y^{k'-k}-c)$, with $y^k>0$ and the bracket nondecreasing.
(d) $k>k'$ is symmetric to (b) and (c), with nonincreasing functions.
\end{proof}
```
Weak PNM does occur in support-only QBAGs under DFQuAD (Fig. 5, CERTIFIED), so C2 is the sharp statement.

**C3 (CERTIFIED, quick search, T3 to refine).** All three use contributor x with τ(x)=0.5 as drawn; the witness
points are values of τ(x).

| semantics | graph | weak PNM | strong PNM |
|---|---|---|---|
| SD-DFQuAD | attack-only multitree. Att: x→c→d→t, x→t', a→t, b→t'. τ(t,t',a,b,c,d)=(0.57,0.7,0.07,0.91,0.47,0.74) | (0, 0.63, 1), 8.9e-4 | (0, 0.44, 1), 2.8e-4 |
| EBT | same graph, τ=(0.49,0.56,0.14,0.89,0.63,0.39) | (0, 0.89, 1), 2.0e-3 | (0, 0.73, 1), 8.5e-4 |
| EB | support-only multitree. Supp: x→c→t, x→d→t', a→t, b→t'. τ=(0.25,0.1,0.56,0.99,0.11,0.75) | (0, 0.41, 1), 1.4e-3 | (0, 0.41, 1), 5.4e-4 |

## 5. Changes to `nme-nb/claude/nmelib.py`
`python nmelib.py` was re-run and passes, and it now also prints a Ctrb check for Fig. 4.
* `QBAG.__post_init__` drops duplicate edges, keeping their order. QBAF-Py stores relations as sets; without this,
  nmelib would count the duplicate (c,t) of cells 46 and 48 twice.
* `QBAG.sweep` had a broadcasting bug with batched IS: shapes (B,1) and (G,) were mixed inside one product
  aggregation, which raised a `ValueError` for arguments with both x and another argument as parents. All
  strengths are now broadcast to a common shape. Scalar sweeps are unchanged.
* New `ctrb_mp(G, sem, x, t, s)` returns the one-sided difference quotients of Ctrb at step 1e-30 in mpmath.
* New `qbafpy_ctrb(G, sem, x, t, s)` wraps QBAF-Py's `qbaf_ctrbs.gradient.determine_gradient_ctrb`.

## 6. Orchestrator review (2026-10-01)
Checks run by the orchestrating session, independently of the agent's code where noted.
* `T1_audit.ipynb` re-executed headless from a clean `nme` kernel: 0 errors, 17/17 code cells, 38 s. It regenerates
  `T1_witnesses.json` byte-identically. The witness file has all schema keys, 124 unique ids, min margin 5.48e-5.
* The fixed `non_monotonic_effects.ipynb` re-executed headless (install cell skipped): 52 code cells, 0 errors; the
  four changed code cells reproduce their saved outputs. Cell-level diff against `d9907c8`: only the 15 inserted
  `[Claude]` notes and the 4 replaced code cells listed above; notebook metadata unchanged.
* Independent QBAF-Py checks (no nmelib): Fig. 13's drawn graph is byte-identical in the TikZ source to Fig. 5's;
  under EB it gives σ(t)=0.588897, σ(t')=0.195608, σ(a)=0.336133. Fig. 3 as drawn gives σ(t)=0.021125, σ(d)=0.25,
  max_s σ(t)=0.021164 < 0.03. Filled cells 110/120/124: weak-PNM margins 1.672e-2 / 4.5e-3 / 3.405e-2. C2: Δ changes
  sign at most once over 40,448 triples (300 random support-only DAGs, 3-7 arguments, 41-point grid). C1: max second
  difference 4.4e-16 over 200 random one-polarity multitrees. Fig. 6 strong PNM checked by hand: Δ = +0.02, -0.02,
  +0.08 at τ(x) = 0, 0.4, 1.
* The proofs of C1 and C2 were read line by line and are correct as stated.
* One edit by the orchestrator: in the note at new index 91, "exactly one parent of each such argument depends on
  τ(x)" was changed to "at most one parent of each argument depends on τ(x)" (arguments that do not depend on x have
  no x-dependent parent).
