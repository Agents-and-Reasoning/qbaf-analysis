# T4: Generalisations of the earlier Claude results, and effect magnitudes

## Session prompt
> Read `nme-supp/plan/README.md` and `nme-supp/plan/T4_generalisations.md`, and the T2/T3 findings if they exist.
> You are the orchestrator for T4. Spawn agents D1, D2, D3 in parallel (`nme-researcher`).
> Check each proof yourself and re-run the key computations. Commit locally (push only the `claude/research` branches, never `main`),
> update `nme-supp/plan/README.md`, and report back briefly.

Source: `nme-supp/nonmonotonic_semantics.tex` (Props 10, 12, 14, §8) and the scripts next to
it (`depth2b.py`, `qe_attack.py`, `euler_multitree.py`, `amplitude.py`). Re-derive, don't
just cite: every result that goes into the paper must be re-checked in this session.

## Agent D1: when can sum-aggregation semantics have NM? (generalise Prop 10)
1. Re-prove Prop 10 (depth-2 fan-out, separable influence, sum aggregation ⇒ no NM) and check
   its hypotheses carefully, including x not being a source, and the boundary s = 0, where
   h_p'(0)=0 for p≥2.
2. Generalise. Candidates: (a) all x→t paths of length 2 but intermediates with extra
   parents; (b) all paths of equal length k with a "fan" structure; (c) a sharp
   characterisation of the minimal graphs admitting NM under QE (find the smallest graphs by
   exhaustive enumeration of shapes, 4–6 arguments, with optimisation over τ). Do the same
   for EB and EBT (Euler is not separable, so expect smaller witnesses) and for the product
   semantics. Output a "minimal witness size per semantics × topology" table. Humans like this kind of
   table.
3. Status-label everything. Deliverables: `T4_D1.ipynb`, `findings/T4_D1.md`.

## Agent D2: closed-form criteria (generalise Props 12 and 14)
1. Re-derive Prop 12 (QE, attack-only Fig 2 topology, iff-criterion) with sympy, check it
   against sweeps on a grid of parameters (not 5 sets: a few thousand), and report any
   disagreement.
2. Generalise Prop 12 to the attack-only topology with arbitrary initial strengths for x's
   children and/or n parallel attackers. Is there a clean condition?
3. Prop 14 (EB, multitree, weak PNM): re-derive, and drop the assumptions τ(t)=τ(t'),
   τ(a)≠τ(b) if possible (the general crossing condition is a quadratic in z = e^{τ(x)}).
   Determine when the effect is *strong* as well (the FS curves cross twice).
   Do the same for EBT on the same topology (here sum and top agree, since t has a single
   attacker and a single supporter; check this), and see whether an analogous closed form
   exists for QE and SD-DFQuAD on the journal's multitree figure.
4. Deliverables: `T4_D2.ipynb`, `findings/T4_D2.md`.

## Agent D3: how big are the effects? (replaces §8 of the earlier write-up)
The earlier table came from random sampling on one topology (lower bounds only) and the
aggregation column in the compiled PDF looks swapped for EB/EBT. Redo it properly:
1. Define the magnitudes precisely: NM "reversal depth" = min of the two monotone excursions
   of σ(t); strong-PNM depth = min over the three |Δ| at the witness points; weak PNM
   analogously. Choose definitions that a reader finds natural, and justify them.
2. For each semantics and each topology class where the effect exists, **maximise** the
   magnitude by optimisation (differential evolution over τ, several restarts, over all
   shapes up to 5–6 arguments), not random sampling. Report the maxima found, the arg-max
   witnesses, and plots of the extreme cases.
3. Where possible, give analytic upper bounds (e.g. from Prop 12's closed form for QE on the
   Fig 2 topology; DF-QuAD supremum on its Fig 4 topology).
4. Write a short neutral paragraph the authors could use in the Discussion. Report facts,
   not advocacy for any semantics.
5. Deliverables: `T4_D3.ipynb`, `findings/T4_D3.md`, `findings/fig/T4_magnitudes.pdf`.
