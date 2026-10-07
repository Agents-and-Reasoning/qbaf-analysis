# NME paper: research plan (temporary, written by Claude)

Goal: bring the earlier Claude results into the journal draft as *proposals*, fill in the
missing results (Table 1 "???" cells, appendix TODOs, missing proofs) and document everything
in notebooks. The paper is written by humans for humans: Claude proposes, the authors decide.

Run the tasks one session at a time, in order. Each `T*.md` has a **Session prompt** to paste
into a fresh Claude Code session started in `C:\Users\kcyra\Desktop\git\Research`.
This folder lives in `nme-supp/plan/` (backed up with the repo). `plan/agents/` holds a backup copy
of the agent definition, whose live copy is `Research/.claude/agents/nme-researcher.md`.

## Status

| Task | What | Status |
|---|---|---|
| T0 | env, kernel, shared lib, agent def, plan | done 2026-10-01 (rename and Overleaf snapshot done by the user, checked 2026-10-02) |
| T1 | notebook audit + journal figures reproduced | done 2026-10-01 (orchestrator-checked; see session log) |
| T2 | proofs: Prop 3.2, Prop 4.1 / Lemma 4.2 | done 2026-10-01 (orchestrator-checked; see session log) |
| T3 | missing results: Table 1 "???" cells, appendix witnesses | done 2026-10-02 (B1, B2a, B2b, B3; B2a's report assembled by the orchestrator in a later session; B3 orchestrator-checked) |
| T4 | generalisations of earlier Claude results + magnitude study | done 2026-10-02 (D1, D2, D3; orchestrator-checked; see session log) |
| T5 | collect everything into orange LaTeX proposals | done 2026-10-03 (39 blocks, preview built; nothing pasted into Overleaf; see session log) |
| R1 | revision of the proposals after KC's feedback on the preview (12 items) | done 2026-10-04 (44 blocks, 39-page preview; see session log) |
| T6 | fresh critic + worker sessions (prompts provided) | done 2026-10-05 (critic: `proposals/REVIEW.md`, 2026-10-04; worker: `proposals/CHANGELOG.md`, 41 blocks, 39-page preview; see session log) |
| R2 | clean version after KC's decisions on T6 (in place, R outgoing, TO CHECKs merged, small fixes) | done 2026-10-05 (47 blocks, 38-page preview; `proposals/CHANGELOG.md`, R2; see session log) |
| Sync | R2 preview uploaded to Overleaf by KC; KC's Overleaf edits mirrored (P51) | done 2026-10-05 (48 blocks; preview = Overleaf download; `proposals/CHANGELOG.md`, Overleaf sync) |
| Copy | nme-supp copied into the co-authors' repo as `claude/supp/`; notebooks self-contained | done 2026-10-05 (from `17861fa`; all notebooks re-executed in a standalone clone; see session log) |
| L0 | Lean tooling: elan, Mathlib cache, Tim's tests, Lean MCP server, version trial (`L0_tooling.md`; pilot plan in `lean_formalisation.html` / `.md`) | done 2026-10-05/06 (step 5 Mathlib v4.34.1 trial run on 2026-10-06 after KC allowed worktree creation: 8 errors in QBAF.lean, Semantics.lean blocked by a renamed module; trial: .lake 7.2 GB, smoke check cold 102 s / warm 12 s, peak RSS 1.5 GB; `findings/L0_tooling.md`) |
| L1 | Lean pilot, prototype before Tim's design decision (KC's go-ahead 2026-10-06): steps 1 and 2 and most of step 3 of `lean_formalisation.md` | done 2026-10-06 on the **local** branch `claude/lean` of Lean-QBAFs (worktree `Research/Lean-QBAFs-nme`, Lean/Mathlib v4.34.1; nothing pushed): 22 statements by `\label` in `QBAFs/NME/Statements.lean`, incl. both DFQuAD propositions of KC's TO CHECK note; 15 figure QBAGs; report `QBAFs/NME/README.md` in that worktree (branch pushed on 2026-10-06, see L2) |
| L2 | Lean pilot: rest of step 3, EB/EBT figures (stretch goal), regression tests against QBAF-py (KC's request 2026-10-06) | done 2026-10-06 on `claude/lean` of Lean-QBAFs, **pushed** to `origin/claude/lean` at KC's request (not `main`): 32 statements by `\label`, standard axioms only; `prop:principle-based`, `prop:monotonicity-counterexamples` (as stated), `prop:depth2` with the same-h example, `prop:depth-bounds` (claims before (i), and (i)); `prop:no-nmn-consistent-polarity` and `lemma:no-nmn-multitree` as stated for any modular semantics; 9 EB/EBT figure QBAGs with certified bounds on exp; 224 regression cases (194 T3 witnesses, 30 figure effects) agree with QBAF-py; report `QBAFs/NME/README.md` |
| R3 | fixes from the Lean pilot in the proposals; a label for the corollary of Sec. 4.2; what Lean checks, in KC's TO CHECK note (KC's go-ahead 2026-10-06) | done 2026-10-06 (50 blocks, 38-page preview; `proposals/CHANGELOG.md`, R3); KC uploaded `preview/main.tex` to Overleaf on 2026-10-06 (the next revision needs a fresh download in `overleaf-snapshot/<date>/`); `lean_formalisation.html`/`.md` now open with the pilot's status, for Tim |
| L3 | Lean, after the pilot (KC's go-ahead 2026-10-06; KC talks to Tim on 2026-10-07): `prop:incoming-R`, derivative forms of the example effects | done 2026-10-06 on `claude/lean` of Lean-QBAFs, pushed (not `main`): 38 statements, standard axioms only; `prop:df-equivalence` for QE and EB as stated (their curves are differentiable everywhere) and its equivalence part for any curve with finitely many kinks; the effects of the 10 DFQuAD and SD-DFQuAD figures with contributions (dual numbers over ℚ, proved sound, checked by `decide +kernel`); hence all existence results of Sec. 4 with contributions except under EBT; `prop:incoming-R` (i)–(iii), its values and the remark after it; report `QBAFs/NME/README.md`, overview `lean_formalisation.html`/`.md` updated |
| L4 | Lean: the EBT figures with contributions (suggestion 1 at the end of L3; KC: "do the next step", 2026-10-07) | done 2026-10-07 on `claude/lean` of Lean-QBAFs, pushed (not `main`): `IntervalDerivatives.lean` (interval value–derivative pairs with a validity flag, proved sound; EBT's top aggregation valid only where a single parent can be the largest); the effects of the 4 EBT figures as defined, checked by `decide +kernel` in about 15 s; six statements now state their EBT parts with contributions, so every existence result of Sec. 4 holds with contributions under all five semantics; still 38 statements, standard axioms only; report and overview updated |
| L5 | Lean: the regularity in `prop:df-equivalence` (finitely many kinks) for DFQuAD, SD-DFQuAD and EBT (suggestion 2 at the end of L4; KC: "Do 2 now", 2026-10-07) | done 2026-10-07 on `claude/lean` of Lean-QBAFs, pushed (not `main`): `PiecewiseAnalytic.lean` (analytic germs on each side of a point, closed under the operations of the five semantics incl. `max` via isolated zeros; induction along a topological order; compactness of 𝕀); `prop:df-equivalence` and `prop:nonmon-psnonmon`(ii) as stated for all five semantics; 40 statements, standard axioms only; report and overview updated |
| R4 | Claude's orange Lean sentence in KC's TO CHECK note (P44) brought up to date after L3–L5 (KC's go-ahead 2026-10-07; Overleaf unchanged since the R3 upload, KC); amended after L6 (KC: "Put them in", "Yes"): `rem:kinks` on the checked list, and an SD-DFQuAD example in `rem:kinks` (P33) | done 2026-10-07 (50 blocks, 38-page preview; differs from the uploaded R3 in the P44 line and the `rem:kinks` line only; the R3 sentence kept as `% OLD (P44, R4)`; marking check clean; `proposals/CHANGELOG.md`, R4); not yet in Overleaf |
| L6 | Lean: Remark `rem:kinks` (KC: "Then `rem:kinks`: a small step, since its example values come from the existing calculations", 2026-10-07) | done 2026-10-07 on `claude/lean` of Lean-QBAFs, pushed (not `main`): `Kinks.lean`; `rem:kinks` as stated with its values (DFQuAD in closed form; EBT: tie point by the intermediate value theorem, signs by the chain rule, the two one-sided contributions by the L4 interval evaluation run over an interval of IS values); for SD-DFQuAD, which the remark names without an example, the QBAG of `fig:tree-like-dfquad`; 41 statements, standard axioms only; report and overview updated |
| L7 | Lean: the next step of the analytic phase (KC: "proceed with the next lean step", 2026-10-07): `prop:mt-shape` and `prop:depth-bounds`(ii)–(iii) | done 2026-10-07 on `claude/lean` of Lean-QBAFs, pushed (not `main`): `MtShape.lean` (`prop:mt-shape` by the paper's proof: along a path final strengths are 1-Lipschitz functions of each other, Lipschitz bounds for the five aggregation and influence functions; also the polarity version for every multitree-like QBAG), `DepthEbt.lean` (`D < 0.33` under EBT, polynomial certificate), `DepthAmp.lean` (QE, EB: depth arbitrarily close to 1, via copies of two topics with a strong effect, no sources); 46 statements, standard axioms only; report and overview updated |
| L8 | Lean: `prop:qe-fig4` and `prop:eb6` (KC: "continue on open: prop:qe-fig4, prop:eb6", 2026-10-07) | done 2026-10-07 on `claude/lean` of Lean-QBAFs, pushed (not `main`): `AnalyticTools.lean` (p-Max's `h` and its derivatives, `h' ≤ 3√3/8`; derivative signs on pieces of a curve, end points included), `QeFig4.lean` (`prop:qe-fig4` as stated, arbitrary IS, `m`, `M` as inf and sup), `Eb6.lean` (`prop:eb6` (i) and (ii) as stated, arbitrary IS; strong-effect examples under SD-DFQuAD and QE on that topology); 49 statements, standard axioms only; report and overview updated |
| L9 | Lean: the lower bounds of `rem:nm-min-size` and the DFQuAD criterion after the proof of `prop:eb6` (KC: "Do 1 and 2 then", 2026-10-07) | done 2026-10-07 on `claude/lean` of Lean-QBAFs, pushed (not `main`): `NmMinSize.lean` (≤ 2 arguments: unique paths; the remark's difference quotients for sum aggregation, `λ ≤ 3√3/8` (QE), `≤ 1/4` (EB); every QBAG with 3 arguments (QE, EB) and every attack-only one with 4 (EB) has monotone curves), `Eb6Dfquad.lean` (three affine pieces, valley/peak; the figure's best margin 1/50); 51 statements, standard axioms only; report and overview updated |

T1 and T2 are independent and can share a session. T3 and T4 can each take a full session.
Update this table at the end of every session.

## Manual steps (user)
1. Folder rename (`qbag-nonmonotonic-effects` → `nme-supp`, `qbaf-nonmonotonic-effects` → `nme-nb`): done
   (checked 2026-10-02). Remotes are unchanged.
2. **Overleaf snapshot**: Menu → Download → Source, unzip into `nme-supp/overleaf-snapshot/`.
   (The browser extension won't let Claude read the editor text.) Current snapshot: 2026-10-01, checked against a
   fresh download on 2026-10-02 21:17 (all 19 files byte-identical: no Overleaf changes since, so the snapshot and the
   2026-10-01 build in `build/` are current for T5, and newer than the latest findings). That download sits untracked in
   `overleaf-snapshot/2026-10-02-2117/`. It is a duplicate: ignore it and use `overleaf-snapshot/` itself.
   Checked again on 2026-10-04 against the download `overleaf-snapshot/Journal_Paper__Non_monotonic_effects_in_QBAFs.zip`
   (untracked, a duplicate as well): all 19 files still byte-identical. Overleaf also holds the 15 proposal figure PDFs
   (uploaded by KC, identical to `proposals/figures/`). No proposal text is in Overleaf yet.
   **Since 2026-10-05** Overleaf's `main.tex` is the R2 preview plus KC's own edits there (author list, Disclaimer); KC's
   download is tracked as `overleaf-snapshot/2026-10-05/main.tex`. `overleaf-snapshot/main.tex` stays the authors' draft
   of 2026-10-01: all proposal blocks are anchored on it, and the T1–T6 notebooks read it. Later downloads go into a new
   dated folder `overleaf-snapshot/<date>/`; `apply_proposals.py` compares the preview with the newest one.

## Costs
Compute costs of every session, from the 2026-09-20 supplementary results on, are logged in `nme-supp/costs/`
(`COSTS.md` = summary, CSVs = raw token counts per call, no conversation content). **At the end of every session:**
add the session to `costs/sessions_labels.json` (session id = transcript name in
`~/.claude/projects/C--Users-kcyra-Desktop-git-Research/`; `COSTS.md` lists unlabelled ones), run
`.venv/Scripts/python nme-supp/costs/session_costs.py` and commit `costs/`. A session's final figure is
written when it closes, so the next run completes it. Claude Code deletes transcripts after 30 days
(`cleanupPeriodDays`); the CSVs keep the numbers.

## Repos (local names)
- `nme-supp` (remote `kcyras/qbag-nonmonotonic-effects`; **deleted by KC on 2026-10-06, local and GitHub**; its
  content lives on in `claude/supp/`, copied at `17861fa`): first draft PDF (human only),
  earlier Claude write-up `nonmonotonic_semantics.tex` plus scripts.
  New: `findings/` (per-task findings md + witness json), `proposals/` (T5),
  `overleaf-snapshot/`, `costs/` (cost log).
- `nme-nb` (remote `Agents-and-Reasoning/qbaf-nonmonotonic-effects`, **co-authors' repo: never push `main`, never rename the remote**): `non_monotonic_effects.ipynb`. New: `claude/` with `nmelib.py` and one executed
  notebook per task.
- `Lean-QBAFs` (remote `Agents-and-Reasoning/Lean-QBAFs`, **co-authors' repo, Tim's code**): Lean formalisation of
  the paper, planned in `plan/lean_formalisation.html` (same content in `.md`; since 2026-10-06 it opens with the pilot's
  status), first task `L0_tooling.md`. Claude's pilot is on the branch `claude/lean` (pushed at KC's request on
  2026-10-06; never `main`). Local folders: `Research/Lean-QBAFs` = checkout of `main` (Tim's code, v4.13.0-rc3);
  `Research/Lean-QBAFs-nme` = git worktree of `claude/lean` (v4.34.1, the pilot); both are one repository. The L0
  version-trial worktree `Research/Lean-QBAFs-bump` (local branch `claude/lean-bump-trial`) was removed on 2026-10-06 at
  KC's request; its results are in `findings/L0_tooling.md`.
- Both repos have a branch `claude/research` (pushed to origin as a backup). Commit there and
  push that branch at the end of each session. **Never push or merge into `main`.**

## Journal draft source
The only copy of the journal draft is the Overleaf snapshot `nme-supp/overleaf-snapshot/`
(`main.tex`, `refs.bib`, LNGAI class files, figure PDFs). Nothing in the repo is a compiled PDF.
For figure, proposition and table numbers, compile it once per snapshot:
`cd nme-supp/overleaf-snapshot; pdflatex -output-directory=build main; bibtex build/main; pdflatex -output-directory=build main; pdflatex -output-directory=build main`
(MiKTeX; on bibtex path trouble, run the passes inside `build/` with `TEXINPUTS=..;`), then read
`build/main.pdf` / `build/main.aux` for the numbering. As written, the snapshot hits an xcolor option clash
(tikz-cd loads xcolor before `[dvipsnames]`, so `OrangeRed` is undefined). Replace `main` in each pdflatex
call by `-jobname=main '\PassOptionsToPackage{dvipsnames}{xcolor}\input{main}'` (no snapshot edit needed).
The remaining "missing \item" error at Table 1 is in the source and harmless. A build from
2026-10-01 is in `build/` (Figs 1, 3–14 as in the map below). Never edit the snapshot and never commit
`build/`. If the snapshot is missing, stop and ask the user to download it (Overleaf Menu →
Download → Source).
Since the Overleaf sync (2026-10-05), Overleaf holds the R2 preview plus KC's edits; its download is
`overleaf-snapshot/2026-10-05/main.tex` (= `proposals/preview/main.tex`). `overleaf-snapshot/main.tex` above stays the
2026-10-01 draft: the base of the proposal blocks and of the T1–T6 notebooks.

## Environment
- venv: `Research/.venv` (Python 3.14). Run with `.venv/Scripts/python`. It has QBAF-Py[Visualizer]
  (from git), numpy, scipy, sympy, mpmath, pandas, matplotlib, networkx, pygraphviz (bundled
  Graphviz, `dot` layout works), jupyterlab, nbclient.
- Jupyter kernel: `nme` ("Python (nme)"). Execute notebooks headless with nbclient, or
  `.venv/Scripts/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=nme X.ipynb`.
  The original notebook runs end to end (108 code cells, 0 errors, ~1 min), once its Colab
  install cell (cell 1) is skipped.
- `nme-nb/claude/nmelib.py`: shared toolkit (all 5 semantics vectorised + mpmath, QBAF-Py
  wrapper, topology predicates, random DAG / multitree generators, detectors
  `find_nm / find_weak_pnm / find_strong_pnm`, `certify_*`). Use it and extend it rather than
  re-implementing. If you change it, rerun `python nmelib.py`.
- Agent type `nme-researcher` (`.claude/agents/nme-researcher.md`): Opus, xhigh effort. Spawn
  research agents with this type. Use max effort only when the user asks for it.

## Conventions
**Overleaf marking.** Every addition is wrapped in the authors' macro
`\newcommand{\claude}[1]{{\color{orange}{[#1]}}}`.
- Text: `\claude{...}` (it can span paragraphs).
- Whole environments: `\claude{\begin{proposition}...\end{proposition}}`. If that breaks
  (verbatim, `align`, floats, tabular cells), use `{\color{orange} ... }` around the block
  plus a `% CLAUDE` comment, and inside math use `\textcolor{orange}{...}`. Figures: orange
  frame or orange caption prefix "[Claude]". Never leave an addition unmarked.
- Deletions and replacements are never done silently. Propose them as
  `\claude{Replace ``old'' by: new}`, or leave the old text and add an orange note.

**Verification standard** (all tasks).
1. Search with numpy (`sweep`), then **certify** every witness with `certify_*`: mpmath at 60
   digits *and* QBAF-Py, both margins > 0. Report the margins. Margins below 1e-6 must be
   flagged. Prefer witnesses with large margins and "nice" numbers (2 decimals).
2. Check the topology claims with the predicates (`is_multitree`, `is_attack_only`, ...).
3. Proofs: state the hypotheses explicitly. Try the narrow version first, then generalise.
   Note which ones are Lean-friendly (no derivatives, finite combinatorics).
4. Status labels: PROVED / CERTIFIED (numerical witness) / EVIDENCE (search found nothing,
   with sample sizes) / CONJECTURE / REFUTED.

**Deliverables per task.**
- `nme-nb/claude/Tn_<topic>.ipynb`, executed and saved with outputs. Markdown cells explain
  what and why. Its first cell says "Notebook by Claude (task Tn)".
- `nme-supp/findings/Tn_<topic>.md`: results with status labels, LaTeX-ready statements and
  proofs, pointers to notebook cells.
- `nme-supp/findings/Tn_witnesses.json`: one record per witness:
  `{id, semantics, effect: NM|weakPNM|strongPNM, graph:{tau,att,sup}, x, t, t2, points,
  margin_mp, margin_qbafpy, topology:{...}, paper_ref, notes}`.
- Plots for possible paper figures: PDF in `nme-supp/findings/fig/`, in the style of the
  existing figures (two curves "FS of t", "FS of t'", x-axis "IS of x").

## Numbering map (journal draft ↔ first draft ↔ earlier Claude write-up)
| Journal draft | First draft | Claude write-up | Note |
|---|---|---|---|
| Def 3.1 (NM, weak PNM, strong PNM) | Def 3.1 (NM, PNM) | — | strong PNM is new. T2: derivative-free version equivalent for the 5 sems (findings/T2_C1.md §3) |
| Prop 3.2(i) NM ⇒ strong PNM construction | Prop 3.2 | Remark 7 | T2: statement PROVED, draft proof wrong (τ(t'):=r' is an IS value; peak value gives equality); corrected proof in T2_C1.md §4 |
| Prop 3.2(ii) strong ⇒ weak | — | — | T2: PROVED (needs piecewise C¹, holds for 5 sems); converse false (Fig 5) |
| Principle 1 (monotonicity) | — | — | T2: vacuous as printed (R defined as incoming edges; [20] uses outgoing). Fix in T2_C2.md §6.6 |
| Prop 4.1 consistent polarity ⇒ no NM | §3 text (informal) | Prop 4 | T2: false as worded ("any semantics satisfying monotonicity"); PROVED for modular sems with H1–H4 (all 5), local version too (T2_C2.md) |
| Lemma 4.2 multitree ⇒ no NM | — | Cor 5 | T2: PROVED under the same hypotheses; also support-only ⇒ no NM |
| Prop 4.3 / App. Prop 5.1 NM in general & attack-only, 5 sems | Prop 3.3 (DFQuAD) | Table 2, Prop 12, Cor 13 | Prop 12 gives an exact QE criterion. T4: Prop 12′ (needs τ(t)>0, τ(c)τ(d)>0), Theorem L (T4_D2); minimal NM sizes, 4-arg QE AO witness (T4_D1 §1) |
| Cor 4.4 PNM in general & attack-only | Cor 3.4 | Remark 7 | |
| Prop 4.5 / App. Prop 5.2 PNM support-only | Prop 3.5 | Table 2 | QE/SD/EB/EBT proofs TODO; strong PNM for DFQuAD open |
| Prop 4.6 / App. Prop 5.3 PNM multitree | Prop 3.6 | Prop 14, Cor 15 | QE/SD/EB/EBT TODO; Prop 14 = EB weak PNM. T4: Theorem EB6 (any IS; never strong under EB/EBT on this topology), DF6/SD6/QE6 (T4_D2 §3) |
| Fig 1 (intro, DFQuAD) | Fig 1 | Fig 1 topology | Claude Prop 10: no QE analogue |
| Fig 4 (attack-only DFQuAD), Fig 3 (construction) | Fig 2 | Fig 2 topology | |
| Fig 5 (support-only DFQuAD) | Fig 3 | Fig 3 topology | |
| Fig 6 (multitree DFQuAD) | Fig 4 | Fig 4 topology | T4: = Prop 14 topology; margin 0.02 optimal for its IS (DF6) |
| Figs 7–10 (attack-only QE/SD/EB/EBT) | — | — | |
| Figs 11–14 (support-only QE/SD/EB/EBT) | — | — | Fig 13 (EB): drawn graph and numbers are Fig 5's (T1, confirmed); its plot is notebook cell 81. "[T: TODO: Update the graph]" |
| footnote 4 (EB multitree not found) | footnote 4 | Prop 14 | removed in the journal draft, which now claims the effect for EB |
| — | — | Prop 10 (depth-2 cancellation) | new result. T4: its Definition is too weak (η must be even); corrected Theorem A; the Remark after it is REFUTED (T4_D1 §2) |
| §5 Discussion | §4 | §8 magnitudes | framing for the authors to decide. T4: §8 redone with optimisation and bounds (T4_D3, neutral paragraph in §5) |

## Session log
- 2026-10-01 (T0): env and kernel set up; original notebook executes cleanly; `nmelib.py`
  written and smoke-tested (agrees with QBAF-Py to ~1e-17; reproduces journal Fig 4 NM and
  Fig 6 strong PNM); agent definition and plan written.
- 2026-10-01 (T2): two `nme-researcher` agents (C1: Def 3.1 / Prop 3.2; C2: Prop 4.1 /
  Lemma 4.2), proofs checked line by line by the orchestrator, and every computable claim re-run
  with independent code (exact sympy curves, mpmath, own consistent-polarity generator: 1,500 DAGs,
  622,620 curves, 0 violations). [20]'s definition of R (outgoing edges) checked in the IJCAI PDF.
  Deliverables: `findings/T2_C1.md`, `findings/T2_C2.md`, `findings/T2_witnesses.json`
  (17 records), `findings/fig/T2C*_*.pdf`; `nme-nb/claude/T2_C1.ipynb`, `T2_C2.ipynb`,
  `t2_c1_helpers.py`, `t2_c2_helpers.py`. Status:
  - Prop 3.2(i): statement PROVED; the draft's proof is REFUTED. It sets τ(t') := r', and the
    intended peak value gives equality. Fixed by choosing τ(t') strictly between. Needs modularity
    (an isolated argument changes no FS), FS ∈ I, and "isolated keeps IS"; all 5 semantics PROVED.
    The construction preserves attack-only, support-only, multitree and consistent polarity.
    Strong PNM in attack-only QBAGs CERTIFIED for all 5 semantics (smallest margin 5.7e-5, EB).
  - Prop 3.2(ii): PROVED (derivative-free; the Def 3.1 version needs piecewise C¹, true for the
    5 semantics). Converse REFUTED: Fig 5 has weak but no strong PNM (exact).
  - Def 3.1: Ctrb fails to exist only at DFQuAD/SD kinks (zeros of bipolar aggregates) and EBT Top
    ties. For DFQuAD/SD/EBT, Ctrb can change sign only across a kink (K1, K3, Fig 6, Fig 10).
    No paper claim is affected. Derivative-free definitions: PROVED equivalent for the 5 semantics.
  - Principle 1 as printed: vacuous (PROVED). "Monotonicity alone suffices" for Prop 4.1 /
    Lemma 4.2: REFUTED (counterexamples CE1–CE3, certified).
  - Prop 4.1 / Lemma 4.2 / support-only: PROVED for modular semantics with sign-consistent
    aggregation and influence non-decreasing in the aggregate and in w (all 5), derivative-free,
    with a local version (all x→t paths share a polarity). Principle-based variant (T2 in
    T2_C2.md): modular + "isolated keeps IS" + Principle 1 with [20]'s reading ⇒ no NM for x ≠ t.
  - Draft errata found: Fig 3 labels (t should be (0.5): 0.05, d's FS 0.25). Line 518 overstates
    [20] Prop 7 / [17] Prop 4, which cover only unique-path edges.
  - Note: `T2_C2.ipynb` uses batched `tau` in `QBAG.sweep`. This needs the `[T1 fix]` in
    `nmelib.py`, made by the parallel T1 session and not committed with T2.
  - Helpers worth merging into nmelib (T3/T4): `polarity_sets`, consistent-polarity generators,
    `qbafpy_fs_custom`, `ExactCurves`, interval `enclose`.
- 2026-10-01 (T1, run in parallel with T2): one `nme-researcher` agent. The orchestrator re-ran
  `T1_audit.ipynb` (0 errors, 38 s, regenerates `T1_witnesses.json` byte-identically) and the fixed
  notebook (52 code cells, 0 errors), cell-diffed the notebook against `d9907c8` (15 `[Claude]`
  notes inserted, 4 code cells replaced, nothing deleted or reordered, metadata unchanged),
  re-checked the key numbers with independent QBAF-Py code, and read the C1/C2 proofs line by line.
  The agent could not write `findings/T1_audit.md` itself (harness: subagents return findings as text),
  so the orchestrator saved it from the report. Deliverables: `findings/T1_audit.md`,
  `findings/T1_witnesses.json` (124 records, min margin 5.5e-5); `nme-nb/non_monotonic_effects.ipynb`
  (fixed), `nme-nb/claude/T1_audit.ipynb`; `nmelib.py` changes (dedupe edges, batched-`sweep` fix
  needed by `T2_C2.ipynb`, `ctrb_mp`, `qbafpy_ctrb`). Status:
  - All 13 QBAG figures (1, 3–14) reproduced from the TikZ source and the plot PDFs.
    Errata: **Fig 13** is a copy of Fig 5 (its plot is notebook cell 81, 23 arguments);
    **Fig 3** labels are wrong (plot uses τ(t)=0.5; as drawn, with 0.2, no strong PNM; agrees with T2);
    Fig 12 prints "683" for 0.683. All other printed values, topology labels and claimed effects CERTIFIED.
  - Notebook: 11 of 49 example cells don't back their heading (77, 88, 97, 99, 101–104, 107–109).
    Empty cells 101/107/109 filled (SD-DFQuAD/EB/EBT attack-only multitree, weak PNM CERTIFIED).
  - Table 1, DFQuAD "???": strong PNM in consistent-polarity / general multitree is present (Fig 6,
    CERTIFIED); weak and strong PNM in attack-only / support-only multitrees absent (C1, PROVED: all FS
    affine in τ(x)); strong PNM in support-only absent (C2, PROVED: 1−σ = c·y^k). Both derivative-free.
  - Quick-search strong PNM examples (C3): attack-only multitree SD-DFQuAD and EBT, EB support-only
    multitree (all CERTIFIED, margins ~3e-4 to 9e-4). Open for T3: strong PNM, EB, attack-only multitree
    (nothing found).
  - Untracked `nme-nb/bash.exe.stackdump` and `nme-supp/plan/launch_task.ps1` were left uncommitted
    (not from T1).
- 2026-10-02 (T3, partial; stopped at the usage limit). The orchestrator brief is in `plan/T3_brief.md`: T1/T2 had already
  settled every DFQuAD "???" (C1, C2, Fig 6), so the scope was narrowed. Agents B1 (theory), B2a (weak PNM) and B2b (strong
  PNM) ran in parallel.
  - **The only open cell, strong PNM / EB / attack-only multitree, is now ✓.** Certified 5-argument witness:
    x→a→t, x→c→t' (attacks), τ = (0.15, 0.37, 0.72, 0.45), points (0, 0.42, 1), margin 3.35e-4. B1 and B2b found
    it independently, and the orchestrator re-checked it with its own EB code and QBAF-Py. 5 is PROVED minimal.
  - **B1** (`findings/T3_B1.md`, reviewed line by line, all 20 witnesses re-certified):
    - path-count formula, and C1/C2 confirmed;
    - closed form for weak PNM in support-only DFQuAD (Fig 5: s* = 17/27, ranks flip at 7/27);
    - chain reduction, parity, nested-topic and depth-1 lemmas;
    - proved minimal sizes for strong PNM in AOMT/SOMT: QE 4/4, SD-DFQuAD 6/5, EB 5/5, EBT 5/5.
  - **B2b** (`findings/T3_B2b.md`, saved by the orchestrator, with a review section):
    - better strong witnesses in most cells, e.g. EB AO 5.7e-5 → 1.6e-3, EB SO 23 → 5 arguments, QE SO/SOMT
      1e-3 → 2.5e-2 to 6e-2;
    - its "no length-1 branch" CONJECTURE is **REFUTED** by B1's (3,1) witness (certified by the orchestrator,
      13 arguments, margin 9.1e-5, `T3orch-EB-AOMT-strong-branch31`).
  - **B2a:** stopped by the API spend limit right after its final build. Searches complete, `T3_B2a_witnesses.json`
    (112 records) written. Findings and notebook were completed in the B2a wrap-up session below.
  - **Merged:** `findings/T3_witnesses.json` (170 records, 0 schema problems). Orchestrator re-certification with
    `nmelib.certify_*`: 16 records (seeded random sample of 15 plus the EB AOMT witness), 16/16 consistent.
  - **Next:** B2a wrap-up (done, below), then B3 (figures, TikZ, appendix text, `findings/T3_table1.tex`).
    Not committed: `nme-nb/claude/t3_data/b2a/*.part.jsonl` (up to 109 MB of raw search logs).
- 2026-10-02 (status check, cost log). T1, T2 and the partial T3 are in place: both `claude/research` branches
  are pushed and in sync with origin. Findings and witness JSONs are present (T1 124, T2 17, T3 170 = 20 + 112 + 37 + 1
  records), and all 7 notebooks are executed with 0 errors (`T3_B2a.ipynb` is still the stale 05:34 build).
  - New: `costs/` (script, labels, CSVs, `COSTS.md`). Total before this session ≈ $197 at API list prices; the T3 session alone $141,
    of which B2a ≈ $39, B2b ≈ $44, B1 ≈ $20.
  - `nme-nb/claude/.gitignore` now ignores the raw B2a search logs (`t3_data/**/*.part.jsonl`, ~196 MB).
- 2026-10-02 (T3, B2a wrap-up; orchestrator only, no new agent).
  - **Sources.** The agent's final build had completed (`log_build.txt`, 112 records). Its proofs survived in the T3
    session's scratchpad (`proofs.md`). The agent's draft header was recovered from its session log.
  - **`findings/T3_B2a.md` written.** It contains the agent's text, the tables from `t3_b2a_report.py`, the coverage
    table, and an orchestrator review (§7).
  - **Notebook.** `T3_B2a.ipynb` was rebuilt and executed: 16 code cells, 0 errors, 442 s. One generated cell (the NM side
    result) had a quoting error and had never run; it is fixed in `t3_b2a_make_nb.py`.
  - **Checks.**
    - All proofs read line by line. Correct, apart from two wording slips in Lemma R and one overclaim in Remark SO-DFQuAD
      (search optima equal K_n only for n ≤ 4); all three are corrected and marked "[orch.]".
    - All 112 witnesses re-certified with an own mpmath evaluator (no nmelib, no QBAF-Py): all agree to 1e-12.
    - Prop N3's 75-cell yes/no table re-derived with an own float evaluator: all agree.
  - **Results.**
    - Minimal size for weak PNM: 3 in gen/AO/SO/CP for all five semantics. In multitrees: 3 for EB/EBT, 4 for
      QE/SD-DFQuAD. All PROVED.
    - Every non-✗ weak cell has a nice witness, 1.05× to 94× better than T1/T2.
    - Closed-form optima for twin-topic graphs (MT 1/5, 1/3, 1/2; CP 4/13, 2/5, 1).
    - Side result for the strong block: a 3-argument attack-only QE strong-PNM witness, margin 2.0e-2 (before: 6.9e-3,
      6 arguments). Added as `T3orch-QE-AO-strong-n3`.
  - **Files.** `T3_witnesses.json` re-merged: 171 records, 0 schema problems. The merge script is now in the repo as
    `nme-nb/claude/t3_merge.py` (it had lived only in a temp scratchpad).
  - **Next:** B3. Its inputs are `T3_B1.md`, `T3_B2a.md` and `T3_B2b.md` (each with an orchestrator review section) and
    `T3_witnesses.json`. Merge the QE/AO strong witness into B2b's strong table.
- 2026-10-02 (T3, B3; orchestrator + one `nme-researcher` agent, ≈ $7 for the agent). T3 is complete.
  - **Table 1 completed** (`findings/T3_table1.tex`: paste-ready table plus a justification for all 105 cells). The seven
    DFQuAD "???" cells:
    - ✗ (PROVED): weak AOMT/SOMT and strong AOMT/SOMT (T1 C1), strong SO (T1 C2 / B1 Thm A).
    - ✓ (CERTIFIED, Fig 6): strong CP and strong MT.
    - The mechanical check in the notebook finds 0 problems: 75 ✓ cells each have a live re-certified witness, and 30 ✗ cells
      each cite a theorem. No mark already in the paper disagrees with the findings.
  - **Appendix and figures** (`findings/T3_B3_snippets.tex`, blocks S1–S9, all orange, each with a location line for T5):
    - S1: Table 1.
    - S2/S3: DFQuAD impossibility propositions with proofs, polished from T1 C1/C2 and B1. S2 includes the Fig 5 closed form
      7/27, 17/27.
    - S4/S5: every TODO in appendix Props 5.2/5.3, weak and strong.
    - S6: new Fig 13 (5-argument EB support-only multitree), replacing the copy of Fig 5.
    - S7: Fig 12 typo 683 → 0.683.
    - S8: four new attack-only multitree figures (QE, SD-DFQuAD, EB, EBT). The paper's AOMT ✓ had no figure behind it.
    - S9: optional replacement for Fig 11.
    - Figs 11, 12 and 14 are reused. Plot PDFs are in `findings/fig/T3B3_*.pdf`; the `*_delta.pdf` companions are for the
      authors only.
    - New small result: a QE attack-only multitree witness with 6 arguments, IS 0.6/1.0/0.8/0.8/0.9, strong margin 2.95e-2
      (best before: 5.0e-3, second crossing invisible).
  - **Files.** `findings/T3_B3.md` (with a "for the authors to check first" list), `T3_B3_witnesses.json` (23 records);
    `nme-nb/claude/T3_B3.ipynb` (15 code cells, the build) and `t3_b3_*.py`. `T3_witnesses.json` re-merged with `t3_merge.py`:
    194 records, 0 schema problems.
  - **Orchestrator checks.**
    - The notebook re-runs with 0 errors in 15 s and regenerates the witness file and both `.tex` files byte for byte.
    - Own evaluator, without nmelib or QBAF-Py: all 194 merged T3 records agree to 1e-12 on margins, topology flags,
      `x_reaches_both`, `n_args` and `nice`. My first version had SD-DFQuAD with 2-max influence; nmelib and QBAF-Py use 1-max,
      as in the literature.
    - All 12 weak records: Ctrb(t) − Ctrb(t') changes sign at the two points quoted in the appendix text, with no kink at
      either point.
    - All 6 new or optional TikZ figures: node and edge counts, polarities and every IS:FS label (at τ(x) = 0.5) match.
    - S2/S3 proofs read line by line: correct.
    - B3's compile check (a copy of the snapshot outside the repos) shows no new LaTeX errors.
  - **For the authors** (see `T3_B3.md` §6):
    - The EB effects are tiny (3.3e-4 in the AOMT figure, 1.1e-3 in the new Fig 13).
    - Whether to take all four AOMT figures. The EB one alone also covers EBT.
    - The gen/AO cells rest on Prop 3.2(i), whose draft proof needs the T2_C1 §4 fix.
  - **Next:** T4 (generalisations and magnitude study). Refresh the Overleaf snapshot before T5.
- 2026-10-02 (T4; orchestrator + agents D1, D2, D3 in parallel, ≈ $61 for the session so far). T4 is complete. Brief:
  `plan/T4_brief.md`. The API spend limit stopped all three agents twice; each was resumed with its context, and no work was lost.
  The harness again kept D1 from writing its findings `.md`, so the orchestrator saved it from D1's report.
  - **D1** (`findings/T4_D1.md`, 176 witnesses): when sum-aggregation semantics have NM.
    - Prop 10's Definition of "separable" is too weak: its proof needs η even. A counterexample influence meets the Definition and
      has NM (CERTIFIED). Theorem A is the corrected version, derivative-free.
    - The Remark after Prop 10 is REFUTED: QE has NM in a 4-argument attack-only graph of depth 2 (all IS 1, margin 0.020).
    - New results:
      - Theorem B: an exact characterisation for QE when every path has length 2.
      - Lemma S and Cor S1: with a direct edge x→t, EB needs n ≥ 6.
      - Prop FD.
      - A complete classification of the 186 reduced 4-argument shapes.
    - Minimal NM size per semantics × topology, every cell proved and certified. QE 4 (general and AO), EB 4 / AO 5;
      DFQuAD, SD and EBT 3.
  - **D2** (`findings/T4_D2.md`, 17 witnesses):
    - Prop 12′: Prop 12 plus the hypotheses τ(t) > 0 and τ(c)τ(d) > 0. The "iff" holds at both ends.
    - Theorem L: a depth-3 attack fan, with n parallel attackers and m chains. Prop L-fail: with unequal external attacks there is
      no threshold criterion.
    - Theorem EB6 generalises Prop 14 to any IS. EB = EBT on this topology, and strong PNM never occurs there.
    - DF6, SD6, QE6: weak PNM is generic on the Fig 6 topology under DFQuAD, SD and QE. QE's turning point is not expressible in
      radicals (Galois group S5).
    - The write-up's remark after Cor 15 ("narrow region") is REFUTED.
  - **D3** (`findings/T4_D3.md`, 204 witnesses, `fig/T4_magnitudes.pdf`): magnitudes.
    - Depth definitions; Lemma D1: depth = min(largest rise, largest fall).
    - NM maxima for n ≤ 6:
      - general: DFQuAD 1, SD 0.371, QE 0.347, EBT 0.047, EB 0.020 (D1's witness; D3 had 0.013);
      - attack-only: 0.578, 0.047, 0.064, 0.0094, 3.3e-4.
    - Suprema over all sizes: QE and EB 1 (amplification, never attained), SD ≤ 1/2, EBT ≤ 0.132.
    - The earlier table's topology, by DE: QE 4.7e-3, DFQuAD 1/4 (exact), SD 5.9e-3, EBT 2.5e-3, EB 1.8e-4.
    - The "swapped aggregation column" is a pdftotext artefact; the rendered PDF is correct.
    - A neutral Discussion paragraph (§5).
  - **Orchestrator checks.**
    - Every proof read line by line.
    - Own code throughout, without nmelib or QBAF-Py:
      - Prop 12 criterion: 20,000 sets, 0 disagreements. Theorem L: 1,500 random fans, 0 disagreements.
      - EB6 on the full 0.1-grid: 14,641 points, 14.0% weak, 0 strong.
      - The QE6 quintic and its Galois group.
      - Shape enumeration (186 / 50 / 20, and the 8 attack-only shapes).
      - C7's bound; every Prop U constant and the F4 bounds.
      - DE on the earlier table's topology, run before D3 reported, which matches D3's values.
    - All 397 T4 witness records re-certified with own mpmath code. All three notebooks re-executed with 0 errors; they regenerate
      the witness files (up to QBAF-Py last-digit noise).
    - Small corrections, each in an "Orchestrator review" section at the end of the file:
      - D2: Cor L3 has h′(0.8) = 0.5949.
      - D1: 10 unsigned 4-argument shapes, not 11.
      - D3: EB general n = 6 is 0.0199 (from D1); and "EB requires hundreds of arguments" is reworded (no lower bound is proved).
  - **Not done / open.**
    - D3's n = 6 strong-PNM screens.
    - The SD and EBT suprema, and the EB attack-only supremum.
    - `fig/T4_magnitudes.pdf` panels (a) and (h) still show EB 0.013. Redraw in T5 if the figure is used.
  - **Next:** T5 (collect everything into orange LaTeX proposals). Refresh the Overleaf snapshot first.
- 2026-10-02 (T5 prep, short session). Cloud vs local for T5 discussed; T5 stays local (a cloud session would need the
  new snapshot pushed, access to the co-authors' private org repo, a setup script for Python, Graphviz and TeX Live,
  and would miss the local cost log). The user's fresh Overleaf download (21:17) is byte-identical to the tracked
  2026-10-01 snapshot, so nothing changed in Overleaf and the existing `build/` stays valid. MiKTeX
  `[MPM]AutoInstall=1` (no install prompts in an unattended run). T5 launched with
  `.\nme-supp\plan\launch_task.ps1 -Task T5_proposals.md -Hours 3`.
- 2026-10-03 (T5; orchestrator only, no agent, ≈ $16 at the last cost-log run). T5 is complete. Deliverables in `proposals/`:
  `proposals.tex` (39 blocks P1–P39 in `main.tex` order, every addition orange), `INDEX.md` (one row per block:
  location, kind, summary, status, source, priority A/B/C, what to check first; dependencies; new labels; results not
  turned into text), `apply_proposals.py`, `preview/main.pdf` (34 pages; `preview/main.tex` is the merged source),
  `figures/` (6 plot PDFs to upload), and the check files `recertification.json`, `notebook_reruns.json`,
  `apply_report.json`. Notebook `nme-nb/claude/T5_recertify.ipynb` (6 code cells, 0 errors; built by `t5_make_nb.py`,
  checks by `t5_recertify.py`).
  - **Checks before writing.**
    - All 732 witness records of T1–T4 re-certified (mpmath at 60 digits and QBAF-Py): 732/732, equal to the stored
      margins to 1.1e-16. The five contrived-semantics records are checked with their own helpers (CE2 with exact
      rationals). The smallest margin is 3.6e-6 (a structural T3 record, not cited).
    - All ten T* notebooks re-run headless, into scratch copies: 194 code cells, 0 errors. They regenerate their
      witness files and figures identically, apart from QBAF-Py float noise (≤ 2.2e-16), the record order of
      `T2_witnesses.json`, and PDF creation dates. The committed versions were kept.
  - **Proposals.** Built on B3's snippets S1–S9 (Table 1, Figs 12/13 fixes, four AOMT figures, appendix items for
    Props 4.5/4.6). Added in T5:
    - preface fill-ins;
    - errata (intro typos, G ∖ {(x,y)} braces, the Lemma 4.2 → Prop 4.1 reference after Fig 5, Sec. 3 "only DFQuAD",
      the overstated [20]/[17] citation, wording after Prop 3.2);
    - corrected 𝓡(x) and Principle 1; corrected proof of Prop 3.2(i), a proof of (ii) and its failing converse;
      Fig 3 labels;
    - Prop 4.1 replaced by the local version, with proof; the remark that monotonicity alone is not enough;
    - a derivative-free reading of Def 3.1;
    - the earlier write-up's Props 4, 10, 12, 14, Remark 7 and magnitudes as short, corrected proposals (priority C);
    - appendix proofs for everything new (P33–P39).
    - The block headers cite 80 distinct witnesses; all are certified (cross-check in `T5_recertify.ipynb`).
  - **Preview build.** `apply_proposals.py --compile` resolves every anchor uniquely, checks order, overlaps and orange
    marking, and builds with MiKTeX. The only LaTeX error is the snapshot's own "missing \item" at Table 1. No
    undefined or multiply defined labels. 44 of 48 orange parts were found in the PDF text automatically, and the other
    4 on the rendered pages. Fixed during the build (proposal text only): three undefined macros (`\argm`, `\argp`,
    `\argv`: the draft has no such macros) and `\begin{proof}[...]`, which LNGAI prints literally.
  - **Found in T5:** misplaced braces in the definition of G ∖ {(x,y)} (Preliminaries); the remark after Fig 5 cites
    Lemma 4.2, but Fig 5 is not multitree-like (it should cite Prop 4.1). The snapshot builds to 19 pages.
  - **For the authors** (INDEX.md, "check first"): the preface fill-ins describe their own drafts; [17] was read in
    its arXiv v1 (numbering may differ in KR); Prop 4.1 has two possible replacements (local, self-contained = P16;
    principle-based = P35); the EB effects in the new figures are tiny (1e-3 to 3e-4).
  - **Next:** user-approved pasting into Overleaf (browser, block by block; upload `proposals/figures/*.pdf` first),
    then T6 (fresh critic and worker sessions).
- 2026-10-04 (R1; orchestrator only, no agent). KC read the T5 preview and sent 12 items; all done in `proposals/`
  (table "Revision R1" in `INDEX.md`). Nothing pasted into Overleaf.
  - **Markings.** KC's own changes use the authors' `\KC{...}` (OrangeRed): the Preface renamed Disclaimer (P1) and the
    "Intuitively, …" paragraph moved before Principle 1 (new P41). Points the authors still have to verify carry a red
    `\textcolor{red}{TO CHECK: ...}`: 𝓡 incoming vs outgoing (P5, P16), and Props 4.7 and 4.9 of the preview, which KC
    could not check and which need Lean (P21, P23). `apply_proposals.py` accepts these markings, and a `% KC:` comment
    for the moved paragraph's old place.
  - **Text.** Costs in the disclaimer (P1); names for the Preliminaries notations (P40); intuition before Def 3.1 (P42);
    P12 rewritten: the Fig 4 example spelled out (f(q) = (1−q)(0.3+0.7q)²/4, peak 10/189 at 11/21; σ(t)−σ(t′) at
    r, r′, r″ for s* = 11/21, 10/189, 0.03), four local fixes to the draft's proof instead of a replacement, and why (ii)
    is not "by definition"; Remark 4.3 (P17) rewritten as one item per reading of 𝓡; "affine" defined (P23).
  - **Figures** (new P43): Figs 20–22 of the preview draw the P18 examples (3 arguments under DFQuAD/SD/EBT; QE and EB with
    4 and 5 arguments; QE on Fig 4's topology); Fig 23 shows the P12 example (for the authors only). Built by
    `nme-nb/claude/r1_figures.py` and `R1_figures.ipynb` (7 code cells, 0 errors): the seven P18 witnesses re-certified
    (mpmath 60 digits and QBAF-Py, smallest margin 1.8e-4), the P12 example exact (sympy). PDFs in `proposals/figures/R1_*.pdf`.
  - **Preview.** 43 blocks, 57 parts, 39 pages; the only LaTeX error is the snapshot's own Table 1 "missing \item"; no
    undefined or multiply defined labels; 49 orange spans found in the PDF text, 0 missing.
  - **Follow-up (same session).** Red TO CHECK after the proof of Prop 3.2(ii) (KC could not check it; needs Lean) and,
    as new block P44, at the start of the appendix: KC has checked nothing there except Lemma 5.4 (`lem:turn`); all of it
    would need Lean. 44 blocks, 58 parts; preview unchanged otherwise (39 pages).
  - **Next:** KC's review of R1, then pasting into Overleaf (upload the figure PDFs first; INDEX.md says which and why), then T6.
- 2026-10-04 (after R1; orchestrator only, short). KC is done with T5/R1. Order agreed: **T6 before Overleaf.** The critic is the
  first independent review of the 44 blocks, and Overleaf's `main.tex` is still the 2026-10-01 text. So after T6 (and KC's look at
  its changes), the whole proposal set can go in as one upload: replace `main.tex` with `proposals/preview/main.tex`, after a fresh
  download confirms nobody has edited Overleaf in the meantime. That works only while nobody has edited around the blocks, so it is done once.
  - Overleaf snapshot re-checked: unchanged; the 15 figure PDFs are already uploaded (Manual steps, item 2).
  - Draft PRs `claude/research` → `main`: kcyras/qbag-nonmonotonic-effects#1 and
    Agents-and-Reasoning/qbaf-nonmonotonic-effects#1 (the co-authors' repo). Both say "do not merge before T6".
  - `plan/launch_task.ps1` now has `-Section` (default `Session prompt`), for the critic and worker prompts of
    `T6_review_prompts.md`; it is now tracked. The T6 prompts now describe the R1 markings (`\KC{}`, red TO CHECK), ask the
    critic to give the TO CHECK items the most care, and ask both sessions to push `claude/research`.
  - Cost-log label of the R1 session corrected ("KC's feedback", not "the first author's").
  - **Next:** T6 critic, then T6 worker (fresh sessions, started by KC), then KC's review, then the Overleaf upload, then the PRs
    can leave draft.
- 2026-10-04 (T6 critic; fresh session, no agent; entry written by the T6 worker from `REVIEW.md` and commit `da7ea10`).
  `proposals/REVIEW.md`: 29 accept, 12 revise, 3 drop (P19, P20, P29). Red TO CHECK items: P5 (outgoing edges, checked in
  [20]), P12(ii), P21 and P23 correct; P16's replacement correct, but the authors' Prop 4.1 holds for modular semantics
  with outgoing 𝓡 and x ≠ t. Main fixes: "at most 4.7e-3" is a search optimum (P18, P43); P25's coverage overstated;
  padding (19 → 39 pages); the disclaimer's model (Opus 5 in September). Evidence: `nme-nb/claude/T6_critic.ipynb` and
  `t6_critic_*.py` (own exact/interval evaluator, cross-checked against QBAF-Py); all 727 standard witness records re-certify.
- 2026-10-05 (T6 worker; fresh session, no agent). Every "revise" item addressed, P19/P20/P29 removed; log with evidence in
  `proposals/CHANGELOG.md`. Nothing pasted into Overleaf.
  - **Main changes.** Prop 4.1 repaired rather than replaced (critic's Option 1: modular, sources keep their IS, x ≠ t;
    all pairs if the FS is non-decreasing in its own IS), with the principle-based proof written out (P16, P35); the
    𝓡-independent version is the fallback (P34). P17's remark, P18 and P25 shortened; P25's numbers in a new appendix
    Table `table:depths` (P39). "At most 4.7e-3" → "in the best case we found" (P18, P43). EB attack-only ≥ 5 arguments:
    a short proof instead of a computer check (P36). History sentences gone (P36, P38). P11 one sentence, its kinks a
    Remark in the appendix (P33). P12: the note is marked for the authors, (ii) via Prop `df-equivalence`; R1's Fig 23
    out of the preview (its PDFs stay in `findings/fig/`). P1: costs as of 5 October, wording.
  - **Markings.** `\KC` text and the six red TO CHECK notes unchanged (checked byte for byte against `da7ea10`). The critic's
    findings sit next to the TO CHECK notes as `\claude{T6 critic: ...}` (P5, P12, P16, P21, P23, P44).
  - **Checks.** `nme-nb/claude/T6_worker.ipynb` (12 code cells, 0 errors; `t6_worker_checks.py`, `findings/T6_worker_checks.json`):
    all 76 cited witnesses certify with the critic's exact/interval code and with nmelib (mpmath + QBAF-Py); every changed
    number recomputed; Prop `principle-based` tested on 197,175 curves, the EB lower bound on all 543 four-argument
    attack-only DAGs (plus 64,500 random-IS curves), 0 failures. Preview: 41 blocks, 55 parts, 39 pages, only the snapshot's
    own Table 1 error, 47/47 probed orange spans found.
  - **Open for KC** (CHANGELOG.md, last section): the disclaimer's "Opus 5.5" and its placeholders (`\KC` text); "to a graph"
    → "from" in P41; Option 1 vs 2 for Prop 4.1, and whether Def 3.1 excludes x = t; the P16 TO CHECK's wording predates T6.
    Not done: the 20 problems in the existing text that no proposal covers (REVIEW.md §3).
  - **Next:** KC's review of the T6 changes, then the Overleaf upload (fresh download first), then the PRs can leave draft.
- 2026-10-05 (R2; orchestrator only, no agent). KC read T6's result and decided; all done in `proposals/` (log: `CHANGELOG.md`, R2;
  INDEX.md, "Revision R2"). Nothing pasted into Overleaf.
  - **KC's decisions.** 𝓡(x) is the set of outgoing edges (Prop 4.1 keeps T6's Option 1), with footnotes at the definition of 𝓡
    and at Prop 4.1 and a separate appendix part (new P48, Prop `incoming-R`) on what incoming edges would give. Replacements
    are applied in place, with the new text orange and the old text kept as comments. KC's four red TO CHECK notes are merged
    into one at the start of the appendix (P44). The optional material stays. The Disclaimer's placeholders are filled in
    place, and the model name is fixed (Opus 5 in September). Small fixes to the draft where no proposal existed (REVIEW.md §3).
  - **Mechanism.** `apply_proposals.py` writes each replaced piece of the draft into `preview/main.tex` as
    `% OLD (P<k>): ...` (136 lines). New blocks P45–P47, P49, P50 hold the small fixes (abstract, intro, Table 2, Figs 9/10
    captions, Discussion); P7, P9, P12, P13 and P41 got small fixes too. The critic's notes and the notes "for the
    authors" are out of the paper text.
  - **Checks.** `nme-nb/claude/R2_checks.ipynb` (`r2_checks.py`, `r2_make_nb.py`; results in `findings/R2_checks.json`):
    - a character diff of the snapshot against `preview/main.tex` finds 0 unmarked insertions and 0 dropped pieces without an
      `% OLD` comment (it caught one unmarked `|` → `\mid` of mine, reverted);
    - the Figs 9/10 effect sizes (1.7e-4/1.6e-4, 1.3e-3/1.0e-3; the plots are zoomed, so REVIEW.md's "invisible" is not
      right);
    - the CE1 example of Prop `incoming-R`(ii), with own mpmath code;
    - all cited witnesses, via `t6_worker_checks.check_cited`.

    Preview: 47 blocks, 77 parts, 38 pages, only the snapshot's Table 1 error, no undefined or multiply defined labels,
    54/54 probed orange spans found.
  - **Next:** KC's look at the R2 preview, then the Overleaf upload (fresh download first; replace `main.tex` by
    `proposals/preview/main.tex`, upload `proposals/figures/*.pdf`), then the PRs can leave draft.
- 2026-10-05 (Overleaf sync; orchestrator only, no agent). KC uploaded `proposals/preview/main.tex` (R2) to Overleaf
  (the 12 figure PDFs were already there), then edited it there: KC added as an author (running head, author list),
  and in the Disclaimer "[Tim to fill in ...]" became a `\KC` note and "Then ..." was deleted. Log: `proposals/CHANGELOG.md`,
  "Overleaf sync"; INDEX.md, same section.
  - **Snapshot.** KC's download moved to `overleaf-snapshot/2026-10-05/main.tex` (tracked); `overleaf-snapshot/main.tex`
    restored to the 2026-10-01 draft, which stays the base of all blocks and of the T1–T6 notebooks.
  - **P51** (kind `overleaf`, status AUTHORS) mirrors KC's edits verbatim: no marking, no `% OLD` comment.
    `apply_proposals.py` accepts that kind and reports whether the preview equals the newest download: identical.
    Preview: 48 blocks, 81 parts, 38 pages, only the draft's Table 1 error, 54/54 probed orange spans found.
  - **Checks.** `R2_checks.ipynb` re-run (7 code cells, 0 errors): §1 marking 0 unmarked insertions and 0 lost pieces
    (6 chunks inside P51 counted apart; without that, exactly KC's author-list insertions are flagged); §4 all 77 cited
    witnesses certify; new §5 preview = Overleaf download.
  - **Housekeeping.** Two `bash.exe.stackdump` files deleted in nme-nb; cost log re-run ($381.18, 19 sessions).
  - **For the authors** (Overleaf is now the master; not changed): running head "Kampik, {\v{C}yras} Ganguly, and
    Naudot" lacks a comma, and lists Čyras second while the author list has Čyras fourth; the Disclaimer's "about
    USD~380 in 18 sessions" is now $381 in 19 sessions.
  - **Next:** the PRs left draft (both descriptions rewritten for T6, R2 and the sync); merge them. Any later change
    to the paper: fresh Overleaf download into `overleaf-snapshot/<date>/` first.
- 2026-10-05 (copy into the co-authors' repo; same orchestrator session as the Overleaf sync). Both PR #1s were merged
  (merge commits). KC's repo is private, so the co-authors could not open the findings, proposals or review, and 40
  notebooks and scripts in `nme-nb/claude/` read `../../nme-supp`. At KC's request, nme-supp (commit `17861fa`, 139
  files) was copied to `nme-nb/claude/supp/`, the master copy from now on.
  - **Paths.** Code in `claude/` now uses `claude/supp/` (18 files). T1_audit, T2_C1 and T3_B1 no longer look for
    local folders named nme-nb/nme-supp or an absolute path. Prose still says `nme-supp/...` (= `claude/supp/...`).
  - **T6 pinned.** T6_critic reviewed the R1 version of `proposals.tex` and T6_worker compared R1 with T6 (reading R1
    via `git show` in KC's repo), so neither ran against today's version. `proposals/history/proposals_R1.tex` and
    `_T6.tex` now hold those versions; the critic's scripts read R1, and T6_worker.ipynb sets `PROP` to the T6 version.
  - **Re-run.** All 15 notebooks re-executed in a fresh clone in the scratchpad (no nme-supp nearby): 0 errors, 29 min.
    Every computed value reproduces. The differences are timings, record order, one print, and two notebooks that read
    files later steps extended (T3_B3, T5). Details: `findings/standalone_rerun.json`. The committed notebooks keep
    their original outputs. The first attempt was stopped by Claude Code when memory ran low; it resumed after T2_C2.
  - **Next:** PR `claude/research` → `main` in Agents-and-Reasoning/qbaf-nonmonotonic-effects (#2). nme-supp is
    history from now on: edit `claude/supp/`, not nme-supp.

- **2026-10-05, L0 (Lean tooling, overnight, orchestrator only).** elan 4.2.4, uv 0.12.23, lean-lsp-mcp 0.31.0 installed at
  user level; MCP `lean-lsp` registered at local scope for the Research root (Connected). Pinned Lean-QBAFs (Lean
  4.13.0-rc3): Mathlib cache served (5167 files, 313 s), `lake build` 61 s, `.lake` 5.0 GB, `~/.elan` 1.2 GB, peak lean RSS ~1 GB,
  smoke check ~5 s. Tim's 6 `.lean` tests pass; his pytest errors on Windows (bash not on PATH in PowerShell, backslash path
  stripped by bash): an adapted copy passes 75/75. Step 5 (version trial) was first blocked by the permission classifier; after KC added `Bash(git worktree add:*)` on 2026-10-06 it ran: Mathlib v4.34.1, cache served, `lake build` fails (8 errors in QBAF.lean, Semantics.lean blocked by the removed module `Mathlib.Algebra.BigOperators.Group.Finset`). Worktree `Lean-QBAFs-bump` left uncommitted; trial smoke check later measured (cold 102 s, warm 12 s, 1.5 GB RSS, .lake 7.2 GB). Lean-QBAFs untouched.
  Report: `findings/L0_tooling.md`.
- 2026-10-06 (L1; orchestrator only, no agent; Opus). Lean pilot as a prototype, at KC's request before Tim has settled
  the design; KC chose "local branch only" for backup (local commits plus a git bundle in the session scratchpad). Worktree
  `Research/Lean-QBAFs-nme`, branch `claude/lean` from Tim's `b26e32f`: one commit moves to Lean/Mathlib v4.34.1 (only
  toolchain, lakefile, manifest; `.lake/packages` copied from the trial worktree), then a self-contained layer
  `QBAFs/NME/` that does not import Tim's files: QBAG with τ separate from the arguments, modular semantics on multisets
  iterated |Args| times (unique fixed point on acyclic QBAGs), the five semantics, one-sided-derivative contributions, the
  three effects and their turn forms, paths/polarity/multitree-like/consistent polarity with `decide`-able criteria.
  - **Proved** (axioms only propext, Classical.choice, Quot.sound): `lem:turn`; `prop:nonmon-psnonmon`(i) (any modular
    semantics keeping isolated IS, FS in 𝕀) and (ii) (turn form); `prop:polarity-monotone`; `lem:five-semantics`;
    `prop:no-nmn-consistent-polarity` and `lemma:no-nmn-multitree` (five semantics, derivative form as stated);
    `prop:five-monotonicity`; `lemma:dfquad-onepolarity`; `prop:dfquad-support-no-strong`;
    `prop:dfquad-onepolarity-multitree`; the existence results of Sections 4.1–4.2 for DFQuAD, QE, SD-DFQuAD (turn form
    for NM and weak, strong as stated); `rem:nm-min-size` upper bounds.
  - **Figures:** 15 DFQuAD/QE/SD-DFQuAD figure QBAGs generated from the R2 TikZ (`scripts/nme/gen_figures.py`): exact
    final strengths, printed values = exact rounded, topology by `decide`, effects at grid points.
  - **Found:** no errors in the paper; three remarks in the report (domain reading of the hypotheses of
    `prop:polarity-monotone`, the exponent in `prop:dfquad-support-no-strong`, FS ∈ 𝕀 in `prop:nonmon-psnonmon`(i)).
  - **Version:** v4.34.1 despite the L0 recommendation, as lean-lsp-mcp refuses Lean < 4.24 (so the MCP never worked on
    the pinned project) and the layer does not need Tim's files. `lake`/`lean` proxies copied to `~/.local/bin` so the MCP
    server of a session started before elan finds them. `deriving Fintype` is broken in this Mathlib (explicit instances).
  - **Size and cost:** 2,522 hand-written + 1,903 generated lines in about 75 minutes; about $15 at API list prices
    (the plan estimated $180–430 for steps 1–3).
  - **Next:** Tim reviews the design and `Statements.lean`; then the rest of step 3 (`prop:principle-based`,
    `prop:monotonicity-counterexamples`, `prop:depth2`, `prop:depth-bounds`(i)), EB/EBT figures, ℚ/Float regression
    tests, the bridge to Tim's semantics.
- 2026-10-06 (L2; orchestrator only, no agent; Opus). At KC's request: push `claude/lean` (done: new branch on
  `Agents-and-Reasoning/Lean-QBAFs`, `main` untouched), then the rest of step 3, the EB/EBT figures and regression tests.
  - **Proved** (axioms only propext, Classical.choice, Quot.sound; 32 statements in `Statements.lean`):
    `prop:principle-based` for any modular semantics (the paper's grafted QBAG on `B ⊕ Option A`, a locality lemma for
    final strengths); with it `prop:no-nmn-consistent-polarity` and `lemma:no-nmn-multitree` **as stated in the main
    text** (any modular semantics with monotonicity and kept IS; all `x, t` under the own-IS hypothesis);
    `prop:monotonicity-counterexamples` as stated, effects with contributions, plus a Lean proof that (a) is not modular;
    `prop:depth2` (and QE is of its form), the same-h example after it; `prop:depth-bounds`: `D > 0` iff not monotone,
    `D ≤ sup - inf`, and (i).
  - **EB/EBT:** the 9 figure QBAGs (`fig:attack-only-eb`/`-ebt`, `fig:support-only-eb`/`-ebt`,
    `fig:attack-only-multitree-eb`/`-ebt`, `fig:nm-min-3`(e, f), `fig:nm-min-45`(c–f)) with certified rational bounds:
    Taylor bounds on exp checked by `decide +kernel` (no `native_decide`), one checked step per argument. Printed
    values and effects all check (smallest margin 1.6e-4). The existence results of Sections 4.1–4.2, the multitree
    table cells and the `rem:nm-min-size` upper bounds now cover all five semantics.
  - **Regression tests:** `test/test_nme_regression.py` in Lean-QBAFs: exact ℚ evaluation (DFQuAD, QE, SD-DFQuAD; proved
    equal to the real semantics) and certified intervals (EB, EBT; proved to enclose them) against QBAF-py on the 194
    T3 witnesses and the 30 figure effects: 224/224 pass, and Lean's values confirm every claimed effect.
  - **Found** (no false statement): `prop:principle-based` and `prop:depth2` use final strengths in 𝕀 (resp. `u ≥ 0`),
    which their statements do not list; the proof of `prop:depth-bounds`(i) does not treat `t = x` (claim still holds,
    as `f_x` is non-decreasing); `fig:graph-support-only-eb` labels two TikZ pictures (the old one in `% OLD (P31)`
    comments; harmless for LaTeX).
  - **Size and cost:** 4,948 hand-written lines in all (L1 + L2), generated files for 24 figures; L2 about $19 at
    API list prices (`costs/COSTS.md`), so the pilot with its stretch goal cost about $35 against the planned $190–470.
  - **Not done:** `prop:incoming-R`; the QE examples after `prop:depth2` (no IS values in the paper); derivative forms
    of the example effects (need `prop:df-equivalence`); the bridge to Tim's semantics.
- 2026-10-06 (R3; orchestrator only, no agent; Opus). KC asked whether the unchanged Overleaf draft should get the labels
  the Lean statements use; only the corollary of Sec. 4.2 lacked one. At KC's go-ahead: P53 (`cor:pnm-attackonly`, with
  a `% Claude:` comment; new block kind `label`, accepted by `apply_proposals.py` and `r2_checks.py`); P52 (Sec. 2: FS lie
  in I); P34, P36, P39 (the Lean findings on `prop:polarity-monotone`, `prop:depth2`, `prop:depth-bounds`); P44: KC's TO
  CHECK sentence kept, an orange sentence added on what Lean checks and what not. KC: no Lean costs anywhere in the paper;
  the Disclaimer keeps the costs of the work on the paper. Lean-QBAFs `claude/lean`: `Statements.lean` and README cite
  `cor:pnm-attackonly` and the R3 fixes.
- 2026-10-06 (L3; orchestrator only, no agent; Opus). KC asked what comes next in Lean; my answer: Tim's review first
  (KC talks to Tim on 2026-10-07; no PR opened), then `prop:incoming-R` and the derivative forms of the example
  effects, then the regularity of `prop:df-equivalence`. KC: "go ahead" for the first two.
  - **`Regularity.lean`:** the equivalence part of `prop:df-equivalence` for any curve continuous on I and
    differentiable on (0, 1) outside a finite set (mean value theorem on the pieces, by strong induction on the number
    of kinks); `max{0, g}` and `max{0, g}²` along differentiable `g`; under QE and EB every curve is differentiable at
    every point of I, so `prop:df-equivalence` holds for them as stated, and `prop:nonmon-psnonmon`(ii) too.
  - **`Derivatives.lean`:** pairs (value, derivative) over ℚ for DFQuAD and SD-DFQuAD, `DualSound.tracks_curve`
    (soundness where every aggregate is kink-free); `Examples/Contributions.lean`, generated by
    `scripts/nme/gen_contributions.py`: NM and weak effects of the 10 DFQuAD/SD-DFQuAD figures as defined, about 15 s.
  - **`IncomingR.lean`:** `prop:incoming-R` (i)–(iii), the consequences of (ii), the values `0.682`, `0.705`, `0.5`
    (exp bounds by `decide +kernel`) and the remark that the semantics of (ii) violates monotonicity with outgoing edges.
  - **Statements:** 38 (32 after L2); effects with contributions everywhere except under EBT; the corollary with
    contributions via `weakEffectAt_addIsolated` (`x` contributes 0 to the isolated argument).
  - **Found:** no false statement. QE's curves have no kinks (2-Max is differentiable at 0), consistent with
    `rem:kinks`; in `fig:tree-like-dfquad` the exact derivatives give -0.1 at 1/2 and +0.7 at 7/8, as `rem:kinks` says.
    The orange sentence after KC's TO CHECK note (P44) is out of date since L3 (for a next revision, at KC's go-ahead).
  - **Not done:** the regularity for DFQuAD, SD-DFQuAD and EBT (finitely many kinks), so `prop:nonmon-psnonmon`(ii)
    as stated for them; EBT figures with contributions (would need pairs with interval bounds); `rem:kinks`; the
    analytic results; the bridge to Tim's semantics.
- 2026-10-07 (L4; orchestrator only, no agent; Opus). KC: "Do the next step (1 from previous sessions suggestions)",
  i.e. the EBT figures with contributions.
  - **`IntervalDerivatives.lean`:** interval value–derivative pairs (`IDual`: bounds on a value and on its derivative in
    τ(x), and a validity flag; `TracksI`). Sound sum, difference, product, quotient (positive denominator), `exp` (the
    Taylor bounds of `EulerBounds.lean`), outward rounding to 1e-15. EBT's top aggregation on pairs (`topD`) is valid
    only if exactly one of 0 and the parents can be the largest; then the maximum equals that parent near τ(x) and has
    its derivative, so kinks are never crossed silently. `ISound.tracks_curve`: soundness along a topological order.
  - **`Examples/ContributionsEbt.lean`**, generated by `scripts/nme/gen_contributions_ebt.py` (a Python mirror of the
    Lean evaluation, same rounding): NM and weak effects of `fig:attack-only-ebt`, `fig:support-only-ebt`,
    `fig:attack-only-multitree-ebt`, `fig:nm-min-3`(f) as defined; smallest margin 3.3e-4; about 15 s. Central finite
    differences of the plain EBT semantics (mpmath) agree with the certified bounds to 8 digits.
  - **Statements:** `prop_nonmon_attackonly`, `rem_nm_min_size`, `corollary_pnm_attackonly`,
    `prop_pnonmon_supportonly`, `prop_pnonmon_multitree`, `table_multitree_one_polarity` now state EBT with
    contributions; 38 statements, standard axioms only; regression tests 224/224.
  - **Found:** no false statement. Under EBT a contribution is often exactly 0 (in `fig:support-only-ebt` at τ(x) = 1/4
    and 1/2, `b` is the strongest supporter of `t`); the weak effect there is 0 < 0.034. The orange sentence of P44 is
    now out of date on EBT too (for a next revision, at KC's go-ahead).
  - **Not done:** the regularity for DFQuAD, SD-DFQuAD and EBT (finitely many kinks), so `prop:nonmon-psnonmon`(ii)
    as stated for them; `rem:kinks`; the analytic results; the bridge to Tim's semantics.
- 2026-10-07 (L5; orchestrator only, no agent; Opus; same Claude Code session as L4). KC: "Do 2 now", i.e. the
  regularity in `prop:df-equivalence` (finitely many kinks), which the plan had rated the riskiest part.
  - **`PiecewiseAnalytic.lean`:** a local form of the paper's "piecewise analytic": `AnGerm S s f` (on the side `S` of
    `s`, `f` agrees with a function analytic at `s`). Closed under sums, products, powers, quotients (non-zero
    denominator), `exp`, `max{0, .}` and `max`; for `max{0, g}`, Mathlib's isolated zeros theorem gives `g = 0` near `s`
    or `g = (t - s)^n h` with `h(s) != 0`, hence a constant sign on each side (the identity-theorem step). Every curve
    under the five semantics has such germs at every point of I (`five_anGerm`, induction along a topological order;
    EB/EBT need tau in I for the denominator), and by compactness of I such a function is continuous with finitely
    many points of non-differentiability (`regularOn_of_anGerm`). About 330 lines, compiled after one round of name
    fixes.
  - **Statements:** `prop_df_equivalence` (all five, as stated) and `prop_nonmon_psnonmon_ii_five` (as stated); 40
    statements, standard axioms only; full build and regression tests 224/224.
  - **Found:** no false statement; the paper's proof is the one formalised. The P44 sentence is now out of date on
    `prop:df-equivalence` and `prop:nonmon-psnonmon`(ii) too (next revision, at KC's go-ahead).
  - **Not done:** `rem:kinks` (sign changes at kinks, its values); the analytic results; the bridge to Tim's semantics.
- 2026-10-07 (R4; orchestrator only, no agent; Opus). KC: "A revision of the paper proposals that rewrites the P44
  sentence for L3 to L5. The overleaf has not changed." P44's orange sentence now says "as stated" instead of "in their
  derivative-free form" and lists `prop:df-equivalence` and `prop:incoming-R` (with the values in its proof and the last
  sentence of the appendix) as checked. The R3 sentence is kept as `% OLD (P44, R4)`. No fresh download (KC: unchanged), so
  the preview was compared with the uploaded R3 `preview/main.tex` (commit `e7075b6`): one line differs, plus the comment
  line. 38 pages, 55/55 orange spans, marking check clean. Log: `proposals/CHANGELOG.md`, R4.
- 2026-10-07 (L6; orchestrator only, no agent; Opus; same Claude Code session as R4). KC: "Then `rem:kinks`: a small
  step, since its example values come from the existing calculations."
  - **`Kinks.lean`** (825 lines, about 20 s to check): `SignChangeAtKink f s₀` states the remark's claim. At `s₀ ∈ (0, 1)`
    `f` has no derivative within 𝕀, and wherever it has one, the derivative is non-zero, with one strict sign before `s₀` and
    the other after it.
    - DFQuAD (`fig:tree-like-dfquad`): closed-form curves; the contributions to `t` and `t'` are 1/10 and 1/5 on [0, 0.8)
      and 9/10 and 1/5 on (0.8, 1], and the one to `t` does not exist at 0.8, as the remark says.
    - EBT (`fig:attack-only-ebt`): the FS of `x` reaches that of `b` at a single `z ∈ (0.47965, 0.47966)`, found by the
      intermediate value theorem with Taylor bounds on exp. The contribution to `t` is positive before `z` and negative
      after it, wherever it exists. The signs come from the chain rule. At the second kink (`s ≈ 0.0563`, where `σ(b)` and
      `σ(c)` tie), a lemma on minima shows the contribution is still positive. The one-sided contributions at `z` lie in
      [3.033, 3.034]·10⁻⁴ and [−2.296, −2.295]·10⁻³; they come from the L4 interval evaluation, run over τ(x) ∈
      [0.47965, 0.47966] on the two branches of the QBAG.
  - **Found:** no false statement. One gap: the remark names SD-DFQuAD but gives no example. The QBAG of
    `fig:tree-like-dfquad` works under SD-DFQuAD too: the difference of the contributions is −0.039 just before 0.8 and
    +0.76 just after it, and non-zero everywhere else. Lean proves this. A clause in the remark could say so (for KC; not in
    the proposals). R4's P44 sentence still lists `rem:kinks` as not in Lean (next revision, at KC's go-ahead).
    Both done in the next session (R4 amended, below).
  - **Statements:** 41, standard axioms only (`#print axioms` on all 41); full build and regression tests 224/224.
  - **Not done:** the analytic results (`prop:qe-fig4`, `prop:mt-shape`, `prop:eb6`, lower bounds in `rem:nm-min-size`,
    `prop:depth-bounds`(ii)–(iii), Table `table:depths`); the QE examples after `prop:depth2`; the bridge to Tim's semantics.
- 2026-10-07 (R4 amended; orchestrator only, no agent; Opus; new Claude Code session after L6). KC on the two L6 points:
  "Put them in" (the SD-DFQuAD example) and "Yes" (`rem:kinks` onto P44's checked list). R4 was not yet uploaded,
  so both went into R4: P44's orange sentence lists `rem:kinks` as checked; `rem:kinks` (P33) gained a clause for
  SD-DFQuAD (the QBAG of `fig:tree-like-dfquad`; about −0.039 just before 0.8 and +0.76 just after). Against the uploaded
  R3 the preview differs in these two lines plus the OLD comment line. 38 pages, 55/55 orange spans, marking check clean.
  Log: `proposals/CHANGELOG.md`, R4 (amended).
- 2026-10-07 (L7; orchestrator only, no agent; Opus; same Claude Code session as R4 amended). KC: "proceed with the
  next lean step". Chosen from the open analytic results: `prop:mt-shape` and `prop:depth-bounds`(ii) and (iii).
  - **`MtShape.lean`** (566 lines): `prop:mt-shape` as stated, by the paper's proof. Each failing condition makes
    `f_t - f_t'` monotone. If `t` lies on the path to `t'`, `f_t' = Φ ∘ f_t` with `Φ` 1-Lipschitz on 𝕀 (`chain`): every
    argument on the path has one parent that depends on `τ(x)`, and each aggregation and influence function is
    1-Lipschitz (`LipHyp`, all five; the Euler-based one without calculus). The attack-only parity claim is stated for
    every common argument of the two paths.
  - **`DepthEbt.lean`** (95 lines): `prop:depth-bounds`(ii), `D(f_t) < 0.33` under EBT. The bound on
    `ι_w(1) - ι_w(-1)` reduces, with Mathlib's bounds on e, to a cubic with minimum about 4·10⁻⁴ on 𝕀, certified by
    `nlinarith` with two hint terms.
  - **`DepthAmp.lean`** (352 lines): `prop:depth-bounds`(iii) under QE and EB. The construction differs from the
    sketch: `k` copies of `t'` support and `k` copies of `t` attack a new topic `T`, where `x, t, t'` have a strong
    effect (`fig:support-only-qe`, `fig:support-only-eb`). The aggregate of `T` is `k (f_t' - f_t)`, and no sources are
    needed.
  - **Found:** no false statement. `prop:mt-shape`'s proof gives more than its statement: in every multitree-like QBAG
    the two paths have the same polarity (`prop_mt_shape_polarity`). The sketch of `prop:depth-bounds`(iii) could become a
    short full proof with the variant above; its two gadgets are not checked. R4's P44 sentence (not yet uploaded) now
    lists `prop:mt-shape` and `prop:depth-bounds`(ii), (iii) as not in Lean, which is out of date (for KC).
  - **Statements:** 46, standard axioms only (`#print axioms` on all 46); full build and regression tests 224/224.
  - **Not done:** `prop:qe-fig4`, `prop:eb6`, the lower bounds in `rem:nm-min-size`, Table `table:depths`, the QE examples
    after `prop:depth2`; the bridge to Tim's semantics.
- 2026-10-07 (O1, O2 and L8; orchestrator only, no agent; Opus; new Claude Code session after L7). KC: "Make note on
  the previous sessions two optional proposals, we may add them later to the paper. (Eventually we will move out many
  of the results into the appendix, w/o publishing, but good to have them if ready.) And then continue on open:
  prop:qe-fig4, prop:eb6."
  - **Held-back proposals** `proposals/pending.tex` (not read by `apply_proposals.py`; preview and Overleaf unchanged),
    listed in `proposals/INDEX.md` ("Held back"): O1, `prop:mt-shape` for every multitree-like QBAG (the two paths have
    the same polarity; attack-only parity as an instance; statement in P38 and its summary in P24); O2, a full proof
    of `prop:depth-bounds`(iii) instead of the sketch (P39), the variant Lean uses. Both ready to paste, with the old
    text quoted, both checked in Lean (L7).
  - **`AnalyticTools.lean`**, **`QeFig4.lean`**, **`Eb6.lean`** (1,256 lines, each file 15–35 s): both propositions as
    stated, for `G.withIS τ'` with `G` the QBAG of the figure and `τ'` any IS in 𝕀, by the paper's proofs (closed forms of
    the curves; monotone iff a derivative keeps its sign; one-sided derivatives on the pieces between kinks, end points
    included). Details in `QBAFs/NME/README.md`, "Session L8".
  - **Found:** no false statement. One gap: the main text after Figure 6 (P24) says that on its topology strong effects
    occur for some IS under DFQuAD, SD-DFQuAD and QE, citing `prop:eb6`, but the proposition gives only weak effects for
    these three and the sentence after its proof covers DFQuAD only. True: under SD-DFQuAD with
    `(w, w', p, q) = (0.7, 0.3, 1, 0)`, `f_t - f_t'` is `1/20, -1/15, 1/20` at `τ(x) = 0, 1/2, 1`; under QE with
    `(0.4, 0.6, 0.2, 0.8)` about `0.019, -0.101, 0.019` (search: best margins about 0.059 and 0.057). Lean:
    `prop_eb6_strong_examples`. A clause in the sentence after the proof could give them (for KC; not in the
    proposals). R4's P44 sentence (not yet uploaded) also lists `prop:qe-fig4` and `prop:eb6` as not in Lean.
  - **Statements:** 49, standard axioms only (`#print axioms` on all 49); full build and regression tests 224/224.
  - **Not done:** the sentence after the proof of `prop:eb6` (DFQuAD criterion, best margin 0.02); the lower bounds
    in `rem:nm-min-size`, Table `table:depths`, the QE examples after `prop:depth2`; the bridge to Tim's semantics.
- 2026-10-07 (R5; orchestrator only, no agent; Opus; same Claude Code session as L8). KC: "Add those to proposals. Also
  those held back - everything is I think in the appendix so we'll select what we don't need. Also update what's
  needed." R4 was never uploaded, so R5 contains it (upload R5 instead).
  - O1 and O2 moved from `proposals/pending.tex` (removed) into `proposals.tex`: `prop:mt-shape` for every
    multitree-like QBAG (P38; its summary in P24) and a full proof of `prop:depth-bounds`(iii) (P39). After the proof of
    `prop:eb6` (P38): the strong-effect examples under SD-DFQuAD and QE found in L8; P24 cites them. P44: Claude's Lean
    sentence after L7 and L8 (still not in Lean: the QE examples after `prop:depth2`, the lower bounds in
    `rem:nm-min-size`, the DFQuAD criterion after `prop:eb6`, Table `table:depths`). Replaced Claude text already in
    Overleaf kept as `% OLD (P<k>, R5)`.
  - 39 pages, only the draft's own Table 1 error, 55/55 orange spans; marking check clean (143 OLD comment lines).
    Against the uploaded R3 preview (`e7075b6`; KC: Overleaf unchanged) six of its lines change, plus five OLD comment
    lines. Log: `proposals/CHANGELOG.md`, R5; `proposals/INDEX.md`, "Revision R5".
- 2026-10-07 (L9 and R5 amended; orchestrator only, no agent; Opus; same Claude Code session as L8 and R5). KC: "Do 1 and 2
  then", i.e. the lower bounds of `rem:nm-min-size` and the DFQuAD criterion after the proof of `prop:eb6`.
  - **`NmMinSize.lean`** (546 lines): at most two arguments, paths are unique, so `lemma:no-nmn-multitree` applies (all
    five semantics). Sum aggregation: the remark's difference quotients, `Δ_z = λ_z Σ_u ε(u, z) Δ_u` with
    `λ_z ∈ [0, L]`, `L = 3√3/8` (QE) and `1/4` (EB). Three arguments (QE, EB) and four in attack-only QBAGs (EB): the
    sign of `Δ_t` depends only on the edges, so every curve is monotone. This covers all QBAGs of these sizes.
  - **`Eb6Dfquad.lean`** (252 lines): `f_t - f_t'` under DFQuAD has slopes `k`, `μ`, `-k` on three pieces; it rises then
    falls (no strong effect) or falls then rises (the criterion); the figure's best margin is `1/50`, at `(0, 4/5, 1)`.
  - **Found:** no false statement; one detail in the remark's proof (the difference quotient where the two aggregates
    coincide; any `λ ∈ [0, 1/4]` works), not worth a proposal.
  - **R5 amended** (not yet uploaded): P44's orange sentence now lists `rem:nm-min-size` and the sentences after
    `prop:eb6` as checked; still not in Lean: the QE examples after `prop:depth2`, Table `table:depths`.
  - **Statements:** 51, standard axioms only; full build and regression tests 224/224.
