# L0: Lean tooling (report, Claude, 2026-10-05)

## Status per step
| Step | Status |
|---|---|
| 1 elan | done |
| 2 pinned version (cache + build) | done |
| 3 Tim's tests | done (`.lean` files pass; pytest passes only with an adapted copy, see below) |
| 4 Lean MCP server | done (registered, `claude mcp list` says Connected) |
| 5 version trial | done on 2026-10-06 after KC added the permission rule `Bash(git worktree add:*)`; build ran, errors counted, smoke test and disk size of the trial measured afterwards (the first attempt was stopped by Claude Code, low memory). Worktree `Research/Lean-QBAFs-bump`, branch `claude/lean-bump-trial`, left uncommitted. |
| 6 smoke test | done for both projects |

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

## Version trial (run 2026-10-06)
Target: latest stable Mathlib tag `v4.34.1`, whose `lean-toolchain` is `leanprover/lean4:v4.34.1` (Lake 5.0.0). The newer
`v4.35.0-rc1..3` are release candidates and were not used. In the worktree: `lean-toolchain` set to v4.34.1,
`rev = "v4.34.1"` added to the `[[require]]` of `lakefile.toml`, then:
- `lake update`: 1319 s (22 min; clones Mathlib and its packages). `lake exe cache get`: 8908 files, a cache **is** served
  for the tag; 70 s on the second call (first call's download was ~50 min wall time but partly overlapped with `lake update` waits; not timed separately).
- `lake build`: 163 s, **fails** (`lake build -k` does not exist in Lake 5.0.0; plain `lake build` already continues
  past failed independent jobs).
- Errors per file: `QBAFs/QBAF.lean` **8 errors** (lines 183, 191, 229, 233, 234, 250, 254, 255); `QBAFs/Semantics.lean`
  not checked at all: `bad import 'Mathlib.Algebra.BigOperators.Group.Finset'` (the module no longer exists, it was split
  into `Mathlib/Algebra/BigOperators/Group/Finset/{Defs,Basic,...}.lean`) and `QBAFs.QBAF` (failed) is a dependency.
  `QBAFs.lean` fails as a consequence. So the true error count for `Semantics.lean` (787 lines, the bulk of the code)
  is unknown until the import is fixed and `QBAF.lean` compiles. No deprecation warnings were counted (not checked).
- Kinds and examples (all in `QBAF.lean`, the `removeEdge`/`updateStrength` lemmas):
  1. `Tactic 'tauto' failed` after `simp only [attackers, removeEdge, Finset.mem_filter, Finset.mem_erase, and_true]` (l. 183, 191):
     the simp set leaves `x ∈ {source_1 ∈ g.nodes | ...} ↔ ...`, i.e. `Finset.filter` is now displayed/unfolded differently
     (set-builder `Finset.filter` notation), so `Finset.mem_filter` no longer fires.
  2. `rcases failed ... Quot.lift (fun l ↦ y ∈ l) ⋯ ... .val is not an inductive datatype` (l. 229, 250):
     after `simp only [..., Finset.mem_filter, Finset.mem_image]` the goal is stated in terms of `Multiset` membership
     (`Finset.val`) instead of `Finset` membership, so `rintro ⟨⟨x, hx, rfl⟩, -, -, h⟩` has no structure to destruct.
  3. `Invalid ⟨...⟩ notation ... is not an inductive type` (l. 233, 254): same cause as 2.
  4. `No goals to be solved` (l. 234, 255): a later tactic is redundant once `simp` closes the goal differently.
  5. `Semantics.lean`: removed module `Mathlib.Algebra.BigOperators.Group.Finset` (rename).
  Most of the visible errors thus share one root cause: the way `Finset.mem_filter`/`mem_image` unfold in new Mathlib.
- Trial measurements (added later on 2026-10-06): `.lake` 7.18 GB; `~/.elan` now 4.18 GB with both toolchains;
  smoke test (same file as for the pinned project) 101.6 s on the first run (OS file cache cold after a memory-pressure
  episode, so this is a true cold figure), 16.4 s and 12.3 s on the next runs; peak `lean` RSS 1486 MB. All three exit 0.
  So the new Mathlib is clearly heavier than the pinned one: warm check ~12 s vs ~5 s, RSS ~1.5 GB vs ~1 GB (single
  runs, indicative only). The pinned project's cold figure was not measured.
- **Recommendation:** the move looks feasible but is not free: a one-line import fix plus rework of the `simp`/`rcases`
  lemma proofs; the effort for `Semantics.lean` (787 lines) is unknown and probably the larger part. Staying on
  v4.13.0-rc3 is the safe choice for the pilot (cache works, everything passes); move only when new Mathlib lemmas are
  needed, and then as a separate step by Tim. Decision is Tim's.

## For the next session
- Call `lake` as `$env:USERPROFILE\.elan\bin\lake.exe` or with `~/.elan/bin` on PATH; run it inside `Lean-QBAFs`.
- The MCP server `lean-lsp` is registered at local scope for the Research root, `LEAN_PROJECT_PATH` = `Lean-QBAFs`.
  Its tools appear only in new sessions started in `Research`. Ripgrep (`rg`) is optional and was not installed.
- Local loogle is not supported on Windows; the remote API is rate-limited.
- The REPL option of lean-lsp-mcp needs `repl` in the lakefile: not done (would modify Lean-QBAFs).
