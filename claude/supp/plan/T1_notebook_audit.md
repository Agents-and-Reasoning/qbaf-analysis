# T1: Notebook audit and reproduction of the journal figures

## Session prompt (paste into a fresh session in `Research/`)
> Read `nme-supp/plan/README.md` and `nme-supp/plan/T1_notebook_audit.md`. You are the orchestrator for T1. Spawn
> one `nme-researcher` agent with the agent prompt below, review its output critically (re-run
> the notebook yourself), commit on the `claude/research` branches and push them as a backup (never `main`), and
> update the status table and session log in `nme-supp/plan/README.md`. Report back briefly.

## Agent prompt
Audit `nme-nb/non_monotonic_effects.ipynb` against the journal draft. Its source is the Overleaf
snapshot `nme-supp/overleaf-snapshot/main.tex` (plus the figure PDFs next to it). There is no
compiled PDF in the repo, so build one first (see "Journal draft source" in `nme-supp/plan/README.md`)
and use it for the figure, proposition and table numbers. Work on the local branch
`claude/research`.

1. **Reproduce every journal figure** (Figs 1, 3–14). For each one, encode the QBAG in
   `nmelib`, check the initial and final strengths printed in the figure, check the claimed
   effect and semantics, and certify a witness. Check the topology label (attack-only,
   support-only, multitree-like, consistent polarity) with the predicates. Note that Fig 1
   edge polarities may be hard to read in the PDF. The notebook cells hold the ground truth.
2. **Map notebook cells to the paper**: for each section/cell, record the claim (heading), the
   actual graph, whether the claim holds (certified), and the paper figure it backs, if any.
   Known suspects: cell 97 ("attack-only multitree, QE") is a copy of the support-only
   example; cell 99 (DFQuAD "attack-only multitree") uses supports; cell 102 (under SD-DFQuAD)
   runs DFQuAD; cell 77 (EB "support-only") uses only attacks; cells 101/107/109 are empty;
   cells 103/106 are duplicates; cell 104 passes `allow_cycles=True`. Also check whether journal
   Fig 13 (EB support-only) is really an EB example or a copy of Fig 5.
3. **Fix the notebook**:
   - *Obvious fixes* (wrong semantics string, mislabeled heading, empty cells): edit in place.
     Add a markdown cell right above each one: `> **[Claude]** changed: <what>, because <why>.`
   - *Non-trivial issues* (a claim with no valid example): don't delete anything. Add new cells
     below with a `[Claude]` markdown explanation and, where possible, a correct certified
     example. Leave the full search to T3 and just say so.
   - Leave the Colab install cell, but add a `[Claude]` note on running locally
     (`Research/.venv`, kernel `nme`).
   - Re-execute the whole notebook headless, skipping the install cell, and save it with
     outputs. Keep the diff minimal: don't reformat or reorder existing cells.
4. Deliverables: the fixed notebook; `nme-nb/claude/T1_audit.ipynb` (reproduction of all
   journal figures with certification); `nme-supp/findings/T1_audit.md` with two tables
   (journal figure → reproduced? values match? topology correct? margin; notebook cell → claim
   → valid?) and a list of discrepancies the authors must look at, most important first;
   `nme-supp/findings/T1_witnesses.json`.

## Orchestrator checks
- Before spawning the agent, check that `nme-supp/overleaf-snapshot/main.tex` exists, and build
  the PDF once as described in the README. If the snapshot is missing, stop and ask the user.
- `git diff --stat` on nme-nb: only expected cells changed, every change has a `[Claude]` note.
- Re-run `T1_audit.ipynb` headless and confirm 0 errors.
