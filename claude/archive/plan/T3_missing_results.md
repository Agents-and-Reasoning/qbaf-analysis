# T3: Missing results (Table 1 "???" cells, appendix TODOs)

## Session prompt
> Read `nme-supp/plan/README.md` and `nme-supp/plan/T3_missing_results.md`. You are the orchestrator for T3. If
> they exist, read the T1/T2 findings first (`nme-supp/findings/`). Spawn agents B1, B2a, B2b
> in parallel (`nme-researcher`). When they're done, merge their witness JSONs and spawn B3.
> Re-certify a random sample of the reported witnesses yourself with `nmelib.certify_*`. Commit
> locally (push only the `claude/research` branches, never `main`), update `nme-supp/plan/README.md`, and report the completed Table 1 back.

Shared context for all agents: Table 1 of the journal draft has 3 blocks (NM, weak PNM,
strong PNM) × 7 topologies (general acyclic, attack-only, support-only, consistent polarity,
general multitree, attack-only multitree, support-only multitree) × 5 semantics (QE, DFQuAD,
SD-DFQuAD, EB, EBT). Read the exact current cell contents from
`nme-supp/overleaf-snapshot/main.tex` (numbering from its compiled `build/main.pdf`, see README), including which cells are "???".
NM cells in the bottom four topologies are settled by theory (T2/Claude Prop 4). Don't redo them.
Treat the notebook's claims as hypotheses: T1 found which ones are valid.

Search method (all agents): enumerate small graph shapes systematically before falling back to random
graphs. Use all DAG shapes of the relevant class up to 5–6 arguments with designated x, t, t',
where x must reach both t and t' (otherwise PNM reduces to NM on one topic). Then use random τ
sampling plus **optimisation** (`scipy.optimize.differential_evolution` on τ, maximising the
certified margin) rather than pure random search. Report the sample/shape counts for every
negative result. Push the computation into scripts. Don't reason numerically by hand.

## Agent B1: strong PNM in support-only graphs under DFQuAD (the authors' explicit open question)
Hint to check, not to trust: in a support-only graph under DFQuAD every argument has aggregate
≥ 0, and σ(v) = w + (1−w)(1−∏(1−σ(s))), so 1−σ(v) = (1−w_v)·∏_{s∈Supp(v)}(1−σ(s)), which is
multiplicative. Then log(1−σ(t)) = c_t + N_t·log(1−τ(x)), where N_t is the number of x→t paths
and c_t doesn't depend on τ(x). So Δ = σ(t)−σ(t') compares two functions that are *affine in
L = log(1−τ(x))* (after taking logs). That suggests Δ changes sign at most once, so strong PNM
is **impossible**. Your job:
1. Verify the identity symbolically (sympy) and numerically.
2. Write a rigorous proof, handling the edge cases (τ = 1 anywhere, so 1−σ = 0; τ(x) = 1;
   N_t = N_t'; x not reaching one topic; several topics; the domain I = [0,1]).
3. Determine exactly what it implies: no strong PNM in support-only DFQuAD QBAGs (general,
   so multitree too). Also find out whether *weak* PNM in support-only DFQuAD can be
   characterised in closed form (Fig 5 is a witness). What does Δ' look like?
4. Explore analogues: which other semantics have such a "log-affine" structure on some class?
   (E.g. DFQuAD attack-only: σ(v) = w·∏(1−σ(a)), which is multiplicative in σ but mixes σ and
   1−σ along paths. Is there an at-most-k-sign-changes result in multitrees?) Narrow first.
5. Deliverables: `T3_B1.ipynb`, `findings/T3_B1.md` (theorem + proof, LaTeX-ready, status
   labels), and a certified numerical sanity check (a large search finding no witness).

## Agent B2a: weak PNM cells
For every (topology, semantics) cell of the weak-PNM block that is "???" or not yet backed by a
certified example, settle it: a **certified witness** (prefer the smallest graph, nice
numbers, large margin), or a **proof** of impossibility (look for structural reasons like the B1
log-affine argument or Claude's Prop 10 depth-2 cancellation), or failing both, **evidence**
with counts. Priorities: attack-only multitree and support-only multitree (the "???" cells),
then EB/EBT multitree (cf. Claude Prop 14), then everything else. Also record whether
each witness happens to be strong.

## Agent B2b: strong PNM cells
Same as B2a for the strong-PNM block, except DFQuAD support-only (B1 does that). Note:
Prop 3.2(i) gives strong PNM wherever NM exists (general acyclic, attack-only), so the real
cells are support-only, consistent polarity and the three multitree ones. Pay special attention to
whether strong PNM in multitrees exists per semantics, and whether impossibility arguments
like B1's apply to other semantics/classes (e.g. QE support-only, where aggregation is a sum
and influence is 2-max).

## Agent B3 (after B1, B2a, B2b): appendix witnesses, polished
Input: the merged `findings/T3_*witnesses.json` and T1's table. For every TODO in appendix
Props 5.1–5.3 (QE, SD-DFQuAD, EB, EBT parts), and for every new Table 1 cell, pick the
witness that is best *for a human reader*: few arguments, 1–2-decimal strengths, a
clearly visible effect (large margin, curves visibly crossing for strong), the same layout as
the paper's existing figures where possible. Re-certify it. Produce:
- plots as PDF in `nme-supp/findings/fig/` in the paper's style (match `support_only_qe.pdf`
  etc. in the snapshot: two lines, legends "FS of t, given IS of x" / "FS of t', given IS of
  x", axis label "IS of x");
- for each graph, a TikZ/graph snippet matching how the paper draws QBAGs (read the snapshot
  to copy the macros/style), labels `y (IS) : FS`;
- the proof text for the appendix in the paper's style ("Consider Figure N; e.g., set
  τ(x)=s, then τ(x)=s'.");
- the completed Table 1 as LaTeX with every cell justified (witness id / theorem / evidence).
Deliverables: `T3_B3.ipynb`, `findings/T3_B3.md`, figures, `findings/T3_table1.tex`.
