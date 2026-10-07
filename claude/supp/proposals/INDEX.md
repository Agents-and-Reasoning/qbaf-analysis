# T5 proposals: index

Written by Claude (task T5), 2026-10-03. Proposals only: the authors decide. On 2026-10-05 KC uploaded the R2 preview to
Overleaf as `main.tex` (see "Overleaf sync" below).

* `proposals.tex`: 50 blocks (P1 to P53; P40–P44 added in revision R1; P19, P20 and P29 removed in T6; P45–P50 added in
  R2; P51, KC's own edits in Overleaf, at the Overleaf sync; P52, P53 added in R3), one per change, in `main.tex` order. Each block gives its status, source findings, location (anchor in the snapshot's
  `main.tex`), kind, and the witnesses it relies on.
* `REVIEW.md`: the T6 critic's review (2026-10-04); `CHANGELOG.md`: what the T6 worker changed in response (2026-10-05),
  and the clean version R2 (2026-10-05).
* `apply_proposals.py`: applies all blocks to a copy of the snapshot (`preview/main.tex`) and, with `--compile`,
  builds `preview/main.pdf` (MiKTeX) and checks it. It fails if an anchor is missing or not unique, if two edits
  overlap, if a block is out of order, or if a part has no marking (orange, `\KC`, or a red TO CHECK).
* `preview/main.pdf`: the draft with all proposals applied, 38 pages after R2, 39 after R5 (the snapshot builds to 19). Every addition is
  orange, KC's own changes are OrangeRed (`\KC`), and the one open point is red (TO CHECK, start of the appendix). Since R2,
  replacements are applied in place; `preview/main.tex` keeps each replaced piece of the draft as a comment
  `% OLD (P<k>): ...`.
  Numbers of propositions and figures shift in the preview; the table below uses the **snapshot's** numbers and labels.
* `figures/`: the plot PDFs that the new figures include (P31, P32, and P43 since R1); see "Pasting into Overleaf".
* `recertification.json`, `notebook_reruns.json`, `apply_report.json`: the checks below.

Snapshot: `nme-supp/overleaf-snapshot/` (checked identical to a fresh Overleaf download on 2026-10-02, 21:17). Its
`main.tex` is the authors' draft of 2026-10-01, the base of every block. The Overleaf download after KC's upload is
`overleaf-snapshot/2026-10-05/main.tex`.

## Revision R5 (2026-10-07, from the Lean sessions L7 and L8)

KC: "Add those to proposals. Also those held back - everything is I think in the appendix so we'll select what we don't
need." R4 was never uploaded, so R5 contains it; upload R5 instead. The held-back proposals O1 and O2 (`pending.tex`,
now removed) are in `proposals.tex`. All four changes are checked in Lean (branch `claude/lean` of Lean-QBAFs). Where
R5 replaces Claude's text that is already in Overleaf, the old text stays as `% OLD (P<k>, R5): ...`.

| block | where | change | Lean |
|---|---|---|---|
| P38, P24 | statement of `prop:mt-shape`; its summary in §4.2 | (O1) in every multitree-like QBAG the two paths have the same polarity (the proof already shows it); the attack-only parity of lengths is an instance | `prop_mt_shape_polarity` (L7) |
| P39 | proof of `prop:depth-bounds`(iii) | (O2) a full proof instead of the sketch: start from a strong effect (Figs `fig:support-only-qe`, `fig:support-only-eb`), add `k` copies of each topic and a new topic; no sources, no unchecked gadgets | `prop_depth_bounds_iii` (L7) |
| P38, P24 | after the proof of `prop:eb6`; the citation in §4.2 | strong effects on the topology of Fig 6 under SD-DFQuAD, (w, w', p, q) = (0.7, 0.3, 1, 0), and QE, (0.4, 0.6, 0.2, 0.8); the main text claimed them citing `prop:eb6`, which showed only DFQuAD's | `prop_eb6_strong_examples` (L8) |
| P44 | KC's red TO CHECK note | Claude's sentence after KC's: `prop:qe-fig4`, `prop:mt-shape`, `prop:eb6` (with the new examples) and `prop:depth-bounds` move to the checked list; still not in Lean: the QE examples after `prop:depth2`, the lower bounds in `rem:nm-min-size`, the DFQuAD criterion after the proof of `prop:eb6`, Table `table:depths` | L7, L8 |

Against the R3 `preview/main.tex` that KC uploaded (commit `e7075b6`; KC said that Overleaf had not changed since),
the preview differs in six of its lines (P24, now three lines; P44; `rem:kinks` from R4; `prop:mt-shape`; the sentence after
`prop:eb6`; the proof of `prop:depth-bounds`), plus five OLD comment lines. 39 pages (the longer proof of (iii)). Log:
`CHANGELOG.md`, R5.

## Revision R4 (2026-10-07, the Lean sentence after L3–L6)

At KC's go-ahead, Claude's orange sentence after KC's TO CHECK sentence (P44) now says what the Lean formalisation
checks after the sessions L3–L6: everything listed holds as stated (effects with contributions under all five
semantics), and `prop:df-equivalence`, `prop:incoming-R` (with the values in its proof and the last sentence of the
appendix) and `rem:kinks` move to the checked list. Still not in Lean: the QE examples after `prop:depth2`,
`prop:qe-fig4`, `prop:mt-shape`, `prop:eb6`, the lower bounds in `rem:nm-min-size`, `prop:depth-bounds`(ii), (iii),
Table `table:depths`. KC's sentence is unchanged; the R3 sentence stays in the block as `% OLD (P44, R4)`. After L6, and
before KC's upload, `rem:kinks` (P33) also gained an example for SD-DFQuAD, which it names but did not illustrate (the
QBAG of `fig:tree-like-dfquad`, proved in Lean). Overleaf had not changed since the R3 upload (KC), and the R4 preview
differs from the uploaded R3 in these two lines only. Log: `CHANGELOG.md`, R4.

## Revision R3 (2026-10-06, fixes from the Lean pilot)

At KC's go-ahead, the findings of the Lean pilot (Lean-QBAFs, branch `claude/lean`, `QBAFs/NME/README.md`, "Findings
for the paper") go into the proposals, and the red TO CHECK note says what Lean checks. KC's sentence in the note is
unchanged (KC has still not checked these results); Claude's sentence after it is orange. The Disclaimer is unchanged:
Lean costs are not mentioned in the paper (KC's decision). Seven places change against Overleaf (2026-10-05 download):

| block | where | change |
|---|---|---|
| P52 (new) | §2, "A gradual semantics σ updates IS to FS" | adds "[in 𝕀]"; the proofs of Prop 3.2(i), `prop:principle-based` and `prop:depth2` use it |
| P53 (new) | §4.2, the corollary | `\label{cor:pnm-attackonly}`, with a `% Claude:` comment (a label cannot be orange); the Lean statements cite results by label |
| P44 | appendix, red TO CHECK note | after KC's sentence: what the Lean pilot checks, and what it does not yet |
| P34 | `prop:polarity-monotone` | its hypotheses hold for strengths in 𝕀 and the aggregates of such strengths (for DFQuAD, Linear(1) is non-decreasing in the IS only for aggregates in [-1, 1]) |
| P36 | proof of `prop:depth2` | why u ≥ 0: final strengths lie in 𝕀 |
| P39 | `prop:depth-bounds`, statement and proof | sup and inf instead of max and min (no continuity needed); the proof treats t = x (f_x is non-decreasing, so D = 0); the replaced text is kept as `% OLD (P39, R3)` comments |

`apply_proposals.py` and `nme-nb/claude/r2_checks.py` accept a block of kind `label` whose part is only
`\label{...} % Claude: ...`. The preview builds as before (38 pages, only the draft's own Table 1 error, no undefined or
multiply defined labels, 55/55 probed orange spans in the PDF); `preview/main.tex` now differs from the Overleaf download
in exactly these seven places, until they are made in Overleaf.

## Overleaf sync (2026-10-05)

KC uploaded `preview/main.tex` (R2) to Overleaf as `main.tex`; the 12 figure PDFs were already there. KC then edited two
places in Overleaf: KC was added as an author (running head and author list, with ORCID, e-mail and address), and in the
Disclaimer "[Tim to fill in as regards copilot and what it did?]" became "AI \KC{Tim -- fill in as regards copilot and
what it did?}" and "Then ..." was deleted. KC's download is `overleaf-snapshot/2026-10-05/main.tex`.

* The new block P51 mirrors these edits verbatim. Its kind is `overleaf` and its status AUTHORS: it is the authors' text,
  not a proposal, so it carries no marking and leaves no `% OLD` comment (`apply_proposals.py` allows exactly this kind).
* `apply_proposals.py` now reports whether `preview/main.tex` equals the newest Overleaf download: **identical** (byte
  for byte, line endings aside). The preview builds as before: 38 pages, only the draft's own Table 1 error, no undefined
  or multiply defined labels, 54/54 probed orange spans in the PDF.
* `nme-nb/claude/R2_checks.ipynb` re-run: the marking check (§1) counts P51's differences apart, and its new §5 checks
  that the preview equals the Overleaf download.
* For the authors (not changed, since Overleaf is now the master): the running head reads "Kampik, {\v{C}yras} Ganguly,
  and Naudot" (no comma after Čyras), and it lists Čyras second while the author list has Čyras fourth.
* From now on, Overleaf is the authors' working copy. A later revision either starts from a fresh download (new anchors)
  or keeps this base, mirrors any Overleaf edits as `overleaf` blocks, and must again equal the newest download before
  `main.tex` is uploaded whole.

## Revision R2 (2026-10-05, a clean version after KC's decisions)

KC decided: 𝓡(x) is the set of **outgoing** edges (so Prop 4.1 keeps T6's repair, Option 1), with notes on the change in
footnotes and in a separate appendix part on what incoming edges would give (P48); replacements **in place**, old text as
LaTeX comments; KC's four red TO CHECK notes **merged** into one at the start of the appendix (P44); the optional
material stays; the Disclaimer's placeholders filled and its model name fixed; small fixes to the draft where no
proposal existed (REVIEW.md §3; new blocks P45–P47, P49, P50). The critic's notes and the notes "for the authors" are
no longer in the paper. Details in `CHANGELOG.md` (R2). Checks: `nme-nb/claude/R2_checks.ipynb` (its §1 shows that every
difference between the snapshot and the preview is marked, and that every dropped piece of the draft is kept in an
`% OLD` comment).

## Revision T6 (2026-10-05, after the critic's review)

The T6 critic (`REVIEW.md`) gave 29 accept, 12 revise, 3 drop. The T6 worker addressed every "revise" item, removed
P19, P20 and P29, and added the critic's findings next to the red TO CHECK notes (as `\claude{T6 critic: ...}`).
`\KC` text and the TO CHECK notes are unchanged. Details, with the evidence for each change, are in `CHANGELOG.md`;
the checks are in `nme-nb/claude/T6_worker.ipynb` (12 code cells, 0 errors) and `findings/T6_worker_checks.json`.

The main changes: Prop 4.1 is now **repaired** rather than replaced (P16, P35: the authors' statement with "modular",
"sources keep their IS" and x ≠ t, proved from the principle; the 𝓡-independent version is the fallback if 𝓡 stays
incoming); P18 and P25 are three sentences each, with the numbers of P25 in a new appendix table (`table:depths`,
P39); "at most 4.7·10⁻³" is now "in the best case we found"; the computer-assisted step of the EB minimal-size
remark is a short proof (P36); history sentences about the earlier write-up are gone (P36, P38); P11 is one sentence
(its kinks moved to the appendix, P33); the P12 note is marked as for the authors, and Fig 23 is no longer in the
preview.

## Revision R1 (2026-10-04, KC's feedback on the preview)

Markings: KC's own changes are wrapped in the authors' `\KC{...}` (OrangeRed, in brackets); points still to be verified
by the authors carry a red `\textcolor{red}{TO CHECK: ...}`. New blocks P40–P44. The preview now has 39 pages.
Preview numbers below (Prop 4.7, Remark 4.3, …) refer to `preview/main.pdf`.

| item | what was asked | what changed |
|---|---|---|
| 1 | Rename Preface to Disclaimer | P1, new part 1: `\section*{\KC{Disclaimer}}` |
| 2 | Add the costs to the disclaimer | P1, new last part (orange): total cost at API list prices, from `costs/COSTS.md` |
| 3 | What to upload from `figures/`, and why | Answered below ("Pasting into Overleaf") |
| 4 | P5: red TO CHECK (outgoing vs incoming edges) | P5: red TO CHECK before the note; "outgoing edges" in italics |
| 5 | Names for the Preliminaries notations | New P40 (names for G←τ(x)=s, G_τ′, G∖{(x,y)}); 𝓡's name ("outgoing edges") is in P5 |
| 6 | Move "Intuitively, …" before Principle 1, as KC's change | New P41 (`\KC{...}` before the principle; old paragraph removed, `% KC:` comment left) |
| 7 | A similar intuition before Def 3.1 | New P42 (orange) |
| 8 | P12: a)–e) | P12 rewritten: explicit example with values and a new appendix figure (Fig 23 in the preview, P43); the draft's proof is kept, with four local fixes instead of a replacement; f is the map q ↦ FS of t at IS q; σ(t)−σ(t′) spelled out per case; the proof of (ii) now says why it is not "by definition" |
| 9 | P16: explain; red TO CHECK on 𝓡 | P16: red TO CHECK on the definition of 𝓡; P17: Remark 4.3 rewritten as a list (a)–(d), one item per reading |
| 10 | P18: draw the graphs in the appendix | New P43: Figs 20–22 in the preview (3-argument DFQuAD/SD/EBT; QE and EB with 4 and 5 arguments; QE on Fig 4's topology); P18 points to them. Notebook `nme-nb/claude/R1_figures.ipynb` |
| 11 | Prop 4.7: TO CHECK, KC could not check, needs Lean | P21: red TO CHECK after the proposition |
| 12 | Prop 4.9: what is affine; TO CHECK | P23: "affine" defined in the statement, a plain-words paragraph after it, red TO CHECK |
| 13 | (follow-up) Prop 3.2(ii): TO CHECK as for 11; KC checked nothing in the appendix except Lemma 5.4, all would need Lean | P12: red TO CHECK after the proof of (ii) (p. 10); new P44: red TO CHECK at the start of the appendix (p. 21) |

The R1 figures: `R1_figures.ipynb` (7 code cells, 0 errors) re-certifies all seven P18 witnesses with
`nmelib.certify_nm` (mpmath at 60 digits and QBAF-Py; smallest margin 1.8e-4, EB attack-only) and checks the P12
example exactly with sympy (f(q) = (1−q)(0.3+0.7q)²/4, maximum 10/189 at 11/21; the formula agrees with nmelib to
2e-18). TikZ in `findings/R1_figures.tex`, checks in `findings/R1_checks.json`.

## Checks done in T5

* **Witnesses:** all 732 records of T1-T4 re-certified (`nme-nb/claude/t5_recertify.py`, notebook
  `nme-nb/claude/T5_recertify.ipynb`): mpmath at 60 digits and QBAF-Py, both margins > 0 in all 732. They agree with
  the stored margins to 1.1e-16. Smallest margin: 3.6e-6 (a structural T3 record, not cited); none below 1e-6. The 80
  distinct witnesses cited in `proposals.tex` (135 citations) all exist and are certified; the smallest cited margin
  is 4.1e-5 (`T4D2-EB-MT-weak-cor15`, the earlier write-up's own example, cited in P24 for comparison).
* **Notebooks:** all ten T* notebooks re-run headless (kernel `nme`): 194 code cells, 0 errors. They regenerate their
  witness files and figures: identical apart from QBAF-Py float noise (≤ 2.2e-16), the record order of
  `T2_witnesses.json`, and PDF creation dates. The committed versions were kept.
* **Preview build:** the only LaTeX error is the snapshot's own "missing \item" at Table 1 (the original build has it
  too). No undefined references, no multiply defined labels. In the PDF text, 44 of the 48 orange parts were found
  automatically, and the other 4 (P1 part 3, P2, P6, P8) were checked on the rendered pages; the 6 new or replaced
  figures carry the "[Claude]" caption prefix.

## Checks done in T6 (worker)

`nme-nb/claude/T6_worker.ipynb` (12 code cells, 0 errors; `t6_worker_checks.py`, results in
`findings/T6_worker_checks.json`):
* `\KC` text and the red TO CHECK notes are byte-identical to the version the critic reviewed (`da7ea10`).
* All 76 witnesses cited in the revised `proposals.tex` certify with the critic's exact/interval code and with
  `nmelib` (mpmath + QBAF-Py); largest deviation from the stored margins 1.1e-15; smallest cited margin 4.1e-5
  (`T4D2-EB-MT-weak-cor15`, cited in P24 for comparison).
* Every number changed or moved in T6 (P1 costs, P12 example, `rem:kinks`, Table `table:depths`, P18/P43 on Fig 4's
  topology, P35 counterexamples, P36's asymmetric example) recomputed; the new proofs tested: Prop `principle-based`
  on 197,175 FS curves (five semantics, random consistent-polarity DAGs, including x = t), 0 non-monotone; the EB
  attack-only lower bound on all 543 attack-only DAGs with four labelled arguments (both cases of the proof, the three
  printed polynomials) plus 64,500 random-IS curves under EB, 0 non-monotone.
* Preview: 41 blocks, 55 parts, 39 pages; only the snapshot's own Table 1 error; no undefined or multiply defined
  labels; 47 of 47 probed orange spans found in the PDF text.

## Priorities

* **A**: fixes an error, a false statement, a wrong figure or a missing proof, or fills a "???", "TODO" or
  "[Claude to fill in]" in the draft.
* **B**: a new result or clarification that supports what the draft already claims.
* **C**: optional. This includes the earlier supplementary results (Props 4, 10, 12, 14 and the magnitudes
  of the 2026-09-20 write-up; its Remark 7 was P20, dropped in T6) as short proposals.

## Index

Location = section, snapshot line, label or anchor. Kinds: *insert*; *note* (an orange "Replace … by: …", with the
old text kept); *replace* (old text quoted in a `%% Old:` comment; used for floats, TikZ labels and TODO placeholders);
*new figure*; *new appendix item*.

| id | location | kind | summary | status | source | prio | check first |
|---|---|---|---|---|---|---|---|
| P1 | Preface, l.174–177 | `\KC` rename + in place (5 spans) + insert | R1: Preface renamed Disclaimer (`\KC`). R2: the four "[Claude to fill in]" placeholders replaced in place by the fill-ins (content of the drafts; what Claude did); "Claude Opus 5.5" → "Claude [Opus 5 (September 2026) and Opus 5.5 (October 2026)]"; compute costs (as of 5 October 2026) | EDITORIAL | plan/README.md, T1–T4, costs/COSTS.md | A | That the description of your own two drafts is right. "[Tim to fill in]" and "Then ..." are left for you and Tim (KC edited both in Overleaf: P51). Re-run `costs/session_costs.py` before submission. |
| P2 | §1, l.232 | in place | "to then [show] that"; second "(a.iii)" → "(a.iv)" | EDITORIAL | T1_audit §3.8 | A | – |
| P3 | §1, Table 1, l.239 | replace | The 7 DFQuAD "???" cells: 5 crosses (weak AOMT/SOMT, strong SO/AOMT/SOMT), 2 ticks (strong CP/MT, Fig 6); orange caption sentence (R2: for readers, it names the two propositions behind the crosses) | PROVED / CERTIFIED | T3_B3 §2, T3_table1.tex, T1_audit §4 | A | Read the two DFQuAD proofs (P37) behind the crosses. |
| P4 | §1, l.282 | insert | One sentence: the DFQuAD exceptions of Table 1 | PROVED | T1_audit §4, T3_B1 §1 | B | – |
| P5 | §2, l.301 (def. of 𝓡) | in place + footnote | R2 (KC's decision): 𝓡(x) is the set of outgoing edges, as in [20]. Footnote: the earlier draft had incoming edges, with which Principle 1 is vacuous; Prop `incoming-R` (P48) says what that would mean. The TO CHECK and the critic's note are gone | PROVED | T2_C2 §6.1–6.2 | A | – |
| P6 | §2, l.304 | in place | Misplaced brace in the definition of G ∖ {(x,y)}; R2: with P40's name for it | EDITORIAL | found in T5 | A | – |
| P52 | §2, l.308 (R3) | insert | "updates IS to FS [in 𝕀]": final strengths lie in 𝕀 (the Lean pilot's `FSInI`, used by the proofs of Prop 3.2(i), `prop:principle-based`, `prop:depth2`) | EDITORIAL | Lean pilot README | A | – |
| P7 | §2, Principle 1 (l.359–369) | in place | R2: the principle corrected in place ("semantics", τ(y) ≤ τ′(y), G ∖ {(y,x)}, G instead of 𝒢), and one sentence: the precondition says that x is the only argument that y attacks or supports | PROVED / EDITORIAL | T2_C2 §6.6, REVIEW §3.7 | A | – |
| P8 | §2, l.374 ("TODO: expand?") | replaces the TODO | All five semantics satisfy monotonicity; [20] covers DFQuAD and QE; proof P34 | PROVED | T2_C2 §6.5 | A | – |
| P9 | §2, l.382 (Ctrb) | in place | Set braces {x₁, …, xₙ}; "f is a composition …" → what f_t is (composition along all paths into t); contribution 0 without a path | EDITORIAL | T2_C1 §1, REVIEW §3.8 | B | – |
| P10 | §3, l.392 | in place | "counter-examples only for DFQuAD" → mostly DFQuAD in the main text, all five in the appendix | EDITORIAL | T1_audit §3.8 | A | – |
| P11 | §3, after Def 3.1 (l.406) | insert | T6: one sentence: for the five semantics, Def 3.1 can be stated without derivatives (P33). The kinks are now Remark `rem:kinks` in the appendix (P33) | PROVED | T2_C1 §2–3 | B | Whether Def 3.1 should say that the contributions must exist (one-sided at the end points of 𝕀); T6 dropped the sentence that read this into it. |
| P12 | §3, proof of Prop 3.2 (l.437–464) | in place + replaces TODO | R2: the four fixes applied in the proof (r′; "by Lemma `turn`"; s* chosen strictly between, with f(q); G → G′ in the last display; in case (a) the effect is for x, t′, t); the cases relabelled (a), (b), as they clashed with the items (i), (ii); proof of (ii) (says why it is not "by definition", concludes from Prop `df-equivalence`); converse of (ii) false (Fig 5). Why the draft's step τ′(t′) := r′ fails (r′ is an IS; the peak value gives equality) is no longer in the paper: T2_C1 §4, example in `findings/R1_checks.json`. KC's TO CHECK on (ii) is in P44 | PROVED; one step of the draft proof REFUTED | T2_C1 §4–6, R1_figures | A | The fixed proof. |
| P13 | §3, l.466–468 | in place | "strong [pseudo-nonmonotonic] effect"; "the second topic's [(constant) FS lies strictly between the initial topic's FS at a turning point and its FS on either side of it]"; "exist" → "exists" | EDITORIAL | T2_C1 §7.4, REVIEW §3.11 | A | – |
| P14 | §3, Fig 3 (`fig:construction`, l.476–496) | in place (2 labels) + insert | t (0.2): 0.15 → (0.5): 0.05; d's FS 0.05 → 0.25; caption names DFQuAD. As printed, the figure has no strong effect (the plot was made with τ(t) = 0.5; with 0.2 the FS of t never exceeds 0.022 < 0.03) | PROVED / CERTIFIED | T1_audit §3.2, T2_C1 §4.4 | A | That the plot, not the labels, is what you intended. |
| P15 | §4.1, l.518–520 | in place | [20, Prop 7] and [17, Prop 4] cover only unique paths (edge attributions); "If a topic cannot reach each a contributor" → "If the contributor cannot reach the topic" | EDITORIAL | T2_C2 §7, §6.6.5 | A | [17] was read in arXiv:2507.11323v1 (the KR PDF returned 403); check its numbering in the KR version. |
| P16 | §4.1, Prop 4.1 (`prop:no-nmn-consistent-polarity`, l.524–527) | in place + footnote + replaces TODO | R2: the authors' statement with orange insertions (for x ≠ t; modular; sources keep their IS; for all x, t if the FS is non-decreasing in its own IS, as for the five semantics); footnote: what changed, and that with incoming edges it would hold for the five semantics but not as stated (Prop `incoming-R`). Proof in P35 (fills the TODO). The TO CHECK, the critic's note and the fallback sentence are gone | PROVED; statement as worded REFUTED | T2_C2 §6.4, §6.6, §3–5 | A | Whether Def 3.1 should exclude x = t (then the second sentence can go). |
| P17 | §4.1, Lemma 4.2 (l.533) and after it | in place + insert | Lemma 4.2: "under the hypotheses of Prop 4.1 (for x ≠ t, or for all x, t under its additional hypothesis)"; Remark: a non-modular semantics (CE2) and x = t (CE3) show that monotonicity alone is not enough (R2: the incoming reading moved to P48) | PROVED / CERTIFIED | T2_C2 §6.3–6.4 | A | – |
| P18 | §4.1, after Prop 4.3 (l.546) | insert | T6: three sentences. Minimal sizes (3 for DFQuAD/SD/EBT, 4 for QE/EB, 5 for EB attack-only); depth-2 cancellation (earlier Prop 10, corrected), hence no QE analogue of Fig 1; QE on Fig 4's topology has an effect only for some IS, 4.7·10⁻³ in the best case found. Figures in P43, proofs in P36 | PROVED / CERTIFIED; "best case found" EVIDENCE | T4_D1 §1–3, T4_D2 §1, T4_D3 §4 | C | Whether you want these at all. A proved upper bound on Fig 4's topology, 1.2·10⁻² (T4_D3 Prop F4(b)), is not proposed as text. |
| P53 | §4.2, the corollary (l.584) (R3) | label | `\label{cor:pnm-attackonly}` with a `% Claude:` comment; Lean cites results by label | EDITORIAL | Lean pilot `Statements.lean` | A | – |
| P21 | §4.2, l.595–596 and after Prop 4.5 (l.600) | in place + insert | Replaces "we leave this property for future research" and the tnote: under DFQuAD, no strong PNM in support-only QBAGs (the ranking reverses at most once); closed form for Fig 5 (7/27, 17/27). R2: KC's TO CHECK is in P44 | PROVED | T1_audit §4 C2, T3_B1 §1–2, T3_B3 S2 | A | The proof (P37). |
| P22 | §4.2, l.627 | in place | Lemma 4.2 → Prop 4.1: Fig 5 is not multitree-like, but every support-only QBAG is of consistent polarity | EDITORIAL | T1_audit §1 (topology), found in T5 | A | – |
| P23 | §4.2, after Fig 6 (l.660) | insert | The AOMT/SOMT rows: QE, SD-DFQuAD, EB, EBT via Figs 11–14 and the four new AOMT figures; DFQuAD impossible (affine FS), with "affine" defined and explained; new proposition, proof in P37. R2: KC's TO CHECK is in P44 | PROVED / CERTIFIED | T1_audit §4 C1, T3_B3 S3 | A | The proof (P37). |
| P24 | §4.2, after Fig 6 (l.660) | insert | Shape of multitree examples (both topics reached, neither on the other's path, equal parity in AOMT); on Fig 6's topology EB = EBT have weak but never strong PNM, while DFQuAD/SD/QE have weak PNM for all IS in (0,1) with τ(t) ≠ τ(t′) (earlier Prop 14, generalised) R5: the two paths have the same polarity (all multitree-like QBAGs); the strong effects cite the examples after `prop:eb6` (Lean L7, L8). | PROVED | T3_B1 §3, T4_D2 §3 | C | – |
| P25 | §5, after l.684 | insert | T6: three sentences on magnitudes (depth; DFQuAD 1 vs EB 0.020, attack-only 0.58 vs 3.3·10⁻⁴; bounded under SD-DFQuAD/EBT, not under QE/EB); all numbers in the new Table `table:depths` (P39) | CERTIFIED (lower bounds) / PROVED (bounds) / EVIDENCE (optimality) | T4_D3 §2–6, T4_D1 | C | Framing. Every value except DFQuAD's 1 is a lower bound from a heuristic search; on Fig 4's topology DFQuAD's 0.25 is also a proved maximum (T4_D3 Prop F4(a), not proposed as text). A sharper EBT bound (0.1324) is available (T4_D3 Prop U.4). |
| P44 | Appendix, before l.697 | TO CHECK | R2: one red note, merged from KC's four: KC has not checked part (ii) of Prop 3.2 and its proof, Props 4.7 and 4.9 (preview numbers) and their proofs, or anything in the appendix except Lemma 5.4 (`lem:turn`); all of these would need Lean. The critic's notes (what its independent checks covered) are in REVIEW.md §1 R3: after KC's sentence (unchanged), an orange sentence on what Claude's Lean pilot checks and what it does not yet. R4: that sentence brought up to date after L3–L5. R5: that sentence after L7 and L8 (`prop:qe-fig4`, `prop:mt-shape`, `prop:eb6`, `prop:depth-bounds` checked). | EDITORIAL | KC's request | A | – |
| P26 | Appendix, l.697 | insert | R2: what "set …, then …" means in the appendix proofs (opposite strict signs of the contribution, or of the difference of two); the last part of the appendix (further proofs, the definition of 𝓡) | EDITORIAL | REVIEW §3.17 | A | Only if P33–P39, P48 are kept. |
| P27 | Appendix, proof of Prop 4.5 (l.831–840) | replace TODOs | QE, SD-DFQuAD, EB, EBT items, each with a weak (Ctrb points) and a strong (three points, Δ values) part; DFQuAD item unchanged | CERTIFIED | T3_B3 S4 | A | The EB values are tiny (Δ ≈ 1e-3). Drop the "σ(t) − σ(t′) = …" tails if you prefer the terser style. |
| P28 | Appendix, proof of Prop 4.6 (l.842–852) | replace TODOs | QE, SD-DFQuAD, EB, EBT items (support-only via Figs 11–14, attack-only via the new figures); strong part for DFQuAD/Fig 6 | CERTIFIED | T3_B3 S5 | A | EB attack-only margin 3.3e-4. |
| P30 | Appendix, Fig 12 (l.888) | replace | Label typo "683" → 0.683 | CERTIFIED | T1_audit §1, T3_B3 S7 | A | – |
| P31 | Appendix, Fig 13 (`fig:support-only-eb`, l.911–930) | replace | New graph and plot. The old figure showed Fig 5's graph with its DFQuAD values, and its plot came from a 23-argument QBAG; the new one is a 5-argument EB support-only multitree (minimal size). R2: the caption's note for the authors removed | CERTIFIED | T3_B3 S6, T1_audit §3.1 | A | Upload `figures/T3B3_SOMT_EB.pdf`. Margins are small (weak 2.3e-3, strong 1.1e-3). |
| P32 | Appendix, at "%%%% Attack-only multitree-like" (l.960) | new figure ×4 | AOMT figures for QE, SD-DFQuAD, EB (also EBT), EBT: nothing in the draft backed the AOMT ticks | CERTIFIED | T3_B3 S8 | A | Upload the four `figures/T3B3_AOMT_*.pdf`. The EB figure alone also covers EBT if you want fewer figures. |
| P33 | Appendix, end | new appendix item | Lemma (turns), regularity of the five semantics and derivative-free equivalence (for P11, P12); T6: Remark `rem:kinks` (moved from P11: sign changes at kinks, Figs 6 and 10); R4: an SD-DFQuAD example in `rem:kinks` (Fig 6's QBAG; Lean L6) | PROVED (condensed) / CERTIFIED (Fig 10 kink) | T2_C1 §2–3 | B | The regularity proof is condensed (full proof in T2_C1 §2.1). |
| P34 | Appendix, end | new appendix item | Prop `polarity-monotone` (induction on path polarities; no principle); the five semantics satisfy its hypotheses; the five semantics satisfy monotonicity (for P8, P16, P48). R2: it gives Prop 4.1 and Lemma 4.2 for the five semantics directly, x = t included R3: the hypotheses of `prop:polarity-monotone` are read on strengths in 𝕀 (Lean pilot). | PROVED | T2_C2 §2–6 | A | – |
| P35 | Appendix, end | new appendix item | Prop `principle-based` with a full proof, and the proof of Prop 4.1 as proposed (for P16); counterexamples CE2 (not modular) and CE3 (x = t) (for P17). R2: "with 𝓡 the set of outgoing edges" dropped (it is the definition now) | PROVED / CERTIFIED | T2_C2 §6.3–6.4, §6.6 | A | The proof, steps (a)–(c). |
| P36 | Appendix, end | new appendix item | Depth-2 cancellation (corrected) with proof and necessity of each hypothesis; QE criterion on Fig 4's topology with proof; minimal sizes (for P18). T6: a short proof that EB needs five arguments for attack-only NM (no computer check); no history sentences R3: the proof of `prop:depth2` says why u ≥ 0 (Lean pilot). | PROVED; earlier Prop 10's definition and remark REFUTED as stated | T4_D1 §2–3, T4_D2 §1, T3_B2a §3 | C | – |
| P37 | Appendix, end | new appendix item | Lemma (DFQuAD with one-polarity parents); proofs of the two DFQuAD propositions (for P21, P23) | PROVED | T1_audit §4, T3_B1 §1, T3_B3 S2–S3 | A | – |
| P38 | Appendix, end | new appendix item | Shape of multitree examples (proof); Fig 6 topology under all five semantics (proof) (for P24; T6: no history sentence) R5: `prop:mt-shape` for every multitree-like QBAG (same polarity); strong-effect examples under SD-DFQuAD and QE after `prop:eb6` (Lean L7, L8). | PROVED | T3_B1 §3, T4_D2 §3 | C | – |
| P39 | Appendix, end | new appendix item | Depth: definition, SD ≤ 1/2, EBT < 0.33, QE/EB amplification (sketch); T6: Table `table:depths` with the numbers of P25, in Table 1's order (for P25) R3: sup/inf instead of max/min; the proof treats t = x (Lean pilot). R5: a full proof of (iii) instead of the sketch (the variant Lean proves, L7). | PROVED ((iii) in full since R5); table CERTIFIED (lower bounds) / EVIDENCE (optimality) | T4_D3 §1–6, T4_D1 | C | – |
| P40 | §2, l.302–303 (R1) | insert (2 spans) | Names for the notations of the Preliminaries (G←τ(x)=s, G_τ′); R2: the name for G∖{(x,y)} is in P6 | EDITORIAL | KC's request | A | – |
| P41 | §2, before Principle 1 (l.359) and l.371 (R1) | move (`\KC`) | KC's change: the "Intuitively, Conditions (i) and (ii) …" paragraph moves before the principle ("the principle" → "the principle below"). R2: "edge to a graph" → "edge [from] a graph" (orange inside your `\KC`) | EDITORIAL | KC's request, REVIEW (P41) | A | "Always" holds only under the principle's precondition (REVIEW.md). |
| P42 | §3, before Def 3.1 (l.395) (R1) | insert | Intuition for the three notions of Def 3.1 | EDITORIAL | KC's request | A | That it matches your intended reading. |
| P43 | Appendix, end (R1) | new figure ×3 | Figs 19–21 of the preview (20–22 in R1): graphs and plots of the smallest NM examples and of QE on Fig 4's topology (for P18; T6: Fig 22's caption corrected). R1's Fig 23 (the construction of Prop 3.2(i), for the authors) is no longer in the preview | CERTIFIED | R1_figures.ipynb, T4_D1 §1, T4_D2 §1, T4_D3 §4 | C | Upload the seven `figures/R1_NM*.pdf` if used. |
| P45 | Abstract, l.160–161 (R2) | in place | "a inversion" → "an inversion"; "final strengths" → "final strength" | EDITORIAL | REVIEW §3.2 | A | – |
| P46 | §1, l.195 and l.230 (R2) | in place | "effect describe" → "effects describe"; "have not been studied explicitly so far[, apart from our previous workshop paper (see below)]" | EDITORIAL | REVIEW §3.3–3.4 | A | That this is how you want to credit the workshop paper. |
| P47 | §2, Table 2 (l.323) (R2) | in place | Top aggregation: a_v^max → α_v^max | EDITORIAL | REVIEW §3.6 | A | – |
| P48 | Appendix, end (last part) (R2) | new appendix item | "On the definition of 𝓡": Prop `incoming-R`: with incoming edges, (i) every semantics satisfies monotonicity; (ii) CE1 (EB with a penalty for supports above 1: modular, sources keep their IS, FS non-decreasing in its own IS) has a nonmonotonic effect for x ≠ t in a 3-argument support-only multitree, so Prop 4.1, Prop `principle-based` and Lemma 4.2 would fail as stated; (iii) Prop 4.1 and Lemma 4.2 hold for every semantics with the hypotheses of Prop `polarity-monotone`, so for the five semantics, and Table 1 is unchanged | PROVED / CERTIFIED (`T2C2-CE1`) | T2_C2 §6.1–6.3, §3–5; R2_checks §3 | A | – |
| P49 | Appendix, Figs 9 and 10 (l.797, l.827) (R2) | insert | Captions: the vertical axis is scaled to the curve; the FS of t rises by 1.7·10⁻⁴ and falls back by 1.6·10⁻⁴ (EB), 1.3·10⁻³ and 1.0·10⁻³ (EBT) | CERTIFIED | REVIEW §3.18; R2_checks §2 | B | – |
| P50 | §5, l.678–681 (R2) | in place | "in [consistent-polarity graphs, and hence in] multitree-like graphs"; "argumentation [for] explainable AI"; "rationale" | EDITORIAL | REVIEW §3.19–3.20 | A | – |
| P51 | Running head (l.146), author list (l.156), Disclaimer (l.177) (Overleaf sync) | overleaf (KC's edits, verbatim, unmarked) | KC's own edits in Overleaf after the upload: KC added as an author; "[Tim to fill in …]" → "AI \KC{Tim -- fill in …}"; "Then ..." deleted | AUTHORS | `overleaf-snapshot/2026-10-05/main.tex` | – | The running head: comma after Čyras, and the order of the authors |

Dependencies: P3 → P21, P23 (labels of the two DFQuAD propositions) and P37 (their proofs); P16/P17 → P34/P35;
P11/P12 → P33; P18 → P36, P43; P23 → P32 (figure labels); P24 → P38; P25 → P39 (Prop `depth-bounds`, Table `table:depths`).
P16 → P35 (the proof) and P48 (incoming edges; it uses P34); P5 → P48. P26 mentions P48. If a block is dropped, its
references must go too.

## New labels introduced

`prop:dfquad-support-no-strong`, `prop:dfquad-onepolarity-multitree`, `lemma:dfquad-onepolarity`,
`rem:monotonicity-not-enough`, `lem:turn`, `prop:df-equivalence`, `prop:polarity-monotone`, `lem:five-semantics`,
`prop:five-monotonicity`, `prop:monotonicity-counterexamples`, `prop:principle-based`, `prop:depth2`, `prop:qe-fig4`,
`rem:nm-min-size`, `prop:mt-shape`, `prop:eb6`, `prop:depth-bounds`, `fig:attack-only-multitree-{qe,sddfquad,eb,ebt}`
(and their `fig:graph-…`, `…-plot` sublabels); R1: `fig:nm-min-3`, `fig:nm-min-45`, `fig:nm-qe-fig4` (and their
`fig:graph-…`, `fig:plot-…` sublabels); T6: `rem:kinks`, `table:depths`; R2: `prop:incoming-R`. (Removed in T6: `fig:support-only-qe-alt`, P29;
`fig:p32-construction`, R1's Fig 23.)

## Pasting into Overleaf (a separate, user-approved step)

**Done on 2026-10-05**, in one step instead of block by block: KC replaced Overleaf's `main.tex` by `preview/main.tex`
(R2), after uploading the figure PDFs below (see "Overleaf sync"). The rest of this section is kept as it was.

Through the browser, block by block, each change wrapped as in `proposals.tex`.

**What to upload, and why.** Each new or replaced figure has two halves: the graph is TikZ code inside `main.tex`, but
the plot is a separate PDF (made with matplotlib in a notebook, like the existing `attack_only_dfquad_plot.pdf` etc.),
pulled in with `\includegraphics{<name>.pdf}`. Overleaf compiles only from the files in the project, so each of these PDFs
must be uploaded to the project root (next to `main.tex`) before the block that includes it is pasted; otherwise the
build fails with "File `<name>.pdf' not found". Which files, by block:
* P31 (new Fig 13, EB support-only): `T3B3_SOMT_EB.pdf`;
* P32 (four attack-only multitree figures): `T3B3_AOMT_QE.pdf`, `T3B3_AOMT_SD-DFQuAD.pdf`, `T3B3_AOMT_EB.pdf`, `T3B3_AOMT_EBT.pdf`;
* P43 (R1), only if taken: `R1_NM3_DFQuAD.pdf`, `R1_NM3_SD-DFQuAD.pdf`, `R1_NM3_EBT.pdf`, `R1_NM4_QE.pdf`, `R1_NM4_EB.pdf`,
  `R1_NM5_EB_AO.pdf`, `R1_NM_QE_fig4topo.pdf` (Figs 19–21 of the preview, for P18).

These 12 files are exactly the contents of `figures/` since T6 (the PDFs of the dropped P29 and of R1's Fig 23 were
removed from it; they are still in `findings/fig/`).

Nothing else needs uploading: the `*_delta.pdf` companions in `findings/fig/` are for the authors only, and the snapshot
needs no new packages.

To rebuild the preview: `.venv/Scripts/python nme-supp/proposals/apply_proposals.py --compile` (MiKTeX; the snapshot's
xcolor clash is handled by the README's jobname command).

## Not proposed as text (available in the findings)

* T3_B1: path-count formula and Theorem B (exact weak-PNM criterion for support-only DFQuAD); chain reduction;
  Template (1,1); SD-DFQuAD Möbius bound; EB support-only Prop H; EB attack-only mechanism (Prop E) and the shape
  conjecture; minimal strong-PNM sizes in multitrees (QE 4/4, SD 6/5, EB 5/5, EBT 5/5).
* T3_B2a: minimal weak-PNM sizes (3; 4 in multitrees for QE/SD/DFQuAD), Prop N3 (all 3-argument QBAGs), twin-topic
  Lemma T and its closed-form optima, EB fork criterion; 112 best weak witnesses.
* T3_B2b: the minimal-size theorem for strong PNM in multitrees, the linearisation lemma; 37 strong witnesses
  (several are candidates for smaller or clearer figures, e.g. a 4-argument DFQuAD multitree, 1-decimal IS).
* T4_D1: the full minimal-NM-size table by topology class, Theorem B (exact QE criterion for depth 2), Lemma S,
  Prop FD, the classification of all 4-argument shapes; a 4-argument QE attack-only witness that could replace Fig 7.
* T4_D2: Theorem L (depth-3 attack fans) and Prop L-fail; Props DF6/SD6/QE6 in full (QE's turning point is not
  expressible in radicals).
* T4_D3: the refined EBT caps (0.1324 / 0.0230), Prop F4 (on Fig 4's topology: DFQuAD depth at most 1/4, attained;
  QE depth at most 0.0121, by a two-point lemma and one interval-arithmetic maximisation), per-row weak/strong depth
  tables, `fig/T4_magnitudes.pdf` (panels (a) and (h) still show the EB value 0.013 instead of 0.020; redraw before use).
* T2_C2: counterexample CE1 (a modular semantics that satisfies the principle read as "y is the only parent of x" and
  has NM in a support-only multitree); dropped from the remark after Lemma 4.2 in T6, as the paper has no such reading.
* R1's Fig 23 (the construction of Prop 3.2(i) with three choices of s*, for the authors): TikZ in
  `findings/R1_figures.tex`, plots `findings/fig/R1_P32_choices_full.pdf` and `_zoom.pdf`.
* R1/T6's note for the authors on why the draft's proof of Prop 3.2(i) needed a fix, with the Fig 4 example
  (f(q) = ¼(1−q)(0.3+0.7q)², peak 10/189 at 11/21; σ(t)−σ(t′) for s* = 11/21, 10/189, 0.03): taken out of the paper in R2;
  it is in `findings/T2_C1.md` §4 and `findings/R1_checks.json`, and in `proposals.tex` at commit `ef22345`.
