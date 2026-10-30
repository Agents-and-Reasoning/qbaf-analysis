# T2: Missing proofs (Prop 3.2, Prop 4.1, Lemma 4.2)

## Session prompt
> Read `nme-supp/plan/README.md` and `nme-supp/plan/T2_proofs.md`. You are the orchestrator for T2. Spawn the two
> `nme-researcher` agents below in parallel, then check their proofs line by line yourself.
> Where a proof relies on a claim that can be computed, re-run the computation. Commit locally
> (push only the `claude/research` branches, never `main`) and update `nme-supp/plan/README.md`. Report back briefly, with the list of
> statements and their status.

Inputs for both agents: journal draft `nme-supp/overleaf-snapshot/main.tex` (numbering from
`overleaf-snapshot/build/main.pdf`, see README), `nme-supp/nonmonotonic_semantics.tex` (earlier Claude write-up: Prop 4, Cor 5, Remarks 6–7),
`nmelib.py`.

## Agent C1: Prop 3.2 and Definition 3.1
1. **Def 3.1 relies on derivatives.** Ctrb is a partial derivative, but DF-QuAD's linear
   influence has a kink at aggregate 0, the p-max ones are only C^(p-1) at 0, and Top
   aggregation is non-differentiable where the maximiser switches. Find out where
   Ctrb fails to exist for each semantics, and whether this can affect any claim in the paper
   (e.g. can a "sign change" happen only across a kink?). Propose a **derivative-free
   reformulation** of the three notions (finite differences / monotonicity on intervals),
   prove it's equivalent to Def 3.1 for C^1 curves, and state exactly what still holds when
   curves are only piecewise C^1 / Lipschitz. Keep it light: one definition plus one lemma.
   It also has to suit Lean later.
2. **Prop 3.2(i)** (NM ⇒ strong PNM by adding an isolated t'): check whether the proof as
   written gives *strict* inequalities at the middle point (setting τ(t') to the peak value
   gives equality). Give a corrected proof (choose τ(t') strictly between the peak and the
   larger endpoint value). Make the hypothesis explicit (an isolated argument keeps its IS), and
   check that all 5 semantics satisfy it (influence(w,0)=w). Mention, as in Claude's Remark 7,
   that the construction preserves attack-only, support-only and multitree-likeness. So it can't
   produce PNM in classes where NM is impossible.
3. **Prop 3.2(ii)** (strong ⇒ weak): proof via the mean value theorem / the derivative-free
   version. Under the derivative-based Def 3.1, make the needed regularity explicit (Δ continuous
   and differentiable at the two chosen points; with kinks, pick points of differentiability,
   which exist a.e. since everything is locally Lipschitz). Is the converse false? Give a
   certified witness of weak-but-not-strong PNM (Fig 5 may already be one; check whether its
   curves cross, using a fine grid plus mpmath).
4. Also check whether "the FS of a source equals its IS" is the only assumption Prop 3.2 needs.

## Agent C2: Prop 4.1 and Lemma 4.2 (consistent polarity ⇒ no NM)
1. **Narrow version first.** Modular semantics with sign-consistent aggregation (non-decreasing
   in supporters, non-increasing in attackers) and influence non-decreasing in the aggregate,
   acyclic. Give a **derivative-free** proof: if every x→t path is even, σ(t) is non-decreasing
   in τ(x) (and non-increasing if every path is odd), by induction over a topological order.
   Note the subtlety: the induction must track, for every node v, the polarity of *all* x→v
   paths. Nodes not reachable from x are constant. Make sure nodes with mixed polarity
   that cannot reach t don't break the argument. Show that all 5 semantics satisfy the
   hypotheses (check monotonicity of every aggregation/influence function, including Top
   and p-max, with sympy or a direct argument).
   Then state Lemma 4.2 (multitree ⇒ no NM) and "support-only ⇒ no NM" as corollaries.
   Also state the *local* version (it suffices that all x→t paths share a polarity), which is
   stronger than the global consistent-polarity hypothesis in the paper.
2. **Does Principle 1 (monotonicity) alone suffice?** As stated in the journal draft it only
   speaks about edges into arguments whose attackers and supporters are *only* that edge (check
   the exact wording in the source). Try to build a counterexample: a (possibly contrived,
   even non-modular) gradual semantics that satisfies Principle 1 on acyclic graphs and has an NM
   effect in a consistent-polarity graph. If it exists, Prop 4.1 must be restricted (e.g. to
   modular semantics as above, or to a stronger principle such as Baroni et al.'s
   (bi-)variable monotony / Potyka's "monotonicity"); propose the minimal fix and the wording.
   If you think Principle 1 does suffice, prove it.
3. Compare with the cited results ([20] Prop 7, [17] Prop 4) as far as the bib entries allow.
   Just note what they cover. Don't speculate on what they say beyond what's citable.
4. Empirical sanity check with `nmelib`: random consistent-polarity (not only multitree) DAGs,
   all 5 semantics, with reporting of the counts (the earlier Claude Cor 5 tests did a version
   of this; extend it to consistent polarity, which neither test covered directly).

## Deliverables (both agents)
`nme-nb/claude/T2_<C1|C2>.ipynb`, `nme-supp/findings/T2_<C1|C2>.md` with LaTeX-ready statements
and proofs (as they would appear in the paper, without orange marking; T5 adds that), each
with its status label and a "Lean notes" line.
