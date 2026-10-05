# T6 critic review of the proposals

Written by Claude (task T6, critic session), 2026-10-04. I am a fresh session; I did not write the proposals.
Read: `plan/README.md`, the snapshot `overleaf-snapshot/main.tex`, `proposals/proposals.tex` (44 blocks), `INDEX.md`,
the findings `findings/T1–T4_*.md`, and the rendered `preview/main.pdf`. I edited neither the proposals nor the paper.

**Evidence.** Everything numerical below was recomputed with my own code, written from the formulas of the draft
(its Tables 2 and 3), not from `nmelib.py`:

* `nme-nb/claude/t6_critic_lib.py`: exact rational arithmetic for QE, DFQuAD and SD-DFQuAD (all three are rational
  functions of the initial strengths), 60-digit interval arithmetic for EB and EBT, and exact contributions
  (Definition 3.1) by forward-mode differentiation, with kinks detected. No finite differences.
* `T6_critic.ipynb` (8 code cells, 0 errors) runs all checks:
  `t6_critic_xcheck.py`, `_recertify.py`, `_table1.py`, `_figs.py`, `_claims.py`, `_props.py`.
* Cross-checks:
  * my evaluator agrees with QBAF-Py to 2.2e-16 on 300 random QBAGs × 5 semantics;
  * my derivatives agree with finite differences in 1,500 of 1,500 cases;
  * `nmelib.fs_mp` agrees with QBAF-Py to 3.3e-16 (so `nmelib` is sound where I spot-checked it).
* Papers: [20] (Yin, Potyka, Toni, IJCAI-24) read in the proceedings PDF; [17] read in arXiv:2507.11323v1.

Verdicts: **29 accept, 12 revise, 3 drop.** Numbers of propositions and figures are the snapshot's unless "preview" is said.

---

## 1. Summary for KC

### The red TO CHECK items

| item | what | verdict | evidence |
|---|---|---|---|
| P5 | is 𝓡 the outgoing edges? | **Yes, use outgoing.** It is what [20] defines, and the draft cites [20] for Principle 1. As printed (incoming), the principle is vacuous. | [20], p. 3623: "R(α) = {(α, β) ∈ R \| β ∈ A} denotes the set of all outgoing edges from α"; [20] Def. 4 has the precondition R(β) = {(β, α)}. Vacuity: (y, x) ∈ 𝓡(y) would need x = y. |
| P12 | Prop 3.2(ii) and its proof | **Correct.** The proof can be cut to two lines (see P12). | Read line by line. It needs only Prop. `df-equivalence` (P33), whose proof I also checked. Sanity check: 50 strong effects found on random graphs, all 50 with a weak one. |
| P16 | which reading of 𝓡; Prop 4.1 | **Replacement statement correct.** But the authors' own claim holds once 𝓡 = outgoing, semantics modular, and x ≠ t. Prefer that minimal repair (see P16). | The proof of the replacement (P34) was read line by line. 25,330 single-polarity FS curves on random DAGs (5 semantics), 0 violations. The sketch of the principle-based version (P35) was checked step by step. |
| P21 | DFQuAD: no strong effect in support-only QBAGs | **Correct.** | Proof (P37) read line by line. 4,000 random support-only DAGs (up to 116 paths from x to one argument): the closed form 1 − f_z = c_z(1 − s)^{k_z} holds exactly for every argument; in 133,758 ordered topic pairs, Δ never changed its strict sign twice. Fig 5: 7/27 and 17/27, exact. |
| P23 | DFQuAD: FS affine in attack-only / support-only multitrees | **Correct.** | Proof (P37) read line by line. 3,000 random attack-only and support-only multitrees: all 19,498 FS curves exactly affine (exact slopes on four rational sub-intervals). Control: 911 of 3,000 bipolar multitrees have a non-affine curve. |
| P44 | KC has checked nothing in the appendix except Lemma 5.4 | **Fine as a note.** It can now be narrowed (list in §4). | The figure-based items do not need Lean: I re-certified all of them independently, in exact or interval arithmetic. What would still benefit from Lean is the proofs. |

For Lean, if wanted: P21 and P23 are finite inductions with polynomials, so they are easy. P12(ii) is immediate once
P33 is there. P33's regularity proof (piecewise real-analytic) is the hardest part to formalise.

### The most important findings

1. **Prop 4.1 is not really false (P16).** With 𝓡 read as in [20], modular semantics (the paper's stated scope), and
   x ≠ t, the authors' claim "monotonicity suffices" holds; P35 proves it (sketch). P16's "As stated, the proposition
   does not hold" is literally true: as printed, 𝓡 makes every semantics monotone, and CE3 has x = t. But it is not
   the best message. Recommend repairing the authors' statement rather than replacing it.
2. **An optimality claim that is only evidence (P18, P43).** "The FS of t rises and falls back by *at most*
   4.7·10⁻³" (QE on Fig 4's topology) is a differential-evolution optimum. The proved bound is 1.2·10⁻²
   (T4_D3 Prop F4(b)). The same holds for "IS that maximise the effect" in the caption of preview Fig 22.
3. **A wrong fact in the disclaimer sentence that P1 completes.** "Claude Opus 5.5 was used to [supplementary
   results]": `costs/COSTS.md` shows the 20 September sessions ran on `claude-opus-5`. This is KC's text, so KC
   should fix it.
4. **Padding.** The preview grows the paper from 19 to 39 pages. I recommend:
   * drop P19, P20, P29 and the authors-only Fig 23;
   * shorten P11, P12's note, P17, P18 and P25;
   * move P24 to the appendix;
   * remove the sentences about "the earlier supplementary write-up" from the paper text (P36, P38). Readers never
     saw that write-up.
5. **All numbers check out.**
   * All 727 standard-semantics witness records re-certify with my code; margins agree with the stored ones to 6e-15.
   * All 80 witness ids cited in `proposals.tex` exist; the 4 custom-semantics ones were checked separately.
   * Every IS:FS label in every QBAG drawn in the draft and in the proposals is correct, except the three known
     errata (Fig 3, Fig 12, Fig 13).
   * Every "set τ(x) = a, then b" item has contributions of opposite signs, computed exactly.
   * Every printed Δ value rounds correctly.
   * Table 1 as proposed: each of the 75 ticks has a certified witness of the right topology (classified by my own
     predicates), and no cross has one.

---

## 2. Per proposal

Order as in `proposals.tex`. "Marking" refers to the header of `proposals.tex`. Every block is marked as required
unless noted.

### P1: Disclaimer fill-ins and compute costs: **revise**
* Correct:
  * The description of the first draft matches `2026-09-20 Non_monotonic_effects_writeup.pdf`, whose footnote 4
    lists the notebook's five semantics.
  * Costs match `costs/COSTS.md`: $339.30 in total; S0 $11.21; T3 $165.58 ≈ half of the October $328.
* Revise:
  * (a) "an impossibility result for sum-based semantics" overstates the write-up's Prop 10. It is a monotonicity
    result for a class of depth-two QBAGs, and its hypothesis was too weak (T4_D1). Suggest "a monotonicity result
    for sum-based semantics on QBAGs of depth two".
  * (b) The cost sentence will be stale at submission: T6 adds to it, and COSTS.md now lists 15 sessions, not 14.
    Re-run `session_costs.py` before submission and keep "as of ⟨date⟩".
  * (c) "about half of it for completing Table 1 (the searches for the missing examples)": T3 also produced the
    appendix figures and the DFQuAD proofs. Say "for task T3 (Table 1, the missing examples and their proofs)".
  * (d) When accepted, the "[Claude to fill in …]" placeholders must be deleted. P1 inserts next to them.
* For KC, not for the worker (it is `\KC` text): "Claude Opus 5.5 was used to …" should be "Claude (Opus 5 in
  September, Opus 5.5 from October)". The "Then …" placeholder is still open.

### P2: two typos in the list of contributions: **accept**

### P3: Table 1, the seven DFQuAD "???" cells: **accept**
* The five crosses rest on P21 and P23, both correct (see §1).
* The two ticks rest on Fig 6: Δ = +0.02, −0.06, +0.08 at τ(x) = 0, 0.8, 1, exact. Fig 6 is a multitree and of
  consistent polarity.
* Minor: the `%% Old:` comments cite stale block numbers. They say "P22" and "P20", but the blocks are P23 and P21.

### P4: the DFQuAD exceptions in words: **accept**

### P5 (TO CHECK): 𝓡 as outgoing edges: **accept**; KC confirms the intent
* See §1.
* Suggested critic note next to the TO CHECK: `\claude{T6 critic: [20] defines ${\cal R}(\alpha)$ as the outgoing
  edges of $\alpha$ (IJCAI-24, p. 3623); with incoming edges the principle is vacuous.}`

### P40: names for the notations: **accept**

### P6: braces in G ∖ {(x, y)}: **accept**

### P41 (KC's change): move the "Intuitively, …" paragraph: **accept**
* Mechanically fine.
* Wording points in the moved (authors') text, for KC: "removing an attack/support edge **to** a graph" should be
  "from". And "always" holds only under the principle's precondition.

### P7: corrected Principle 1: **accept** (together with P5)
* `G_{𝓡∖{(y,x)}}` is [20]'s notation σ_{R∖{(β,α)}} (Def. 4). Replacing it by the paper's own G ∖ {(y, x)} is right.

### P8: the five semantics satisfy monotonicity: **accept**
* [20] Prop. 1 reads "DF-QuAD, QE, REB satisfy monotonicity in acyclic QBAFs" (checked). Citing it for DFQuAD and
  QE only is safe; REB need not be the paper's EB.
* The proof for all five (P34, Prop `five-monotonicity`) was read line by line and is correct.

### P9: what f_t is: **accept**

### P10: "counter-examples only for DFQuAD": **accept**

### P42: intuition before Def 3.1: **accept**
* Consistent with Def 3.1, including the >, <, > pattern of the strong effect.
* It partly repeats the Introduction (l. 189–198); trim if space is tight.

### P11: existence of contributions, derivative-free reading, kinks: **revise**
* Correct:
  * The equivalence is P33, checked.
  * Fig 10 (EBT): the contribution jumps from +3.0·10⁻⁴ to −2.3·10⁻³ at the tie σ(x) = σ(b), s ≈ 0.47965, without
    vanishing.
  * Fig 6: Δ′ = −0.1 on [0, 0.8) and +0.7 on (0.8, 1].
* Revise for the reader:
  * Keep one sentence in the main text: "For the five semantics, Definition 3.1 can equivalently be stated without
    derivatives: … (Proposition … in the appendix)."
  * Move the kink observation to the appendix, or drop it.
  * "We read Definition 3.1 as requiring the contributions … to exist" quietly adds a condition to the authors'
    definition. If the authors want it, it belongs in Definition 3.1 itself.

### P12 (TO CHECK on (ii)): Prop 3.2: **revise**
* Correct:
  * f(q) = ¼(1−q)(0.3+0.7q)² is the DFQuAD FS of t in Fig 4 (exact at 4 rational points).
  * Its maximum is at 11/21, with f(11/21) = 10/189 and f(0) = 9/400.
  * All nine differences in the bullet list are right.
  * s* = r′ gives curves that never meet; s* = f(r′) gives equality.
  * The four local fixes are right:
    * in case (i), the triple gives −, +, − with the topics exchanged;
    * s* lies in 𝕀 because 𝕀 is an interval.
  * The proof of (ii) is right.
* Revise:
  * (a) The proof of (ii) re-does the mean-value step that P33 (Prop `df-equivalence`) already contains. With P33,
    two lines suffice: "Δ(s) > 0 > Δ(s′) and Δ(s″) > 0, so Δ is neither non-decreasing nor non-increasing, and by
    Proposition `df-equivalence` a weak pseudo-nonmonotonic effect occurs."
    Keep the sentence on why it is not "by definition" (the step function).
  * (b) The "Note on the proof of (i)", its example and Fig 23 explain the fix to the authors. Only the fixed proof
    belongs in the paper.
  * (c) "Figure 3 uses s* = 0.03, so the figure is right" contradicts P14, under which two labels of Fig 3 are wrong.
    Say "the figure's choice of s* is right".
* Keep the paragraph after the proof (the converse of (ii) fails: Fig 5 has a weak, no strong effect, exact).
* Suggested critic note next to the TO CHECK: `\claude{T6 critic: proof checked line by line; with
  Proposition~\ref{prop:df-equivalence}, (ii) follows in two lines.}`

### P13: three wording slips after Prop 3.2: **revise** (minor)
* The fixes are right, but the replacement sentence is hard to read. Suggest: "… when the second topic's (constant)
  FS lies strictly between the topic's FS at a turning point and its FS on either side of it (cf. Figure 3)".

### P14: Fig 3 labels: **accept**
* As printed, my label check gives t: 0.0211 (printed 0.15) and d: 0.25 (printed 0.05).
* With τ(t) = 0.2, max FS(t) = 0.02116 < 0.03, so there is no strong effect.
* The plot was made with τ(t) = 0.5: cell 53 of the notebook on `main` (cell 54 on `claude/research`).
* Optional: "never exceeds 0.022" could be "0.021".

### P15: what [20] and [17] actually show: **accept**
* [20] Prop. 7 concerns Shapley-based attributions of *indirect* edges, "on single paths to α".
* [17] (arXiv v1) Prop. 4, "Indirect Influence", concerns G-RAEs of indirect edges.
* Neither covers several paths. The KR numbering of [17] is still unchecked (T5's note stays).

### P16 (TO CHECK): Prop 4.1: **revise** (the framing; the mathematics is correct)
* Correct:
  * The replacement statement holds, and its proof (P34, Prop `polarity-monotone`) is correct, read line by line.
  * Random test: 1,500 DAGs × 5 semantics, 25,330 curves s ↦ f_z with all x→z paths of one polarity, 0 violations.
  * The TO CHECK text is right that the replacement does not depend on 𝓡.
* But: "The proposition as worded fails under every reading" is too strong for the outgoing reading. There it fails
  only for non-modular semantics (CE2) and for x = t (CE3). Both are outside what the paper intends: Sec. 2 says "we
  are interested in so-called modular semantics", and Table 1's caption assumes "modular semantics satisfying
  monotonicity".
* With 𝓡 outgoing, Prop. `principle-based` (P35) proves the authors' claim for modular semantics with values in 𝕀
  under which sources keep their IS, for x ≠ t. I checked its sketch step by step:
  * Φ is monotone in each parent's strength, by fresh sources and (iii)/(iv).
  * Replacing σᵃ(x) by σᵇ(x) does not decrease Φ: copy x's ancestors and give x a single child, then apply (iv) to x.
    This works even though σ(x) need not be monotone in τ(x).
  * Then the induction of P34 goes through.
* Recommend:
  * **Option 1 (closest to the authors):** keep Prop 4.1 with "any *modular* semantics that satisfies monotonicity
    and under which arguments without attackers and supporters keep their IS", for x ≠ t (or exclude x = t in
    Definition 3.1). Prove it with P35's argument, written out in full (T2_C2 §6.4). Keep P34's proposition as the
    tool for the five semantics and for Lemma 4.2.
  * **Option 2:** keep P16's replacement, but replace "does not hold" by "needs stronger hypotheses than
    monotonicity as printed".
  * Either way, use one version, not both (P16 and P35 now overlap).
* Suggested critic note next to the TO CHECK: `\claude{T6 critic: with ${\cal R}$ the outgoing edges (as in [20]),
  the proposition holds for modular semantics under which sources keep their IS, for $\argx \neq \argt$
  (Proposition~\ref{prop:principle-based}).}`

### P17: Lemma 4.2's hypotheses; Remark "monotonicity is not enough": **revise** (shorten)
* All counterexamples are right:
  * CE1 gives 0.682, 0.705, 0.5; CE2 gives 0.682, 0.589, 0.682; CE3 gives 13/16, 1, 15/16.
  * CE3's influence stays in [0, 1] (its maximum is 1, at w = 1/2).
  * CE2 satisfies (iii)/(iv) under the outgoing reading: 3,000 random tests, 0 violations.
* Once 𝓡 is fixed to outgoing edges (P5), items (a) and (b) discuss readings the paper no longer has.
* With Option 1 of P16, the remark reduces to one sentence each for "modular" (CE2) and "x ≠ t" (CE3). With
  Option 2, keep (c) and (d) only.

### P18: minimal sizes, depth-2 cancellation, QE on Fig 4's topology: **revise**
* Correct:
  * 3 arguments: DFQuAD gives s(1−s); SD-DFQuAD gives (1+s)/(2+s+s²) (exact).
  * The QE 4-argument formula holds, with values 0.2, 0.18, 0.2.
  * QE/EB need ≥ 4 arguments: the Lipschitz argument is right, and a random test found nothing with 3.
  * EB attack-only needs ≥ 5: re-derived, see P36.
  * Prop `depth2`: 3,000 random graphs of its class, 0 non-monotone.
  * Prop `qe-fig4`: 20,000 random IS, 0 disagreements with the criterion.
  * "No QE analogue of Fig 1": Fig 1's paths all have length 2 and a, b, c have the single parent x.
* Wrong: "the FS of t rises and falls back by **at most** 4.7·10⁻³". The 4.7·10⁻³ is a search optimum. Say "by
  4.7·10⁻³ in the best case we found (and provably by at most 1.2·10⁻²)".
* Fit: twelve lines of priority-C material in Sec. 4.1. Keep two or three sentences (smallest sizes; no QE
  analogue of Fig 1) and move the QE criterion to the appendix.

### P19: explicit attack-only strong witness: **drop**
* The values are right (−0.0175, +0.0129, −0.04).
* But Fig 3, once P14 fixes it, is exactly this witness (s* = 0.03 instead of 0.04). "Figures 7–10 give explicit
  witnesses … in the same way" gives no s*, so it is not explicit.
* If anything, let the corollary's proof cite Fig 3.

### P20: why positive results do not transfer: **drop** (or rewrite)
* Correct, but it answers another question. The authors' sentence is about *absence* results not transferring. P20
  explains why the construction yields no *existence* results in SO/MT/CP, so "The reason is" is a non sequitur.
* If kept: "Proposition 3.2(i) only goes from nonmonotonic to pseudo-nonmonotonic effects, and its construction
  preserves these classes; examples there must be found directly."

### P21 (TO CHECK): DFQuAD, support-only, no strong effect: **accept**
* See §1.
* Suggested critic note next to the TO CHECK: `\claude{T6 critic: proof checked line by line; closed form verified
  exactly on 4,000 random support-only QBAGs, no counterexample in 133,758 topic pairs.}`

### P22: Lemma 4.2 → Prop 4.1 after Fig 5: **accept**
* Fig 5 has two paths from x to t′.

### P23 (TO CHECK): DFQuAD, attack-only and support-only multitrees: **accept**
* See §1. The first paragraph's figure claims also hold: Figs 11, 12, 14 and the new Fig 13 are support-only
  multitrees with weak and strong effects, and the four new AOMT figures are attack-only multitrees.
* Suggested critic note next to the TO CHECK: `\claude{T6 critic: proof checked line by line; affinity verified
  exactly on 3,000 random attack-only and support-only multitrees.}`

### P24: shape of multitree examples; Fig 6's topology under five semantics: **accept** (optional; better in the appendix)
* Prop `mt-shape`:
  * proof correct;
  * 3,554 non-monotone Δ in random multitrees under all five semantics, 0 violations;
  * the proof actually gives "equal parity of the attacks after the split" for any multitree, not only attack-only
    ones.
* Prop `eb6`:
  * proofs of (i) and (ii) correct, including the A₁…A₄ algebra for SD-DFQuAD;
  * criterion (i): 20,000 random IS, 0 disagreements, and no strong effect under EB/EBT;
  * (ii): 11 apparent exceptions on a 2,001-point grid are all grid artefacts (p or q within 4·10⁻⁴ of 0 or 1); a
    200,001-point grid shows a rise and a fall in each.
* "Figure 6 attains the best margin for its IS, 0.02": right.

### P25: Discussion paragraph on magnitudes: **revise**
* Numbers: all 20 cited witnesses re-certified, and every quoted value matches:
  * nonmonotonic, general: DFQuAD 1, SD-DFQuAD 0.371, QE 0.347, EBT 0.0472, EB 0.0199;
  * nonmonotonic, attack-only: 0.578, 0.0469, 0.0642, 0.00944, 0.00033;
  * strong: 0.6, 0.170, 0.145, 0.0349, 0.0071;
  * Fig 4's topology: 0.25, 5.92e-3, 4.69e-3, 2.46e-3, 1.80e-4.

  Depths on a 100,001-point grid equal the three-point margins.
* Revise:
  * (a) "on all non-isomorphic graph shapes with up to five arguments" overstates T4_D3 §6. There, the five-argument
    bipolar shapes were screened and only the 60 best per semantics optimised, and only reduced shapes were used.
  * (b) "the maxima are" for Fig 4's topology: only DFQuAD's 0.25 is a proved maximum (F4(a)). Say "the largest values
    found are …".
  * (c) "In our constructions for EB, depths of a few tenths needed hundreds of arguments" is backed by no result in
    the proposals. Drop it.
  * (d) Use Table 1's order of semantics.
  * (e) It is about fifteen lines of numbers in a discussion for general readers. Suggest three sentences: EB/EBT
    effects are orders of magnitude smaller in small graphs, and the depth is bounded under SD-DFQuAD/EBT but not
    under QE/EB. T4_D3 §5 has a short variant. Put the numbers in a small table in the appendix if wanted.
* This is a framing decision for the authors: it supports their own caveat at l. 683.

### P44 (TO CHECK, KC's note): appendix not checked by KC: **accept**
* It could now say which items an independent check covered. All figure-based items (Props 4.3, 4.5, 4.6 and
  the new figures) were re-certified exactly or with intervals. All proofs were read line by line in this review.

### P26: one sentence announcing further proofs: **accept** (if P33–P39 stay)

### P27: Prop 4.5 proof items: **accept**
* All four weak items have contributions of opposite signs (exact). For example, QE at 0.9 gives (+0.046, +0.087),
  and at 0.2 gives (+0.037, +0.022).
* All strong Δ values round correctly.

### P28: Prop 4.6 proof items: **accept**
* All verified as for P27, including "the EB figure also works for EBT, with the same values" (no argument has two
  attackers).

### P29: optional alternative to Fig 11: **drop**
* The values are right.
* But Fig 11 already certifies the cell. "All final strengths at these points are rational" is true of every QE
  example with rational IS (QE is a rational function), so it is no advantage.

### P30: Fig 12 "683" → 0.683: **accept** (0.682667)

### P31: new Fig 13 (EB, support-only multitree): **accept** (needed)
* The draft's Fig 13 under EB on its drawn graph has a weak effect (0.0155) but no strong one, so the figure is
  wrong as it stands.
* New figure: 5 arguments, support-only multitree, labels right; weak margin 2.3·10⁻³, strong 1.15·10⁻³.
* The caption's second sentence is for the authors and should go in the final version.

### P32: four attack-only multitree figures: **accept**
* Labels, topology and effects verified (weak / strong margins):
  * QE: 0.060 / 0.030;
  * SD-DFQuAD: 6.3·10⁻³ / 3.1·10⁻³;
  * EB (also under EBT): 6.7·10⁻⁴ / 3.35·10⁻⁴;
  * EBT: 9.1·10⁻³ / 4.5·10⁻³.
* To save space, drop the EBT figure (the EB one covers EBT). QE and SD-DFQuAD each need their own figure.

### P33: regularity and the derivative-free reading: **accept**
* Lemma `turn` and Prop `df-equivalence`: proofs correct. Real-analytic branches of all three influence functions on
  neighbourhoods of the half-planes; identity theorem for the aggregate and max-candidate zeros; common refinement.
* Needed by P12(ii), P34 and P37 even if P11 shrinks.

### P34: proof of Prop 4.1 as proposed; the five semantics: **accept**
* Prop `polarity-monotone`, Lemma `five-semantics` and Prop `five-monotonicity`: read line by line; correct.

### P35: counterexamples; principle-based version: **revise** (depends on the choice in P16)
* Counterexamples correct (see P17).
* With Option 1 of P16, Prop `principle-based` becomes the main proof: write it out (T2_C2 §6.4), not as a sketch.
* With Option 2, keep only what the shortened remark cites.

### P36: depth-2 cancellation, QE on Fig 4's topology, minimal sizes: **revise**
* Props `depth2` and `qe-fig4`: proofs correct (and tested, see P18).
* Remark `nm-min-size`: "a computer-assisted check of the eight reduced attack-only shapes" is correct, but the
  reader gets no method.
  * I re-derived it. With x a source, every argument an ancestor of t, and x→t paths of both parities, there are 10
    attack-only 4-argument DAGs, 8 without a dominator. In all 10, the secant-slope polynomial (T4_D1 Lemma S,
    slopes in [0, 1/4] for EB) is sign-definite. A random screen with 3,000 IS per shape found nothing.
  * A short human argument replaces the computer check:
    * with a direct edge x→t, the other paths contribute at most 2·(1/4) + (1/4)² < 1;
    * without one, the polynomial is λ_a + λ_b − λ_aλ_b, λ_a(1 − λ_b) or λ_b(1 − λ_a), all ≥ 0.
* Drop the history sentences: "The earlier supplementary version of this result …" and "This corrects the
  criterion of the earlier supplementary write-up …". They concern a document the readers never saw. Keep the
  necessity examples, all of which are certified (QE 5 and 6 arguments, EB 4 arguments, SUM-asym 0.0806 checked
  by hand).

### P37: the two DFQuAD proofs: **accept**
* See P21 and P23.

### P38: Props `mt-shape` and `eb6`: **revise** (minor)
* Correct (see P24).
* Drop "Part (i) generalises the criterion of the earlier supplementary write-up …", for the same reason as in P36.

### P39: depth bounds: **accept** (if P25 stays)
* (i) holds: ι_w(1) − ι_w(−1) = 1/2.
* (ii) holds: the maximum is 0.329937 at w = 0.3904, and the closed form is checked symbolically.
* (iii) holds:
  * the QE pair has a peak of 0.223;
  * the EB pair has a valley of 0.0115 ("exchange u and v" applies);
  * the amplification step is right.
* A sharper EBT bound (0.1324) is available (T4_D3 Prop U.4) if wanted.

### P43: appendix figures: **revise**
* Preview Figs 20–22: every label and formula verified. Keep them if P18's material stays.
* The caption of `fig:nm-qe-fig4` says "IS that maximise the effect on this topology". Say "the largest effect we
  found".
* Fig 23 (`fig:p32-construction`) is marked "for the authors … not meant for the final paper". Do not paste it; keep
  it in the repo.

---

## 3. Problems in the existing text

**Already covered by proposals; I confirm each:**
* l. 232 typos (P2);
* the seven "???" (P3);
* 𝓡 incoming (P5);
* G ∖ {(x, y)} braces (P6);
* Principle 1 typos (P7);
* "TODO: expand?" (P8);
* "only DFQuAD" (P10);
* Prop 3.2(i) proof: r, r, r″; s* := r′; G instead of G′ (P12);
* "TODO" for (ii) (P12);
* l. 466 slips (P13);
* Fig 3 labels (P14);
* l. 518 citations and l. 520 garble (P15);
* Prop 4.1 TODO (P16);
* l. 595 open question (P21);
* l. 627 Lemma 4.2 → Prop 4.1 (P22);
* appendix TODOs (P27, P28);
* Fig 12 "683" (P30);
* Fig 13 is Fig 5's graph with DFQuAD values (P31);
* the AOMT ticks have no figure (P32).

**Not covered by any proposal:**
1. Disclaimer: "Claude Opus 5.5 was used to [supplementary results]". Those sessions used Claude Opus 5
   (`costs/COSTS.md`).
2. Abstract: "a inversion" → "an inversion"; "maximize an argument's final strengths" → "strength".
3. l. 195: "pseudo-nonmonotonic effect describe" → "effects describe".
4. l. 230: "Pseudo-nonmonotonic effects have not been studied explicitly so far" conflicts with l. 234 and with the
   footnote to Def 3.1: the workshop paper introduced them.
5. l. 282: "topologically intuitively very simple" (wording).
6. Table 2: the Top row writes `a_v^{max}` where the other rows use α, and `max` should be `\max` throughout.
7. Principle 1, condition 1 uses \graph (𝒢) where the rest uses G.
8. l. 381–382: `${\argx_1, ..., \argx_n}$` has no set braces in the output; "f is a composition …" should be f_t
   (P9 adds an explanation but not this fix).
9. Def 3.1:
   * the Ctrb subscripts write G ← τ(x) = s, while the Preliminaries define G_{←τ(x)=s};
   * the definition does not say whether x may equal t or t′, which matters for Prop 4.1 (P16, P17).
10. Proof of Prop 3.2(i): the case labels (i)/(ii) clash with the proposition's items (i)/(ii).
11. l. 468: "whenever a strong pseudo-nonmonotonic effect exist" → "exists".
12. l. 517: "(given, e.g. DFQuAD semantics)" is attached to the topology condition, but it belongs to "do not occur".
13. The corollary after Prop 4.3 has no label; P19 and other text can only call it "the corollary".
14. The paper calls existence results "negative" and absence results "positive" (l. 582, 591, 697). Say so once,
    as many readers use the opposite convention.
15. l. 594: "We can observe strong pseudo-nonmonotonic effects in support-only graphs for … EB": not in the draft's
    Fig 13 (no strong effect under EB; fixed by P31).
16. Appendix, Prop 4.5, DFQuAD item: "set G←τ(x) = 0". At τ(x) = 0 the aggregate of t is exactly 0, so only the
    one-sided contribution exists. It is still right (Ctrb_t − Ctrb_t′ = 0.5 − 1.35 < 0), but 0.1 avoids the end
    point (0.5 − 1.215 < 0).
17. The appendix items "set …, then …" do not say what is compared. Add one sentence: the contribution (or the
    difference of the two contributions) has opposite signs at the two values.
18. Figs 9 and 10: the effects are 1.6·10⁻⁴ and 1.0·10⁻³, invisible at the plots' scale. Say so in the caption,
    or zoom.
19. l. 677–678: "nonmonotonic effects do not exist in consistent-polarity QBAGs. This simplifies … in
    multitree-like graphs": the argument applies to all consistent-polarity QBAGs.
20. l. 681: "An intuitive rational" → "rationale"; l. 680: "argumentation explainable AI" (wording).

**Existing claims the proposals rely on: checked, all hold except where noted above.**
* All 13 drawn QBAGs (Figs 1, 3–14):
  * printed labels correct except Figs 3, 12, 13;
  * claimed effects present, except Fig 3 as printed and Fig 13 under EB.
* Fig 1 has a nonmonotonic effect on both t and t′, and a strong one: Δ = 0.2 − 1.2·s(1−s), exact.
* All seven "set …, then …" items of the draft's appendix: contributions of opposite signs, exact.
* Prop 3.2(i)'s statement: true. Its proof needs P12's fixes.
* Prop 4.1 and Lemma 4.2: true under 𝓡 outgoing, modular semantics whose sources keep their IS, and x ≠ t (P16).
* Table 1's marks that were already in the draft: all consistent with the certified witnesses and the proofs.

---

## 4. What I did not check

* Lean formalisation.
* [17] in its KR version (numbering).
* The plot PDFs' curves themselves. I checked the graphs and labels they belong to, and one plot's source cell
  (Fig 3).
* The page-by-page layout of the preview. I checked that every TO CHECK and the unprobed P8 and P40 parts render.
* `costs/session_costs.py`'s method.
* T2_C2's full write-up of Prop `principle-based`. I checked P35's sketch.
