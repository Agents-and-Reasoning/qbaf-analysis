# Changes to the proposals

Written by Claude. One section per revision; the newest first.

## R5 (2026-10-07): from the Lean sessions L7 and L8; the held-back O1 and O2 adopted

**Amended after L9, before KC's upload (2026-10-07).** KC: "Do 1 and 2 then" (the lower bounds of `rem:nm-min-size`
and the DFQuAD criterion after the proof of `prop:eb6`, in Lean). R5 was not yet in Overleaf, so P44's orange sentence
is amended in place: `prop:eb6` is checked "with the sentences after its proof", and "Remarks `rem:kinks` and
`rem:nm-min-size`" replaces "Remark `rem:kinks`, and the upper bounds in Remark `rem:nm-min-size`". Still not in Lean:
the QE examples after `prop:depth2`, and Table `table:depths`. Result as below (39 pages, same six changed lines
against the uploaded R3), marking check: 0 unmarked insertions, 0 deletions without an OLD comment (143 OLD comment lines); 55/55 orange
spans; only the draft's own Table 1 error.


KC: "Add those to proposals. Also those held back - everything is I think in the appendix so we'll select what we don't
need. Also update what's needed." R4 was never uploaded, so R5 contains it: upload R5 instead. Overleaf: KC said that it
had not changed since the R3 upload, so no fresh download; the preview is compared with the uploaded R3
`preview/main.tex` (commit `e7075b6`).

* **P38**, statement of `prop:mt-shape` (O1, held back earlier the same day in `pending.tex`, now removed): "and the two
  paths have the same polarity, i.e. the parts of the two paths after their last common argument contain numbers of
  attacks of the same parity; in particular, if G is attack-only, these parts have lengths of the same parity". The
  proof already shows this ("numbers of attacks of different parity"); Lean: `prop_mt_shape_polarity` (L7). The old
  sentence is kept as `% OLD (P38, R5)`.
* **P24**, its summary in §4.2: "moreover, the two paths must have the same polarity, so in attack-only multitree-like
  QBAGs they continue with parts of equal length parity after they split"; and the strong effects on the topology of
  Fig 6 cite "Proposition `prop:eb6` and the examples after it". Two `% OLD (P24, R5)` comments.
* **P39**, proof of `prop:depth-bounds`(iii) (O2): the sketch is replaced by a full proof, the variant that Lean proves
  (`prop_depth_bounds_iii`, L7): from a strong effect for x, t, t' (Figs `fig:support-only-qe`, `fig:support-only-eb`),
  k copies of t attack and k copies of t' support a new topic T; its aggregate is k (f_t' - f_t), so
  D(f_T) >= ι_w(kδ) - ι_w(-kδ), which tends to 1 under QE (w = 0) and to 1 - w² under EB. No sources, and the sketch's
  gadgets (IS 0.96, 0 and 0.13, 0.64), which nothing had checked, are gone. Old text as `% OLD (P39, R5)`; the
  block's status is now PROVED for (iii) too.
* **P38**, after the proof of `prop:eb6`: strong effects on the topology of Fig 6 under SD-DFQuAD,
  (w, w', p, q) = (0.7, 0.3, 1, 0), f_t - f_t' = 1/20, -1/15, 1/20 at τ(x) = 0, 1/2, 1, and under QE,
  (0.4, 0.6, 0.2, 0.8), about 0.019, -0.101, 0.019. The main text (P24) claimed strong effects for some IS under
  DFQuAD, SD-DFQuAD and QE, citing `prop:eb6`, which showed only DFQuAD's (Fig 6). Exact in Lean
  (`prop_eb6_strong_examples`, L8); found by a search (best margins about 0.059 and 0.057). An insertion in Claude's
  own text; nothing removed.
* **P44**, Claude's sentence after KC's TO CHECK sentence: `prop:qe-fig4`, `prop:mt-shape`, `prop:eb6` (with the new
  examples) and `prop:depth-bounds` move to the checked list (L7, L8). Still not in Lean: the QE examples after
  `prop:depth2`, the lower bounds in `rem:nm-min-size`, the DFQuAD criterion after the proof of `prop:eb6`, and
  Table `table:depths`. R4's sentence was never in Overleaf, so it gets no OLD comment; `% OLD (P44, R4)` still holds
  the R3 sentence, which is the one in Overleaf.

**Result.** 50 blocks, 83 parts; 39 pages (38 before: the longer proof of (iii)); only the draft's own Table 1 error; no
undefined or multiply defined labels; 55 probed orange spans found, 0 missing. Marking check (`r2_checks.check_marking`,
base 2026-10-01 vs preview): 0 unmarked insertions, 0 deletions without an OLD comment (143 OLD comment lines). Against
the uploaded R3 `preview/main.tex` (commit `e7075b6`), the preview differs in six of its lines (P24, now three lines; P44; `rem:kinks`
from R4, `prop:mt-shape`, the sentence after `prop:eb6`, the proof of `prop:depth-bounds`), plus five OLD comment lines.

## R4 (2026-10-07): the Lean sentence in KC's TO CHECK note, after L3–L6

**Amended after L6, before KC's upload (2026-10-07).** KC: "Put them in" (the SD-DFQuAD example) and "Yes" (move
`rem:kinks` to the checked list). R4 was not yet in Overleaf, so both go into R4 rather than a new revision.

* **P44**, orange sentence: `rem:kinks` moves from "Not yet in Lean" to the checked list, after `prop:incoming-R`
  (L6, `QBAFs/NME/Kinks.lean`). The `% OLD (P44, R4)` comment is unchanged: it holds the R3 sentence, which is the one
  in Overleaf.
* **P33**, `rem:kinks`: the remark names SD-DFQuAD but gave examples only for DFQuAD and EBT. New clause after the
  DFQuAD sentence: under SD-DFQuAD, the QBAG of `fig:tree-like-dfquad` gives a difference of the contributions of x to t
  and t' that is negative on [0, 0.8) and positive on (0.8, 1], about −0.039 just before 0.8 and +0.76 just after.
  Lean (`TreeLikeDfquad.rem_kinks_sdDfquad`): the contributions are 1/(10 (9/5 − s)²) and 1/(5 (2 − s)²) on [0, 0.8),
  9/(10 (s + 1/5)²) and 1/(5 (2 − s)²) on (0.8, 1]; the limits at 0.8 are 0.1 − 1/7.2 ≈ −0.0389 and 0.9 − 1/7.2 ≈ 0.7611.
  The insertion is inside Claude's own orange appendix text (as P36 in R3); nothing is removed, so no OLD comment.

**Result (amended).** 50 blocks, 83 parts; 38 pages; only the draft's own Table 1 error; no undefined or multiply
defined labels; 55 probed orange spans found, 0 missing. Marking check: 0 unmarked insertions, 0 deletions without an OLD
comment (139 OLD comment lines). Against the uploaded R3 `preview/main.tex` (commit `e7075b6`), the preview differs in
two lines, the P44 note and the remark, plus the comment line holding the R3 sentence.

### R4 as first committed (commit `6091844`)

**Overleaf:** KC says that Overleaf has not changed since KC uploaded the R3 preview on 2026-10-06, so no fresh download
was taken. `apply_proposals.py` still compares against the 2026-10-05 download and reports a difference. Against the R3
`preview/main.tex` that KC uploaded (commit `e7075b6`), the R4 preview differs in one line, the P44 note, plus the
comment line holding the R3 sentence.

KC's go-ahead (2026-10-07): bring Claude's orange sentence after KC's TO CHECK sentence (P44, R3) up to date with the
Lean sessions L3–L5 (branch `claude/lean` of Lean-QBAFs, `QBAFs/NME/README.md`). KC's sentence is unchanged.

* **P44**, orange sentence:
  * "with nonmonotonic and weak pseudo-nonmonotonic effects in their derivative-free form" becomes "as stated". Since L4
    the figure effects are proved as Definition `def:nonmonotonic-effect` states them, with contributions, under all
    five semantics. Since L5, part (ii) of `prop:nonmon-psnonmon` and `prop:df-equivalence` hold as stated.
  * Now on the checked list: `prop:df-equivalence` (L3 for QE and EB, L5 for all five), and `prop:incoming-R`, with the
    values in its proof and the last sentence of the appendix (L3).
  * Still not in Lean: `rem:kinks`; the QE examples after `prop:depth2`; `prop:qe-fig4`, `prop:mt-shape` and `prop:eb6`;
    the lower bounds in `rem:nm-min-size`; `prop:depth-bounds`(ii) and (iii); Table `table:depths`.
  * The R3 sentence is kept in the block as `% OLD (P44, R4): ...`, because it is already in Overleaf (as for P39 in R3).

**Result.** 50 blocks, 83 parts; 38 pages; only the draft's own Table 1 error; no undefined or multiply defined labels;
55 probed orange spans found, 0 missing. Marking check (`r2_checks.check_marking`, base 2026-10-01 vs preview): 0 unmarked
insertions, 0 deletions without an OLD comment (139 OLD comment lines).

## R3 (2026-10-06): fixes from the Lean pilot

**In Overleaf:** KC uploaded `preview/main.tex` (R3) to Overleaf as `main.tex` on 2026-10-06. `apply_proposals.py`
compares the preview with the newest download in `overleaf-snapshot/`, which is still that of 2026-10-05, so it reports
a difference until a fresh download is saved as `overleaf-snapshot/2026-10-06/main.tex`.

KC asked (2026-10-06) to bring the Lean pilot's findings into the paper, to keep KC's TO CHECK note but add what Lean
checks, and not to mention Lean costs anywhere in the paper (the Disclaimer's costs stay those of Claude's work on the
paper). The Lean pilot is on branch `claude/lean` of Lean-QBAFs; its findings are in `QBAFs/NME/README.md`.

* **P52** (new): §2, "A gradual semantics σ updates IS to FS \claude{in 𝕀}". Three proofs use that final strengths lie
  in 𝕀 (Prop 3.2(i), `prop:principle-based`, `prop:depth2`), but no statement listed it; Lean takes it as `FSInI`.
* **P53** (new): `\label{cor:pnm-attackonly}` on the corollary of §4.2, the one result that Lean cites and that had no
  label. A label cannot be orange, so it carries a `% Claude:` comment; `apply_proposals.py` (kind `label`) and
  `r2_checks.py` (check_marking) accept exactly that.
* **P44**: the red TO CHECK note keeps KC's sentence and adds, in orange, what the Lean pilot checks (with nonmonotonic
  and weak effects in their derivative-free form) and what it does not yet: the turns-to-derivatives direction of
  `prop:df-equivalence` with its regularity, `rem:kinks`, the QE examples after `prop:depth2`, `prop:qe-fig4`,
  `prop:mt-shape`, `prop:eb6`, `prop:incoming-R`, the lower bounds in `rem:nm-min-size`, `prop:depth-bounds`(ii), (iii),
  Table `table:depths`.
* **P34**: `prop:polarity-monotone` reads its hypotheses on strengths in 𝕀 and the aggregates of such strengths. Read
  globally, "non-decreasing in the initial strength" fails for DFQuAD (Linear(1) only for aggregates in [-1, 1]).
* **P36**: the proof of `prop:depth2` says why u ≥ 0 (final strengths lie in 𝕀). The listed hypotheses alone do not give
  it (B(w) = 1, h(z) = z gives negative strengths).
* **P39**: `prop:depth-bounds` says sup f − inf f instead of max f − min f (max and min need continuity, which the
  proposition does not assume); the proof treats t = x (f_x is non-decreasing, so D(f_x) = 0), which the bounds (i) and
  (ii) skipped. The replaced text is kept as `% OLD (P39, R3)` comments, as this text is already in Overleaf.

**Result.** 50 blocks, 83 parts; 38 pages; only the draft's own Table 1 error; no undefined or multiply defined labels;
55 probed orange spans found, 0 missing. Against the Overleaf download of 2026-10-05, `preview/main.tex` differs in exactly
the seven places above. Marking check (`r2_checks.check_marking`, base 2026-10-01 vs preview): 0 unmarked insertions,
0 deletions without an OLD comment, 1 label with a `% Claude:` comment. Not changed: the Disclaimer (no Lean costs in the paper, KC's decision).

## Overleaf sync (2026-10-05): the R2 preview is in Overleaf

KC uploaded `preview/main.tex` (R2) to Overleaf as `main.tex` and then made two edits there: KC was added as an author
(running head and author list), and in the Disclaimer "[Tim to fill in as regards copilot and what it did?]" became
"AI \KC{Tim -- fill in as regards copilot and what it did?}" and "Then ..." was deleted. KC's Overleaf download is
`overleaf-snapshot/2026-10-05/main.tex`. `overleaf-snapshot/main.tex` stays the authors' draft of 2026-10-01: every
block is anchored on it, and the earlier notebooks (T1–T6) read it.

* **P51** (new, first in `main.tex` order) mirrors KC's edits verbatim, so the preview equals Overleaf. Its kind is
  `overleaf` and its status AUTHORS: it is the authors' text, so it carries no marking and leaves no `% OLD` comment.
  `apply_proposals.py` accepts that kind and now reports whether `preview/main.tex` equals the newest download in
  `overleaf-snapshot/<date>/`. Result: **identical**. Preview: 48 blocks, 81 parts, 38 pages; only the draft's own Table 1
  error; no undefined or multiply defined labels; 54 probed orange spans found, 0 missing.
* `nme-nb/claude/R2_checks.ipynb`, re-run: §1 (marking) counts the differences inside P51 apart; without that, they are
  exactly KC's two author-list insertions. §5 (new) checks that the preview equals the Overleaf download.
* Not changed (Overleaf is now the master, so these are for the authors): the running head lacks a comma after
  "{\v{C}yras}", and it lists Čyras second while the author list has Čyras fourth. The Disclaimer's compute cost
  ("about USD 380 in 18 sessions, as of 5 October 2026") predates the R2 session and this one; see `costs/COSTS.md`.

## R2 (2026-10-05): a clean version, after KC's decisions on the T6 version

KC's decisions:
1. ${\cal R}(x)$ is the set of **outgoing** edges, as in [20]. So Prop 4.1 keeps T6's repair (Option 1). Notes on
   the change go in footnotes and in a separate part of the appendix that says what would hold with incoming edges.
2. Replacements are **applied in place**. The new text is orange, and the old text is kept only as a LaTeX comment.
3. KC's red TO CHECK notes on Prop 3.2(ii), Props 4.7 and 4.9 (preview numbers) and the appendix are **merged into
   one** note at the start of the appendix.
4. The optional material (P18, P24, P25 and their appendix parts) stays as T6 left it.
5. The Disclaimer's placeholders are filled in place, and its model name is fixed.
6. Small fixes to the existing text that no proposal covered (REVIEW.md §3) are welcome.

**Result.** 47 blocks (P45–P50 are new), 77 parts. The preview has 38 pages (39 before). The only LaTeX error is the
snapshot's own Table 1 "missing \item", and there are no undefined or multiply defined labels. All 54 probed orange
spans are in the PDF text.

**Marking check** (`nme-nb/claude/R2_checks.ipynb` §1). The snapshot and `preview/main.tex` are compared character by
character, without comments:
* 0 inserted characters lie outside an orange span, a `\KC` span, a red TO CHECK note, an orange-only footnote or a
  float captioned `\claude{Claude}`;
* 0 pieces of the snapshot are dropped without an `% OLD (P<k>): ...` comment in `preview/main.tex` (136 such lines).

The check found one unmarked change of mine (`|` → `\mid` in the definition of 𝓡), which I reverted.

**How the old text is kept.** `apply_proposals.py` now writes every replaced string, on a comment line after its line,
as `% OLD (P<k>): <old text>`. Replaced lines become commented-out lines in front of the new text (not for KC's move,
P41, which carries its own `% OLD` line). `proposals.tex` keeps its `%% Old:` comments as before.

### Per block

| block | R2 change |
|---|---|
| P1 | The four "[Claude to fill in …]" placeholders are replaced in place by the orange fill-ins. "Claude Opus 5.5" is now "Claude [Opus 5 (September 2026) and Opus 5.5 (October 2026)]", following `costs/COSTS.md`. The second fill-in now says "the version of 1 October 2026"; the fourth says "(1–5 October 2026)" and that a separate Claude session reviewed the additions. "[Tim to fill in …]" and "Then ..." are left for the authors. |
| P3 | Table 1's caption sentence was "Orange marks replace former ??? cells: …"; it now says, for readers, which propositions give the DFQuAD crosses. |
| P2, P10, P13, P15, P22 | In place, instead of "Replace … by …". P13 also fixes "exist" → "exists" (l. 468). |
| P5 | In place: ${\cal R}(x) := \{(y,z) \mid$ **y = x**$\}$, "the set of *outgoing edges* of x". A footnote says that the earlier draft had incoming edges, that with them every semantics would satisfy Principle 1, and that Prop `incoming-R` says what that would mean. The TO CHECK and the critic's note are gone. |
| P6, P40 | The brace fixed in place; P40's name for G ∖ {(x,y)} moved into P6 (same line). |
| P7 | Principle 1 is corrected in place, with the changed symbols orange: "semantic**s**", τ(y) ≤ **τ′**(y), **G ∖ {(y,x)}**, and **G** for 𝒢 (REVIEW.md §3 item 7). One added sentence: the precondition says that x is the only argument that y attacks or supports. The list of changes is gone from the paper. |
| P8 | Replaces the blue "TODO: expand?". |
| P9 | In place: set braces {x₁, …, xₙ} (REVIEW.md §3 item 8), and "f is a composition …" → what f_t is. |
| P12 | The four fixes are applied in the proof: r′; "(by Lemma `turn`)"; s* strictly between, written with f(q) := σ_{G←τ(x)=q}(t); G → G′ in the last display; and the conclusion, with t and t′ exchanged in case (a). The cases are relabelled (a), (b) (orange labels), as they clashed with the items (i), (ii) (REVIEW.md §3 item 10). The note for the authors and its example are no longer in the paper; they are in `findings/T2_C1.md` §4 and `findings/R1_checks.json`. KC's TO CHECK on (ii) is now part of P44. |
| P14 | The labels are as before. The caption's explanation (the plot was made with τ(t) = 0.5) is moved to the block's `%% Kind` line and INDEX.md. |
| P16 | The authors' statement is kept, with orange insertions: "for a contributor x and a topic t ≠ x", "[modular]", "and under which every argument without attackers and supporters retains its IS as its FS. If, in addition, …". A footnote says what changed and what holds with incoming edges (Prop `incoming-R`). The TO CHECK, the critic's note and the fallback sentence are gone (the fallback is now P48). |
| P17 | Lemma 4.2 in place: "under the hypotheses of Proposition 4.1 (for x ≠ t, or for all x, t under its additional hypothesis)". The Remark no longer discusses the incoming reading (now P48). |
| P21, P23 | In place. The TO CHECK notes and the critic's notes are gone (P44). |
| P26 | One more sentence, on what "set …, then …" means in the appendix proofs (REVIEW.md §3 item 17). It also mentions the 𝓡 part. |
| P31 | The caption's "For the authors" sentence is gone (it is in the block header). |
| P34, P35 | "with 𝓡 the set of outgoing edges" dropped (it is now the definition). P34's "Without Principle 1" paragraph now says that Prop `polarity-monotone` gives Prop 4.1 and Lemma 4.2 for the five semantics directly, x = t included. |
| P41 | In KC's moved paragraph, "edge to a graph" → "edge [from] a graph" (orange inside `\KC`). |
| P44 | One red note: KC has not checked part (ii) of Prop 3.2 and its proof, Props 4.7 and 4.9 and their proofs, or anything in the appendix except Lemma `turn`; all of these would need Lean. The critic's note is gone (REVIEW.md has it). |

### New blocks

| block | what | evidence |
|---|---|---|
| P45 | Abstract: "a inversion" → "an inversion"; "final strengths" → "final strength" (REVIEW.md §3 item 2) | – |
| P46 | Intro: "effect describe" → "effects describe"; "have not been studied explicitly so far[, apart from our previous workshop paper (see below)]" (items 3, 4: l. 234 and the footnote to Def 3.1 say the workshop paper introduced them) | – |
| P47 | Table 2: the Top aggregation written a_v^max → α_v^max (item 6; `max` → `\max` not done, typography only) | – |
| P48 | Appendix, last part, "On the definition of 𝓡". Prop `incoming-R`: with incoming edges, (i) every semantics satisfies monotonicity; (ii) CE1 of T2_C2 (EB with a penalty for supports above 1: modular, sources keep their IS, FS non-decreasing in its own IS) has a nonmonotonic effect for x ≠ t in a 3-argument support-only multitree, so Prop 4.1, Prop `principle-based` and Lemma 4.2 would fail; (iii) both still hold for every semantics with the hypotheses of Prop `polarity-monotone`, so for the five semantics, and Table 1 is unchanged. With outgoing edges, CE1 violates monotonicity. | `R2_checks.ipynb` §3: FS of t 0.682, 0.705, 0.5 at s = 0, 1/4, 1 (own mpmath code); the aggregate is 1 + s − 2s² on 401 points; `T2C2-CE1` certified (margin 0.0226) |
| P49 | Captions of the draft's Figs 9 and 10 (EB, EBT, attack-only): "The vertical axis is scaled to the curve: the FS of t rises by 1.7·10⁻⁴ and falls back by 1.6·10⁻⁴" (EBT: 1.3·10⁻³, 1.0·10⁻³) (item 18). The critic's "invisible at the plots' scale" is not right: the plots are zoomed to the curve, and the effects are visible. But the scale is easy to miss. | `R2_checks.ipynb` §2: 200,001-point grid, then mpmath and QBAF-Py at 0, the peak and 1 |
| P50 | Discussion: "in [consistent-polarity graphs, and hence in] multitree-like graphs" (item 19); "argumentation [for] explainable AI", "rationale" (item 20) | – |

### Not done (REVIEW.md §3)

* Item 5 ("topologically intuitively very simple") and item 12 (where "(given, e.g. DFQuAD semantics)" sits): wording
  of the authors, left alone.
* Item 9: Def 3.1 writes G ← τ(x) = s, while the Preliminaries define G_{←τ(x)=s}. The notation is used throughout,
  including the proof of Prop 3.2. Whether Def 3.1 allows x = t is now covered by Prop 4.1's second sentence.
* Item 13: the corollary after Prop 4.3 has no label. Nothing refers to it since P19 was dropped.
* Item 14 ("negative" = existence results): the appendix's first sentence already says so.
* Item 16 (the DFQuAD item at τ(x) = 0): it is correct with one-sided contributions (Remark `rem:kinks`).

**Witnesses.** `R2_checks.ipynb` §4 re-runs `t6_worker_checks.check_cited` on the R2 version (`T2C2-CE1` is newly cited):
77 cited witnesses, none missing, all certified with the critic's exact/interval code and with nmelib (mpmath + QBAF-Py);
the largest deviation from the stored margins is 1.1e-15. The notebook has 6 code cells and 0 errors.

## T6 worker (2026-10-05): the critic's review addressed

Input: `REVIEW.md` (T6 critic, 2026-10-04: 29 accept, 12 revise, 3 drop). Every "revise" item is addressed below and
every "drop" item is removed. KC's `\KC{...}` text and the six red TO CHECK notes are unchanged (checked against the
reviewed version, commit `da7ea10`, in `nme-nb/claude/T6_worker.ipynb` §0). Where the critic suggested a note for a
TO CHECK, it is next to the note as `\claude{T6 critic: ...}`. Nothing was pasted into Overleaf.

**Result.** 41 blocks (P19, P20 and P29 removed; the other numbers are kept), 55 parts. The preview has 39 pages,
the only LaTeX error is the snapshot's own Table 1 "missing \item", there are no undefined or multiply defined labels,
and 47 of 47 probed orange spans are found in the PDF text (the 8 unprobed parts are unchanged since R1, except
P1 part 4, found by hand).

**Evidence.** `nme-nb/claude/T6_worker.ipynb` (12 code cells, 0 errors; built by `t6_worker_make_nb.py`, checks in
`t6_worker_checks.py`, results in `findings/T6_worker_checks.json`). Two evaluators: the critic's `t6_critic_lib`
(exact rationals or 60-digit intervals) and `nmelib.certify_*` (mpmath at 60 digits and QBAF-Py). All 76 witnesses
cited in the revised `proposals.tex` certify with both; the largest deviation from the stored margins is 1.1e-15.

### Revise items

| block | what the critic asked | what changed | re-checked |
|---|---|---|---|
| P1 | (a) "impossibility result" overstates Prop 10; (b) costs go stale; (c) T3 did more than searches; (d) the placeholders must go | (a) "a monotonicity result for sum-based semantics on QBAGs of depth two"; (b) costs re-run: about USD 360 in 17 sessions, as of 5 October 2026 (USD 11 in September, USD 350 in October); (c) "(the missing examples and their proofs)"; (d) **not done**: the "[Claude to fill in …]" placeholders are inside KC's `\KC{}` paragraph, so KC deletes them on accepting (now in INDEX.md, "check first") | `costs/COSTS.md` (T3 is 47% of October) |
| P11 | One sentence in the main text; kinks to the appendix; "We read Def 3.1 as requiring …" adds a condition | P11 is now the one sentence (derivative-free reading, pointing to Prop `df-equivalence`). The kink observation is a new Remark `rem:kinks` after Prop `df-equivalence` (P33). The "We read …" sentence is gone; whether Def 3.1 should require the contributions to exist is in INDEX.md for the authors | Fig 10 (EBT): tie at s = 0.479652, Ctrb +3.03e-4 → −2.29e-3, positive on the left and negative on the right on a 201-point grid; Fig 6: Δ′ = −1/10 on [0, 0.8), 7/10 on (0.8, 1], no contribution at 0.8 (exact); K1 under SD-DFQuAD: −5/968 and 65/484 (backs "SD-DFQuAD") |
| P12 | (a) (ii) in two lines via P33; (b) the note on (i), its example and Fig 23 are for the authors; (c) "so the figure is right" contradicts P14 | (a) The proof of (ii) keeps the sentence on why it is not "by definition", then concludes from Prop `df-equivalence`. (b) The note is now headed "For the authors, not for the final paper"; its example values stay, because KC asked for them in R1; "Only the fixed proof below is meant for the paper." Fig 23 is removed from the preview (see P43). (c) "the figure's choice of s* is right". Critic's note next to the TO CHECK on (ii) | f(q) = ¼(1−q)(0.3+0.7q)² agrees with the DFQuAD evaluator (exact), maximum 10/189 at 11/21, all nine differences as printed; 44 strong effects on 500 random graphs, all 44 with contribution differences of both signs (exact) |
| P13 | Simpler replacement sentence | "… a strong pseudo-nonmonotonic effect when the second topic's (constant) FS lies strictly between the initial topic's FS at a turning point and its FS on either side of it (cf. Figure 3)." ("vise versa" disappears with the replaced span) | — (wording) |
| P16 | The authors' Prop 4.1 holds with 𝓡 outgoing, modular semantics and x ≠ t; prefer repairing it (Option 1); use one version | **Option 1.** Proposed statement: "Nonmonotonic effects with x ≠ t do not occur in consistent-polarity QBAGs, given any modular semantics that satisfies monotonicity and under which every argument without attackers and supporters retains its IS as its FS. If, in addition, the FS of every argument is non-decreasing in its own IS (as under the five semantics), they do not occur at all." (the "in addition" clause is T2_C2 §6.6's Option B and covers x = t). Proof: Prop `principle-based` (P35, now in full). If 𝓡 stays as printed, the version of Prop `polarity-monotone` is named as the fallback (one sentence), so one version goes into the paper. Critic's note next to the TO CHECK | 197,175 FS curves on 1,200 random consistent-polarity DAGs, five semantics, all pairs including x = t: 0 non-monotone |
| P17 | Shorten; with Option 1, one sentence each for "modular" (CE2) and "x ≠ t" (CE3) | The remark has three sentences: printed 𝓡 → vacuous; with outgoing 𝓡, a non-modular semantics (CE2) and x = t (CE3) break it. Item (b) of R1 (the "only parent" reading, CE1) is gone, as the paper has no such reading; CE1 stays in T2_C2 §6.3 | CE2: aggregates of t exactly 1, 1/2, 1, FS 0.682, 0.589, 0.682; CE3: 13/16, 1, 15/16 (exact); CE3 non-monotone only for t = x (2,908 curves), never for t ≠ x |
| P18 | "at most 4.7e-3" is a search optimum; keep two or three sentences, the QE criterion to the appendix | Three sentences after the question: minimal sizes; depth-2 cancellation and no QE analogue of Fig 1; on Fig 4's topology QE has an effect only for some IS (Prop `qe-fig4`), and "in the best case we found" it rises and falls back by 4.7e-3. The criterion and the 4-argument closed form are no longer in the main text (they are in Prop `qe-fig4` and the caption of preview Fig 20). The proved bound 1.2e-2 (T4_D3 F4(b)) is not quoted in the paper, since its proof is not in the proposals; it is in INDEX.md | DE optimum 4.6926e-3 (`T4D3-QE-fig4topo-NM-max`, exact); 20,000 random IS: at most 3.8e-3; F4(b)'s bound 0.012139 recomputed |
| P25 | (a) coverage overstated; (b) "maxima"; (c) "hundreds of arguments" unsupported; (d) Table 1's order; (e) three sentences, numbers in an appendix table | Three sentences: depth (defined in Prop `depth-bounds`); the extremes DFQuAD 1 vs EB 0.020, and 0.58 vs 3.3e-4 attack-only ("one to three orders of magnitude"); bounded under SD-DFQuAD/EBT, not under QE/EB. All numbers moved to a new appendix Table `table:depths` (in P39), columns in Table 1's order, caption with the actual search coverage and "lower bound" wording; "hundreds of arguments" dropped | All 20 values = the certified margins of their witnesses to 3 significant digits (exact or interval); EBT bound 0.32994 at w = 0.3904; DFQuAD/EB(T) ratios 10^1.3 to 10^3.2 |
| P35 | With Option 1, write out Prop `principle-based` in full | Full proof: (a) Φ monotone in each parent's strength (fresh sources + conditions (iii)/(iv)); (b) replacing σᵃ(x) by σᵇ(x) does not decrease Φ (x's ancestors plus a single child γ); (c) induction over z ≠ x. Then "Proof of Prop 4.1 (as proposed)", including x = t. Counterexamples reduced to CE2 (a) and CE3 (b), each with its proof | As P16 and P17; proof checked line by line against T2_C2 §6.4 (Lemmas A, B, Thm T2) |
| P36 | Replace the computer-assisted step by the short human argument; drop the two "earlier supplementary write-up" sentences; keep the necessity examples | Remark `nm-min-size`: difference quotients of the FS along paths (secant slopes of ι^e in [0, 1/4]); with x attacking t the other terms sum to at most 2·¼ + 1/16 < 1; otherwise the sum is λ_a(1−λ_b), λ_b(1−λ_a) or λ_a + λ_b − λ_aλ_b ≥ 0. Both history sentences removed; the necessity paragraph keeps all examples, the asymmetric-h one now stated directly (h = z²/(1+z²) above 0, z/(1+z) below; FS of t 0.5, 0.419, 0.5) | All 543 attack-only DAGs on four labelled arguments: 43 with both parities, 37 in case 1 (≤ 3 other paths, sum ≤ 9/16), 6 in case 2 with exactly the three printed polynomials, none in neither; EB screen 64,500 random-IS curves, 0 non-monotone; ∂ι^e/∂α ≤ 0.25; the 5-argument witness certifies (1.80e-4); SUM-asym exact: 1/2, 106151809/253118938, 1/2 |
| P38 | Drop "Part (i) generalises the criterion of the earlier supplementary write-up …" | Dropped | — |
| P43 | Caption "IS that maximise the effect" is a search result; Fig 23 is for the authors, do not paste | Caption: the drawn IS give 4.65e-3 (exact), and "the largest effect we found on this topology, by a heuristic search over the five IS, is 4.69e-3". Fig 23 (`fig:p32-construction`) removed from the preview; its TikZ stays in `findings/R1_figures.tex`, its plots in `findings/fig/R1_P32_choices_*.pdf`; the two PDFs are no longer in `proposals/figures/` (nothing to upload) | Drawn IS: FS of t 0.452489 at s = 0 and 1, 0.457143 at s = 0.51938 (peak), exact |

### Drop items

* **P19** (explicit attack-only strong witness): removed. Fig 3, fixed by P14, is this witness.
* **P20** (why positive results do not transfer): removed.
* **P29** (optional alternative to Fig 11): removed, with its label `fig:support-only-qe-alt`; `figures/T3B3_SOMT_QE_optional.pdf`
  is no longer in the upload folder (it stays in `findings/fig/`).

### Accept items, small changes made

* P3: the `%% Old:` comments now cite P23 and P21 (they said P22 and P20).
* P5, P21, P23, P44: the critic's findings next to the red TO CHECK, as `\claude{T6 critic: ...}`. For P21 and P23
  the critic's random tests were repeated on a smaller scale with a third, minimal exact DFQuAD evaluator: 400
  support-only DAGs (closed form exact, 0 of 5,244 topic pairs with two sign changes) and 400 attack-only or
  support-only multitrees (all 2,155 FS curves affine).
* P31: the caption's second sentence now starts "For the authors:".

### Not changed (accept items with optional suggestions, left to the authors)

* P14: "never exceeds 0.022" could be "0.0212".
* P24: could move to the appendix.
* P32: the EBT figure could be dropped (the EB figure covers EBT).
* P39: the sharper EBT bound 0.1324 (T4_D3 Prop U.4).
* P42: could be trimmed if space is tight.
* The 20 problems in the existing text that no proposal covers (REVIEW.md §3) were not turned into proposals.

### For KC (KC's own text, not changed)

* Disclaimer (`\KC`): "Claude Opus 5.5 was used to [supplementary results]": the September sessions ran on Claude
  Opus 5 (`costs/COSTS.md`), so "Claude (Opus 5 in September, Opus 5.5 from October)". The "Then …" placeholder is
  still open, and the four "[Claude to fill in …]" placeholders must be deleted when P1 is accepted.
* P41 (the moved paragraph, `\KC`): "removing an attack/support edge **to** a graph" should be "from"; "always" holds
  only under the principle's precondition.
* The P16 TO CHECK was written for the R1 version of P16. Its sentence "the replacement below does not depend on 𝓡,
  while the principle-based alternative needs the outgoing edges" now describes the fallback and the main proposal
  the other way round; the critic's note next to it says so.
