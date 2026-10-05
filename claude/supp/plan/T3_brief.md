# T3 orchestrator brief (written by Claude, 2026-10-02)

Read this after `README.md` and `T3_missing_results.md`. It overrides the task file where they differ:
T1/T2 already settled most of what T3 was planned for, so the agents' scopes are narrowed below.

## 1. Table 1 status after T1/T2 (computed by the orchestrator from `findings/T1_witnesses.json` + `T2_witnesses.json`)

Best existing certified witness per cell: `margin (min of mpmath and QBAF-Py)`, `n` = number of arguments, `id`.
Rows: gen = general acyclic, AO = attack-only, SO = support-only, CP = consistent polarity, MT = general multitree,
AOMT = attack-only multitree, SOMT = support-only multitree. A witness in a narrower class backs every wider row
(SOMT ⊂ SO ⊂ CP; AOMT, SOMT ⊂ MT ⊂ CP; everything ⊂ gen).

NM block: rows gen/AO certified for all 5 semantics; rows SO/CP/MT/AOMT/SOMT are ✗ by theory (T2_C2). Not T3's business.

**Weak PNM** (all ✓ cells are backed; DFQuAD AOMT/SOMT are ✗ by T1 C1, PROVED):

| row | QE | DFQuAD | SD-DFQuAD | EB | EBT |
|---|---|---|---|---|---|
| gen  | 3.9e-2 n4 cell62 | 3.0e-1 n6 Fig1 | 6.5e-2 n4 cell66 | 1.6e-2 n4 Fig13 | 3.5e-2 n5 cell70 |
| AO   | 2.1e-2 n8 cell51 | 7.9e-2 n6 cell102 | 1.7e-2 n4 newcell110 | 4.5e-3 n4 newcell120 | 3.4e-2 n4 newcell124 |
| SO   | 3.7e-3 n6 Fig11 | 1.2e-1 n5 cell99 | 7.8e-3 n5 Fig12 | 1.6e-2 n4 Fig13(drawn) | 2.4e-2 n5 Fig14 |
| CP   | 3.9e-2 n4 cell62 | 1.2e-1 n5 cell99 | 6.5e-2 n4 cell66 | 1.6e-2 n4 Fig13 | 3.5e-2 n5 cell70 |
| MT   | 3.9e-2 n4 cell62 | 8.0e-2 n5 Fig6 | 6.5e-2 n4 cell66 | 4.5e-3 n4 newcell120 | 3.5e-2 n5 cell70 |
| AOMT | 1.9e-2 n5 cell103 | ✗ PROVED (C1) | 1.7e-2 n4 newcell110 | 4.5e-3 n4 newcell120 | 3.4e-2 n4 newcell124 |
| SOMT | 3.7e-3 n6 Fig11 | ✗ PROVED (C1) | 7.8e-3 n5 Fig12 | 1.5e-3 n4 cell92 | 2.4e-2 n5 Fig14 |

**Strong PNM** (DFQuAD SO ✗ by T1 C2, DFQuAD AOMT/SOMT ✗ by C1, all PROVED):

| row | QE | DFQuAD | SD-DFQuAD | EB | EBT |
|---|---|---|---|---|---|
| gen  | 1.5e-2 n4 cell62 | 1.0e-1 n6 Fig1 | 2.7e-2 n4 cell66 | 3.5e-3 n23 Fig13plot | 1.2e-2 n5 cell70 |
| AO   | 6.9e-3 n6 T2C1-P32i | 1.9e-2 n6 cell102 | 4.9e-4 n7 T2C1-P32i | **5.7e-5 n7 cell57** | 8.5e-4 n7 T1-side |
| SO   | 1.0e-3 n6 Fig11 | ✗ PROVED (C2) | 2.9e-3 n5 Fig12 | 3.5e-3 n23 Fig13plot | 1.0e-2 n5 Fig14 |
| CP   | 1.5e-2 n4 cell62 | 2.0e-2 n5 Fig6 | 2.7e-2 n4 cell66 | 3.5e-3 n23 Fig13plot | 1.2e-2 n5 cell70 |
| MT   | 1.5e-2 n4 cell62 | 2.0e-2 n5 Fig6 | 2.7e-2 n4 cell66 | 5.4e-4 n7 T1-side-EB-SO | 1.2e-2 n5 cell70 |
| AOMT | 3.6e-3 n5 cell103 | ✗ PROVED (C1) | 2.8e-4 n7 T1-side | **OPEN** | 8.5e-4 n7 T1-side |
| SOMT | 1.0e-3 n6 Fig11 | ✗ PROVED (C1) | 2.9e-3 n5 Fig12 | 5.4e-4 n7 T1-side-EB-SO | 1.0e-2 n5 Fig14 |

So: **the only open cell is strong PNM / EB / attack-only multitree.** T1 found nothing there (6 templates ×
20,000 random 2-decimal assignments, 0.05-grid on 3 depth-1 templates, 3,000 random AO multitrees with 4–6 args),
and showed depth-1 templates are impossible for EB and SD-DFQuAD (σ(t)=σ(t') is linear in e^{-τ(x)} resp. τ(x)).
Everything else is about (a) independent checks of the T1 proofs C1/C2, (b) closed forms and structure, and
(c) better witnesses: smaller, nicer numbers, larger margins (bold = worst).

## 2. A structural hint for multitrees (check it, don't trust it)

In a multitree there is exactly one path x→t and one path x→t'. They share a prefix x→…→b and then split for
good (re-merging would create two paths to the merge node; b may equal x, t or t'). Every argument on these paths
has exactly one x-dependent parent, all its other parents have constant FS. So for a modular semantics,
f_n(s) = φ_n(f_p(s)) for a monotone one-variable map φ_n (increasing for a support edge, decreasing for an attack),
determined by τ(n) and the constant contributions of n's other parents. Hence Δ(s) = g(u) − h(u) with
u = f_b(s) monotone in s, where g, h are compositions of such maps along the two branches. Strong PNM in a multitree
⇔ g − h has two sign changes on the achievable u-interval. This turns the multitree search into a search over two
chains of parameterised 1-D maps (plus the prefix, which only restricts the u-interval), and it is the natural setting
for impossibility proofs ("for semantics σ and polarity P, g − h changes sign at most once").
For sum aggregation (QE, EB) several constant co-parents of the same polarity add up, so one co-parent per node
with an aggregate offset in [0, m] covers m of them. For top aggregation (EBT) and product aggregation they do not
simply add.

## 3. T3 conventions (in addition to README)

* **Do not edit `nme-nb/claude/nmelib.py`** while the parallel agents run (merge conflicts). Put helpers in
  `nme-nb/claude/t3_<agent>_helpers.py` (agent = b1, b2a, b2b, b3) and import nmelib from there. B3 may merge.
* CPU: the machine has 8 cores and three agents run at once. Use at most **2 worker processes** each
  (e.g. `differential_evolution(..., workers=2)` or a 2-process pool). Long searches run as background scripts
  that write results to `nme-nb/claude/t3_data/<agent>/` (keep each file < 5 MB; JSON or small npz). Keep single
  runs bounded (≈ 30 min). The notebook then loads and summarises the cached results, and re-certifies every
  reported witness live.
* Deliverables per agent: `nme-nb/claude/T3_<Agent>.ipynb` (executed, first cell "Notebook by Claude (task T3,
  agent <Agent>)"), `nme-supp/findings/T3_<Agent>.md`, `nme-supp/findings/T3_<Agent>_witnesses.json`.
  If the harness refuses to let you write the findings `.md`, put its full text in your final report instead.
* Witness JSON: a list of records in the T1 format (`id, semantics, effect, graph{tau (dict), att, sup}, x, t, t2,
  points, margin_mp, margin_qbafpy, topology{attack_only, support_only, multitree, consistent_polarity}, paper_ref,
  notes`), semantics as QBAF-Py names (`QuadraticEnergy, DFQuAD, SquaredDFQuAD, EulerBased, EulerBasedTop`),
  effect in `NM | weakPNM | strongPNM`, id prefixed `T3<agent>-` (e.g. `T3B2b-EB-AOMT-strong-1`). Add these fields:
  `n_args` (int), `x_reaches_both` (bool), `also_strong` (bool or null; for weakPNM records: does the same graph with
  the same x,t,t' also have strong PNM), `nice` (bool: every τ and every witness point has ≤ 2 decimals),
  `cells` (list of `"<block>/<row>/<sem>"`, block in weakPNM|strongPNM, row in gen|AO|SO|CP|MT|AOMT|SOMT,
  sem as in the table header above; list every row the witness backs), `agent`.
* Rows SO/CP/MT/AOMT/SOMT need x to reach both t and t' (it does automatically where NM is impossible). In gen/AO,
  prefer witnesses where x reaches both.
* A witness "for a human reader" (B3's criterion; aim for it now): few arguments, τ and witness points with ≤ 2
  decimals (ideally points 0, s, 1), large margin. Always round to 2 decimals and re-certify; report both the
  rounded and the raw-optimum margin when they differ a lot.
* Margins below 1e-6 must be flagged; below 1e-4, say so in the notes.
