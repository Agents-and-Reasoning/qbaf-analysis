# L0: Lean tooling (written by Claude, 2026-10-05)

Step 0 of the pilot planned in `lean_formalisation.md` (same folder; since 2026-10-14 a summary of the finished work). Goal: a working, measured Lean 4 + Mathlib setup on
KC's laptop, so that the next session can start on the formalisation straight away. No Lean proofs in this task.

## Session prompt
> Read `qbaf-nonmonotonic-effects/claude/supp/plan/README.md` and `qbaf-nonmonotonic-effects/claude/supp/plan/L0_tooling.md`, then do task L0 yourself (no subagents). I (KC) authorise everything listed under "Allowed" in L0_tooling.md, including installing elan with its official installer script, installing uv and lean-lsp-mcp at user level, registering the MCP server with Claude Code at local scope, editing my user PATH and ~/.bashrc, and downloading the Mathlib caches. I am asleep while you work: do not wait for me; if a step is blocked, record why and continue with the next one. Do not modify, commit or push anything tracked in Lean-QBAFs. At the end, write the report, update the plan README and the cost log, commit to `claude/research` in qbaf-nonmonotonic-effects and push that branch (never `main`).

## Context
- Machine: Windows 11, i7-8550U (4 cores, 8 threads), 16 GB RAM, about 117 GB free on `C:`. elan, Lean and lake are
  not installed (checked 2026-10-05). Sessions start in `C:\Users\kcyra\Desktop\git\Research`.
- `Research/Lean-QBAFs`: co-authors' repo (`Agents-and-Reasoning/Lean-QBAFs`), `main` at `b26e32f`, Tim's initial
  commit. Toolchain `leanprover/lean4:v4.13.0-rc3`; Mathlib pinned in `lake-manifest.json`; `.lake/` is gitignored.
  Tests: `test/*.lean`, run by `test/test_*.py` (pytest; `test/requirements.txt` = pytest + QBAF-Py from git).
- `Research/.venv` (Python 3.14) already has QBAF-Py. Use `.venv/Scripts/python`.

## Allowed
- elan via its official installer (https://github.com/leanprover/elan, Windows instructions): user level, `~/.elan`.
  Run it non-interactively (read the script's parameters first), with no default toolchain or the one Lean-QBAFs pins.
- Lean toolchains through elan, and Mathlib caches through `lake exe cache get` (several GB each).
- uv (user level), if lean-lsp-mcp needs it; lean-lsp-mcp itself (https://github.com/oOo0oOo/lean-lsp-mcp).
- `claude mcp add` at **local** scope (stored in `~/.claude.json`, no file in any repo).
- User PATH and `~/.bashrc` / `~/.bash_profile`, so that `lake` works in new PowerShell and Git Bash shells.
- `git config --global core.longpaths true`, only if git or lake fails on long paths.
- A git worktree of Lean-QBAFs at `Research/Lean-QBAFs-bump` on a local branch `claude/lean-bump-trial` (step 5).
  Never push it.
- pytest into `.venv` if missing.

Not allowed: editing tracked files in Lean-QBAFs, pushing anything to Lean-QBAFs, porting Tim's code, starting the
formalisation, touching the paper or Overleaf.

## How to work
- Downloads and builds take long. Run them in the background and wait for them to finish (Monitor or an until-loop),
  instead of polling with short sleeps. This keeps the session cheap.
- The installer changes PATH for new processes only. In this session, call the tools by full path
  (`$USERPROFILE/.elan/bin/lake.exe`, `elan.exe`, `lean.exe`), or set PATH per command.
- If a step still fails after 2–3 reasoned attempts, record the error in the report and move on.
- Time every long step. Peak memory of a `lean` process: watch `Get-Process lean` (PeakWorkingSet64) while it checks a file.

## Steps
1. **elan.** Install it. Check `elan --version` in a new PowerShell and in `bash -lc` (Git Bash). Note which `bash`
   PowerShell and Python find (`where.exe bash`): on Windows, `bash` can resolve to WSL instead of Git Bash.
2. **Pinned version.** In `Lean-QBAFs`: `lake exe cache get`, then `lake build`. Record the time and download size.
   If no cache is served for the pinned Mathlib commit, do not build Mathlib from source (many hours on this CPU).
   Record that and go on with step 5.
3. **Tim's tests.** Check each `test/*.lean` with `lake env lean`. Then run pytest from `Lean-QBAFs` with
   `.venv/Scripts/python -m pytest`. The Python tests call `bash -lc "cd <REPO_ROOT> && lake env lean ..."`, and on
   Windows `REPO_ROOT` contains backslashes, which bash strips. So they will probably fail here for that reason
   alone. If so, do not edit Tim's files: copy `test/` to the scratchpad, adapt only that call (e.g.
   `subprocess.run(["lake", "env", "lean", LEAN_FILE], cwd=REPO_ROOT)`), and run the copy. Record the portability
   issue for Tim.
4. **Lean MCP server.** Install lean-lsp-mcp as its README says. Register it with `claude mcp add` at local scope,
   for the Research root (where sessions start), with the Lean project path pointing to `Lean-QBAFs`. Check it with
   `claude mcp list` (it must say connected). Its tools only appear in new sessions, so that check is enough.
   Record the exact command used.
5. **Version trial (measure only, for Tim's decision).** Find the latest Mathlib release tag and the Lean version it
   uses. In the worktree `Research/Lean-QBAFs-bump` (branch `claude/lean-bump-trial`), set `lean-toolchain` and the
   Mathlib requirement to that release, run `lake update`, `lake exe cache get` and `lake build`. Do **not** fix
   anything. Record the number of errors per file and the main kinds (renamed lemmas, deprecations, tactic changes),
   with 3–5 typical examples. Leave the worktree in place, uncommitted.
6. **Smoke test.** Write a scratch file in the scratchpad, e.g. `import Mathlib.Analysis.SpecialFunctions.Exp` and
   `example : (2:ℝ) + 2 = 4 := by norm_num`. Check it with `lake env lean <file>`, run from each project (pinned and
   trial). Record the time of a cold and a warm check.

## Report
Write `claude/supp/findings/L0_tooling.md`:
- Status per step (done / failed / skipped, with the reason).
- Versions installed (elan, Lean, Mathlib commit or tag for each project, lean-lsp-mcp, uv).
- The commands that worked on this machine, in order, so the setup can be repeated.
- Measurements: download sizes, `lake build` times, check times (cold and warm), peak RAM of one `lean` process,
  disk used by `~/.elan` and each `.lake/`.
- Tim's tests: results, and the Windows portability issue if confirmed.
- The version trial: error counts and examples, and a recommendation (stay or move), with the effort to port.
- Anything the next session needs to know (e.g. how to call lake, how to use the MCP tools).

Then: add an L0 row to the status table in `plan/README.md` and a session log entry; add the session to
`costs/sessions_labels.json` (task `L0`) and run `.venv/Scripts/python qbaf-nonmonotonic-effects/claude/supp/costs/session_costs.py`;
commit (report, README, costs) to `claude/research` in qbaf-nonmonotonic-effects and push that branch.

Expected cost: small (mostly waiting). Running it with Sonnet keeps it cheaper:
`.\qbaf-nonmonotonic-effects\claude\supp\plan\launch_task.ps1 -Task L0_tooling.md -Hours 0 -Model sonnet`.
