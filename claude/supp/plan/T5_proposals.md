# T5: Collect everything into orange LaTeX proposals

## Session prompt
> Read `nme-supp/plan/README.md`, `nme-supp/plan/T5_proposals.md` and all `nme-supp/findings/*.md`. Do T5 yourself
> (no subagents needed, but you may spawn one `nme-researcher` to re-certify all witnesses in
> bulk). Commit locally (push only the `claude/research` branches, never `main`), update `nme-supp/plan/README.md`, and report back with the index.

Precondition: a **fresh** Overleaf snapshot in `nme-supp/overleaf-snapshot/` (ask the user to
download it if it's older than the latest findings). **Met:** a download made on 2026-10-02 at 21:17, after the
latest findings, is byte-identical to the tracked snapshot. Its files keep their 2026-10-01 dates, but it is current
(README, Manual steps 2). Don't ask again.

Steps:
1. Re-certify every witness that a proposal relies on (`certify_*`, both margins > 0) and
   re-run every T* notebook headless. Abort and report if anything fails.
2. Write `nme-supp/proposals/proposals.tex`: one block per proposed change, ordered by position
   in `main.tex`. Each block:
   ```
   %% ---- P<k>: <short title>  [status: PROVED|CERTIFIED|EVIDENCE]  source: findings/T?_?.md
   %% Location: after line "<exact anchor text from main.tex>" (Section x.y)
   %% Kind: insert | replace (old text quoted in comment) | new figure | new appendix item
   \claude{ ... }
   ```
   Every addition is wrapped in `\claude{}`, following the marking conventions in the README.
   Old text is never deleted, only flagged. Keep the proposals **concise and in the authors'
   voice and notation**. The earlier Claude results (Props 4, 10, 12, 14, Remark 7, magnitudes)
   go in as short proposals, so the authors can choose. Prefer short statements with proofs in
   the appendix.
3. Write `nme-supp/proposals/INDEX.md`: a table with id, location, kind, one-line summary,
   status, source findings, and the risk/what a human should check first.
4. Build a local preview: copy the snapshot to `nme-supp/proposals/preview/`, apply all proposals
   with a script (`apply_proposals.py`, anchor-based, failing loudly if an anchor isn't unique),
   compile with MiKTeX pdflatex/bibtex, and fix any LaTeX errors in the *proposals* (never in
   the authors' text). Commit the PDF preview. Every orange span must be visible in it.
5. Don't touch Overleaf. Pasting proposals into Overleaf is a separate, user-approved step
   (via the browser, each change wrapped in `\claude{}`).

Deliverables: `proposals/proposals.tex`, `proposals/INDEX.md`, `proposals/apply_proposals.py`,
`proposals/preview/main.pdf`, plus new figure PDFs to upload.
