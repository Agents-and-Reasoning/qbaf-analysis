# T4 orchestrator brief (written by Claude, 2026-10-02)

Read this after `README.md` and `T4_generalisations.md`. It adds context from T1–T3 and fixes the shared
conventions for the three parallel agents D1, D2, D3. Where it differs from the task file, this brief wins.

## 1. What T1–T3 already settled (reuse, don't redo)

* **Definitions** (journal Def 3.1, `overleaf-snapshot/main.tex` l. 395): NM = Ctrb_t(x) takes both strict signs over
  τ(x) ∈ [0,1]; weak PNM = Ctrb_t(x) − Ctrb_t'(x) takes both strict signs; strong PNM = Δ = σ(t) − σ(t') has sign
  pattern +,−,+ (or −,+,−) at s < s' < s''. Derivative-free equivalents (curve not monotone) are PROVED equivalent for the
  5 semantics (`findings/T2_C1.md` §3). `nmelib.find_*` / `certify_*` implement the derivative-free versions.
* **No NM** in consistent-polarity QBAGs, hence none in SO, CP, MT, AOMT, SOMT (T2_C2, PROVED for all 5 semantics).
  NM needs two x→t paths of different parity. So the NM topology classes are: general acyclic, attack-only, and
  finer structural classes (depth-2 fan-out, equal path lengths, ...).
* **Minimal NM size** (T3_B2a.md, Remark NM3): 3 arguments for DFQuAD, SD-DFQuAD, EBT (even attack-only);
  ≥ 4 for QE and EB (3-argument shapes ruled out, proof in NM3). The exact minimum for QE/EB is open → D1.
* **Shape enumeration**: `nme-nb/claude/t3_b2a_helpers.py` (`signed_shapes`, reduced shapes up to isomorphism, Lemma R
  in T3_B2a.md §3) and the search driver `t3_b2a_search.py` (random + vectorised DE over shapes, 2 workers).
  B2b's `t3_b2b_eb_shapes.py`, B1's `t3_b1_chainsearch.py` (two-chain model for multitrees, T3_brief §2).
  Lemma R was proved for weak PNM; check that the reduction steps you use also hold for NM / strong PNM before relying on them.
* **Best weak / strong PNM margins per Table-1 cell** (n ≤ 6–7, DE-optimised, mostly also rounded to 2 decimals):
  T3_B2a.md (weak; closed-form optima for twin-topic graphs: MT 1/5, 1/3, 1/2; CP 4/13, 2/5, 1) and T3_B2b.md §2.1
  (strong; e.g. EB AOMT ≤ 3.6e-4 over 399 shapes). Witness records with margins: `findings/T3_witnesses.json` (194).
* Prop 3.2(i) construction (NM ⇒ strong PNM with an isolated t'): corrected proof in T2_C1.md §4. The strong-PNM depth it
  yields is tied to the NM reversal depth (relevant for D3).

## 2. Pointers per agent (check them, don't trust them)

* **D1 / Prop 10.** Check whether the proof uses properties that the Definition of "separable" does not give
  (e.g. that η depends on |s| only; what happens at FS(x) = 0, where sgn(0) is ambiguous; t having other parents
  that are independent of x; x having parents). State a corrected hypothesis set if needed.
* **D2 / Prop 12.** Hidden non-degeneracy hypotheses (τ(t) > 0, Σ > 0, τ(c)τ(d) > 0)? Is the "iff" right when the threshold
  equals max h' (attained inside the interval)? Journal Fig 4 is this topology (DFQuAD there).
* **D2 / Prop 14.** On this topology Δ(s) = K_t'/(1+c_t' z) − K_t/(1+c_t z). Check whether Δ = 0 is linear in z
  (which would rule out strong PNM there, for EB and EBT) before searching for a double crossing.
  The journal's multitree figure is Fig 6 (DFQuAD); find its topology in `overleaf-snapshot/main.tex`.
* **D3 / §8.** The earlier table used 2.5e4 random samples on one topology. T3's margins are already larger for most cells;
  start from them. The magnitudes of NM (reversal depth) are new work. Report the earlier table's numbers next to yours.
  Check the aggregation column of `nme-supp/nonmonotonic_semantics.pdf` against the `.tex` (task file says it looks swapped).

## 3. Conventions for T4 (in addition to README)

* **Do not edit `nme-nb/claude/nmelib.py`** (three agents run in parallel). Helpers go into
  `nme-nb/claude/t4_<agent>_helpers.py` (agent = d1, d2, d3); import nmelib and the T3 helpers from there.
* **CPU**: 8 cores, three agents at once → **at most 2 worker processes each**. Long searches run as background scripts
  writing to `nme-nb/claude/t4_data/<agent>/` (each file < 5 MB, JSON or small npz; raw logs `*.part.jsonl` are git-ignored).
  Keep single runs bounded (≈ 30 min). The notebook loads cached results and re-certifies every reported witness live.
* **Deliverables per agent**: `nme-nb/claude/T4_<Agent>.ipynb` (executed, 0 errors, first cell
  "Notebook by Claude (task T4, agent <Agent>)"), `nme-supp/findings/T4_<Agent>.md`,
  `nme-supp/findings/T4_<Agent>_witnesses.json`. D3 also: `nme-supp/findings/fig/T4_magnitudes.pdf`.
  If the harness refuses to let you write the findings `.md`, put its full text in your final report instead.
* **Witness JSON**: T3 format (see T3_brief.md §3: `id, semantics, effect, graph{tau,att,sup}, x, t, t2, points,
  margin_mp, margin_qbafpy, topology{...}, paper_ref, notes, n_args, x_reaches_both, also_strong, nice, cells, agent`),
  ids prefixed `T4<agent>-` (e.g. `T4D1-QE-AO-NM-n5`). For NM records `t2` is null; `cells` uses block `NM`.
* **Status labels** on every claim: PROVED / CERTIFIED / EVIDENCE (with sample sizes) / CONJECTURE / REFUTED.
  Margins below 1e-6 flagged, below 1e-4 noted.
* **Proofs**: LaTeX with the draft's macros, hypotheses named, derivative-free where the semantics has kinks.
  Mark which proofs are Lean-friendly. No orange marking (T5 adds it).
* Don't commit or push; the orchestrator handles git. Keep the final report short: results, status, where the evidence is.
