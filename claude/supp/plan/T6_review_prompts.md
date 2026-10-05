# T6: Fresh critic and worker sessions (run by the user)

Run each in a fresh Claude Code session started in `Research/`, critic first. The worker starts only
after the critic has written `REVIEW.md`. From the `Research/` folder, in a terminal of your own:

    .\nme-supp\plan\launch_task.ps1 -Task T6_review_prompts.md -Section 'Critic prompt' -Hours 0
    .\nme-supp\plan\launch_task.ps1 -Task T6_review_prompts.md -Section 'Worker prompt' -Hours 0

Both `claude/research` branches have open draft PRs into `main` (2026-10-04), which pick up every push.

## Critic prompt
> You are reviewing proposed additions to a human-authored research paper on nonmonotonic and
> pseudo-nonmonotonic effects in quantitative bipolar argumentation graphs. Read
> `nme-supp/plan/README.md` (context only; you are not bound by its plan), the authors' current text
> `nme-supp/overleaf-snapshot/main.tex`, the proposals `nme-supp/proposals/proposals.tex` and
> `INDEX.md`, and the evidence in `nme-supp/findings/` and `nme-nb/claude/*.ipynb`.
> Be adversarial. For each proposal: (1) is it correct? Re-check proofs line by line and
> re-certify witnesses independently with your own code in `Research/.venv` (QBAF-Py is installed);
> don't trust `nmelib.py` without spot-checking it against QBAF-Py. (2) Does it conflict
> with, or quietly change, anything the authors claim? (3) Is it needed, and does it fit a
> paper written by humans for humans, or is it padding? (4) Is it marked as the header of
> `proposals.tex` says (`\claude{}` in orange for Claude's text, `\KC{}` for KC's own changes, a red
> TO CHECK for points the authors still have to verify)? Give the red TO CHECK items the most care:
> KC could not check them, so your verdict there matters most.
> Also review the authors' existing claims that the proposals rely on.
> Write `nme-supp/proposals/REVIEW.md`: per proposal, a verdict (accept / revise / drop) with
> reasons and the evidence you computed, then a list of problems in the existing text.
> Don't edit the proposals or the paper. Commit `REVIEW.md` (and any notebook or script you wrote)
> on `claude/research` and push that branch, never `main`.

## Worker prompt
> Read `nme-supp/plan/README.md`, `nme-supp/proposals/REVIEW.md`, `proposals.tex` and `INDEX.md`. Address
> every "revise" item and remove "drop" items (keep a log in `proposals/CHANGELOG.md`),
> re-certifying anything you change with code. Rebuild the preview (`apply_proposals.py`,
> pdflatex) and make sure every addition stays marked as the header of `proposals.tex` says:
> `\claude{}` for Claude's text. Don't change KC's `\KC{}` text and don't remove a red TO CHECK;
> those are KC's to resolve (you may add the critic's finding next to one). Commit on
> `claude/research` and push only the `claude/research` branches, never `main`. Don't edit Overleaf.
> Report what changed and what is still disputed.
