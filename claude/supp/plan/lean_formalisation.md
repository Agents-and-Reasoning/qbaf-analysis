# Lean formalisation of the NME paper

2026-10-05 (plan), updated 2026-10-07 (pilot done; follow-up sessions L3 to L9) · written by Claude (Anthropic) for KC, to discuss with Tim · paper version: R3 as uploaded to Overleaf on 2026-10-06

The pilot is done, with its stretch goal, and seven follow-up sessions (L3 to L9) went further: 51 statements, naming the paper's results by their LaTeX labels, are proved in Lean, using only Lean's standard axioms. Since L4 the examples' effects are proved as the paper defines them, with contributions, under all five semantics, and since L5 `prop:df-equivalence` holds as stated for all five; L6 added Remark `rem:kinks`, L7 `prop:mt-shape` and `prop:depth-bounds`(ii) and (iii), L8 `prop:qe-fig4` and `prop:eb6`, and L9 the lower bounds of `rem:nm-min-size` and the DFQuAD criterion after `prop:eb6`. It is a prototype on the branch `claude/lean` of Lean-QBAFs, not yet reviewed by Tim, and the design decisions below are still Tim's. Formalising found no false statement, but a few gaps in the paper's proofs, which are now fixed in the paper (revision R3). The first section is the status; the rest of this page is the plan as written on 2026-10-05, before the pilot.

## Status after the pilot (2026-10-07)

**Where it is.** Branch `claude/lean` of `Agents-and-Reasoning/Lean-QBAFs` (pushed, not merged; `main` is untouched). The new layer `QBAFs/NME/` has 25 files with about 8,900 hand-written lines, plus generated files for 24 figure QBAGs and for the contributions in 14 of them, and does not import Tim's files. The full report is `QBAFs/NME/README.md`; the file to review is `QBAFs/NME/Statements.lean`. Build: `lake build QBAFs.NME` (Lean and Mathlib v4.34.1).

**What it consists of.**

- **Definitions** that mirror Sections 2 and 3: QBAGs with a real τ separate from the graph; paths, polarity and the topology predicates; modular semantics and the five semantics of Tables 2 and 3; final strengths (the iteration, which on acyclic QBAGs reaches the unique fixed point); contributions as one-sided derivatives within [0, 1]; the three effects and their derivative-free (turn) forms; Principle 1; the depth D(f).

- **No new axioms.** For each of the 46 statements, `#print axioms` shows only Lean's standard `propext`, `Classical.choice` and `Quot.sound`, which all of Mathlib uses. There is no `sorry` and no `native_decide`.

- **Hypotheses instead of hidden assumptions.** Where a proof in the paper uses a fact that its statement does not list, such as "final strengths lie in 𝕀", the Lean theorem takes it as an explicit hypothesis (`FSInI`). The hypothesis is then proved for each semantics the theorem is applied to.

- **Examples.** The 24 figure QBAGs are generated from the paper's TikZ code. Under DFQuAD, QE and SD-DFQuAD, Lean computes the exact rational final strengths and proves that they are the fixed point, that each printed value is the exact one rounded, the topology claims, and the claimed effects. Under EB and EBT the strengths are irrational, so Lean proves rational bounds about 10⁻¹² wide, from Taylor bounds on exp that the kernel checks itself. Since L3, under DFQuAD and SD-DFQuAD the effects are also proved with contributions: an evaluation on pairs (value, derivative), proved sound, gives exact derivatives at two points, which the kernel checks. Since L4, the same holds under EBT, with certified rational bounds on the derivatives instead of exact values; the evaluation refuses points where a maximum in EBT's aggregation could switch (a kink).

- **Regression tests** (tests, not proofs). On the 194 certified witnesses of T3 and the 30 figure effects, Lean's values agree with QBAF-py, 224 of 224. This is evidence that the definitions compute what the notebooks compute.

**Plan and result.**

| Step | Result |
|---|---|
| 0. Tooling | Done: Lean and the Mathlib cache on KC's laptop, the Lean MCP server for the agents, Tim's tests, a version trial |
| 1. Foundations | Done |
| 2. Examples | Done: 15 figure QBAGs under DFQuAD, QE and SD-DFQuAD |
| 3. Structural results | Done (`prop:incoming-R` in L3). Also done, although the plan had put it after the pilot: `prop:principle-based`, and with it `prop:no-nmn-consistent-polarity`, `lemma:no-nmn-multitree` and `prop:nonmon-psnonmon`(i) for any modular semantics |
| Stretch | Done: the 9 EB and EBT figure QBAGs, `prop:monotonicity-counterexamples`(a), and the derivative lemma (both parts of `lem:turn`) |
| L3 (after the pilot) | `prop:df-equivalence` for QE and EB, whose curves are differentiable everywhere, and its equivalence part for every curve with finitely many kinks; the effects of the 10 DFQuAD and SD-DFQuAD figures with contributions; `prop:incoming-R` |
| L4 (2026-10-07) | The effects of the 4 EBT figures with contributions; with them, all existence results of Section 4 hold with contributions under all five semantics |
| L5 (2026-10-07) | The regularity in `prop:df-equivalence` for all five semantics: every curve is piecewise analytic, so it has finitely many kinks; hence `prop:df-equivalence` and `prop:nonmon-psnonmon`(ii) as stated |
| L6 (2026-10-07) | Remark `rem:kinks` with its examples and values: the DFQuAD one in closed form; the EBT one with the tie point found by the intermediate value theorem and the two one-sided contributions bounded by the interval evaluation of L4, run over an interval of IS values; for SD-DFQuAD, which the remark names without an example, the QBAG of `fig:tree-like-dfquad` |
| L7 (2026-10-07) | `prop:mt-shape` (by the paper's proof: along a path, final strengths are 1-Lipschitz functions of each other), and a strengthening its proof gives; `prop:depth-bounds`(ii) (a polynomial certificate for the bound 0.33 under EBT) and (iii) (copies of two topics with a strong effect amplify it, under QE and EB) |
| L8 (2026-10-07) | `prop:qe-fig4` and `prop:eb6`, each on the topology of a figure with arbitrary IS, by the paper's proofs (closed forms of the curves; monotonicity from the sign of a derivative, also one-sided at kinks); examples of strong effects on the topology of `fig:tree-like-dfquad` under SD-DFQuAD and QE |
| L9 (2026-10-07) | the lower bounds of `rem:nm-min-size` (unique paths with two arguments; the remark's difference quotients for sum aggregation, so every QBAG with three arguments under QE and EB, and every attack-only one with four under EB, has monotone curves) and the DFQuAD criterion after the proof of `prop:eb6` (three affine pieces) |

The regression tests use exact rationals (DFQuAD, QE, SD-DFQuAD) and certified intervals (EB, EBT), proved to agree with the real-valued semantics, instead of the Floats the plan had in mind.

**What "proved in Lean" certifies.** Lean's kernel has checked a proof of each Lean statement, so an error in the proof scripts cannot get through. There are four limits:

1. **Fidelity.** What is certified is the Lean statement, not the English one. Whether the definitions and the 46 statements say what the paper says needs a human reader. This is the review we ask of Tim; `Statements.lean` opens with a table from the paper's notions to the Lean names.
2. **Form.** Since L4, nonmonotonic and weak effects in the examples are proved as the paper defines them, by derivatives, under all five semantics. Since L5, `prop:df-equivalence` and `prop:nonmon-psnonmon`(ii) are proved as stated for all five semantics. Strong effects are proved as defined, and the "no effect" results (`prop:no-nmn-consistent-polarity`, `lemma:no-nmn-multitree`, `prop:dfquad-onepolarity-multitree`) hold in the paper's derivative form.
3. **Coverage.** See "Open" below.
4. **Trust base.** Lean's kernel and Mathlib's definitions (derivatives, exp), as for any Lean proof.

**Findings for the paper (revision R3, in Overleaf since 2026-10-06).** No statement was false. The changes, all marked:

- Section 2 now says that a gradual semantics updates IS to FS in 𝕀. The proofs of `prop:nonmon-psnonmon`(i), `prop:principle-based` and `prop:depth2` use this, but their statements did not list it.
- `prop:polarity-monotone` reads its hypotheses on strengths in 𝕀. Read globally they fail for DFQuAD: Linear(1) is non-decreasing in the initial strength only for aggregates in [−1, 1].
- The proof of `prop:depth2` says why u ≥ 0.
- `prop:depth-bounds` uses sup and inf instead of max and min (which need continuity), and its proof now treats t = x, which the bounds (i) and (ii) skipped.
- The corollary in Section 4.2 has a label, `cor:pnm-attackonly`, as Lean cites results by label.
- KC's red TO CHECK note at the start of the appendix still says that KC has not checked these results. An orange sentence after it lists what the Lean pilot checks and what it does not yet. Revision R5 of the proposals (2026-10-07, not yet in Overleaf; it contains R4, which was never uploaded) brings that sentence up to date after L3 to L9 (amended after L9).

L3 to L6 found no false statement either. L6 found one gap: `rem:kinks` says that sign changes at kinks occur under DFQuAD, SD-DFQuAD and EBT, but gives examples only for DFQuAD and EBT. The QBAG of `fig:tree-like-dfquad` works under SD-DFQuAD too; R4 adds this to the remark. L7 found no gap. The proof of `prop:mt-shape` gives more than its statement: in every multitree-like QBAG, not only in attack-only ones, the two paths must have the same polarity. Lean proves `prop:depth-bounds`(iii), which the paper only sketches, by a variant of the sketch that needs no sources. L8 found one gap: the main text after Figure 6 says that on its topology strong effects occur for some IS under DFQuAD, SD-DFQuAD and QE, citing `prop:eb6`, which shows such an effect only for DFQuAD; they do occur under the other two, and Lean checks an example for each. Revision R5 adds these examples to the paper, together with the stronger statement of `prop:mt-shape` and the full proof of `prop:depth-bounds`(iii).

**Open.**

- Not yet in Lean: the QE examples after `prop:depth2` (the paper gives no IS values), and Table `table:depths` (search results).
- A bridge theorem to Tim's `QBAFs/Semantics.lean`, and porting Tim's tests.

**For Tim.**

1. Review the definitions and `Statements.lean` (740 lines) against the paper.
2. The design decisions below, now with a prototype to look at. The prototype follows every proposal. One has a consequence: it uses Lean and Mathlib v4.34.1 (the Lean MCP server refuses versions below 4.24), and Tim's files do not build there (8 errors in `QBAF.lean`, a renamed import in `Semantics.lean`). Should Tim's files be ported, or the layer stay separate?
3. Merge `claude/lean` into `main` by a PR, or keep it as a branch for now.

*The rest of this page is the plan as written on 2026-10-05, before the pilot.*

Formalising the paper on top of Lean-QBAFs is feasible. The whole paper would take about 7–12k lines of Lean and 16–34 agent sessions. We propose starting with a pilot of results that need no real analysis (about 1–2 weeks), once Tim has settled the design questions below.

## What Lean-QBAFs has and what the paper needs

Tim's initial commit (b26e32f, about 1,000 lines, no `sorry`) gives a good base: the five semantics' aggregation and influence functions, their monotonicity lemmas (most of Lemma `lem:five-semantics`), and Float tests against QBAF-py. Four basic pieces are missing.

| Topic | Lean-QBAFs today | The paper needs |
|---|---|---|
| Evaluation | The first round of the iterative update only: a final strength uses the *initial* strengths of the direct parents. This equals the real semantics only when all parents are unattacked and unsupported, as in Tim's test cases | The fixed point of the iteration, which uses the parents' *final* strengths. On acyclic QBAGs it is reached after at most n rounds and equals one pass in topological order |
| Initial strength | Stored inside the node, as a rational (ℚ) | A real-valued τ separate from the graph, so that τ(x) = s can vary over [0, 1] |
| Aggregation | Over ℚ, of initial strengths | Over ℝ, of final strengths (EB and EBT strengths are irrational) |
| Graph notions | Attackers, supporters, edge removal, strength update | Paths, polarity, acyclic, multitree-like, consistent polarity, attack-only, support-only |
| Effects | None | Contributions (derivatives in s), the three effects of Def. `def:nonmonotonic-effect`, Principle 1 |

We would add these as a new layer (for example `QBAFs/NME/`) rather than rewrite Tim's files. A bridge theorem would show that the new semantics agrees with Tim's on depth-1 graphs, so the existing tests keep their meaning.

## Decisions for Tim

Lean-QBAFs is Tim's repo, so these are Tim's calls. Each row gives our proposal.

| Decision | Proposal | Why |
|---|---|---|
| Initial strengths | A new QBAG structure with τ : arguments → ℝ, beside Tim's `QBAFNode`, which stays unchanged | Derivatives in s need real s, and changing τ(x) should not change which node x is |
| Iterative semantics | Iterate Tim's update map (computable: exact over ℚ for DFQuAD, QE, SD-DFQuAD; Float for tests). Prove that on acyclic QBAGs it stabilises after n rounds at the unique fixed point, and derive the recursion along a topological order | Matches the iterative definition in the literature; examples and tests need computation; the paper's proofs use induction along a topological order |
| Lean version | Move from v4.13.0-rc3 (Mathlib of October 2024) to the current stable release first; porting Tim's code takes about one session | Mathlib's API has changed a lot since; Claude knows the newer one; later phases need newer analysis results; the cache for the old version may no longer be served |
| Where the work goes | A `claude/lean` branch, merged by PR after Tim's review; Claude never pushes to `main` | Same rule as in the notebook repo |
| Who checks statements | Tim (and KC, if KC reads Lean) review the definitions and one `Statements.lean` file | Lean checks the proofs, but not that the definitions and statements match the paper |
| Marking | Every Lean file written by Claude says so in its header | Same transparency rule as the orange marking in the paper |

## Pilot scope: results without real analysis

Most results can be piloted without real analysis: the examples under DFQuAD, QE and SD-DFQuAD, and the simpler structural results. This covers the two DFQuAD propositions in KC's TO CHECK note fully, and most of the appendix.

There is one catch. Def. `def:nonmonotonic-effect` defines nonmonotonic and weak effects by derivatives, but strong effects by final strengths. So the pilot states the paper's definitions and also derivative-free versions:

- **Nonmonotonic (turn form):** s ↦ FS of t is neither non-decreasing nor non-increasing on [0, 1], shown by three points as in `lem:turn`.

- **Weak (turn form):** the same for the difference of the FS of t and t'.

- **Strong:** already derivative-free, so proved as stated.

`prop:df-equivalence` says the two versions coincide for the five semantics. The pilot states it as an open statement, with no `sorry`, and proves it later. If the authors preferred, Def. `def:nonmonotonic-effect` could make the derivative-free forms primary, and the pilot would then match the paper as written.

Under DFQuAD, QE and SD-DFQuAD, all final strengths of the examples are rational, so Lean checks them exactly (`norm_num`, `decide`). 13 figure QBAGs use these semantics.

| Result | Pilot proves | Gap to the paper |
|---|---|---|
| `prop:nonmon-attackonly` | DFQuAD, QE, SD-DFQuAD on the figures' QBAGs, turn form | Derivative form needs `df-equivalence`; EB, EBT need bounds on exp (stretch) |
| `prop:pnonmon-supportonly` | Weak for DFQuAD, QE, SD-DFQuAD (turn form); strong for QE, SD-DFQuAD as stated | As above |
| `prop:pnonmon-multitree` | Weak (turn form) and strong (as stated) for DFQuAD, QE, SD-DFQuAD, including the attack-only multitree figures | As above |
| Corollary in Section 4.2 | Weak and strong effects in attack-only QBAGs, via the construction of `prop:nonmon-psnonmon`(i) | As above |
| Figures | The final strengths printed in each figure; each figure's topology (attack-only, multitree-like, …) by `decide` | None; this also tests that the definitions match the paper |
| `rem:nm-min-size`, depths table | Upper bounds by example (3 arguments suffice under DFQuAD and SD-DFQuAD, 4 under QE); depth lower bounds for DFQuAD, QE, SD-DFQuAD | Lower bounds on size need analysis |
| `prop:monotonicity-counterexamples` | (b) as stated, effect in turn form | (a) uses exp: with the EB stretch |
| `lem:turn` | First part (three-point characterisation), order only | Second part (derivatives): stretch |
| `lem:five-semantics`, `prop:five-monotonicity` | As stated, reusing Tim's lemmas | None |
| `prop:polarity-monotone` | As stated | None |
| `prop:no-nmn-consistent-polarity`, `lemma:no-nmn-multitree` | For the five semantics: the FS of t is monotone in the IS of x | Derivative form: stretch lemma; any modular semantics: needs `prop:principle-based` |
| `prop:nonmon-psnonmon`(i) | For the five semantics, starting from a turn | Any modular semantics: next wave |
| `lemma:dfquad-onepolarity`, `prop:dfquad-onepolarity-multitree`, `prop:dfquad-support-no-strong` | As stated: affine strengths, at most one sign change, no strong effect | The “no nonmonotonic or weak effect” corollaries: stretch lemma |
| `prop:incoming-R` | As stated, effect in turn form | None |
| `prop:depth2` and its counterexample | As stated | None |
| `prop:depth-bounds` | The depth definition, D > 0 iff not monotone, D ≤ max − min, and (i) for SD-DFQuAD | (ii) and (iii) later |

**Stretch goals, if the pilot goes well:**

- EB and EBT examples (9 figure QBAGs), with verified rational bounds on exp. Their margins go down to about 3·10⁻⁴.

- One short lemma with light analysis: a monotone function has no one-sided derivatives of both strict signs. It turns the monotone forms above into the paper's exact statements.

**Not in the pilot:** `prop:df-equivalence` and `prop:nonmon-psnonmon`(ii); `prop:qe-fig4`, `prop:eb6`, `prop:mt-shape`; the size lower bounds in `rem:nm-min-size`; `prop:depth-bounds`(ii)–(iii); `rem:kinks`; `prop:principle-based` (no analysis, but heavy graph surgery with fresh arguments).

## Pilot plan

The pilot takes 7–13 agent sessions and about 1–2 weeks. Each step ends with a check-in, and we can stop after any of them.

| Step | Content | Sessions |
|---|---|---|
| 0. Tooling | Lean and the Mathlib cache on KC's laptop; a Lean MCP server (goal states, lemma search) for the agents; Tim's repo built and tested; the Lean version moved if Tim agrees. Task file: `claude/supp/plan/L0_tooling.md` | 1–2 |
| 1. Foundations | QBAG with real τ, paths and polarity, topology predicates, iterative semantics and its fixed point, Principle 1, contributions, the three effects and their turn forms | 2–4 |
| 2. Examples | The 13 figure QBAGs under DFQuAD, QE and SD-DFQuAD, with Lean files generated from the certified witnesses in `claude/supp/findings/*_witnesses.json` | 1–2 |
| 3. Structural results | The no-analysis rows of the table above | 3–5 |
| Stretch | EB and EBT examples with bounds on exp; the derivative lemma | 1–3 |

What the pilot delivers:

- One `Statements.lean` that states every result covered, named by its LaTeX `\label` (numbers keep shifting), with the proofs in other files.

- `#print axioms` for each theorem, showing no `sorry` and no `native_decide`.

- Float regression tests of the iterative semantics against QBAF-py, on the 194 certified witnesses of T3.

- A measured number of proved lines per session, from which we re-estimate the rest of the paper.

## After the pilot

The rest of the paper adds 9–21 sessions. With the pilot, the whole paper comes to 16–34 sessions and 2–4 weeks. These figures are ±50% until the pilot has measured real effort.

| Phase | Content | Sessions |
|---|---|---|
| EB and EBT | The 9 EB and EBT figure QBAGs and the derivative lemma, if not done as pilot stretch goals | 1–3 |
| Any modular semantics | `prop:principle-based`, then `prop:no-nmn-consistent-polarity` and `prop:nonmon-psnonmon`(i) for any modular semantics, not only the five | 2–4 |
| Regularity | `prop:df-equivalence` (strengths are piecewise analytic with finitely many kinks), hence `prop:nonmon-psnonmon`(ii) and the derivative forms of all example results. This is the riskiest phase: real-analysis proofs are where Claude is weakest in Lean | 3–8 |
| Analytic results | `prop:qe-fig4`, `prop:eb6`, `prop:mt-shape`, the size lower bounds in `rem:nm-min-size`, `prop:depth-bounds`(ii)–(iii) (part iii is only a sketch in the paper), `rem:kinks` | 3–6 |

The search claims (“the largest depths we found”), the intuitions and the plots cannot be formalised.

## Considerations

- **Trust.** Lean checks proofs, not definitions. Humans review the definitions and `Statements.lean`, about 400–600 lines in all. The example theorems double as tests that the definitions match the paper.

- **Contributions.** Mathlib's `deriv` silently returns 0 wherever a function is not differentiable. Contributions must use one-sided derivatives within [0, 1] (`HasDerivWithinAt`); the kinks of `rem:kinks` are where this matters.

- **Machine.** KC's laptop (4 cores, 16 GB RAM) is fine with the Mathlib cache and runs about two Lean processes at a time, so at most two agents in parallel. Building Mathlib from source would take many hours. Cloud sessions are possible, but each one has to set up Lean again.

- **Moving paper.** We formalise a dated snapshot of the Overleaf source (R2 as of 2026-10-05) and refer to results by `\label`.

- **Findings for the paper.** Formalising usually finds gaps, as T2 and T6 did. Likely spots: what “modular semantics” means exactly in `prop:nonmon-psnonmon`(i) and `prop:principle-based`, and the sketched proofs of `prop:df-equivalence` and `prop:depth-bounds`(iii). Paper changes follow the usual marking; a Lean-checked result can replace its red TO CHECK.

- **Licence.** Lean-QBAFs is GPL-3.0, and the new files would be too.

*Markdown copy of `lean_formalisation.html` (same folder), for viewing on GitHub. The HTML version is the one to open in a browser.*
