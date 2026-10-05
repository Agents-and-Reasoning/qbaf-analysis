# Lean formalisation of the NME paper

2026-10-05 · written by Claude (Anthropic) for KC, to discuss with Tim · paper version: R2 as uploaded to Overleaf on 2026-10-05

Formalising the paper on top of Lean-QBAFs is feasible. The whole paper would take about 7–12k lines of Lean, 16–34 agent sessions and $460–1,370 at API list prices. We propose starting with a pilot of results that need no real analysis (about $190–470, 1–2 weeks), once Tim has settled the design questions below.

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

## Pilot plan and cost

The pilot takes 7–13 agent sessions, $190–470 and about 1–2 weeks. Costs are at API list prices, the same basis as `claude/supp/costs/COSTS.md` in the notebook repo, where the project so far totals $388. Each step ends with a check-in, and we can stop after any of them.

| Step | Content | Sessions | Cost (USD) |
|---|---|---|---|
| 0. Tooling | Lean and the Mathlib cache on KC's laptop; a Lean MCP server (goal states, lemma search) for the agents; Tim's repo built and tested; the Lean version moved if Tim agrees. Task file: `claude/supp/plan/L0_tooling.md` | 1–2 | 10–40 |
| 1. Foundations | QBAG with real τ, paths and polarity, topology predicates, iterative semantics and its fixed point, Principle 1, contributions, the three effects and their turn forms | 2–4 | 60–150 |
| 2. Examples | The 13 figure QBAGs under DFQuAD, QE and SD-DFQuAD, with Lean files generated from the certified witnesses in `claude/supp/findings/*_witnesses.json` | 1–2 | 30–80 |
| 3. Structural results | The no-analysis rows of the table above | 3–5 | 90–200 |
| Stretch | EB and EBT examples with bounds on exp; the derivative lemma | 1–3 | 30–100 |

What the pilot delivers:

- One `Statements.lean` that states every result covered, named by its LaTeX `\label` (numbers keep shifting), with the proofs in other files.

- `#print axioms` for each theorem, showing no `sorry` and no `native_decide`.

- Float regression tests of the iterative semantics against QBAF-py, on the 194 certified witnesses of T3.

- A measured cost per proved line, from which we re-estimate the rest of the paper.

## After the pilot

The rest of the paper adds 9–21 sessions and $270–900. With the pilot, the whole paper comes to 16–34 sessions, $460–1,370 and 2–4 weeks. These figures are ±50% until the pilot has measured real costs.

| Phase | Content | Sessions | Cost (USD) |
|---|---|---|---|
| EB and EBT | The 9 EB and EBT figure QBAGs and the derivative lemma, if not done as pilot stretch goals | 1–3 | 30–100 |
| Any modular semantics | `prop:principle-based`, then `prop:no-nmn-consistent-polarity` and `prop:nonmon-psnonmon`(i) for any modular semantics, not only the five | 2–4 | 60–150 |
| Regularity | `prop:df-equivalence` (strengths are piecewise analytic with finitely many kinks), hence `prop:nonmon-psnonmon`(ii) and the derivative forms of all example results. This is the riskiest phase: real-analysis proofs are where Claude is weakest in Lean | 3–8 | 100–400 |
| Analytic results | `prop:qe-fig4`, `prop:eb6`, `prop:mt-shape`, the size lower bounds in `rem:nm-min-size`, `prop:depth-bounds`(ii)–(iii) (part iii is only a sketch in the paper), `rem:kinks` | 3–6 | 80–250 |

At the scale of the heaviest past sessions, the whole paper means roughly 0.7–2 billion tokens processed, mostly cache reads, and 5–10 million output tokens. The search claims (“the largest depths we found”), the intuitions and the plots cannot be formalised.

## Considerations

- **Trust.** Lean checks proofs, not definitions. Humans review the definitions and `Statements.lean`, about 400–600 lines in all. The example theorems double as tests that the definitions match the paper.

- **Contributions.** Mathlib's `deriv` silently returns 0 wherever a function is not differentiable. Contributions must use one-sided derivatives within [0, 1] (`HasDerivWithinAt`); the kinks of `rem:kinks` are where this matters.

- **Machine.** KC's laptop (4 cores, 16 GB RAM) is fine with the Mathlib cache and runs about two Lean processes at a time, so at most two agents in parallel. Building Mathlib from source would take many hours. Cloud sessions are possible, but each one has to set up Lean again.

- **Moving paper.** We formalise a dated snapshot of the Overleaf source (R2 as of 2026-10-05) and refer to results by `\label`.

- **Findings for the paper.** Formalising usually finds gaps, as T2 and T6 did. Likely spots: what “modular semantics” means exactly in `prop:nonmon-psnonmon`(i) and `prop:principle-based`, and the sketched proofs of `prop:df-equivalence` and `prop:depth-bounds`(iii). Paper changes follow the usual marking; a Lean-checked result can replace its red TO CHECK.

- **Budget.** T3 and T4 both stopped at a spend limit, so each step gets its own cap.

- **Licence.** Lean-QBAFs is GPL-3.0, and the new files would be too.

*Markdown copy of `lean_formalisation.html` (same folder), for viewing on GitHub. The HTML version is the one to open in a browser.*
