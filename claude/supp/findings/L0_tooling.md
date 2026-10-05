# L0: Lean tooling (report, Claude, 2026-10-05)

## Status per step
| Step | Status |
|---|---|
| 1 elan | done |
| 2 pinned version (cache + build) | done |
| 3 Tim's tests | done (`.lean` files pass; pytest passes only with an adapted copy, see below) |
| 4 Lean MCP server | done (registered, `claude mcp list` says Connected) |
| 5 version trial | **not done**: the permission classifier of the session denied the command that would have created the worktree `Lean-QBAFs-bump` (branch `claude/lean-bump-trial`) and edited `lakefile.toml` / `lean-toolchain` there ("Modify Shared Resources"). Nothing was created or changed; a follow-up read-only check was denied too, so the state of `Lean-QBAFs` branches/worktrees was not re-checked. No Mathlib bump data. |
| 6 smoke test | done for the pinned project only (trial project does not exist) |

Nothing tracked in `Lean-QBAFs` was modified (`git status` clean after every step).

## Versions
- elan 4.2.4 (2026-08-25), installed with `elan-init.ps1 -NoPrompt $true -DefaultToolchain none`.
- Lean 4.13.0-rc3 (x86_64-w64-windows-gnu, commit 01d414ac36dc), pulled by lake from `lean-toolchain`.
- Mathlib: commit `0d4b02ed386a928bde1684cb15c64b7e2a1aa38d` (from `lake-manifest.json`, `inputRev: master`).
- uv 0.12.23; lean-lsp-mcp 0.31.0 (run through `uvx`).
- Latest Mathlib tags seen (not used): `v4.34.1` (stable), `v4.35.0-rc3`.

## Commands that worked (in order)
```powershell
# 1. elan (downloaded https://elan.lean-lang.org/elan-init.ps1 first, read it, then:)
.\elan-init.ps1 -NoPrompt $true -DefaultToolchain none      # user PATH gets ~\.elan\bin
# bash side
echo 'export PATH="$HOME/.elan/bin:$PATH"' >> ~/.bashrc
printf '[ -f ~/.bashrc ] && . ~/.bashrc\n' >> ~/.bash_profile
# 2. in Research/Lean-QBAFs (Git Bash, PATH including ~/.elan/bin)
lake exe cache get ; lake build
# 4. uv + MCP, from Research/
irm https://astral.sh/uv/install.ps1 | iex
claude mcp add lean-lsp --scope local -e LEAN_PROJECT_PATH=C:/Users/kcyra/Desktop/git/Research/Lean-QBAFs -- C:\Users\kcyra\.local\bin\uvx.exe lean-lsp-mcp
# pytest into the venv
uv pip install --python .venv\Scripts\python.exe pytest
```
`elan --version` works in a new `bash -lc` (Git Bash). In this PowerShell, `bash` is **not on PATH** (`Get-Command bash`
finds nothing; only `wsl.exe` exists), so `where.exe bash` is only meaningful inside Git Bash. Open new shells for
PATH changes; in the current session use `$env:USERPROFILE\.elan\bin`.

## Measurements
- Toolchain download: ~1.2 GB in `~/.elan` after the first use (Lean 4.13.0-rc3 only).
- `lake exe cache get`: 5167 files, 100 % success, 313 s total (97.7 s of that decompressing). No source build needed.
- `lake build` after the cache: 61 s (1421 jobs; Mathlib came from the cache).
- Disk: `~/.elan` 1.2 GB, `Lean-QBAFs/.lake` 5.0 GB.
- Checking one test file (`lake env lean test/*.lean`): 6-7 s each. Smoke test (import of
  `Mathlib.Analysis.SpecialFunctions.Exp` plus `norm_num` on reals): 5.1-5.7 s (3 runs; the first lake call after the
  build was already warm, so no separate cold figure). A truly cold check (cleared OS file cache) was not measured.
- Peak RAM of one `lean` process checking `test/graph_operations.lean`: 993 MB (PeakWorkingSet64).
- pytest (adapted copy): 75 passed in 37 s.

## Tim's tests
- `lake env lean test/*.lean`: all 6 files elaborate (exit 0); outputs are the expected value tables.
- `pytest` from `Lean-QBAFs` as shipped: **75 errors**, before any Lean code runs. Two portability problems:
  1. In PowerShell (and for Python started from it) `bash` is not found: `FileNotFoundError: [WinError 2]`.
  2. With Git Bash on PATH it is found, but `cd {REPO_ROOT}` gets a Windows path with backslashes, which bash strips:
     `cd: C:UserskcyraDesktop...: No such file or directory`.
  Fix for Tim (not applied; his files are untouched): `subprocess.run(["lake", "env", "lean", LEAN_FILE], cwd=REPO_ROOT, ...)`
  in all six `test_*.py` (one line each, line 41, and line 68 in `test_graph_operations.py`). It also needs `lake` on PATH.
- With that change in a copy (`scratchpad/lq/test`, REPO_ROOT hard-coded to the repo): **75 passed**.
  Besides, pytest was missing in `.venv` and was installed (9.1.1).

## Version trial
Not run (see step 5). Open question for Tim remains. If wanted, the next session needs the user's explicit OK, or a
shell where `git worktree add` in `Lean-QBAFs` is allowed. Rough expectation, unmeasured: the cache for `v4.34.1` is
likely to exist, so the work would be the port, not the build.

## For the next session
- Call `lake` as `$env:USERPROFILE\.elan\bin\lake.exe` or with `~/.elan/bin` on PATH; run it inside `Lean-QBAFs`.
- The MCP server `lean-lsp` is registered at local scope for the Research root, `LEAN_PROJECT_PATH` = `Lean-QBAFs`.
  Its tools appear only in new sessions started in `Research`. Ripgrep (`rg`) is optional and was not installed.
- Local loogle is not supported on Windows; the remote API is rate-limited.
- The REPL option of lean-lsp-mcp needs `repl` in the lakefile: not done (would modify Lean-QBAFs).
