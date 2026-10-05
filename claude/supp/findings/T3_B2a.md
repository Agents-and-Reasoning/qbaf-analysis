# T3 / agent B2a: weak pseudo-nonmonotonic effects (Table 1, weak-PNM block): minimal sizes and best witnesses

Written by Claude (task T3, agent B2a, 2026-10-02). The agent finished every search and the final build, then hit the API
spend limit before it wrote its report. The orchestrator assembled this file in the next session (2026-10-02). It used:
the agent's proofs (its scratch file `proofs.md`, reproduced in §3 with the corrections listed in §7), the agent's draft
header (session log), the tables printed by `t3_b2a_report.py` from the final witness file, and the executed notebook.
§7 is the orchestrator's review. Proposals only: the authors decide.

**Evidence.**
* `nme-nb/claude/T3_B2a.ipynb`: rebuilt from `t3_b2a_make_nb.py` and executed by the orchestrator (kernel `nme`,
  0 errors, 442 s). It loads the cached searches, re-runs the cheap parts live (all 3-argument shapes, the symbolic
  facts, the Lemma C / Lemma T checks, the 3-argument NM side result) and re-certifies every reported witness (mpmath
  60 digits and QBAF-Py, topology predicates, strong-PNM check, NM-on-topic check). "[nb §k]" points to its sections.
* `nme-supp/findings/T3_B2a_witnesses.json`: 112 records, all CERTIFIED. Brief §3 format plus `t_t2_incomparable`,
  `nm_on_topic`, `selected_for`, `raw_optimum`, `method`, `strong_check`.
* Scripts in `nme-nb/claude/`: `t3_b2a_helpers.py` (reduced shapes, batched evaluator, margins, nice refinement),
  `t3_b2a_search.py` (resumable search), `t3_b2a_queue2.sh`, `t3_b2a_queue3.sh` (the runs), `t3_b2a_build.py`
  (refinement, certification, JSON), `t3_b2a_report.py` (tables of §1, §2), `t3_b2a_make_nb.py` (notebook).
  Data: `nme-nb/claude/t3_data/b2a/` (`n*_full*.json`, `n*_screen*.json`, `summary.json`, `candidates.json`,
  `refine_cache.json`, each < 5 MB; the raw `*.part.jsonl` search logs are git-ignored).

**Conventions.** x = contributor, t, t' = topics, s = τ(x), Δ(s) = σ(t) − σ(t'). A weak PNM is a triple s1 < s2 < s3
with Δ(s2) strictly above or strictly below both Δ(s1) and Δ(s3). This is equivalent to Def 3.1 for the five semantics
(T2_C1 §3). Margin = the smaller of the two gaps. Reported margins are min(mpmath, QBAF-Py). Rows gen, AO, SO, CP, MT,
AOMT, SOMT as in the brief. "Nice" means every IS and witness point has ≤ 2 decimals; "simple" means IS with 1 decimal.
Topic variants:
* *any*: t may reach t' or vice versa;
* *incomp*: neither topic reaches the other. Every figure in the paper is drawn this way.

In rows gen/AO, where NM exists, only *genuine* witnesses are reported: neither σ(t) nor σ(t') alone is nonmonotonic
(certified with `find_nm` / `certify_nm`). Otherwise the "weak PNM" would just be an NM on one topic. In every witness,
x reaches both topics. Status labels: PROVED / CERTIFIED / EVIDENCE / CONJECTURE.

## 0. Summary

| # | Result | Status |
|---|---|---|
| 1 | Every weak-PNM cell not ruled out by T1 C1 has a certified witness with 2-decimal IS, all with points (0, s, 1). The margin beats the best T1/T2 witness in every cell, by a factor of 1.05 (EBT AO/AOMT) to 94 (QE SO); exact factors from the witness files. Largest: DFQuAD gen/CP margin **1** (4 arguments; the maximum possible in CP), QE gen/CP 0.5 (n5), SD-DFQuAD 0.42 (n5); MT with 4 arguments: QE 0.2, SD-DFQuAD 1/3, DFQuAD 1/2 (optimal for that graph); SO: QE 0.0037 → 0.35, SD-DFQuAD 0.0078 → 0.30, DFQuAD 0.12 → 0.78; EB 0.016 → 0.072 (gen/SO/CP, n6) | CERTIFIED |
| 2 | **Minimal number of arguments.** Rows gen, AO, SO, CP: 3 for all five semantics. Rows MT, AOMT, SOMT: 3 for EB and EBT, 4 for QE and SD-DFQuAD (and for DFQuAD in MT). With incomparable topics: 4 for QE, DFQuAD and SD-DFQuAD in every row, 3 for EB and EBT | PROVED (Prop N3, Cor N3), upper bounds by CERTIFIED witnesses |
| 3 | Complete classification of the 3-argument QBAGs (15 shapes × 5 semantics, Prop N3) | PROVED (negative cases), CERTIFIED (positive cases) |
| 4 | Lemma R: reduced shapes suffice. x is parentless, constants point only into x's descendants, every argument is an ancestor of a topic, and in rows SO/CP/MT/AOMT/SOMT no argument dominates both topics | PROVED |
| 5 | Lemma C: in a multitree, if one topic reaches the other, Δ is monotone. This is B1's Theorem `thm:no-pnm-path`, found independently | PROVED |
| 6 | Prop EB-fork: closed-form criterion for the 3-argument fork x→t, x→t' under EB/EBT | PROVED |
| 7 | Lemma T (twin topics; QE, DFQuAD, SD-DFQuAD): Δ = (τ(t) − τ(t'))·(1 − h(\|α\|)). Cor T1/T2: optimal margins of two 4-argument graphs in closed form: multitree h(1/2) = 1/5, 1/3, 1/2; consistent polarity h(c*) = 4/13, 2/5, 1 | PROVED |
| 8 | Remark SO-DFQuAD: complete support-only DAGs with all IS 0 give margin (1 − 1/k)·k^(−1/(k−1)), k = 2^(n−2): 0.25, 0.47, 0.65, 0.78 for n = 3..6, → 1 | values PROVED; optimality EVIDENCE for n ≤ 4 only (§7) |
| 9 | EB under attacks: weak-PNM margins stay small. The best found are 6.5e-3 in AO (n ≤ 6) and 4.8e-3 in AOMT, the latter flat for n = 3..6 | EVIDENCE |
| 10 | Side result (NM block): with 3 arguments, NM occurs under DFQuAD, SD-DFQuAD and EBT (also attack-only), but not under QE or EB (these need ≥ 4) | PROVED (QE, EB), CERTIFIED (others) |
| 11 | Side result (strong-PNM block): `QE-n3-035` (attack-only, 3 arguments) also has a strong PNM at its points (0, 0.32, 1), margin 2.0e-2. Before: 6.9e-3 with 6 arguments (T2). 3 is the absolute minimum. Orchestrator record `T3orch-QE-AO-strong-n3` in `T3_orch_witnesses.json` | CERTIFIED (agent's check, orchestrator's record and re-check, §7) |

## 1. Per-cell results

For each cell and topic variant:
* n_min: the least n with a witness;
* "minimal": the best nice witness at n_min;
* "best": the best nice witness found with n ≤ 6;
* "simple": the best 1-decimal witness at n_min or n_min + 1.

Entries are "id, n, margin" (ids without the prefix `T3B2a-`), with margin = min(mpmath, QBAF-Py). "(strong)" means the same
QBAG and points also have a strong PNM. The T1 column is the best witness from the brief §1 (margin, n); gain = best / T1, from the brief's rounded values (exact factors in §0 item 1).
The lower bound for n_min = 4 is Cor N3 (§3). [nb §7]

**Topics: any**

| row | sem | n_min | lower bound | minimal: id, margin | best (n ≤ 6): id, n, margin | simple (1-dec.): id, n, margin | T1 (margin, n) | gain |
|---|---|---|---|---|---|---|---|---|
| gen | QE | 3 | 3 (trivial) | QE-n3-001, 0.223 | QE-n5-002, n5, 0.5 | QE-n4-004, n4, 0.338 | 0.039, n4 | 12.8× |
| gen | DFQuAD | 3 | 3 (trivial) | DFQuAD-n3-009, 0.5 | DFQuAD-n4-010, n4, 1 | DFQuAD-n4-011, n4, 1 | 0.3, n6 | 3.3× |
| gen | SD-DFQuAD | 3 | 3 (trivial) | SD-DFQuAD-n3-013, 0.256 | SD-DFQuAD-n5-014, n5, 0.418 | SD-DFQuAD-n4-016, n4, 0.388 | 0.065, n4 | 6.4× |
| gen | EB | 3 | 3 (trivial) | EB-n3-019, 0.0144 | EB-n6-020, n6, 0.0724 | EB-n4-022, n4, 0.0223 | 0.016, n4 | 4.5× |
| gen | EBT | 3 | 3 (trivial) | EBT-n3-027, 0.0215 | EBT-n4-028, n4, 0.0586 | EBT-n4-030, n4, 0.0578 | 0.035, n5 | 1.7× |
| AO | QE | 3 | 3 (trivial) | QE-n3-035, 0.0905 (strong) | QE-n6-036, n6, 0.166 | QE-n4-038, n4, 0.113 | 0.021, n8 | 7.9× |
| AO | DFQuAD | 3 | 3 (trivial) | DFQuAD-n3-043, 0.125 | DFQuAD-n6-044, n6, 0.472 | DFQuAD-n4-045, n4, 0.25 | 0.079, n6 | 6.0× |
| AO | SD-DFQuAD | 3 | 3 (trivial) | SD-DFQuAD-n3-049, 0.0446 | SD-DFQuAD-n4-050, n4, 0.0446 | SD-DFQuAD-n4-052, n4, 0.0436 | 0.017, n4 | 2.6× |
| AO | EB | 3 | 3 (trivial) | EB-n3-055, 0.00497 | EB-n6-056, n6, 0.00652 | EB-n4-058, n4, 0.00508 | 0.0045, n4 | 1.4× |
| AO | EBT | 3 | 3 (trivial) | EBT-n3-063, 0.00467 | EBT-n4-064, n4, 0.0358 | EBT-n4-066, n4, 0.0334 | 0.034, n4 | 1.1× |
| SO | QE | 3 | 3 (trivial) | QE-n3-067, 0.0692 | QE-n6-068, n6, 0.349 | QE-n4-070, n4, 0.145 | 0.0037, n6 | 94.2× |
| SO | DFQuAD | 3 | 3 (trivial) | DFQuAD-n3-074, 0.25 | DFQuAD-n6-075, n6, 0.779 | DFQuAD-n4-076, n4, 0.472 | 0.12, n5 | 6.5× |
| SO | SD-DFQuAD | 3 | 3 (trivial) | SD-DFQuAD-n3-080, 0.0858 | SD-DFQuAD-n6-081, n6, 0.3 | SD-DFQuAD-n4-082, n4, 0.167 | 0.0078, n5 | 38.5× |
| SO | EB | 3 | 3 (trivial) | EB-n3-019, 0.0144 | EB-n6-020, n6, 0.0724 | EB-n4-022, n4, 0.0223 | 0.016, n4 | 4.5× |
| SO | EBT | 3 | 3 (trivial) | EBT-n3-027, 0.0215 | EBT-n5-086, n5, 0.055 | EBT-n4-034, n4, 0.0535 | 0.024, n5 | 2.3× |
| CP | QE | 3 | 3 (trivial) | QE-n3-001, 0.223 | QE-n5-002, n5, 0.5 | QE-n4-088, n4, 0.321 | 0.039, n4 | 12.8× |
| CP | DFQuAD | 3 | 3 (trivial) | DFQuAD-n3-009, 0.5 | DFQuAD-n4-010, n4, 1 | DFQuAD-n4-011, n4, 1 | 0.12, n5 | 8.3× |
| CP | SD-DFQuAD | 3 | 3 (trivial) | SD-DFQuAD-n3-013, 0.256 | SD-DFQuAD-n5-014, n5, 0.418 | SD-DFQuAD-n4-016, n4, 0.388 | 0.065, n4 | 6.4× |
| CP | EB | 3 | 3 (trivial) | EB-n3-019, 0.0144 | EB-n6-020, n6, 0.0724 | EB-n4-022, n4, 0.0223 | 0.016, n4 | 4.5× |
| CP | EBT | 3 | 3 (trivial) | EBT-n3-027, 0.0215 | EBT-n5-032, n5, 0.0576 | EBT-n4-034, n4, 0.0535 | 0.035, n5 | 1.6× |
| MT | QE | 4 | PROVED (Prop N3) | QE-n4-089, 0.2 | QE-n5-090, n5, 0.254 | QE-n5-091, n5, 0.252 | 0.039, n4 | 6.5× |
| MT | DFQuAD | 4 | PROVED (Prop N3) | DFQuAD-n4-092, 0.5 | DFQuAD-n4-092, n4, 0.5 | DFQuAD-n4-092, n4, 0.5 | 0.08, n5 | 6.2× |
| MT | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-094, 0.333 | SD-DFQuAD-n4-094, n4, 0.333 | SD-DFQuAD-n4-094, n4, 0.333 | 0.065, n4 | 5.1× |
| MT | EB | 3 | 3 (trivial) | EB-n3-023, 0.0115 | EB-n6-096, n6, 0.0231 | EB-n4-097, n4, 0.0168 | 0.0045, n4 | 5.1× |
| MT | EBT | 3 | 3 (trivial) | EBT-n3-031, 0.0115 | EBT-n5-098, n5, 0.0565 | EBT-n4-034, n4, 0.0535 | 0.035, n5 | 1.6× |
| AOMT | QE | 4 | PROVED (Prop N3) | QE-n4-039, 0.112 | QE-n4-039, n4, 0.112 | QE-n4-041, n4, 0.11 | 0.019, n5 | 5.9× |
| AOMT | DFQuAD | — | none: PROVED (T1 C1) | | | | ✗ | |
| AOMT | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-100, 0.018 | SD-DFQuAD-n4-100, n4, 0.018 | SD-DFQuAD-n5-102, n5, 0.0153 | 0.017, n4 | 1.1× |
| AOMT | EB | 3 | 3 (trivial) | EB-n3-059, 0.00467 | EB-n4-103, n4, 0.00475 | EB-n4-062, n4, 0.00386 | 0.0045, n4 | 1.1× |
| AOMT | EBT | 3 | 3 (trivial) | EBT-n3-063, 0.00467 | EBT-n4-064, n4, 0.0358 | EBT-n4-066, n4, 0.0334 | 0.034, n4 | 1.1× |
| SOMT | QE | 4 | PROVED (Prop N3) | QE-n4-104, 0.112 | QE-n4-104, n4, 0.112 | QE-n4-105, n4, 0.11 | 0.0037, n6 | 30.3× |
| SOMT | DFQuAD | — | none: PROVED (T1 C1) | | | | ✗ | |
| SOMT | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-107, 0.0333 | SD-DFQuAD-n6-108, n6, 0.0596 | SD-DFQuAD-n5-110, n5, 0.0486 | 0.0078, n5 | 7.6× |
| SOMT | EB | 3 | 3 (trivial) | EB-n3-023, 0.0115 | EB-n6-096, n6, 0.0231 | EB-n4-111, n4, 0.0159 | 0.0015, n4 | 15.4× |
| SOMT | EBT | 3 | 3 (trivial) | EBT-n3-031, 0.0115 | EBT-n4-112, n4, 0.055 | EBT-n4-034, n4, 0.0535 | 0.024, n5 | 2.3× |

**Topics: incomparable**

| row | sem | n_min | lower bound | minimal: id, margin | best (n ≤ 6): id, n, margin | simple (1-dec.): id, n, margin | T1 (margin, n) | gain |
|---|---|---|---|---|---|---|---|---|
| gen | QE | 4 | PROVED (Prop N3) | QE-n4-005, 0.307 | QE-n5-006, n5, 0.5 | QE-n5-008, n5, 0.5 | 0.039, n4 | 12.8× |
| gen | DFQuAD | 4 | PROVED (Prop N3) | DFQuAD-n4-010, 1 | DFQuAD-n4-010, n4, 1 | DFQuAD-n4-011, n4, 1 | 0.3, n6 | 3.3× |
| gen | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-017, 0.398 | SD-DFQuAD-n5-014, n5, 0.418 | SD-DFQuAD-n5-018, n5, 0.408 | 0.065, n4 | 6.4× |
| gen | EB | 3 | 3 (trivial) | EB-n3-023, 0.0115 | EB-n6-024, n6, 0.0614 | EB-n4-026, n4, 0.0211 | 0.016, n4 | 3.8× |
| gen | EBT | 3 | 3 (trivial) | EBT-n3-031, 0.0115 | EBT-n5-032, n5, 0.0576 | EBT-n4-034, n4, 0.0535 | 0.035, n5 | 1.6× |
| AO | QE | 4 | PROVED (Prop N3) | QE-n4-039, 0.112 | QE-n6-040, n6, 0.161 | QE-n5-042, n5, 0.124 | 0.021, n8 | 7.7× |
| AO | DFQuAD | 4 | PROVED (Prop N3) | DFQuAD-n4-046, 0.125 | DFQuAD-n6-047, n6, 0.385 | DFQuAD-n5-048, n5, 0.25 | 0.079, n6 | 4.9× |
| AO | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-053, 0.0479 | SD-DFQuAD-n4-053, n4, 0.0479 | SD-DFQuAD-n4-052, n4, 0.0436 | 0.017, n4 | 2.8× |
| AO | EB | 3 | 3 (trivial) | EB-n3-059, 0.00467 | EB-n6-060, n6, 0.00601 | EB-n4-062, n4, 0.00386 | 0.0045, n4 | 1.3× |
| AO | EBT | 3 | 3 (trivial) | EBT-n3-063, 0.00467 | EBT-n4-064, n4, 0.0358 | EBT-n4-066, n4, 0.0334 | 0.034, n4 | 1.1× |
| SO | QE | 4 | PROVED (Prop N3) | QE-n4-071, 0.124 | QE-n6-072, n6, 0.282 | QE-n5-073, n5, 0.185 | 0.0037, n6 | 76.2× |
| SO | DFQuAD | 4 | PROVED (Prop N3) | DFQuAD-n4-077, 0.25 | DFQuAD-n6-078, n6, 0.65 | DFQuAD-n5-079, n5, 0.472 | 0.12, n5 | 5.4× |
| SO | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-083, 0.0858 | SD-DFQuAD-n6-084, n6, 0.239 | SD-DFQuAD-n5-085, n5, 0.167 | 0.0078, n5 | 30.6× |
| SO | EB | 3 | 3 (trivial) | EB-n3-023, 0.0115 | EB-n6-024, n6, 0.0614 | EB-n4-026, n4, 0.0211 | 0.016, n4 | 3.8× |
| SO | EBT | 3 | 3 (trivial) | EBT-n3-031, 0.0115 | EBT-n5-087, n5, 0.055 | EBT-n4-034, n4, 0.0535 | 0.024, n5 | 2.3× |
| CP | QE | 4 | PROVED (Prop N3) | QE-n4-005, 0.307 | QE-n5-006, n5, 0.5 | QE-n5-008, n5, 0.5 | 0.039, n4 | 12.8× |
| CP | DFQuAD | 4 | PROVED (Prop N3) | DFQuAD-n4-010, 1 | DFQuAD-n4-010, n4, 1 | DFQuAD-n4-011, n4, 1 | 0.12, n5 | 8.3× |
| CP | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-017, 0.398 | SD-DFQuAD-n5-014, n5, 0.418 | SD-DFQuAD-n5-018, n5, 0.408 | 0.065, n4 | 6.4× |
| CP | EB | 3 | 3 (trivial) | EB-n3-023, 0.0115 | EB-n6-024, n6, 0.0614 | EB-n4-026, n4, 0.0211 | 0.016, n4 | 3.8× |
| CP | EBT | 3 | 3 (trivial) | EBT-n3-031, 0.0115 | EBT-n5-032, n5, 0.0576 | EBT-n4-034, n4, 0.0535 | 0.035, n5 | 1.6× |
| MT | QE | 4 | PROVED (Prop N3) | QE-n4-089, 0.2 | QE-n5-090, n5, 0.254 | QE-n5-091, n5, 0.252 | 0.039, n4 | 6.5× |
| MT | DFQuAD | 4 | PROVED (Prop N3) | DFQuAD-n4-092, 0.5 | DFQuAD-n4-092, n4, 0.5 | DFQuAD-n4-092, n4, 0.5 | 0.08, n5 | 6.2× |
| MT | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-094, 0.333 | SD-DFQuAD-n4-094, n4, 0.333 | SD-DFQuAD-n4-094, n4, 0.333 | 0.065, n4 | 5.1× |
| MT | EB | 3 | 3 (trivial) | EB-n3-023, 0.0115 | EB-n6-096, n6, 0.0231 | EB-n4-097, n4, 0.0168 | 0.0045, n4 | 5.1× |
| MT | EBT | 3 | 3 (trivial) | EBT-n3-031, 0.0115 | EBT-n5-098, n5, 0.0565 | EBT-n4-034, n4, 0.0535 | 0.035, n5 | 1.6× |
| AOMT | QE | 4 | PROVED (Prop N3) | QE-n4-039, 0.112 | QE-n4-039, n4, 0.112 | QE-n4-041, n4, 0.11 | 0.019, n5 | 5.9× |
| AOMT | DFQuAD | — | none: PROVED (T1 C1) | | | | ✗ | |
| AOMT | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-100, 0.018 | SD-DFQuAD-n4-100, n4, 0.018 | SD-DFQuAD-n5-102, n5, 0.0153 | 0.017, n4 | 1.1× |
| AOMT | EB | 3 | 3 (trivial) | EB-n3-059, 0.00467 | EB-n4-103, n4, 0.00475 | EB-n4-062, n4, 0.00386 | 0.0045, n4 | 1.1× |
| AOMT | EBT | 3 | 3 (trivial) | EBT-n3-063, 0.00467 | EBT-n4-064, n4, 0.0358 | EBT-n4-066, n4, 0.0334 | 0.034, n4 | 1.1× |
| SOMT | QE | 4 | PROVED (Prop N3) | QE-n4-104, 0.112 | QE-n4-104, n4, 0.112 | QE-n4-105, n4, 0.11 | 0.0037, n6 | 30.3× |
| SOMT | DFQuAD | — | none: PROVED (T1 C1) | | | | ✗ | |
| SOMT | SD-DFQuAD | 4 | PROVED (Prop N3) | SD-DFQuAD-n4-107, 0.0333 | SD-DFQuAD-n6-108, n6, 0.0596 | SD-DFQuAD-n5-110, n5, 0.0486 | 0.0078, n5 | 7.6× |
| SOMT | EB | 3 | 3 (trivial) | EB-n3-023, 0.0115 | EB-n6-096, n6, 0.0231 | EB-n4-111, n4, 0.0159 | 0.0015, n4 | 15.4× |
| SOMT | EBT | 3 | 3 (trivial) | EBT-n3-031, 0.0115 | EBT-n4-112, n4, 0.055 | EBT-n4-034, n4, 0.0535 | 0.024, n5 | 2.3× |

Reading guide.
* **Twin topics give the large margins** in gen/CP/MT for QE, DFQuAD and SD-DFQuAD. These are the 4-argument graphs of
  Cor T1 (MT: x attacks t and t', a supports both) and Cor T2 (CP: x supports t, t' and attacks a, a attacks t, t'),
  and the 5-argument QE graphs with margin 0.5 (QE-n5-002/-006/-008), where t and t' also have identical parents.
* **SO under DFQuAD and SD-DFQuAD:** the best witnesses are dense support-only DAGs with all IS 0 (Remark SO-DFQuAD).
  There the margin grows with n, because the number of x→t' paths grows as 2^(n−2).
* **EB and EBT** have margins one to two orders of magnitude smaller, as everywhere in the paper. EBT's best are 0.036 (AO) to 0.059 (gen),
  reached at n = 4 or 5. EB's best grow slowly with n (0.014 at n3, 0.072 at n6, both gen/SO/CP).
* **Attack-only EB**: the best found is 6.5e-3 (§0 item 9).

## 2. All witnesses

`T3_B2a_witnesses.json`, 112 records. "graph": − = attack, + = support. IS: τ of all arguments but x (x's IS is the
swept value; the JSON stores 0.5 as a placeholder). "incomp": neither topic reaches the other. "strong": the same
QBAG and topics also have a certified strong PNM (`strong_check`). "rows backed": all rows of Table 1 the witness
backs (`cells`). All CERTIFIED: mpmath and QBAF-Py margins agree to ≥ 12 digits. Smallest margin 1.48e-3
(`EB-n3-061`); none is below 1e-4. [nb §6]

| id | sem | n | graph (− attack, + support) | IS (τ(x) varies) | points | margin (mp / QBAF-Py) | incomp | strong | rows backed |
|---|---|---|---|---|---|---|---|---|---|
| QE-n3-001 | QE | 3 | x−t, x−t', t+t' | t=0.96, t'=0 | (0.0, 0.54, 1.0) | 0.2232 / 0.2232 | no (t→t′) | no | gen,CP |
| QE-n5-002 | QE | 5 | x−t, x−t', x−b, a−t, a−t', a−b, x+a, t+t', b+t, b+t' | t=0, t'=1, a=0, b=1 | (0.0, 0.49, 1.0) | 0.5 / 0.5 | no (t→t′) | no | gen,CP |
| QE-n3-003 | QE | 3 | x−t, x−t', t+t' | t=1, t'=0 | (0.0, 0.55, 1.0) | 0.2225 / 0.2225 | no (t→t′) | no | gen,CP |
| QE-n4-004 | QE | 4 | x−a, t−t', a−t, a−t', x+t, x+t' | t=1, t'=1, a=1 | (0.0, 0.59, 1.0) | 0.338 / 0.338 | no (t→t′) | no | gen |
| QE-n4-005 | QE | 4 | x−a, a−t, a−t', x+t, x+t' | t=0, t'=1, a=0.67 | (0.0, 0.53, 1.0) | 0.3066 / 0.3066 | yes | no | gen,CP |
| QE-n5-006 | QE | 5 | x−t, x−t', x−b, a−t, a−t', a−b, x+a, b+t, b+t' | t=1, t'=0, a=0, b=1 | (0.0, 0.49, 1.0) | 0.5 / 0.5 | yes | no | gen,CP |
| QE-n4-007 | QE | 4 | x−a, a−t, a−t', x+t, x+t' | t=0, t'=1, a=0.7 | (0.0, 0.54, 1.0) | 0.297 / 0.297 | yes | no | gen,CP |
| QE-n5-008 | QE | 5 | x−t, x−t', x−b, a−t, a−t', a−b, x+a, b+t, b+t' | t=0, t'=1, a=0, b=1 | (0.0, 0.49, 1.0) | 0.5 / 0.5 | yes | no | gen,CP |
| DFQuAD-n3-009 | DFQuAD | 3 | x−t, x−t', t+t' | t=1, t'=0 | (0.0, 0.5, 1.0) | 0.5 / 0.5 | no (t→t′) | no | gen,CP |
| DFQuAD-n4-010 | DFQuAD | 4 | x−a, a−t, a−t', x+t, x+t' | t=1, t'=0, a=1 | (0.0, 0.5, 1.0) | 1 / 1 | yes | no | gen,CP |
| DFQuAD-n4-011 | DFQuAD | 4 | x−a, a−t, a−t', x+t, x+t' | t=0, t'=1, a=1 | (0.0, 0.5, 1.0) | 1 / 1 | yes | no | gen,CP |
| DFQuAD-n5-012 | DFQuAD | 5 | x−b, b−t, b−t', b−a, x+t, x+t', x+a, a+t | t=0, t'=1, a=0, b=1 | (0.0, 0.5, 1.0) | 1 / 1 | yes | no | gen,CP |
| SD-DFQuAD-n3-013 | SD-DFQuAD | 3 | x−t, x−t', t+t' | t=0.77, t'=1 | (0.0, 0.51, 1.0) | 0.2558 / 0.2558 | no (t→t′) | no | gen,CP |
| SD-DFQuAD-n5-014 | SD-DFQuAD | 5 | x−t, x−t', x−a, x−b, a+t, a+t', a+b, b+t | t=0, t'=1, a=0.56, b=0 | (0.0, 0.4, 1.0) | 0.4179 / 0.4179 | yes | no | gen,CP |
| SD-DFQuAD-n3-015 | SD-DFQuAD | 3 | x−t, x−t', t+t' | t=0.8, t'=1 | (0.0, 0.52, 1.0) | 0.2487 / 0.2487 | no (t→t′) | no | gen,CP |
| SD-DFQuAD-n4-016 | SD-DFQuAD | 4 | x−a, a−t, a−t', x+t, x+t' | t=0, t'=1, a=0.7 | (0.0, 0.47, 1.0) | 0.3878 / 0.3878 | yes | no | gen,CP |
| SD-DFQuAD-n4-017 | SD-DFQuAD | 4 | x−a, a−t, a−t', x+t, x+t' | t=0, t'=1, a=0.67 | (0.0, 0.46, 1.0) | 0.3983 / 0.3983 | yes | no | gen,CP |
| SD-DFQuAD-n5-018 | SD-DFQuAD | 5 | x−t, x−t', x−a, x−b, a+t, a+t', a+b, b+t | t=0, t'=1, a=0.6, b=0 | (0.0, 0.42, 1.0) | 0.4078 / 0.4078 | yes | no | gen,CP |
| EB-n3-019 | EB | 3 | x+t, x+t', t+t' | t=0.59, t'=0.06 | (0.0, 0.55, 1.0) | 0.01435 / 0.01435 | no (t→t′) | no | gen,SO,CP |
| EB-n6-020 | EB | 6 | x+t, x+t', x+a, x+b, x+c, t+t', a+t, a+t', a+b, a+c, b+t, b+t', b+c, c+t, c+t' | t=0.04, t'=0.33, a=0.43, b=0.31, c=0.22 | (0.0, 0.51, 1.0) | 0.0724 / 0.0724 | no (t→t′) | no | gen,SO,CP |
| EB-n3-021 | EB | 3 | x+t, x+t', t+t' | t=0.2, t'=0.6 | (0.0, 0.56, 1.0) | 0.01206 / 0.01206 | no (t→t′) | no | gen,SO,CP |
| EB-n4-022 | EB | 4 | x+t, x+t', x+a, t+t', t+a, a+t' | t=0.2, t'=0.6, a=0.5 | (0.0, 0.52, 1.0) | 0.02226 / 0.02226 | no (t→t′) | no | gen,SO,CP |
| EB-n3-023 | EB | 3 | x+t, x+t' | t=0.13, t'=0.64 | (0.0, 0.55, 1.0) | 0.01151 / 0.01151 | yes | no | gen,SO,CP,MT,SOMT |
| EB-n6-024 | EB | 6 | x+t, x+t', x+a, x+b, x+c, a+t, a+t', a+b, b+t, b+t', b+c, c+t, c+t' | t=0.03, t'=0.37, a=0.46, b=0.34, c=0.28 | (0.0, 0.52, 1.0) | 0.06144 / 0.06144 | yes | no | gen,SO,CP |
| EB-n3-025 | EB | 3 | x+t, x+t' | t=0.1, t'=0.7 | (0.0, 0.57, 1.0) | 0.01063 / 0.01063 | yes | no | gen,SO,CP,MT,SOMT |
| EB-n4-026 | EB | 4 | x+t, x+t', x+a, a+t, a+t' | t=0.1, t'=0.5, a=0.5 | (0.0, 0.54, 1.0) | 0.02112 / 0.02112 | yes | no | gen,SO,CP |
| EBT-n3-027 | EBT | 3 | x+t, x+t', t+t' | t=0.18, t'=0.33 | (0.0, 0.21, 1.0) | 0.02148 / 0.02148 | no (t→t′) | no | gen,SO,CP |
| EBT-n4-028 | EBT | 4 | t−t', x+t, x+t', a+t | t=0.3, t'=0.73, a=0.53 | (0.0, 0.53, 1.0) | 0.05861 / 0.05861 | no (t→t′) | no | gen |
| EBT-n3-029 | EBT | 3 | x+t, x+t', t+t' | t=0.7, t'=0.3 | (0.0, 0.8, 1.0) | 0.0206 / 0.0206 | no (t→t′) | no | gen,SO,CP |
| EBT-n4-030 | EBT | 4 | t−t', x+t, x+t', a+t | t=0.3, t'=0.7, a=0.5 | (0.0, 0.5, 1.0) | 0.05777 / 0.05777 | no (t→t′) | no | gen |
| EBT-n3-031 | EBT | 3 | x+t, x+t' | t=0.13, t'=0.64 | (0.0, 0.55, 1.0) | 0.01151 / 0.01151 | yes | no | gen,SO,CP,MT,SOMT |
| EBT-n5-032 | EBT | 5 | x−a, a−t, b−a, x+t, x+t', b+t | t=0.33, t'=0.75, a=0.26, b=0.53 | (0.0, 0.53, 1.0) | 0.05762 / 0.05762 | yes | no | gen,CP |
| EBT-n3-033 | EBT | 3 | x+t, x+t' | t=0.1, t'=0.7 | (0.0, 0.57, 1.0) | 0.01063 / 0.01063 | yes | no | gen,SO,CP,MT,SOMT |
| EBT-n4-034 | EBT | 4 | x+t, x+t', a+t | t=0.3, t'=0.8, a=0.6 | (0.0, 0.6, 1.0) | 0.05352 / 0.05352 | yes | no | gen,SO,CP,MT,SOMT |
| QE-n3-035 | QE | 3 | x−t, x−t', t−t' | t=0.67, t'=1 | (0.0, 0.32, 1.0) | 0.09053 / 0.09053 | no (t→t′) | yes | gen,AO |
| QE-n6-036 | QE | 6 | x−t, x−t', x−a, t−b, a−c, b−a, c−t' | t=1, t'=0.99, a=0.95, b=1, c=1 | (0.0, 0.38, 1.0) | 0.1656 / 0.1656 | no (t→t′) | no | gen,AO,CP |
| QE-n3-037 | QE | 3 | x−t, x−t', t−t' | t=0.7, t'=1 | (0.0, 0.29, 1.0) | 0.08365 / 0.08365 | no (t→t′) | no | gen,AO |
| QE-n4-038 | QE | 4 | x−t, x−t', t−a, a−t' | t=1, t'=0.9, a=1 | (0.0, 0.42, 1.0) | 0.1126 / 0.1126 | no (t→t′) | no | gen,AO,CP |
| QE-n4-039 | QE | 4 | x−t, x−t', a−t | t=1, t'=0.97, a=0.52 | (0.0, 0.37, 1.0) | 0.1123 / 0.1123 | yes | no | gen,AO,CP,MT,AOMT |
| QE-n6-040 | QE | 6 | x−t, x−t', x−a, a−b, b−t, c−a | t=1, t'=1, a=1, b=1, c=0.56 | (0.0, 0.37, 1.0) | 0.1607 / 0.1607 | yes | no | gen,AO,CP |
| QE-n4-041 | QE | 4 | x−t, x−t', a−t | t=1, t'=1, a=0.5 | (0.0, 0.36, 1.0) | 0.1104 / 0.1104 | yes | no | gen,AO,CP,MT,AOMT |
| QE-n5-042 | QE | 5 | x−t, x−t', x−a, a−b, b−t | t=1, t'=1, a=0.7, b=0.9 | (0.0, 0.39, 1.0) | 0.1238 / 0.1238 | yes | no | gen,AO,CP |
| DFQuAD-n3-043 | DFQuAD | 3 | x−t, x−t', t−t' | t=0.5, t'=1 | (0.0, 0.5, 1.0) | 0.125 / 0.125 | no (t→t′) | no | gen,AO |
| DFQuAD-n6-044 | DFQuAD | 6 | x−t, x−t', t−a, t−b, t−c, a−t', b−t', c−t' | t=1, t'=1, a=1, b=1, c=1 | (0.0, 0.37, 1.0) | 0.4725 / 0.4725 | no (t→t′) | no | gen,AO,CP |
| DFQuAD-n4-045 | DFQuAD | 4 | x−t, x−t', t−a, a−t' | t=1, t'=1, a=1 | (0.0, 0.5, 1.0) | 0.25 / 0.25 | no (t→t′) | no | gen,AO,CP |
| DFQuAD-n4-046 | DFQuAD | 4 | x−t, x−t', x−a, a−t | t=1, t'=0.5, a=0.5 | (0.0, 0.5, 1.0) | 0.125 / 0.125 | yes | no | gen,AO |
| DFQuAD-n6-047 | DFQuAD | 6 | x−t, x−a, a−b, a−c, b−t, b−t', c−t | t=1, t'=1, a=1, b=1, c=1 | (0.0, 0.42, 1.0) | 0.3849 / 0.3849 | yes | no | gen,AO,CP |
| DFQuAD-n5-048 | DFQuAD | 5 | x−a, x−b, a−t, a−t', b−t | t=1, t'=1, a=1, b=1 | (0.0, 0.5, 1.0) | 0.25 / 0.25 | yes | no | gen,AO,CP |
| SD-DFQuAD-n3-049 | SD-DFQuAD | 3 | x−t, x−t', t−t' | t=0.41, t'=0.98 | (0.0, 0.35, 1.0) | 0.04458 / 0.04458 | no (t→t′) | no | gen,AO |
| SD-DFQuAD-n4-050 | SD-DFQuAD | 4 | x−t, x−t', t−t', t−a, a−t' | t=0.41, t'=1, a=0.02 | (0.0, 0.35, 1.0) | 0.04462 / 0.04462 | no (t→t′) | no | gen,AO |
| SD-DFQuAD-n3-051 | SD-DFQuAD | 3 | x−t, x−t', t−t' | t=0.4, t'=1 | (0.0, 0.31, 1.0) | 0.03797 / 0.03797 | no (t→t′) | no | gen,AO |
| SD-DFQuAD-n4-052 | SD-DFQuAD | 4 | x−t, x−t', x−a, a−t | t=0.9, t'=0.3, a=0.5 | (0.0, 0.36, 1.0) | 0.04357 / 0.04357 | yes | no | gen,AO |
| SD-DFQuAD-n4-053 | SD-DFQuAD | 4 | x−t, x−t', x−a, a−t | t=0.99, t'=0.33, a=0.5 | (0.0, 0.36, 1.0) | 0.04793 / 0.04793 | yes | no | gen,AO |
| SD-DFQuAD-n5-054 | SD-DFQuAD | 5 | x−t, x−t', x−a, a−t, a−b, b−t, b−t' | t=0.9, t'=0.3, a=0.5, b=0 | (0.0, 0.36, 1.0) | 0.04357 / 0.04357 | yes | no | gen,AO |
| EB-n3-055 | EB | 3 | x−t, x−t', t−t' | t=0.18, t'=0.72 | (0.0, 0.44, 1.0) | 0.004968 / 0.004968 | no (t→t′) | no | gen,AO |
| EB-n6-056 | EB | 6 | x−t, x−t', x−a, x−b, t−t', a−t', a−c, b−t', b−c, c−t | t=0.2, t'=0.6, a=0.16, b=0.2, c=0.35 | (0.0, 0.43, 1.0) | 0.006522 / 0.006522 | no (t→t′) | no | gen,AO |
| EB-n3-057 | EB | 3 | x−t, x−t', t−t' | t=0.2, t'=0.7 | (0.0, 0.54, 1.0) | 0.003151 / 0.003151 | no (t→t′) | no | gen,AO |
| EB-n4-058 | EB | 4 | x−t, x−t', x−a, t−t', a−t' | t=0.2, t'=0.6, a=0.1 | (0.0, 0.42, 1.0) | 0.005082 / 0.005082 | no (t→t′) | no | gen,AO |
| EB-n3-059 | EB | 3 | x−t, x−t' | t=0.18, t'=0.77 | (0.0, 0.44, 1.0) | 0.00467 / 0.00467 | yes | no | gen,AO,CP,MT,AOMT |
| EB-n6-060 | EB | 6 | x−t, x−t', x−a, x−b, a−t, a−c, b−t, b−c, c−t' | t=0.65, t'=0.24, a=0.18, b=0.19, c=0.39 | (0.0, 0.43, 1.0) | 0.006014 / 0.006014 | yes | no | gen,AO |
| EB-n3-061 | EB | 3 | x−t, x−t' | t=0.3, t'=0.6 | (0.0, 0.27, 1.0) | 0.001482 / 0.001482 | yes | no | gen,AO,CP,MT,AOMT |
| EB-n4-062 | EB | 4 | x−t, x−t', a−t | t=0.3, t'=0.8, a=0.6 | (0.0, 0.39, 1.0) | 0.003862 / 0.003862 | yes | no | gen,AO,CP,MT,AOMT |
| EBT-n3-063 | EBT | 3 | x−t, x−t' | t=0.18, t'=0.77 | (0.0, 0.44, 1.0) | 0.00467 / 0.00467 | yes | no | gen,AO,CP,MT,AOMT |
| EBT-n4-064 | EBT | 4 | x−t, x−t', a−t | t=0.48, t'=0.13, a=0.43 | (0.0, 0.43, 1.0) | 0.03584 / 0.03584 | yes | no | gen,AO,CP,MT,AOMT |
| EBT-n3-065 | EBT | 3 | x−t, x−t' | t=0.3, t'=0.6 | (0.0, 0.27, 1.0) | 0.001482 / 0.001482 | yes | no | gen,AO,CP,MT,AOMT |
| EBT-n4-066 | EBT | 4 | x−t, x−t', a−t | t=0.4, t'=0.1, a=0.5 | (0.0, 0.5, 1.0) | 0.03339 / 0.03339 | yes | no | gen,AO,CP,MT,AOMT |
| QE-n3-067 | QE | 3 | x+t, x+t', t+t' | t=0.3, t'=0.46 | (0.0, 0.45, 1.0) | 0.06918 / 0.06918 | no (t→t′) | no | gen,SO,CP |
| QE-n6-068 | QE | 6 | x+t, x+t', x+a, x+b, x+c, t+t', t+a, t+b, a+t', a+b, b+t', c+t, c+t', c+a, c+b | t=0, t'=0.13, a=0.32, b=0, c=0 | (0.0, 0.35, 1.0) | 0.3487 / 0.3487 | no (t→t′) | no | gen,SO,CP |
| QE-n3-069 | QE | 3 | x+t, x+t', t+t' | t=0.4, t'=0.5 | (0.0, 0.43, 1.0) | 0.06509 / 0.06509 | no (t→t′) | no | gen,SO,CP |
| QE-n4-070 | QE | 4 | x+t, x+t', x+a, t+t', t+a, a+t' | t=0, t'=0.2, a=0.5 | (0.0, 0.46, 1.0) | 0.1446 / 0.1446 | no (t→t′) | no | gen,SO,CP |
| QE-n4-071 | QE | 4 | x+t, x+t', x+a, a+t | t=0, t'=0, a=0.6 | (0.0, 0.39, 1.0) | 0.1242 / 0.1242 | yes | no | gen,SO,CP |
| QE-n6-072 | QE | 6 | x+t, x+t', x+a, x+b, x+c, a+t, a+t', a+b, a+c, b+t, b+c, c+t | t=0, t'=0, a=0, b=0.39, c=0 | (0.0, 0.36, 1.0) | 0.2819 / 0.2819 | yes | no | gen,SO,CP |
| QE-n5-073 | QE | 5 | x+t, x+t', x+a, x+b, a+t, a+b, b+t | t=0.2, t'=0, a=0.4, b=0 | (0.0, 0.4, 1.0) | 0.1854 / 0.1854 | yes | no | gen,SO,CP |
| DFQuAD-n3-074 | DFQuAD | 3 | x+t, x+t', t+t' | t=0, t'=0 | (0.0, 0.5, 1.0) | 0.25 / 0.25 | no (t→t′) | no | gen,SO,CP |
| DFQuAD-n6-075 | DFQuAD | 6 | x+t, x+t', x+a, x+b, x+c, t+t', t+a, t+b, t+c, a+t', a+b, a+c, b+t', b+c, c+t' | t=0, t'=0, a=0, b=0, c=0 | (0.0, 0.17, 1.0) | 0.7793 / 0.7793 | no (t→t′) | no | gen,SO,CP |
| DFQuAD-n4-076 | DFQuAD | 4 | x+t, x+t', x+a, t+t', t+a, a+t' | t=0, t'=0, a=0 | (0.0, 0.37, 1.0) | 0.4725 / 0.4725 | no (t→t′) | no | gen,SO,CP |
| DFQuAD-n4-077 | DFQuAD | 4 | x+t, x+a, a+t, a+t' | t=0, t'=0, a=0 | (0.0, 0.5, 1.0) | 0.25 / 0.25 | yes | no | gen,SO,CP |
| DFQuAD-n6-078 | DFQuAD | 6 | x+t, x+a, x+b, x+c, a+t, a+t', a+b, a+c, b+t, b+c, c+t | t=0, t'=0, a=0, b=0, c=0 | (0.0, 0.26, 1.0) | 0.6501 / 0.6501 | yes | no | gen,SO,CP |
| DFQuAD-n5-079 | DFQuAD | 5 | x+t, x+a, x+b, a+t, a+t', a+b, b+t | t=0, t'=0, a=0, b=0 | (0.0, 0.37, 1.0) | 0.4725 / 0.4725 | yes | no | gen,SO,CP |
| SD-DFQuAD-n3-080 | SD-DFQuAD | 3 | x+t, x+t', t+t' | t=0, t'=0 | (0.0, 0.26, 1.0) | 0.08579 / 0.08579 | no (t→t′) | no | gen,SO,CP |
| SD-DFQuAD-n6-081 | SD-DFQuAD | 6 | x+t, x+t', x+a, x+b, x+c, t+t', t+a, t+b, t+c, a+t', a+b, a+c, b+t', b+c, c+t' | t=0, t'=0, a=0, b=0, c=0 | (0.0, 0.11, 1.0) | 0.3 / 0.3 | no (t→t′) | no | gen,SO,CP |
| SD-DFQuAD-n4-082 | SD-DFQuAD | 4 | x+t, x+t', x+a, t+t', t+a, a+t' | t=0, t'=0, a=0 | (0.0, 0.2, 1.0) | 0.1667 / 0.1667 | no (t→t′) | no | gen,SO,CP |
| SD-DFQuAD-n4-083 | SD-DFQuAD | 4 | x+t, x+t', x+a, a+t | t=0, t'=0, a=0 | (0.0, 0.26, 1.0) | 0.08579 / 0.08579 | yes | no | gen,SO,CP |
| SD-DFQuAD-n6-084 | SD-DFQuAD | 6 | x+t, x+t', x+a, x+b, x+c, a+t, a+b, a+c, b+t, b+c, c+t | t=0, t'=0, a=0, b=0, c=0 | (0.0, 0.15, 1.0) | 0.2388 / 0.2388 | yes | no | gen,SO,CP |
| SD-DFQuAD-n5-085 | SD-DFQuAD | 5 | x+t, x+t', x+a, x+b, a+t, a+b, b+t | t=0, t'=0, a=0, b=0 | (0.0, 0.2, 1.0) | 0.1667 / 0.1667 | yes | no | gen,SO,CP |
| EBT-n5-086 | EBT | 5 | x+t, x+t', t+a, a+t', b+t' | t=0.75, t'=0.31, a=0.33, b=0.51 | (0.0, 0.51, 1.0) | 0.05505 / 0.05505 | no (t→t′) | no | gen,SO,CP |
| EBT-n5-087 | EBT | 5 | x+t, x+t', x+a, a+b, b+t | t=0.31, t'=0.75, a=0, b=0.51 | (0.0, 0.51, 1.0) | 0.05505 / 0.05505 | yes | no | gen,SO,CP |
| QE-n4-088 | QE | 4 | x−a, t−a, a−t', x+t, x+t', t+t' | t=0, t'=1, a=1 | (0.0, 0.44, 1.0) | 0.3208 / 0.3208 | no (t→t′) | no | gen,CP |
| QE-n4-089 | QE | 4 | a−t, a−t', x+t, x+t' | t=0, t'=1, a=0.5 | (0.0, 0.5, 1.0) | 0.2 / 0.2 | yes | no | gen,CP,MT |
| QE-n5-090 | QE | 5 | x−t, x−t', a−t', a+t, b+t' | t=1, t'=0, a=0.33, b=1 | (0.0, 0.5, 1.0) | 0.2536 / 0.2536 | yes | no | gen,CP,MT |
| QE-n5-091 | QE | 5 | x−t, x−t', a−t', a+t, b+t' | t=0, t'=1, a=0.7, b=1 | (0.0, 0.5, 1.0) | 0.2519 / 0.2519 | yes | no | gen,CP,MT |
| DFQuAD-n4-092 | DFQuAD | 4 | x−t, x−t', a+t, a+t' | t=0, t'=1, a=0.5 | (0.0, 0.5, 1.0) | 0.5 / 0.5 | yes | no | gen,CP,MT |
| DFQuAD-n5-093 | DFQuAD | 5 | x−t, x−a, b−t', a+t', b+t | t=0, t'=1, a=1, b=0.5 | (0.0, 0.5, 1.0) | 0.5 / 0.5 | yes | no | gen,CP,MT |
| SD-DFQuAD-n4-094 | SD-DFQuAD | 4 | a−t, a−t', x+t, x+t' | t=0, t'=1, a=0.5 | (0.0, 0.5, 1.0) | 0.3333 / 0.3333 | yes | no | gen,CP,MT |
| SD-DFQuAD-n5-095 | SD-DFQuAD | 5 | a−t, b−t', x+t, x+t' | t=0, t'=1, a=0.5, b=0.5 | (0.0, 0.5, 1.0) | 0.3333 / 0.3333 | yes | no | gen,CP,MT |
| EB-n6-096 | EB | 6 | x+t, x+t', a+t, a+t', b+t, c+t | t=0.11, t'=0.06, a=1, b=1, c=1 | (0.0, 0.5, 1.0) | 0.02313 / 0.02313 | yes | no | gen,SO,CP,MT,SOMT |
| EB-n4-097 | EB | 4 | a−t', x+t, x+t', a+t | t=0.6, t'=0.3, a=0.8 | (0.0, 0.52, 1.0) | 0.01679 / 0.01679 | yes | no | gen,CP,MT |
| EBT-n5-098 | EBT | 5 | x−t, x−t', b−t', a+t, a+t', b+t | t=0.08, t'=0.38, a=1, b=0.45 | (0.0, 0.45, 1.0) | 0.05648 / 0.05648 | yes | no | gen,CP,MT |
| QE-n5-099 | QE | 5 | x−t, x−t', a−t, b−t' | t=1, t'=1, a=0, b=0.5 | (0.0, 0.36, 1.0) | 0.1104 / 0.1104 | yes | no | gen,AO,CP,MT,AOMT |
| SD-DFQuAD-n4-100 | SD-DFQuAD | 4 | x−t, x−t', a−t | t=1, t'=0.46, a=0.37 | (0.0, 0.37, 1.0) | 0.01802 / 0.01802 | yes | no | gen,AO,CP,MT,AOMT |
| SD-DFQuAD-n4-101 | SD-DFQuAD | 4 | x−t, x−t', a−t | t=0.9, t'=0.3, a=0.5 | (0.0, 0.38, 1.0) | 0.01515 / 0.01515 | yes | no | gen,AO,CP,MT,AOMT |
| SD-DFQuAD-n5-102 | SD-DFQuAD | 5 | x−t, x−t', a−t, b−t | t=1, t'=0.4, a=0.2, b=0.3 | (0.0, 0.41, 1.0) | 0.01526 / 0.01526 | yes | no | gen,AO,CP,MT,AOMT |
| EB-n4-103 | EB | 4 | x−t, x−t', a−t | t=0.23, t'=0.76, a=0.18 | (0.0, 0.43, 1.0) | 0.004754 / 0.004754 | yes | no | gen,AO,CP,MT,AOMT |
| QE-n4-104 | QE | 4 | x+t, x+t', a+t | t=0, t'=0.03, a=0.52 | (0.0, 0.37, 1.0) | 0.1123 / 0.1123 | yes | no | gen,SO,CP,MT,SOMT |
| QE-n4-105 | QE | 4 | x+t, x+t', a+t | t=0, t'=0, a=0.5 | (0.0, 0.36, 1.0) | 0.1104 / 0.1104 | yes | no | gen,SO,CP,MT,SOMT |
| QE-n5-106 | QE | 5 | x+t, x+t', a+t, b+t | t=0, t'=0, a=0, b=0.5 | (0.0, 0.36, 1.0) | 0.1104 / 0.1104 | yes | no | gen,SO,CP,MT,SOMT |
| SD-DFQuAD-n4-107 | SD-DFQuAD | 4 | x+t, x+a, a+t' | t=0.34, t'=0.01, a=0 | (0.0, 0.29, 1.0) | 0.03334 / 0.03334 | yes | no | gen,SO,CP,MT,SOMT |
| SD-DFQuAD-n6-108 | SD-DFQuAD | 6 | x+t, x+a, a+b, b+t', c+t | t=0.01, t'=0, a=0, b=0, c=0.33 | (0.0, 0.29, 1.0) | 0.05956 / 0.05956 | yes | no | gen,SO,CP,MT,SOMT |
| SD-DFQuAD-n4-109 | SD-DFQuAD | 4 | x+t, x+a, a+t' | t=0.4, t'=0.1, a=0 | (0.0, 0.29, 1.0) | 0.03031 / 0.03031 | yes | no | gen,SO,CP,MT,SOMT |
| SD-DFQuAD-n5-110 | SD-DFQuAD | 5 | x+t, x+a, a+t', b+t | t=0, t'=0, a=0, b=0.2 | (0.0, 0.31, 1.0) | 0.04863 / 0.04863 | yes | no | gen,SO,CP,MT,SOMT |
| EB-n4-111 | EB | 4 | x+t, x+t', a+t | t=0.6, t'=0.1, a=1 | (0.0, 0.54, 1.0) | 0.0159 / 0.0159 | yes | no | gen,SO,CP,MT,SOMT |
| EBT-n4-112 | EBT | 4 | x+t, x+t', a+t | t=0.31, t'=0.75, a=0.51 | (0.0, 0.51, 1.0) | 0.05505 / 0.05505 | yes | no | gen,SO,CP,MT,SOMT |

## 3. Proofs

The agent's text (its scratch file `proofs.md`), with the orchestrator's corrections marked "[orch.]" (§7). Macros as
in the draft ($\argx,\argt,\argtt,\fs,\is$). Inline LaTeX; B3/T5 turn the statements into theorem environments.

Notation. $\sigma$ is one of QE, DFQuAD, SD-DFQuAD, EB, EBT. An argument $v$ with IS $w$ and aggregate $\alpha$ gets
$\fs(v)=\iota_w(\alpha)$. For a contributor $\argx$ and topics $\argt,\argtt$ write $f_v(s)=\fs_{G\leftarrow\is(\argx)=s}(v)$ and
$\Delta(s)=f_{\argt}(s)-f_{\argtt}(s)$, $s\in[0,1]$. By T2 (`T2_C1.md` §3, PROVED for the five semantics) a weak
PNM with $(\argx,\argt,\argtt)$ exists iff $\Delta$ is not monotone on $[0,1]$, i.e.\ there are $s_1<s_2<s_3$ with
$\Delta(s_2)$ strictly above, or strictly below, both $\Delta(s_1)$ and $\Delta(s_3)$. We call $\min\{|\Delta(s_2)-\Delta(s_1)|,|\Delta(s_2)-\Delta(s_3)|\}$ the *margin* of the triple.

Facts used (all five semantics).
* (F1) Modularity; an argument without parents keeps its IS ($\iota_w(0)=w$). [T2]
* (F2) $\iota_w(\alpha)$ is non-decreasing in $\alpha$ and in $w$. The aggregate is non-decreasing in every supporter's FS
  and non-increasing in every attacker's FS. [T2_C2, H1-H4]
* (F3) $\iota_w$ is Lipschitz in $\alpha$ with constant $L\le 1$, uniformly in $w\in[0,1]$:
  QE $L\le 3\sqrt3/8\approx0.65$ ($\iota_w=w+(1-w)h(\alpha)$ for $\alpha\ge0$, $w-wh(-\alpha)$ for $\alpha<0$, $h(a)=a^2/(1+a^2)$,
  $0\le h'(a)=2a/(1+a^2)^2\le 3\sqrt3/8$); SD-DFQuAD $L\le1$ ($h(a)=a/(1+a)$, $h'=(1+a)^{-2}\le1$); DFQuAD $L\le1$
  (slopes $w$ and $1-w$); EB and EBT $L\le 1/4$ ($\partial_\alpha\iota_w=(1-w^2)\,y/(1+y)^2$ with $y=we^\alpha$, and
  $y/(1+y)^2\le1/4$). $\iota_w$ is continuous and piecewise $C^1$, so the derivative bounds give the Lipschitz bounds.
  (sympy check in the notebook, §2.)
* (F4) Changing one parent's FS by $\delta$ (others fixed in $[0,1]$) changes the aggregate by at most $|\delta|$: sum
  aggregation exactly $|\delta|$; product aggregation by $|\delta|\prod(\text{other factors})\le|\delta|$; top aggregation
  ($\max$ is 1-Lipschitz). In particular, with exactly one supporter $u$ and one attacker $a$, the aggregate is $u-a$
  in all five semantics (sum: $u-a$; product: $(1-a)-(1-u)$; top: $u-a$).
* (F5) In a consistent-polarity QBAG (so in SO, MT, AOMT, SOMT) no nonmonotonic effect occurs: every $f_v$ is
  monotone (T2_C2: Prop 4.1 / Lemma 4.2, PROVED for the five semantics).

### Lemma R (reduced shapes suffice) — PROVED
Let $G$ have a weak PNM with $(\argx,\argt,\argtt)$, $\argx$ reaching $\argt$ and $\argtt$, witness triple of margin $m$, and let
$G$ lie in a row $C\in\{$gen, AO, SO, CP, MT, AOMT, SOMT$\}$. Then there is $G^*$ in row $C$ with $|G^*|\le|G|$ and a
weak PNM with the same $\argx,\argt,\argtt$ and margin $\ge m$ such that
(R1) $\argx$ has no parents; (R2) every other argument is either reachable from $\argx$ or has no parents, and
parentless arguments only attack/support arguments reachable from $\argx$; (R3) every argument is $\argt$, $\argtt$ or an
ancestor of one of them. If moreover $C\ne$ gen, AO, also (R4) no argument other than $\argx,\argt,\argtt$ [orch.: $\argx$ added] that is reachable from
$\argx$ lies on every path from $\argx$ to $\argt$ and on every path from $\argx$ to $\argtt$; in this case $\argx$ may change.

*Proof.* All steps delete arguments or edges, so they stay in $C$ (AO, SO, MT, CP are closed under subgraphs: deleting
edges creates no path). (a) Delete every argument that is neither $\argt,\argtt$ nor an ancestor of them; by (F1) no
remaining FS changes. (b) Delete the edges into $\argx$. In $G$, the parents of $\argx$ are not reachable from $\argx$
(acyclicity), so $\fs(\argx)=\varphi(s):=\iota_s(\alpha_0)$ with a constant aggregate $\alpha_0$, and $\varphi$ is non-decreasing by
(F2). Every argument reachable from $\argx$ depends on $s$ only through $\fs(\argx)$ (F1), so $\Delta_G=\Delta_{G'}\circ\varphi$
where $\Delta_{G'}(u)$ is computed with $\is(\argx)=u$ in the new graph (where $\fs(\argx)=u$ by (F1)). For a witness
$s_1<s_2<s_3$ of $\Delta_G$, the values $u_i=\varphi(s_i)$ satisfy $u_1\le u_2\le u_3$ and give the same three values of
$\Delta$; these differ, so $u_1<u_2<u_3$ is a witness of the same margin. Then apply (a) again. (c) Each argument $c\neq\argx$ not
reachable from $\argx$ has a constant FS $k_c\in[0,1]$. Keep those with a child reachable from $\argx$, delete their
incoming edges and set $\is(c):=k_c$; delete the other unreachable arguments. By (F1) all FS of arguments reachable from
$\argx$ are unchanged. (d) (R4) Suppose $b\notin\{\argt,\argtt\}$ is reachable from $\argx$ and lies on all paths
$\argx\to\argt$ and $\argx\to\argtt$. Every parent $p$ of an argument $q\neq b$ [orch.: $q\neq b$ added] that is reachable from $b$ and is (an ancestor of)
a topic is either unreachable from $\argx$ (constant) or reachable from $b$: otherwise a path $\argx\to p\to q\to$ topic avoids
$b$ ($q$ cannot reach $b$, by acyclicity). [orch.: the parents of $b$ itself enter only through $f_b$.] So $\Delta=D\circ f_b$, where $D(u)$ is $\Delta$ in the subgraph spanned by $b$, its
descendants that are (ancestors of) topics and their constant parents, with $b$ as a parentless contributor of IS $u$.
By (F5), $f_b$ is monotone, and as in (b) a witness for $\Delta$ gives a witness for $D$ of the same margin (with the
order of the $u_i$ reversed if $f_b$ is non-increasing). The new graph lacks $\argx$, so it is smaller. Repeat (a)-(d);
each step does not increase the size and (d) strictly decreases it, so the process stops. $\square$

Remarks. (i) (R4) needs (F5), i.e.\ no NM; in gen/AO a dominating $b$ with a nonmonotonic $f_b$ can turn a monotone $D$
into a nonmonotone $\Delta$. The searches below enumerate shapes with (R1)-(R4) in all rows; for gen/AO this is a restriction
(it does not affect the minimal sizes, which are 3). (ii) Step (c) can produce IS values with many decimals; "nice"
witnesses are searched directly on reduced shapes.

### Lemma C (topic chains in multitrees) — PROVED
Let $G$ be multitree-like, $\sigma$ one of the five semantics, and let $\argx$ reach $\argt$ and $\argt$ reach $\argtt$. Then $\Delta$ is
monotone; no weak PNM occurs with $(\argx,\argt,\argtt)$ (nor with $(\argx,\argtt,\argt)$).

*Proof.* The unique path from $\argx$ to $\argtt$ is the path $\argx\to\argt$ followed by the path $\argt=v_0\to v_1\to\dots\to v_k=\argtt$.
As in the proof of C1 (T1), every $v_i$ ($i\ge1$) has exactly one parent reachable from $\argx$, namely $v_{i-1}$, and all its
other parents have constant FS. So $f_{v_i}=\phi_i\circ f_{v_{i-1}}$ with $\phi_i(u)=\iota_{\is(v_i)}(\alpha_i(u))$, where
$\alpha_i(u)$ is the aggregate with $v_{i-1}$'s FS set to $u$. By (F2), $\phi_i$ is monotone (non-decreasing for a support,
non-increasing for an attack), and by (F3)+(F4) it is 1-Lipschitz. Hence $\Phi=\phi_k\circ\dots\circ\phi_1$ is monotone and
1-Lipschitz, and $\Delta=\psi\circ f_{\argt}$ with $\psi(u)=u-\Phi(u)$. If $\Phi$ is non-increasing, $\psi$ is increasing. If
$\Phi$ is non-decreasing, then for $u<u'$: $\psi(u')-\psi(u)=(u'-u)-(\Phi(u')-\Phi(u))\ge0$, so $\psi$ is non-decreasing.
$f_{\argt}$ is monotone by (F5). A composition of monotone maps is monotone. $\square$

Consequence: in a multitree, a weak-PNM witness has incomparable topics, and by Lemma R it can be taken to split at
$\argx$: $\argx$ has two different children, one starting the path to $\argt$ and one starting the path to $\argtt$ (the
brief's chain picture with an empty prefix).

### Proposition N3 (all QBAGs with three arguments) — PROVED (negative cases) / CERTIFIED (positive cases)
Let $G$ have exactly the arguments $\argx,\argt,\argtt$, with $\argx$ reaching $\argt$ and $\argtt$. Then $\argx$ has no parents
(a parent would be $\argt$ or $\argtt$ and close a cycle), and up to swapping $\argt,\argtt$, $G$ is one of 15 shapes. A weak
PNM (for some IS of $\argt,\argtt$) exists exactly in these cases:

| # | shape (+ support, − attack) | row(s) | QE | DFQuAD | SD | EB | EBT |
|---|---|---|---|---|---|---|---|
| 1–4 | chains x→t→t' (4 signings) | MT (+AOMT/SOMT) | no | no | no | no | no |
| 5 | x+t, x+t' | SOMT | no | no | no | **yes** | **yes** |
| 6 | x+t, x−t' | MT | no | no | no | no | no |
| 7 | x−t, x−t' | AOMT | no | no | no | **yes** | **yes** |
| 8 | x+t, x+t', t+t' | SO | yes | yes | yes | yes | yes |
| 9 | x+t, x+t', t−t' | gen | yes | **no** | yes | yes | yes |
| 10 | x+t, x−t', t+t' | gen | no | no | no | no | no |
| 11 | x+t, x−t', t−t' | CP | no | no | no | no | no |
| 12 | x+t, x−t', t'+t | gen | no | no | no | no | no |
| 13 | x+t, x−t', t'−t | CP | no | no | no | no | no |
| 14 | x−t, x−t', t+t' | CP | yes | yes | yes | yes | yes |
| 15 | x−t, x−t', t−t' | AO | yes | yes | yes | yes | yes |

*Proof of the "no" entries.* Write $u=f_{\argt}$, $v=f_{\argtt}$, $s=\is(\argx)$.
* 1–4 (chains): Lemma C.
* 6: $u$ non-decreasing, $v$ non-increasing (F2), so $\Delta=u-v$ is non-decreasing.
* 5 and 7 under QE, SD-DFQuAD, DFQuAD: with a single parent the aggregate is $\pm s$, and $\iota_w(\alpha)=w+(1-w)h(\alpha)$
  ($\alpha\ge0$), $w-wh(-\alpha)$ ($\alpha\le0$) with the *same* $h$ for every $w$ ($h(a)=a^2/(1+a^2)$, $a/(1+a)$, $a$). So
  for 5: $\Delta=(\is(\argt)-\is(\argtt))(1-h(s))$, for 7: $\Delta=(\is(\argt)-\is(\argtt))(1-h(s))$ as well; $h$ is monotone.
* 9 under DFQuAD: $u=1-(1-\is(\argt))(1-s)$; the aggregate of $\argtt$ is $(1-u)-(1-s)=-\is(\argt)(1-s)\le0$, so
  $v=\is(\argtt)(1-\is(\argt)(1-s))$ is affine, and so is $\Delta$.
* 10: $\argtt$ has supporter $\argt$ and attacker $\argx$; its aggregate is $u-s$ (F4), $v=\iota(u-s)$ with $\iota$ non-decreasing and
  1-Lipschitz. For $s<s'$: put $a=u-s$, $a'=u'-s'$. If $a'\le a$ then $v'\le v$ and $\Delta'-\Delta\ge u'-u\ge0$. If $a'>a$ then
  $v'-v\le a'-a=(u'-u)-(s'-s)<u'-u$, so $\Delta'-\Delta>0$. ($u$ is non-decreasing.)
* 11: both parents of $\argtt$ attack and are non-decreasing in $s$, so $v$ is non-increasing and $\Delta=u-v$ non-decreasing.
* 12: $v$ is non-increasing ($\argx$ attacks $\argtt$). $\argt$ has supporters $\argx,\argtt$: $u=\iota(A(s,v))$, $A$ non-decreasing in
  both arguments and 1-Lipschitz in the second (F4). For $s<s'$ ($v'\le v$): if $A(s',v')\ge A(s,v)$ then
  $\Delta'-\Delta\ge v-v'\ge0$; otherwise $u-u'\le A(s,v)-A(s',v')\le A(s',v)-A(s',v')\le v-v'$, so $\Delta'-\Delta\ge0$.
* 13: $v$ non-increasing; $\argt$ is supported by $\argx$ and attacked by $\argtt$, so $u$ is non-decreasing; $\Delta$ non-decreasing.
In every case $\Delta$ is monotone, so there is no weak PNM. $\square$
The "yes" entries are CERTIFIED (notebook §3; witnesses in the JSON).

Corollary N3. (a) In rows gen, AO, SO, CP the minimal number of arguments for a weak PNM is 3 for all five semantics
(3 is the least possible: $\argx,\argt,\argtt$ are distinct). (b) In rows MT, AOMT, SOMT it is 3 for EB and EBT, and at
least 4 for QE, DFQuAD and SD-DFQuAD (any multitree with 3 arguments in which $\argx$ reaches both topics is one of
shapes 1–7; if $\argx$ misses a topic, a weak PNM would be an NM, impossible in multitrees by (F5)).
(c) With incomparable topics, the only 3-argument shapes are 5, 6, 7; so with incomparable topics rows gen/AO/SO/CP
need ≥4 arguments for QE, DFQuAD and SD-DFQuAD.

### Proposition EB-fork (closed form) — PROVED
Let $G$ be $\argx\to\argt$, $\argx\to\argtt$ with both edges supports (shape 5) or both attacks (shape 7), $w=\is(\argt)$,
$w'=\is(\argtt)\in(0,1)$, $\sigma\in\{$EB, EBT$\}$ (they coincide here: single parents). Let $\epsilon=+1$ (supports) or $-1$
(attacks), $C=\frac{(1-w^2)w}{(1-w'^2)w'}$, $q(E)=\frac{1+w'E}{1+wE}$ and $[E_0,E_1]=[1,e]$ if $\epsilon=1$, $[e^{-1},1]$ if
$\epsilon=-1$. Then a weak PNM occurs iff $(Cq(E_0)^2-1)(Cq(E_1)^2-1)<0$.

*Proof.* $f_v(s)=1-(1-\is(v)^2)/(1+\is(v)e^{\epsilon s})$, so $\Delta'(s)=\epsilon\,[g_w(E)-g_{w'}(E)]$ with $E=e^{\epsilon s}$ and
$g_w(E)=\frac{(1-w^2)wE}{(1+wE)^2}>0$. Hence $\operatorname{sign}\Delta'(s)=\epsilon\operatorname{sign}(\rho(E)-1)$ with
$\rho(E)=g_w(E)/g_{w'}(E)=C\,q(E)^2$. For $w\neq w'$, $q$ is strictly monotone in $E>0$ and positive, so $\rho$ is strictly
monotone on $[E_0,E_1]$. $\Delta$ is $C^\infty$; it is non-monotone iff $\Delta'$ takes both signs on $[0,1]$, iff $\rho-1$ takes both signs on
$[E_0,E_1]$, iff (strict monotonicity) $(\rho(E_0)-1)(\rho(E_1)-1)<0$. For $w=w'$, $\Delta\equiv0$ and the product is $0$. $\square$
VERIFIED NUMERICALLY: agreement with the grid detector on 2 × 4,000 random pairs (notebook §3). The cases $w\in\{0,1\}$ or $w'\in\{0,1\}$ give a constant
$f$ for one topic, hence a monotone $\Delta$ (single-topic NM is impossible), and are excluded.

### Lemma T (twin topics) — PROVED
Let $\sigma\in\{$QE, DFQuAD, SD-DFQuAD$\}$ and let $h(a)=a^2/(1+a^2)$, $a/(1+a)$, resp. $a$ (for $a\ge0$; for DFQuAD
$a\le1$). Let $\argt\ne\argtt$ be *twins*: they have the same attackers and the same supporters. Then for every
$\argx$ and $s$, with $\alpha(s)$ the (common) aggregate of $\argt$ and $\argtt$,
$$\Delta(s)=(\is(\argt)-\is(\argtt))\,\bigl(1-h(|\alpha(s)|)\bigr).$$
Hence, if $\is(\argt)\neq\is(\argtt)$, a weak PNM with $(\argx,\argt,\argtt)$ occurs iff $s\mapsto|\alpha(s)|$ is not monotone on
$[0,1]$, and the margin of a triple is $|\is(\argt)-\is(\argtt)|\cdot\min_{j=1,3}|h(|\alpha(s_j)|)-h(|\alpha(s_2)|)|$.

*Proof.* Twins have the same parents with the same FS, so the same aggregate $\alpha$. For $\alpha\ge0$:
$\iota_w(\alpha)=w+(1-w)h(\alpha)=1-(1-w)(1-h(\alpha))$; for $\alpha\le0$: $\iota_w(\alpha)=w-wh(-\alpha)=w(1-h(|\alpha|))$. In both cases
$\iota_w(\alpha)-\iota_{w'}(\alpha)=(w-w')(1-h(|\alpha|))$. As $h$ is continuous and strictly increasing on $[0,\infty)$ (on $[0,1]$
for DFQuAD, where $|\alpha|\le1$), $\Delta$ is monotone iff $h(|\alpha|)$ is, iff $|\alpha|$ is. $\square$
(Derivative-free; verified numerically on 5,883 random (graph, x, semantics) instances with twins added, max deviation
2.2e-16, notebook §3.)

**Corollary T1 (optimal 4-argument multitree, PROVED).** In $G_{\rm MT}$: $\argx\!\to^{-}\!\argt$, $\argx\!\to^{-}\!\argtt$,
$a\!\to^{+}\!\argt$, $a\!\to^{+}\!\argtt$ (multitree-like, consistent polarity), $\alpha(s)=\is(a)-s$ for all three semantics
(sum: $c-s$; product: $(1-s)-(1-c)$). The largest margin over all IS and all triples is $h(1/2)$: $1/5$ (QE), $1/3$
(SD-DFQuAD), $1/2$ (DFQuAD), attained at $\is(\argt)=0$, $\is(\argtt)=1$, $\is(a)=1/2$, $s=(0,\tfrac12,1)$. *Proof.* $|\alpha|$
decreases from $c=\is(a)$ to $0$ and then increases to $1-c$; a triple's margin is at most
$|\is(\argt)-\is(\argtt)|\min(h(c),h(1-c))\le h(1/2)$; equality at the stated point. $\square$ The same holds with all
four polarities flipped ($\argx$ supports, $a$ attacks).

**Corollary T2 (optimal 4-argument CP graph, PROVED).** In $G_{\rm CP}$: $\argx\!\to^{+}\!\argt,\argtt$, $\argx\!\to^{-}\!a$,
$a\!\to^{-}\!\argt,\argtt$ (consistent polarity, incomparable topics), $\alpha(s)=s-\fs(a)=s-\is(a)(1-h(s))$ for all three
semantics; $\alpha$ is strictly increasing from $-\is(a)$ to $1-\is(a)(1-h(1))$. The best margin is $h(c^*)$ with
$c^*=1/(2-h(1))$: QE $h(2/3)=4/13\approx0.3077$, SD-DFQuAD $h(2/3)=2/5$, DFQuAD $h(1)=1$ (at $\is(\argt)=1,\is(\argtt)=0,\is(a)=1$:
$\fs(\argt)=\min(1,2s)$, $\fs(\argtt)=\max(0,2s-1)$, $\Delta=0,1,0$ at $s=0,\tfrac12,1$). *Proof.* As in T1, the margin is at most
$\min(h(\is(a)),h(1-\is(a)(1-h(1))))$, an increasing and a decreasing function of $\is(a)$, maximal where they are equal. $\square$
The search optima (n = 4, any row containing these shapes) coincide with these values: QE 0.3077 (raw) / 0.3066
(2 decimals: $\is(a)=0.67$), SD-DFQuAD 0.3991 / 0.3983, DFQuAD 1.0 / 1.0.
Margin 1 is the largest possible for a weak PNM in a consistent-polarity QBAG (both topic curves are monotone with
values in [0,1]).

### Remark NM3 (side result for the NM block) — PROVED / CERTIFIED
With three arguments, an NM on a topic needs two paths from $\argx$ with different parity (T2), i.e.\ one of the four
non-CP triangles 9, 10, 12, 15. Shapes 9 and 10 have no NM for any of the five semantics (the aggregate of $\argtt$ is
$s-u$ resp. $u-s$ with $u$ monotone and 1-Lipschitz). In shapes 12 and 15 the aggregate of the doubly reached topic is
$s+v$ resp. $-(s+u)$ with $v,u$ non-increasing and $L$-Lipschitz; for sum aggregation (QE, EB) with $L<1$ it is strictly
monotone, so no NM. For product (DFQuAD, SD-DFQuAD) and top (EBT) aggregation NM occurs (CERTIFIED): shape 15
($\argx-\argt,\argx-\argtt,\argt-\argtt$) DFQuAD $\is=(1,1)$, $s=(0,0.5,1)$, margin 0.25; SD-DFQuAD $\is=(1,1)$, margin 0.0469;
EBT $\is=(0.54,0.47)$, $s=(0,0.47,1)$, margin 0.0093; shape 12 similar (0.25, 0.0469, 0.0153).
So the minimal NM size is 3 for DFQuAD, SD-DFQuAD, EBT (even attack-only) and ≥4 for QE, EB.

### Remark SO-DFQuAD (closed form for the best support-only DFQuAD witnesses) — PROVED values / EVIDENCE for optimality
Let $K_n$ be the complete support-only DAG on $\argx=v_0,\argt=v_1,v_2,\dots,v_{n-2},\argtt=v_{n-1}$ (every $v_i$ supports every
$v_j$, $i<j$), all IS $0$ except $\is(\argx)=s$. By T1's C2, $1-\fs(v)=y^{k_v}$ with $y=1-s$ and $k_v$ the number of
$\argx\to v$ paths: $k_{\argt}=1$, $k_{\argtt}=2^{n-2}$. So $\Delta=y^{k}-y$ with $k=2^{n-2}$, $\Delta(0)=\Delta(1)=0$ and the margin
of the triple $(0,1-y^*,1)$, $y^*=k^{-1/(k-1)}$, is $(1-\tfrac1k)k^{-1/(k-1)}$: $1/4$ ($n=3$), $0.4725$ ($n=4$), $0.6501$
($n=5$), $0.7793$ ($n=6$), $\to1$. [orch.:] The search reached these values for $n\le4$ (witnesses DFQuAD-n3-074, DFQuAD-n4-076) but stayed below them
for $n=5,6$ (0.62 and 0.731), so $K_5$ and $K_6$ were added to the candidates by hand ($K_6$ is DFQuAD-n6-075). Note that
$\argt$ reaches $\argtt$. Optimality among all SO DFQuAD graphs of size $n$: EVIDENCE, for $n\le4$ only.

### Remark EB-twins
Prop EB-fork extends to twins under EB/EBT: if $\argt,\argtt$ have the same parents, then
$\Delta(s)=F(\alpha(s))$ with $F(\alpha)=\frac{1-w'^2}{1+w'e^\alpha}-\frac{1-w^2}{1+we^\alpha}$, and $F'$ changes sign at most once
(same ratio argument), so $F$ is unimodal; for monotone $\alpha$, weak PNM iff the turning point of $F$ lies in the interior of
$\alpha([0,1])$. PROVED by the same argument; not separately checked numerically beyond the fork case.

## 4. Search coverage and negative evidence

### 4.1 Runs

All on reduced shapes (Lemma R) up to isomorphism, with s on a 101-point grid, 2 worker processes; seeds fixed (12345).
* **full**: every shape × semantics gets random IS samples plus differential evolution (DE).
* **screen**: random IS samples for every shape, then DE on the 60 best shapes per (semantics, topic variant).

The DE objective is the weak-PNM grid margin when positive, otherwise margin / range(Δ), a scale-free distance to a
turning point, with constant Δ penalised. [nb §5]

| file | n | rows | mode | shapes | semantics | random IS per (shape, sem) | DE runs × generations | time (min) |
|---|---|---|---|---|---|---|---|---|
| n3_full | 3 | all | full | 15 | 5 | 20,000 | 3 × 300 | 1.1 |
| n4_full | 4 | all | full | 630 | 5 | 4,000 | 2 × 200 | 25.4 |
| n5_MT_full | 5 | MT (incomparable topics only, Lemma C) | full | 216 | 5 | 4,000 | 2 × 300 | 13.3 |
| n5_AOSO_full | 5 | AO, SO | full | 916 | 5 | 4,000 | 2 × 200 | 43.9 |
| n5_CP_screen | 5 | CP | screen | 7,296 | 5 | 1,000 | 2 × 300 | 11.8 |
| n5_gen_screen | 5 | gen | screen | 62,724 | 5 | 300 | 2 × 300 | 16.6 |
| n6_MT_full (+ _dfquad) | 6 | MT (incomparable topics only) | full | 1,674 | 4 + 1 | 2,000 | 1 × 200 | 26.2 + 4.7 |
| n6_AO_screen (+ _dfquad) | 6 | AO | screen | 13,340 | 4 + 1 | 500 | 2 × 300 | 14.6 + 2.1 |
| n6_SO_screen (+ _dfquad) | 6 | SO | screen | 13,340 | 4 + 1 | 500 | 2 × 300 | 13.9 + 2.6 |

Total search time ≈ 176 min. At n = 6, rows CP and gen are covered only through their subclasses AO, SO and MT.

### 4.2 Coverage per row and n

Entries: "positive shapes / searched shapes, best raw grid margin". "screen" means random screening (plus DE on the top
shapes). "-" means not searched at that n. The margins are raw grid margins at the search optimum (not rounded, and in
gen/AO not filtered for genuineness), so they can exceed the certified margins of §1. [nb §5]

| row | sem | topics | n = 3 | n = 4 | n = 5 | n = 6 |
|---|---|---|---|---|---|---|
| gen | QE | any | 4/15, 0.22 | 280/630, 0.34 | screen 3376/7296, 0.5 | screen 7851/13340, 0.25 |
| gen | QE | incomp | 0/3 | 36/78, 0.31 | screen 664/1344, 0.5 | screen 1110/1910, 0.25 |
| gen | DFQuAD | any | 3/15, 0.5 | 312/630, 1 | screen 3354/7296, 1 | screen 11847/13340, 0.75 |
| gen | DFQuAD | incomp | 0/3 | 33/78, 1 | screen 600/1344, 1 | screen 1731/1910, 0.6 |
| gen | SD-DFQuAD | any | 4/15, 0.26 | 331/630, 0.4 | screen 3350/7296, 0.41 | screen 11481/13340, 0.33 |
| gen | SD-DFQuAD | incomp | 0/3 | 45/78, 0.4 | screen 664/1344, 0.41 | screen 1743/1910, 0.33 |
| gen | EB | any | 6/15, 0.015 | 282/630, 0.026 | screen 3289/7296, 0.036 | screen 6478/13340, 0.023 |
| gen | EB | incomp | 2/3, 0.012 | 42/78, 0.023 | screen 691/1344, 0.033 | screen 963/1910, 0.023 |
| gen | EBT | any | 6/15, 0.029 | 343/630, 0.068 | screen 3281/7296, 0.057 | screen 11820/13340, 0.057 |
| gen | EBT | incomp | 2/3, 0.012 | 49/78, 0.063 | screen 690/1344, 0.057 | screen 1821/1910, 0.057 |
| AO | QE | any | 1/3, 0.092 | 12/28, 0.12 | 230/458, 0.13 | screen 7851/13340, 0.14 |
| AO | QE | incomp | 0/1 | 2/6, 0.11 | 37/80, 0.13 | screen 1110/1910, 0.12 |
| AO | DFQuAD | any | 1/3, 0.12 | 16/28, 0.5 | 352/458, 0.69 | screen 11847/13340, 0.75 |
| AO | DFQuAD | incomp | 0/1 | 3/6, 0.25 | 61/80, 0.5 | screen 1731/1910, 0.6 |
| AO | SD-DFQuAD | any | 1/3, 0.046 | 17/28, 0.067 | 351/458, 0.067 | screen 11481/13340, 0.067 |
| AO | SD-DFQuAD | incomp | 0/1 | 4/6, 0.051 | 66/80, 0.067 | screen 1743/1910, 0.067 |
| AO | EB | any | 2/3, 0.0051 | 14/28, 0.0056 | 231/458, 0.0062 | screen 6478/13340, 0.006 |
| AO | EB | incomp | 1/1, 0.0048 | 4/6, 0.0051 | 45/80, 0.0056 | screen 963/1910, 0.0048 |
| AO | EBT | any | 2/3, 0.029 | 18/28, 0.041 | 365/458, 0.041 | screen 11820/13340, 0.04 |
| AO | EBT | incomp | 1/1, 0.0048 | 5/6, 0.041 | 71/80, 0.041 | screen 1821/1910, 0.04 |
| SO | QE | any | 1/3, 0.069 | 21/28, 0.15 | 414/458, 0.24 | screen 12757/13340, 0.3 |
| SO | QE | incomp | 0/1 | 4/6, 0.12 | 69/80, 0.19 | screen 1777/1910, 0.22 |
| SO | DFQuAD | any | 1/3, 0.25 | 19/28, 0.47 | 385/446, 0.62 | screen 12133/13340, 0.73 |
| SO | DFQuAD | incomp | 0/1 | 2/6, 0.25 | 47/79, 0.47 | screen 1444/1910, 0.56 |
| SO | SD-DFQuAD | any | 1/3, 0.086 | 21/28, 0.17 | 417/457, 0.23 | screen 9911/13340, 0.25 |
| SO | SD-DFQuAD | incomp | 0/1 | 4/6, 0.086 | 69/80, 0.17 | screen 1759/1910, 0.14 |
| SO | EB | any | 2/3, 0.015 | 22/28, 0.026 | 334/380, 0.036 | screen 12637/13340, 0.057 |
| SO | EB | incomp | 1/1, 0.012 | 6/6, 0.023 | 52/52, 0.025 | screen 1887/1910, 0.049 |
| SO | EBT | any | 2/3, 0.022 | 22/28, 0.055 | 386/432, 0.055 | screen 12449/13340, 0.055 |
| SO | EBT | incomp | 1/1, 0.012 | 6/6, 0.055 | 73/73, 0.055 | screen 1901/1910, 0.055 |
| CP | QE | any | 2/11, 0.22 | 90/224, 0.32 | screen 3376/7296, 0.5 | screen 156/401, 0.25 |
| CP | QE | incomp | 0/3 | 22/48, 0.31 | screen 664/1344, 0.5 | screen 64/125, 0.25 |
| CP | DFQuAD | any | 2/11, 0.5 | 84/224, 1 | screen 3354/7296, 1 | screen 143/401, 0.5 |
| CP | DFQuAD | incomp | 0/3 | 16/48, 1 | screen 600/1344, 1 | screen 42/125, 0.5 |
| CP | SD-DFQuAD | any | 2/11, 0.26 | 89/224, 0.4 | screen 3350/7296, 0.41 | screen 155/401, 0.33 |
| CP | SD-DFQuAD | incomp | 0/3 | 22/48, 0.4 | screen 664/1344, 0.41 | screen 63/125, 0.33 |
| CP | EB | any | 4/11, 0.015 | 90/224, 0.026 | screen 3289/7296, 0.036 | screen 132/401, 0.023 |
| CP | EB | incomp | 2/3, 0.012 | 26/48, 0.023 | screen 691/1344, 0.033 | screen 58/125, 0.023 |
| CP | EBT | any | 4/11, 0.022 | 90/224, 0.055 | screen 3281/7296, 0.057 | screen 149/401, 0.057 |
| CP | EBT | incomp | 2/3, 0.012 | 26/48, 0.055 | screen 690/1344, 0.057 | screen 70/125, 0.057 |
| MT | QE | any | 0/7 | 12/50, 0.2 | 110/230, 0.25 | 844/1674, 0.25 |
| MT | QE | incomp | 0/3 | 12/26, 0.2 | 110/216, 0.25 | 844/1674, 0.25 |
| MT | DFQuAD | any | 0/7 | 6/50, 0.5 | 70/230, 0.5 | 650/1674, 0.5 |
| MT | DFQuAD | incomp | 0/3 | 6/26, 0.5 | 70/216, 0.5 | 650/1674, 0.5 |
| MT | SD-DFQuAD | any | 0/7 | 12/50, 0.33 | 110/230, 0.33 | 844/1674, 0.33 |
| MT | SD-DFQuAD | incomp | 0/3 | 12/26, 0.33 | 110/216, 0.33 | 844/1674, 0.33 |
| MT | EB | any | 2/7, 0.012 | 14/50, 0.019 | 111/229, 0.023 | 846/1674, 0.023 |
| MT | EB | incomp | 2/3, 0.012 | 14/26, 0.019 | 111/215, 0.023 | 846/1674, 0.023 |
| MT | EBT | any | 2/7, 0.012 | 14/50, 0.055 | 103/221, 0.057 | 843/1672, 0.057 |
| MT | EBT | incomp | 2/3, 0.012 | 14/26, 0.055 | 103/207, 0.057 | 843/1672, 0.057 |
| AOMT | QE | any | 0/2 | 1/6, 0.11 | 5/18, 0.11 | 17/35, 0.11 |
| AOMT | QE | incomp | 0/1 | 1/3, 0.11 | 5/11, 0.11 | 17/35, 0.11 |
| AOMT | DFQuAD | any | 0/2 | 0/6 | 0/18 | 0/35 |
| AOMT | DFQuAD | incomp | 0/1 | 0/3 | 0/11 | 0/35 |
| AOMT | SD-DFQuAD | any | 0/2 | 1/6, 0.018 | 5/18, 0.018 | 17/35, 0.018 |
| AOMT | SD-DFQuAD | incomp | 0/1 | 1/3, 0.018 | 5/11, 0.018 | 17/35, 0.018 |
| AOMT | EB | any | 1/2, 0.0048 | 2/6, 0.0048 | 6/18, 0.0048 | 18/35, 0.0048 |
| AOMT | EB | incomp | 1/1, 0.0048 | 2/3, 0.0048 | 6/11, 0.0048 | 18/35, 0.0048 |
| AOMT | EBT | any | 1/2, 0.0048 | 2/6, 0.036 | 6/18, 0.036 | 17/34, 0.036 |
| AOMT | EBT | incomp | 1/1, 0.0048 | 2/3, 0.036 | 6/11, 0.036 | 17/34, 0.036 |
| SOMT | QE | any | 0/2 | 2/6, 0.11 | 10/18, 0.11 | 34/35, 0.11 |
| SOMT | QE | incomp | 0/1 | 2/3, 0.11 | 10/11, 0.11 | 34/35, 0.11 |
| SOMT | DFQuAD | any | 0/2 | 0/6 | 0/18 | 0/35 |
| SOMT | DFQuAD | incomp | 0/1 | 0/3 | 0/11 | 0/35 |
| SOMT | SD-DFQuAD | any | 0/2 | 2/6, 0.034 | 10/18, 0.049 | 34/35, 0.06 |
| SOMT | SD-DFQuAD | incomp | 0/1 | 2/3, 0.034 | 10/11, 0.049 | 34/35, 0.06 |
| SOMT | EB | any | 1/2, 0.012 | 3/6, 0.019 | 10/17, 0.023 | 35/35, 0.023 |
| SOMT | EB | incomp | 1/1, 0.012 | 3/3, 0.019 | 10/10, 0.023 | 35/35, 0.023 |
| SOMT | EBT | any | 1/2, 0.012 | 3/6, 0.055 | 10/17, 0.055 | 34/34, 0.055 |
| SOMT | EBT | incomp | 1/1, 0.012 | 3/3, 0.055 | 10/10, 0.055 | 34/34, 0.055 |

Where several screens cover a (row, n), `summary.json` keeps the one with more samples per shape. So the gen row at
n = 5 shows the CP screen (7,296 shapes, 1,000 samples each), and the gen/CP rows at n = 6 show the AO or SO screen. The
gen screen itself covered all 62,724 shapes at n = 5 (300 samples each). It found positives in 31,943–44,790 shapes per
semantics, with best raw margins QE 0.46, DFQuAD 1.24, SD-DFQuAD 0.42, EB 0.035, EBT 0.069. A margin above 1 needs a
nonmonotonic topic (if both topic curves are monotone, the margin is at most 1, §3 Cor T2). So DFQuAD's 1.24 is an NM on
a topic, and the genuine filter removes it. The certified gen witness has margin 1.

### 4.3 Best raw grid margin per n (topics: any)

Not monotone in n, because coverage differs (e.g. gen/CP at n = 6 only through AO/SO/MT). Reduced shapes have no
padding, so the relevant figure for "n ≤ N" is the maximum over n ≤ N.
Same file selection as in §4.2, and raw margins (gen/AO include non-genuine optima, e.g. DFQuAD AO/gen 0.75 at n = 6).

| row | sem | n=3 | n=4 | n=5 | n=6 |
|---|---|---|---|---|---|
| gen | QE | 0.223 | 0.342 | 0.5 | 0.254 |
| gen | DFQuAD | 0.5 | 1 | 1 | 0.75 |
| gen | SD-DFQuAD | 0.256 | 0.399 | 0.411 | 0.333 |
| gen | EB | 0.015 | 0.0259 | 0.0362 | 0.0234 |
| gen | EBT | 0.0287 | 0.0676 | 0.0566 | 0.0566 |
| AO | QE | 0.0916 | 0.116 | 0.134 | 0.141 |
| AO | DFQuAD | 0.125 | 0.5 | 0.687 | 0.75 |
| AO | SD-DFQuAD | 0.0457 | 0.0671 | 0.0671 | 0.0671 |
| AO | EB | 0.00513 | 0.00564 | 0.00621 | 0.00599 |
| AO | EBT | 0.0287 | 0.0406 | 0.0406 | 0.0398 |
| SO | QE | 0.0694 | 0.151 | 0.244 | 0.3 |
| SO | DFQuAD | 0.25 | 0.472 | 0.62 | 0.731 |
| SO | SD-DFQuAD | 0.0858 | 0.167 | 0.228 | 0.248 |
| SO | EB | 0.015 | 0.0259 | 0.0362 | 0.0569 |
| SO | EBT | 0.0222 | 0.0553 | 0.0553 | 0.0553 |
| CP | QE | 0.223 | 0.321 | 0.5 | 0.254 |
| CP | DFQuAD | 0.5 | 1 | 1 | 0.5 |
| CP | SD-DFQuAD | 0.256 | 0.399 | 0.411 | 0.333 |
| CP | EB | 0.015 | 0.0259 | 0.0362 | 0.0234 |
| CP | EBT | 0.0222 | 0.0553 | 0.0566 | 0.0566 |
| MT | QE | none | 0.2 | 0.254 | 0.254 |
| MT | DFQuAD | none | 0.5 | 0.5 | 0.5 |
| MT | SD-DFQuAD | none | 0.333 | 0.333 | 0.333 |
| MT | EB | 0.012 | 0.0192 | 0.0226 | 0.0234 |
| MT | EBT | 0.012 | 0.0553 | 0.0566 | 0.0566 |
| AOMT | QE | none | 0.112 | 0.112 | 0.112 |
| AOMT | DFQuAD | none | none | none | none |
| AOMT | SD-DFQuAD | none | 0.0181 | 0.0181 | 0.0181 |
| AOMT | EB | 0.00481 | 0.00481 | 0.00481 | 0.00481 |
| AOMT | EBT | 0.00481 | 0.0361 | 0.0361 | 0.0361 |
| SOMT | QE | none | 0.112 | 0.112 | 0.112 |
| SOMT | DFQuAD | none | none | none | none |
| SOMT | SD-DFQuAD | none | 0.0337 | 0.0486 | 0.0601 |
| SOMT | EB | 0.012 | 0.0192 | 0.0226 | 0.0234 |
| SOMT | EBT | 0.012 | 0.0553 | 0.0553 | 0.0553 |

### 4.4 Negative results

Every cell outside the two ✗ cells has a witness, so all negatives are about sizes:
* n = 3 with no witness: PROVED (Prop N3). This covers QE, DFQuAD and SD-DFQuAD in MT/AOMT/SOMT, and in every row with
  incomparable topics.
* DFQuAD AOMT/SOMT: no witness for n = 3..6 (shapes and samples counted in `summary.json`), as T1 C1 PROVES.
* Nothing else is claimed negative. The "best" margins are lower bounds from a non-exhaustive search (§7, item 4).

## 5. Suggestions for the draft (for B3/T5; to be marked orange there)

1. Table 1, weak-PNM block: every ✓ cell can cite a small witness from §1; for figures use the *incomp* variants.
   Candidates for a human reader (few arguments, 1–2 decimals, points 0, s, 1):
   * MT/CP, QE/DFQuAD/SD-DFQuAD: the Cor T1 graph (4 arguments, τ(t) = 0, τ(t') = 1, τ(a) = 0.5, points 0, 0.5, 1;
     margins 1/5, 1/2, 1/3), closed form included;
   * EB/EBT forks: 3 arguments, e.g. `EB-n3-023` (x supports t and t', τ = 0.13, 0.64);
   * SO, DFQuAD: `DFQuAD-n3-074` (x+t, x+t', t+t', all IS 0, margin 1/4).
2. A short remark that weak PNM needs only 3 arguments, and that in multitrees it needs 4 except under EB/EBT
   (Prop N3 / Cor N3), with the fork criterion (Prop EB-fork) as the reason EB/EBT differ.
3. Lemma C and B1's Theorem `thm:no-pnm-path` are the same statement; T5 should propose one version.
4. The twin-topic identity (Lemma T) gives a one-line explanation of a weak-PNM mechanism. Two topics with the same
   attackers and supporters but different IS keep a gap proportional to 1 − h(|α|), so the gap is non-monotone exactly
   when |α| is.
5. Strong-PNM block: QE/AO can cite the 3-argument witness `T3orch-QE-AO-strong-n3` (= the QBAG of `QE-n3-035`; §0 item 11).
   B3 should add it to B2b's table.

## 6. Reproducibility and limits

* Rerun everything: `t3_b2a_queue2.sh`, `t3_b2a_queue3.sh` (≈ 3 h with 2 workers; resumable), then `python t3_b2a_build.py`
  (≈ 20 s with the warm `refine_cache.json`), then `python t3_b2a_make_nb.py` and execute the notebook.
* Gen/AO searches are restricted to shapes satisfying (R4), which Lemma R does not justify for gen/AO (Remark (i) in §3).
  Minimal sizes are unaffected (3, or 4 with incomparable topics, attained). The "best" values in gen/AO are best
  among reduced shapes only.
* The searches are randomised (random IS + DE on a 101-point grid). Witnesses are then rounded to 2 decimals, refined
  on the 0.01 grid (exhaustive for n ≤ 4, hill climbing for n ≥ 5) and certified at the reported points. No witness margin
  depends on the grid.
* Not done: n ≥ 7; full (non-screen) searches for gen/CP at n = 5, 6; a strong-PNM search (only a check of the weak
  witnesses).

## 7. Orchestrator review (2026-10-02)

Checks.
* **Proofs (§3) read line by line** against the semantics definitions in `nmelib.py` (aggregations, and the influence
  functions with h(a) = a²/(1+a²) for QE and a/(1+a) for SD-DFQuAD).
  * Correct: (F1)–(F5), Lemma R (all four steps), Lemma C, all 11 negative cases of Prop N3, Cor N3, Prop EB-fork,
    Lemma T, Cor T1/T2 (including the optimality arguments and c* = 1/(2 − h(1))), Remark NM3, and Remark SO-DFQuAD (values).
  * Agreement with T3_B1:
    * Lemma C is B1's Theorem `thm:no-pnm-path`.
    * B1's Lemma `lem:lipschitz` gives (F3) with the cruder constant max{w, 1−w} for QE.
    * Remark SO-DFQuAD is the case c = c' = 1, k = 1, k' = 2^(n−2) of B1's Theorem `thm:dfquad-support-weak`.
* **All 112 witnesses re-certified with the orchestrator's own mpmath evaluator** (60 digits, written from the semantics
  definitions, without nmelib or QBAF-Py). Results:
  * all margins agree with `margin_mp` to 1e-12;
  * every IS and point has ≤ 2 decimals;
  * x reaches both topics in all 112.
* **Prop N3 table re-derived independently**: own float evaluator, 6,000 IS pairs (half uniform, half on the 0.01
  grid, including 0 and 1) × 401 points for each of the 75 (shape, semantics) cells. Every "yes"/"no" agrees.
* **Closed forms recomputed** (mpmath): Cor T1 (h(1/2) = 0.2, 1/3, 0.5; the G_MT graph gives Δ = −0.8, −1, −0.8 under QE),
  Cor T2 (4/13, 2/5, 1), and Remark SO-DFQuAD (0.25, 0.47247, 0.65012, 0.77929).
* **Strong PNM of `QE-n3-035`** (§0 item 11) re-checked with the own evaluator. At (0, 0.32, 1): Δ = −0.02018, +0.07035,
  −0.02442, so σ(t) < σ(t'), then σ(t) > σ(t'), then σ(t) < σ(t'), with margin 2.02e-2. The agent's `strong_check` used
  the point 0.3155. Neither topic alone is nonmonotonic (`nm_on_topic`). Recorded as `T3orch-QE-AO-strong-n3`
  (`nmelib.certify_strong_pnm`: mpmath and QBAF-Py margins 0.0201788), and merged into `T3_witnesses.json` (now 171 records,
  0 schema problems; merge script saved as `nme-nb/claude/t3_merge.py`).

Corrections (made in this file; the agent's scratch file is unchanged).
1. Lemma R (R4): "no argument other than $\argt,\argtt$" → "other than $\argx,\argt,\argtt$" ($\argx$ itself lies on
   every path).
2. Lemma R, step (d): the domination argument holds for arguments $q\neq b$ reachable from $b$; with $q=b$ the claimed
   path would pass through $b$. Parents of $b$ are absorbed into $f_b$. Wording fixed; the proof is otherwise unchanged.
3. Remark SO-DFQuAD:
   * The witness ids are now those of the final build.
   * "These equal the search optima for n ≤ 5" → n ≤ 4. At n = 5 the full search reached only 0.62 against K_5's 0.6501,
     and at n = 6 the screen reached 0.731 against K_6's 0.7793. The all-zero corner is rarely sampled; the build adds K_5
     and K_6 by hand.
   * The same caveat applies to every "best" value: they are lower bounds.
4. The agent's `t3_b2a_report.py neg` / `evidence` tables are not used here.
   * They label AO/SO DFQuAD at n = 6 "0/35, EVIDENCE". Those 35 shapes are the AOMT/SOMT shapes of the multitree run,
     where C1 rules the effect out.
   * They prefer that subset over the n = 6 screens.
   * §4.2 uses the notebook's coverage table, which resolves files by mode and row.
5. Notebook: one generated cell (the NM side result) had a quoting error (`'tau(t), tau(t')'`). It was added after the
   agent's last test run and never executed. It is fixed in `t3_b2a_make_nb.py`. Nothing else in the generator was changed.
