# T3 / agent B2b: strong pseudo-nonmonotonic effects (Table 1, strong-PNM block)

Written by Claude (task T3, agent B2b), 2026-10-02. Numbering from the Overleaf snapshot (Def 3.1 =
`def:nonmonotonic-effect`, Prop 3.2 = `prop:nonmon-psnonmon`, Lemma 4.2 = `lemma:no-nmn-multitree`).

* Notebook (executed, 0 errors): `nme-nb/claude/T3_B2b.ipynb`. Sections: 1.1-1.5 EB attack-only multitrees, 2 other
  cells, 3 witness file. It loads the cached searches and re-certifies every witness live; "[nb x.y]" below points
  to its sections.
* Helpers: `nme-nb/claude/t3_b2b_helpers.py` (nmelib untouched). Scripts: `t3_b2b_eb_shapes.py` (all reduced shapes
  of a class, random + DE), `t3_b2b_eb_chain2.py` (2-chain model of the brief, sec. 2), `t3_b2b_exhaustive.py` (all
  2-decimal IS of two-chain cores), `t3_b2b_onedec.py` (1-decimal exhaustive), `t3_b2b_select.py` (polish + certify),
  `t3_b2b_featured.py` (featured witnesses), `t3_b2b_build_nb.py` + `t3_b2b_nb_cells.py` (builds the notebook), queues
  `t3_b2b_queue*.sh`. Cached results and logs: `nme-nb/claude/t3_data/b2b/` (largest file < 1 MB).
* Witnesses: `nme-supp/findings/T3_B2b_witnesses.json` (37 records, ids `T3B2b-*`, all CERTIFIED; brief §3 format).
* Figure: `nme-supp/findings/fig/T3B2b_EB_AOMT_strong_n5.pdf` (FS curves and $\Delta$ of the 5-argument EB witness).

LaTeX uses the draft's macros. No orange marking (T5 adds it). All LaTeX blocks of this file compile together with
the draft's preamble (pdflatex, 0 errors; only undefined-reference warnings for the draft's own labels).

## 0. Summary

| # | Result | Status |
|---|---|---|
| 1 | **EB, attack-only multitree: strong PNM exists.** 5 arguments, $\Att=\{(x,a),(a,t),(x,b),(b,t')\}$, $\tau(a,t,b,t')=(0.15,0.37,0.72,0.45)$, points $\tau(x)=0,0.42,1$, margin $3.35\cdot10^{-4}$ (raw optimum $3.63\cdot10^{-4}$) | CERTIFIED (mpmath 60 digits and QBAF-Py) |
| 2 | Minimal sizes in multitrees: no attack-only multitree with $\le4$ arguments has strong PNM under EB or EBT (minimum 5); none with $\le5$ under SD-DFQuAD (minimum 6); no support-only multitree with $\le4$ under SD-DFQuAD (minimum 5); no attack-only or support-only multitree with 3 arguments under QE (minimum 4); bipolar multitrees under DFQuAD need 4 | PROVED (Theorem `thm:b2b-min` with the lemmas of sec. 3, derivative-free except one mean-value step; DFQuAD from T1's C1); the minima are attained by CERTIFIED witnesses |
| 3 | EB attack-only multitrees: the two branches after the branch point need equal attack parity and cannot both have length 1. Witnesses found for branch lengths (2,2), (3,3), (2,4), (4,4), (5,5); none with a branch of length 1 ((1,3), (1,5), (3,1), (5,1)) | parity and (1,1): PROVED; "no branch of length 1": CONJECTURE (EVIDENCE: 0 of 47 such shapes with $n\le7$, chain model) |
| 4 | Largest EB attack-only multitree margin found: $3.6347\cdot10^{-4}$ (the 5-argument graph). Co-attackers, prefixes and longer chains do not increase it | EVIDENCE (399 shapes $n\le7$, chain model with offsets up to 2) |
| 5 | Better witnesses for the other strong-PNM cells, many smaller and with 1-2-decimal values; table in sec. 2.1. Largest gains: QE SO/SOMT $1.0\cdot10^{-3}$ (n6) $\to$ $2.5\cdot10^{-2}$ (n4, 1 decimal) and $6.0\cdot10^{-2}$ (n5); SD-DFQuAD SOMT $2.9\cdot10^{-3}\to2.0\cdot10^{-2}$ (n5); SD-DFQuAD AOMT $2.8\cdot10^{-4}$ (n7) $\to3.1\cdot10^{-3}$ (n6); EBT AO $8.5\cdot10^{-4}$ (n7) $\to5.3\cdot10^{-3}$ (n4); EB AO $5.7\cdot10^{-5}$ (n7) $\to1.6\cdot10^{-3}$ (n5); EB SO/CP/gen 23 arguments $\to$ 5 | CERTIFIED |
| 6 | Linearisation lemma: two copies of one branch family whose parameter sensitivities span $\ge3$ dimensions give strong PNM. It explains why depth-2 EB chains work and depth-1 ones cannot | PROVED (general lemma); application to EB numerical; 9-argument witness CERTIFIED |

## 1. EB, attack-only multitree (the open cell): strong PNM EXISTS

### 1.1 The witness (CERTIFIED)

$G_5$: $\Args=\{x,a,t,b,t'\}$, $\Att=\{(x,a),(a,t),(x,b),(b,t')\}$, no supports, IS
$\tau(a)=0.15$, $\tau(t)=0.37$, $\tau(b)=0.72$, $\tau(t')=0.45$ ($\tau(x)$ is the swept IS; draw it as 0.5).
Two attack chains of length 2 from $x$. Attack-only, multitree-like, consistent polarity (nmelib predicates).

| $\tau(x)$ | $\sigma(a)$ | $\sigma(b)$ | $\sigma(t)$ | $\sigma(t')$ | $\Delta=\sigma(t)-\sigma(t')$ |
|---|---|---|---|---|---|
| 0    | 0.15     | 0.72     | 0.3453736 | 0.3457959 | $-4.223\cdot10^{-4}$ |
| 0.42 | 0.110196 | 0.673065 | 0.3517319 | 0.3513962 | $+3.356\cdot10^{-4}$ |
| 1    | 0.073619 | 0.619250 | 0.3576879 | 0.3580231 | $-3.352\cdot10^{-4}$ |

Margin $3.352\cdot10^{-4}$ (mpmath 60 digits: 3.3518e-4; QBAF-Py: 3.3518e-4). $\Delta$ has exactly two sign changes, near
$\tau(x)=0.139$ and $0.818$ (100,001-point grid). Witness `T3B2b-EB-AOMT-strong-n5-nice`. At $\tau(x)=0.5$:
$\sigma(a)=0.104$, $\sigma(b)=0.665$, $\sigma(t)=0.3527$, $\sigma(t')=0.3524$. Figure:
`findings/fig/T3B2b_EB_AOMT_strong_n5.pdf`.

For the paper, in the appendix style: "Consider the QBAG above; set $\tau(x)=0$, then $\tau(x)=0.42$, then
$\tau(x)=1$: $\sigma(t)<\sigma(t')$, $\sigma(t)>\sigma(t')$, $\sigma(t)<\sigma(t')$." (Def 3.1 with $t$ and $t'$ exchanged.)

Under EBT, $G_5$ gives the same numbers, because every argument has at most one attacker and Top equals Sum then. So
$G_5$ is also a 5-argument EBT witness (attack-only multitree), and $n=5$ is minimal there as well (Theorem, sec. 3).

Notes. The effect is small, like every EB effect in the paper (Fig 9's NM varies by $1.7\cdot10^{-4}$). The margin is
still about 6 times that of the draft's attack-only EB strong-PNM example (cell 57 via Prop 3.2(i): $5.7\cdot10^{-5}$,
7 arguments, not multitree). No 1-decimal version exists for this graph: all $11^4$ 1-decimal IS assignments were tested
on the 0.01 grid of $\tau(x)$.

### 1.2 Sizes and margins

* **Smallest**: $n=5$ is minimal, PROVED (Theorem `thm:b2b-min`(a), sec. 3) and attained by $G_5$.
  Among the 28 reduced 5-argument attack-only multitree shapes, $G_5$'s is the only one with a witness. Of the other
  27, 26 are excluded by the lemmas; the remaining one ($x\to t$, $x\to c\to d\to t'$, branch lengths (1,3)) has no
  witness found (EVIDENCE, counts in 1.4).
* **Best 2-decimal for $G_5$**: exhaustive over all $101^4$ IS assignments (52,025,100 unordered branch pairs), with
  witness points on the 0.01 grid. 704 pairs have a strong PNM (hit rate $1.35\cdot10^{-5}$ per random assignment);
  the best is the witness above.
* **Raw optimum for $G_5$**: $3.6347\cdot10^{-4}$ at $\tau(a,t,b,t')=(0.6998,0.4997,0.1592,0.4250)$, points
  $(0,0.4318,1)$ (DE + Nelder-Mead; it equioscillates: $|\Delta|$ is the same at the three points), witness
  `T3B2b-EB-AOMT-strong-n5-raw`.
* **Largest margin found overall**: the same, $3.6347\cdot10^{-4}$. Co-attackers (offsets) and longer chains do not increase it (sec. 1.4):
  every positive configuration found is built on the (2,2) core, and the chain model's optimum has offsets $\to0$.

### 1.3 How it was found, and why T1 missed it

Linearisation (Lemma `lem:b2b-lin`, sec. 3): with two identical depth-2 EB chains with co-attacker offsets, the four
sensitivity functions have numerical rank 4 on $[0,1]$. A perturbation of the two branches in opposite directions
therefore produces the pattern $+,-,+$. That gave a first 9-argument witness (margin $6.8\cdot10^{-6}$, CERTIFIED,
[nb 1.2]). DE on the scale-free ratio $\text{margin}/\max|\Delta|$ then found the 5-argument core.
T1 searched 6 templates × 20,000 random 2-decimal assignments, an exhaustive 0.05 grid on 3 depth-1 templates, and
3,000 random attack-only multitrees with 4-6 arguments. Depth-1 templates are impossible (Lemma depth one). On the right
template, random sampling hits with probability $\approx1.35\cdot10^{-5}$ per draw: 2,000 random draws per shape in this
search also found nothing on $G_5$'s shape (best $-4.4\cdot10^{-5}$). Optimisation is needed.

### 1.4 Search accounting

(b) **All reduced shapes** (Lemma reduction: every attack-only multitree with designated $x,t,t'$ reduces to one, with
no more arguments): $x$ a source, the arguments reachable from $x$ on the paths to $t,t'$, plus constant source
co-attackers; enumerated up to isomorphism (dedupe checked with networkx). Per shape: 2,000 random IS, DE on the
ratio, DE on the margin (plus a run started at the best ratio point), DE on the 2-decimal grid; margins on the 0.01
grid of $\tau(x)$. Grid margins below $10^{-9}$ count as noise (the provably impossible shapes reach $1.1\cdot10^{-16}$).

| $n$ | shapes | excluded by a lemma | open | with witness | with 2-decimal witness (DE) | best grid margin | best 2-decimal (DE) | DE runs | evaluations |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 2 | 0 | 0 | 0 | - | - | 20 | 96,370 |
| 4 | 8 | 8 | 0 | 0 | 0 | - | - | 80 | 679,255 |
| 5 | 28 | 26 | 2 | 1 | 1 | 3.612e-04 | 3.097e-04 | 280 | 3,632,420 |
| 6 | 88 | 74 | 14 | 6 | 3 | 3.635e-04 | 1.955e-04 | 880 | 15,404,375 |
| 7 | 273 | 205 | 68 | 24 | 12 | 3.624e-04 | 1.790e-04 | 1911 | 41,723,340 |
| total | 399 | 315 | 84 | 31 | 16 | | | 3171 | 61,535,760 |

Plus 2,000 random IS assignments per shape (798,000 in total; none of them hit a witness, not even on $G_5$'s shape) and
the exhaustive 2-decimal search of $G_5$ (52,025,100 pairs, 704 positive, best $3.35\cdot10^{-4}$, which beats the
DE 2-decimal optimum in the table). Settings: $n\le6$ 3 seeds per DE stage, $n=7$ 2 seeds; maxiter 300, popsize 15.

(a) **Chain model** (brief sec. 2, closed-form EB maps; script `t3_b2b_eb_chain2.py`): branch lengths
$1\le Q\le P\le5$, prefix $r\in\{0,1\}$, IS $w\in[0,1]$, offsets $c\in[0,2]$ (on) or $0$ (off); DE on the ratio
(3 seeds; 1 for parity-mismatched), DE on the margin (2 seeds + runs started at the ratio optimum and, with offsets, at
the no-offset optimum), Nelder-Mead polish on a 2001-point grid.

| $(r,P,Q)$ | parity | offsets off: margin | offsets on ($c\le2$): margin | lemma |
|---|---|---|---|---|
| (0,1,1) | ok | none | none | D1 |
| (0,2,1) | mismatch | none | none | P |
| (0,2,2) | ok | 3.6345e-04 | 3.6345e-04 | |
| (0,3,1) | ok | none | none | (length-1 branch) |
| (0,3,2) | mismatch | none | none | P |
| (0,3,3) | ok | 5.0048e-05 | 5.0048e-05 | |
| (0,4,1) | mismatch | none | none | P |
| (0,4,2) | ok | 1.2091e-05 | 1.2091e-05 | |
| (0,4,3) | mismatch | none | none | P |
| (0,4,4) | ok | 5.5951e-06 | 5.5951e-06 | |
| (0,5,1) | ok | none | none | (length-1 branch) |
| (0,5,2) | mismatch | none | none | P |
| (0,5,3) | ok | none | none | |
| (0,5,4) | mismatch | none | none | P |
| (0,5,5) | ok | 2.2175e-07 | 2.2175e-07 | |
| (1,1,1) | ok | none | none | D1 |
| (1,2,2) | ok | 7.4453e-06 | 7.4453e-06 | |

34 configurations, 185 DE runs, 34 Nelder-Mead polishes, 23,789,127 evaluations, 1,802 s. Every positive optimum is
realised as a QBAG and CERTIFIED in [nb 1.5] (mpmath = QBAF-Py). The (5,5) one has margin $2.2\cdot10^{-7}$ (flagged:
below $10^{-6}$) and 11 arguments. The prefix (1,2,2) example confirms that a prefix only shrinks the margin
(Lemma reduction). (0,5,3) found nothing, probably because such deep chains are nearly flat; EVIDENCE only.

A first chain-model run with offsets in $[0,3]$ (`t3_b2b_eb_chain.py`, log `log_eb_chain.txt`) was stopped after 13
configurations: its DE did not converge (it found nothing even where the shape search succeeds). It is superseded by v2.

Lemma coverage (sec. 3; P = parity, D1 = depth one, N = nested; "open" = not excluded by a lemma), from the table
above: every shape with $n\le4$ is excluded. $n=5$: 2 open, the (2,2) core (witness) and the (1,3) core (none).
$n=6$: 14 open; 6 have witnesses ((2,2) plus one co-attacker, 5 shapes, and (2,2) behind a prefix of length 1, margin
$2.3\cdot10^{-6}$); the 8 without contain a branch of length 1. $n=7$: 68 open; 24 have witnesses (21 built on (2,2),
plus (3,3), (2,4), and one prefixed (2,2)); of the 44 without, 38 contain a branch of length 1 and 6 are (2,2) behind a
prefix. No lemma-excluded shape produced a witness.

**CONJECTURE.** Under EB, an attack-only multitree in which one of the two branches after the branch point has length 1
has no strong PNM, whatever the constant co-attackers and the prefix. The case (1,1) is Lemma depth one; open for
$(1,q)$ with $q\ge3$ odd. EVIDENCE: no witness among the 47 open shapes of this kind with $n\le7$ (1, 8 and 38 at
$n=5,6,7$; branch lengths (1,3), (1,5), with prefixes and co-attackers), nor in the chain model ((3,1), (5,1), with and
without offsets).

## 2. The other strong-PNM cells

Method: (i) all reduced shapes (Lemma reduction) of the class, multitree classes with $n\le6$ (EB attack-only $n\le7$),
2 seeds per DE stage (3 for EB $n\le6$), 2,000 random IS per shape; general attack-only / support-only classes with
$n\le5$, 1 seed, maxiter 150. (ii) Exhaustive 2-decimal search of the 5-argument two-chain cores (attack: $x\to a\to t$,
$x\to b\to t'$; support: the same with supports), 52,025,100 unordered pairs each, and of the 4-argument support core
$x\to t$, $x\to c\to t'$ (1,030,301 pairs). (iii) 1-decimal exhaustive search ($11^{k}$ assignments) of the featured
shapes. Witness points are on the 0.01 grid of $\tau(x)$, or on the 0.1 grid for 1-decimal witnesses. Every witness below
is CERTIFIED: mpmath margin = QBAF-Py margin to the digits shown. Raw = unrounded optimum (DE + Nelder-Mead).

### 2.1 Per-cell table (strong-PNM block)

Before = the brief's §1 table (best certified witness after T1/T2). The witness id refers to
`T3_B2b_witnesses.json`. "min n" is the smallest number of arguments with a witness in that class and semantics: PROVED
means the lower bound is a theorem (sec. 3) and the upper bound is a certified witness; found = smallest size found by
the search, with the negative count below it.

| cell (strong PNM) | before (brief §1) | smallest new witness (id, n, margin) | best new witness (id, n, margin) | min $n$ |
|---|---|---|---|---|
| **EB / AOMT** | **OPEN** | `EB-AOMT-strong-n5-nice`, 5, $3.35\cdot10^{-4}$ (2 dec) | `EB-AOMT-strong-n5-raw`, 5, $3.63\cdot10^{-4}$ (raw) | **5, PROVED** |
| EB / AO | $5.7\cdot10^{-5}$, n7 | `EB-AO-strong-n4-nice`, 4, $7.7\cdot10^{-4}$ | `EB-AO-strong-n5-nice`, 5, $1.64\cdot10^{-3}$ | 4 found (n=3: 0 of 3 shapes) |
| EB / SOMT | $5.4\cdot10^{-4}$, n7 | `EB-SOMT-strong-n5-nice`, 5, $1.15\cdot10^{-3}$ | `EB-SOMT-strong-n6-nice`, 6, $1.58\cdot10^{-3}$ (raw $2.08\cdot10^{-3}$) | 5 found; $\le3$ PROVED impossible; n=4: the one open shape has no witness (EVIDENCE) |
| EB / SO | $3.5\cdot10^{-3}$, n23 | `EB-SO-strong-n4-nice`, 4, $7.3\cdot10^{-4}$ | `EB-SO-strong-n5-nice`, 5, $3.35\cdot10^{-3}$ | 4 found (n=3: 0 of 3) |
| EB / MT | $5.4\cdot10^{-4}$, n7 | `EB-AOMT-strong-n5-nice`, 5 | `EB-MT-strong-n5-nice`, 5, $1.62\cdot10^{-3}$ (bipolar, raw $1.82\cdot10^{-3}$) | 5 found (n $\le4$: 0 of 71 bipolar shapes) |
| EB / CP | $3.5\cdot10^{-3}$, n23 | `EB-SO-strong-n4-nice`, 4, $7.3\cdot10^{-4}$ | `EB-SO-strong-n5-nice`, 5, $3.35\cdot10^{-3}$ | $\le4$ |
| EB / gen | $3.5\cdot10^{-3}$, n23 | `EB-AO-strong-n4-nice` / `EB-SO-strong-n4-nice`, 4 | `EB-SO-strong-n5-nice`, 5, $3.35\cdot10^{-3}$ | $\le4$ |
| SD-DFQuAD / AOMT | $2.8\cdot10^{-4}$, n7 | `SD-AOMT-strong-n6-nice`, 6, $3.12\cdot10^{-3}$ (1 dec: $5.4\cdot10^{-4}$) | same | **6, PROVED** |
| SD-DFQuAD / AO | $4.9\cdot10^{-4}$, n7 | `SD-AO-strong-n4-1dec`, 4, $2.97\cdot10^{-2}$ (1 dec) | `SD-AO-strong-n4-nice`, 4, $3.01\cdot10^{-2}$ | 4 found (n=3: 0 of 3) |
| SD-DFQuAD / SOMT | $2.9\cdot10^{-3}$, n5 | `SD-SOMT-strong-n5-nice`, 5, $2.04\cdot10^{-2}$ (1 dec: $1.30\cdot10^{-2}$) | same | **5, PROVED** |
| SD-DFQuAD / SO | $2.9\cdot10^{-3}$, n5 | `SD-SO-strong-n3-nice`, 3, $1.58\cdot10^{-2}$ (1 dec: $9.1\cdot10^{-3}$) | `SD-SO-strong-n5-nice`, 5, $6.61\cdot10^{-2}$ | 3 (absolute minimum) |
| SD-DFQuAD / CP, gen | $2.7\cdot10^{-2}$, n4 | `SD-SO-strong-n3-nice`, 3 | `SD-SO-strong-n5-nice`, 5, $6.61\cdot10^{-2}$ | 3 |
| EBT / AOMT | $8.5\cdot10^{-4}$, n7 | `EBT-AOMT-strong-n5-nice`, 5, $3.35\cdot10^{-4}$ | `EBT-AOMT-strong-n6-nice`, 6, $4.52\cdot10^{-3}$ (1 dec: $1.28\cdot10^{-3}$) | **5, PROVED** |
| EBT / AO | $8.5\cdot10^{-4}$, n7 | `EBT-AO-strong-n4-nice`, 4, $5.25\cdot10^{-3}$ | same | 4 found (n=3: 0 of 3) |
| QE / SOMT | $1.0\cdot10^{-3}$, n6 | `QE-SOMT-strong-n4-nice`, 4, $5.0\cdot10^{-3}$ | `QE-SOMT-strong-n6-nice`, 6, $3.19\cdot10^{-2}$; 5 args: `QE-SOMT-strong-n5-1dec` $1.13\cdot10^{-2}$ (1 dec), `-n5-nice` $1.74\cdot10^{-2}$ | **4, PROVED** |
| QE / SO | $1.0\cdot10^{-3}$, n6 | `QE-SO-strong-n3-nice`, 3, $5.0\cdot10^{-4}$ | `QE-SO-strong-n4-1dec`, 4, $2.55\cdot10^{-2}$ (1 dec); `QE-SO-strong-n5-nice`, 5, $5.97\cdot10^{-2}$ | 3 (absolute minimum) |
| QE / CP, gen | $1.5\cdot10^{-2}$, n4 | `QE-SO-strong-n3-nice`, 3 | `QE-SO-strong-n5-nice`, 5, $5.97\cdot10^{-2}$ | 3 |
| QE / MT | $1.5\cdot10^{-2}$, n4 | `QE-SOMT-strong-n4-nice`, 4, $5.0\cdot10^{-3}$ | `QE-SOMT-strong-n6-nice`, 6, $3.19\cdot10^{-2}$ | $\le4$ |
| DFQuAD / MT, CP | $2.0\cdot10^{-2}$, n5 (Fig 6) | `DFQuAD-MT-strong-n4-1dec`, 4, $7.0\cdot10^{-2}$ (1 dec) | `DFQuAD-MT-strong-n5-1dec`, 5, $1.0\cdot10^{-1}$ (1 dec) | **4, PROVED** (n=3: one polarity per argument, T1 C1) |

All ids carry the prefix `T3B2b-`. "2 dec" / "1 dec" = all IS values and witness points have at most 2 / 1 decimals. Every
listed witness is CERTIFIED in mpmath at 60 digits and in QBAF-Py, with equal margins to the digits shown. Margins below
$10^{-3}$ are EB/EBT-typical; none of the listed ones is below $10^{-4}$ except the structural extras
`EB-AOMT-strong-n7-branch33-nice` ($2.95\cdot10^{-5}$) and `EB-AOMT-strong-n7-branch24-raw` ($3.6\cdot10^{-6}$),
which document the other branch lengths. Cells not listed (QE AOMT 3.6e-3 n5, EBT SO/SOMT 1.0e-2 n5, EBT gen/CP/MT,
QE/SD/DFQuAD AO from Prop 3.2(i), DFQuAD gen) keep the T1/T2 witnesses.


### 2.2 Minimal sizes and negative counts (multitree classes)

| class | semantics | min $n$ with a witness | shapes below it without witness (lemma-excluded / open) | evaluations below | status of the lower bound |
|---|---|---|---|---|---|
| AOMT | EB | 5 | 10 (10 / 0) | 775,625 | PROVED (Thm (a)) |
| AOMT | EBT | 5 | 10 (10 / 0) | 492,185 | PROVED (Thm (a)) |
| AOMT | SD-DFQuAD | 6 | 38 (38 / 0) | 3,379,555 | PROVED (Thm (b)) |
| AOMT | QE | 4 (T1 cell 104) | 2 (2 / 0) | not searched | PROVED (Thm (c)) |
| SOMT | QE | 4 | 2 (2 / 0) | 76,300 | PROVED (Thm (c)) |
| SOMT | SD-DFQuAD | 5 | 10 (10 / 0) | 575,480 | PROVED (Thm (c)) |
| SOMT | EB | 5 | 10 (9 / 1) | 544,145 | $n\le3$ PROVED; $n=4$ EVIDENCE: the open (1,2) core, 1,030,301 2-decimal pairs + DE |
| MT (bipolar) | EB | 5 | 71 | 1,627,435 | EVIDENCE |
| MT (bipolar) | DFQuAD | 4 | 7 | 99,740 | PROVED (3 arguments: one parent each, T1 C1) |
| AO | EB, SD-DFQuAD, EBT | 4 | 3 each | about 45,000 each | EVIDENCE for the triangle $x\to t, x\to t', t\to t'$; the other 2 shapes PROVED |
| SO | QE, SD-DFQuAD | 3 | 0 | 0 | 3 is the absolute minimum |
| SO | EB | 4 | 3 | 43,950 | EVIDENCE for the triangle; the other 2 PROVED |

Notes.
* QE attack-only multitree: not re-searched (not on the brief's list). $n=3$ is impossible (Lemmas nested and Q1), and
  T1's cell 104 (4 arguments, margin $1.96\cdot10^{-4}$) attains $n=4$. So the minimum is 4, PROVED.
* DFQuAD attack-only and support-only multitrees: no strong PNM (T1, C1, PROVED). DFQuAD support-only: none (T1, C2,
  PROVED). Not treated here.
* EBT support-only multitree (Fig 14, 5 arguments, $1.0\cdot10^{-2}$): not re-searched.

### 2.3 Remarks on the new witnesses

* QE, support-only multitree: the 1-decimal 5-argument witness `T3B2b-QE-SOMT-strong-n5-1dec` (supports
  $x\to a\to t$, $x\to b\to t'$, $\tau(a)=0.5$, $\tau(t)=0.1$, $\tau(b)=0$, $\tau(t')=0.3$; points $0,0.5,1$;
  $\Delta=-0.02,\ +0.01131,\ -0.016$) has all FS rational at the three points and can be checked by hand: at $\tau(x)=0$,
  $\sigma(a)=0.5$, $\sigma(t)=0.1+0.9\cdot\frac{0.25}{1.25}=0.28$, $\sigma(b)=0$, $\sigma(t')=0.3$; at $\tau(x)=1$,
  $\sigma(a)=0.75$, $\sigma(t)=0.1+0.9\cdot0.36=0.424$, $\sigma(b)=0.5$, $\sigma(t')=0.3+0.7\cdot0.2=0.44$; at
  $\tau(x)=0.5$, $\sigma(a)=0.6$, $\sigma(t)=0.1+0.9\cdot\frac{0.36}{1.36}$, $\sigma(b)=0.2$,
  $\sigma(t')=0.3+0.7\cdot\frac{0.04}{1.04}$. It is the best candidate for a paper figure replacing or complementing
  Fig 11 (6 arguments, $1.0\cdot10^{-3}$).
* SD-DFQuAD, attack-only multitree: the minimal 6-argument witnesses need a co-attacker that breaks the symmetry of
  Lemma S2 (it attacks one of the two first-level arguments). The margin $3.1\cdot10^{-3}$ is 11 times T1's
  ($2.8\cdot10^{-4}$, 7 arguments).
* EBT, attack-only multitree: 6 arguments give $4.5\cdot10^{-3}$ (2 decimals). The middle witness point sits at the Top
  kink $\tau(x)=\tau(z_1)=0.44$, where $x$ and $z_1$ tie as attackers of $c_1$. The 5-argument EB core (no ties) is the
  minimal one but has only $3.4\cdot10^{-4}$.
* Every 5-argument two-chain core with support edges works for QE (76,923 pairs) and EB (3,577 pairs), and none for
  SD-DFQuAD (0 pairs; impossible by Lemma S2, which covers supports). The attack-only cores work for EB/EBT (704
  pairs) and for neither QE nor SD-DFQuAD (0 pairs; SD-DFQuAD by Lemma S2).

## 3. Proofs (LaTeX-ready)

**Setting and hypotheses.** $G=\QBAF$ acyclic, $\fs$ one of QE, DFQuAD, SD-DFQuAD, EB, EBT. For $\argx\in\Args$ and
$s\in\interval$, $\varphi_{\argy}(s):=\fs_{G\leftarrow\is(\argx)=s}(\argy)$ and $\Delta:=\varphi_{\argt}-\varphi_{\argtt}$.
We use the following, all PROVED in T2 for the five semantics (T2_C1 Lemma `lem:assumptions`; T2_C2 hypotheses H1-H4):
(M) modularity; (A0) $\fs\in\interval$; (A2) an argument without parents has $\fs=\is$;
(H) $\iota(w,\alpha)$ is non-decreasing in $w$ and in $\alpha$, and the aggregate $\alpha$ is non-increasing in each
attacker's FS and non-decreasing in each supporter's FS.
Throughout, $\argx\notin\{\argt,\argtt\}$ and $\argt\neq\argtt$. (Def 3.1 does not say so. With $\argt=\argtt$,
$\Delta\equiv0$; the case $\argx=\argt$ is covered by Lemma nested with $\argx=b$.)

```latex
\begin{definition}
A \emph{strong pattern} of a function $F$ on $J\subseteq\mathbb{R}$ is a triple $u_1<u_2<u_3$ in $J$ with
$F(u_1),F(u_3)>0>F(u_2)$ or $F(u_1),F(u_3)<0<F(u_2)$. A strong pseudo-nonmonotonic effect for
$(\argx,\argt,\argtt)$ is a strong pattern of $\Delta$ on $\interval$ (Definition~\ref{def:nonmonotonic-effect},
up to exchanging $\argt$ and $\argtt$).
\end{definition}

\begin{lemma}[reparametrisation]\label{lem:b2b-reparam}
Let $m:\interval\to\mathbb{R}$ be monotone and $F:m(\interval)\to\mathbb{R}$.
(i) If $F\circ m$ has a strong pattern on $\interval$, then $F$ has one on $m(\interval)$.
(ii) If $F$ is monotone, $F\circ m$ has no strong pattern.
(iii) If $\mathrm{sign}\,F_1(u)=\mathrm{sign}\,F_2(u)$ for all $u$, then $F_1$ has a strong pattern iff $F_2$ has one.
\end{lemma}
\begin{proof}
(i) Let $s_1<s_2<s_3$ be a strong pattern of $F\circ m$ and $u_i:=m(s_i)$. $F(u_1)$ and $F(u_2)$ have opposite signs,
so $u_1\neq u_2$; likewise $u_2\neq u_3$. As $m$ is monotone, $u_1<u_2<u_3$ or $u_1>u_2>u_3$; in both cases the
sorted triple is a strong pattern of $F$, since the two outer values have the same sign.
(ii) $F\circ m$ is monotone, so for $s_1<s_2<s_3$ its value at $s_2$ lies between its values at $s_1$ and $s_3$ and
cannot have the sign opposite to both. (iii) The definition involves only signs.
\end{proof}

\begin{lemma}[reduction]\label{lem:b2b-reduction}
Let $C$ be the set of arguments that are equal to or reachable from $\argx$ and equal to or an ancestor of $\argt$ or
$\argtt$, and $K$ the set of arguments not reachable from $\argx$ with an edge to some argument of
$C\setminus\{\argx\}$. Let $G^r$ have the arguments $C\cup K$, the edges of $G$ from $C\cup K$ to $C\setminus\{\argx\}$,
$\is^r=\is$ on $C$ and $\is^r(\argz)=\fs_G(\argz)$ for $\argz\in K$. If $G$ has a strong pseudo-nonmonotonic effect
for $(\argx,\argt,\argtt)$, so has $G^r$. Moreover $|C\cup K|\le|\Args|$; the edges of $G^r$ are edges of $G$ with the
same polarity, so every path of $G^r$ is a path of $G$, and $G^r$ is attack-only, support-only, multitree-like or of
consistent polarity whenever $G$ is; $\argx$ and the arguments of $K$ have no parents in $G^r$; and $\argx$ reaches
$\argt$ (resp.\ $\argtt$) in $G^r$ iff it does in $G$.
\end{lemma}
\begin{proof}
(1) For $\argz\in K$, $\fs_G(\argz)$ does not depend on $\is(\argx)$: by (M) and acyclicity it is computed from the
ancestors of $\argz$, and $\argx$ is not one of them. By (A0) it is a legal IS.
(2) In $G$, $m(s):=\varphi_{\argx}(s)=\iota(s,\alpha_{\argx})$ with $\alpha_{\argx}$ independent of $s$ (acyclicity),
so $m$ is non-decreasing by (H), and $m(\interval)\subseteq\interval$ by (A0).
(3) Claim: for $s\in\interval$ and $\argy\in C$, $\fs_{G^r\leftarrow\is(\argx)=m(s)}(\argy)=\varphi_{\argy}(s)$. For
$\argy=\argx$ this is (A2). Let $\argy\in C\setminus\{\argx\}$ and let $\mathsf{p}$ be a parent of $\argy$ in $G$. If $\mathsf{p}$
is $\argx$ or reachable from $\argx$, then $\mathsf{p}$ is an ancestor of $\argt$ or $\argtt$ through $\argy$, so
$\mathsf{p}\in C$; otherwise $\mathsf{p}\in K$. So $\argy$ has the same attackers and supporters in $G^r$ as in $G$. Arguments
of $K$ have no parents in $G^r$, so their FS in $G^r$ is $\is^r=\fs_G$ by (A2). Along a topological order, by
induction and (M), $\argy$ gets the same FS in both QBAGs.
(4) Hence $\Delta_G=\Delta_{G^r}\circ m$ on $\interval$; apply Lemma~\ref{lem:b2b-reparam}(i).
(5) A path from $\argx$ to $\argt$ in $G$ consists of arguments reachable from $\argx$ that are ancestors of $\argt$,
so it lies in $C$, and by acyclicity it uses no edge into $\argx$; so it is a path of $G^r$. The rest is immediate.
\end{proof}

\begin{lemma}[two chains]\label{lem:b2b-chains}
Let $G$ be multitree-like and let $\argx$ reach $\argt$ and $\argtt$, via the (unique) paths
$\argx=v_0\to\dots\to v_m=\argt$ and $\argx=w_0\to\dots\to w_{m'}=\argtt$. Then there is $r\le\min(m,m')$ with
$v_i=w_i$ for $i\le r$ and $\{v_{r+1},\dots,v_m\}\cap\{w_{r+1},\dots,w_{m'}\}=\emptyset$. For $i\ge1$ the only parent
of $v_i$ that is $\argx$ or reachable from $\argx$ is $v_{i-1}$ (likewise for $w_i$). Hence
$\varphi_{v_i}=\psi_{v_i}\circ\varphi_{v_{i-1}}$, where $\psi_{v_i}:\interval\to\interval$ is determined by $\is(v_i)$
and the FS of the other parents of $v_i$, which do not depend on $\is(\argx)$; and $\Delta=(g-h)\circ\varphi_b$ with
$b:=v_r$, $g:=\psi_{v_m}\circ\dots\circ\psi_{v_{r+1}}$ and $h:=\psi_{w_{m'}}\circ\dots\circ\psi_{w_{r+1}}$ (an empty
composition is the identity). By (H), $\psi_{v_i}$ is non-increasing if $(v_{i-1},v_i)\in\Att$ and non-decreasing if
$(v_{i-1},v_i)\in\Supp$, and $\varphi_b$ is monotone. We call $p:=m-r$ and $q:=m'-r$ the branch lengths.
\end{lemma}
\begin{proof}
If $v_i=w_j$ with $i,j\ge1$, then $v_0\dots v_i$ and $w_0\dots w_j$ are paths from $\argx$ to the same argument; by
multitree-likeness they are equal, so $i=j$ and $v_l=w_l$ for $l\le i$. Take $r$ maximal with $v_r=w_r$. If $v_i$ had
two parents $\mathsf{p}\neq\mathsf{q}$, each equal to or reachable from $\argx$, then a path from $\argx$ to $\mathsf{p}$ followed by
$(\mathsf{p},v_i)$ and one to $\mathsf{q}$ followed by $(\mathsf{q},v_i)$ would be two paths from $\argx$ to $v_i$ with different
last edges. A parent not reachable from $\argx$ has an FS independent of $\is(\argx)$
(Lemma~\ref{lem:b2b-reduction}(1)). The formula for $\Delta$ is (M) along both paths. Monotonicity: by (H) the
aggregate of $v_i$ is non-increasing (attack) or non-decreasing (support) in the FS of $v_{i-1}$, and $\iota$ is
non-decreasing in the aggregate; $\varphi_b=\psi_{v_r}\circ\dots\circ\psi_{v_1}\circ\varphi_{\argx}$, and
$\varphi_{\argx}$ is non-decreasing by (H).
\end{proof}

\begin{lemma}[parity]\label{lem:b2b-parity}
In the situation of Lemma~\ref{lem:b2b-chains}, if the numbers of attack edges on $b\to\dots\to\argt$ and on
$b\to\dots\to\argtt$ have different parities, there is no strong pseudo-nonmonotonic effect for $(\argx,\argt,\argtt)$.
In an attack-only multitree-like QBAG, strong effects therefore need $p\equiv q\pmod 2$.
\end{lemma}
\begin{proof}
A composition of monotone maps with an odd (even) number of non-increasing factors is non-increasing
(non-decreasing). So one of $g,h$ is non-decreasing and the other non-increasing, and $g-h$ is monotone. Apply
Lemma~\ref{lem:b2b-reparam}(ii) with $m=\varphi_b$.
\end{proof}

\begin{lemma}[EB and SD-DFQuAD, depth one]\label{lem:b2b-d1}
In the situation of Lemma~\ref{lem:b2b-chains} with $p=q=1$ (both topics are children of $b$), there is no strong
pseudo-nonmonotonic effect for $(\argx,\argt,\argtt)$ if (a) $\fs$ is EB and $G$ is attack-only, (b) $\fs$ is EB and
$G$ is support-only, or (c) $\fs$ is SD-DFQuAD and $G$ is attack-only or support-only.
\end{lemma}
\begin{proof}
Write $y:=\varphi_b(s)\in\interval$.
(a) Let $c_{\argt}\ge0$ be the sum of the FS of the attackers of $\argt$ other than $b$, $w_{\argt}:=\is(\argt)$,
$A_{\argt}:=1-w_{\argt}^2$ and $k_{\argt}:=w_{\argt}e^{-c_{\argt}}\ge0$; likewise for $\argtt$. With $v:=e^{-y}>0$,
EB gives $\varphi_{\argt}=1-A_{\argt}/(1+k_{\argt}v)$, and
\[(1+k_{\argt}v)(1+k_{\argtt}v)\,\Delta=(w_{\argt}^2-w_{\argtt}^2)+v\,(k_{\argt}A_{\argtt}-k_{\argtt}A_{\argt})=:N(v).\]
The prefactor is positive, so $\Delta$ has the signs of $s\mapsto N(e^{-\varphi_b(s)})$, which is monotone ($N$ is
affine, $\exp$ and $\varphi_b$ are monotone). Apply Lemma~\ref{lem:b2b-reparam}(ii),(iii).
(b) The same with $v:=e^{y}$ and $k:=we^{c}$, $c$ the sum of the FS of the other supporters.
(c) Under SD-DFQuAD an argument with IS $w$, attacked by an argument with FS $y$ and by others with
$C:=\prod(1-\fs(\argz))\in\interval$, and without supporters, has aggregate $\alpha=C(1-y)-1\le0$ and FS
$w-w\frac{-\alpha}{1-\alpha}=\frac{w}{(2-C)+Cy}$. So
$((2-C_{\argt})+C_{\argt}y)((2-C_{\argtt})+C_{\argtt}y)\,\Delta=w_{\argt}((2-C_{\argtt})+C_{\argtt}y)-w_{\argtt}((2-C_{\argt})+C_{\argt}y)$,
with a positive prefactor and a right-hand side affine in $y$; conclude as in (a). Support-only: with $C$ the product
over the other supporters, the aggregate is $1-C(1-y)\ge0$ and $1-\varphi_{\argt}=\frac{1-w_{\argt}}{(2-C_{\argt})+C_{\argt}y}$,
so $\Delta=(1-\varphi_{\argtt})-(1-\varphi_{\argt})$ times the same positive prefactor is again affine in $y$.
\end{proof}

\begin{lemma}[nested topics]\label{lem:b2b-nested}
In the situation of Lemma~\ref{lem:b2b-chains} with $p=0$ (i.e.\ $\argt=b$ lies on the path to $\argtt$) or $q=0$, there
is no strong pseudo-nonmonotonic effect for $(\argx,\argt,\argtt)$ if $G$ is attack-only or support-only and $\fs$ is
QE, SD-DFQuAD, EB or EBT.
\end{lemma}
\begin{proof}
Say $p=0$. Then $\Delta=(\mathrm{id}-h)\circ\varphi_{\argt}$, where $h$ is a composition of $q\ge1$ maps
$\psi:\interval\to\interval$. If every $\psi$ is $1$-Lipschitz on $\interval$, so is $h$; then for $y<y'$,
$(y'-h(y'))-(y-h(y))\ge(y'-y)-|h(y')-h(y)|\ge0$, so $\mathrm{id}-h$ is non-decreasing and
Lemma~\ref{lem:b2b-reparam}(ii) applies.
EB, attack: $\psi(y)=1-A/(1+ke^{-y})$ with $A=1-w^2$, $k=we^{-c}\in[0,w]$; $\psi$ is differentiable with
$|\psi'(y)|=A\,z/(1+z)^2$, $z:=ke^{-y}\in[0,w]$. As $z\mapsto z/(1+z)^2$ is increasing on $[0,1]$,
$|\psi'|\le(1-w^2)\,w/(1+w)^2=w(1-w)/(1+w)\le(\sqrt2-1)^2=3-2\sqrt2<1$ (the maximum over $w\in\interval$ is at
$w=\sqrt2-1$); the mean value theorem gives the Lipschitz bound.
EBT, attack: $\psi(y)=E(\max(y,c))$, with $E$ the EB map above for $c=0$ and $c$ the largest FS of the other
attackers; $\max(\cdot,c)$ is $1$-Lipschitz, so $\psi$ is $(3-2\sqrt2)$-Lipschitz.
EB, support: $\psi(y)=1-A/(1+ke^{y})$ with $k=we^{c}$, and $|\psi'|=Az/(1+z)^2\le1/4$.
EBT, support: $\psi(y)=1-A/(1+we^{\max(y,c)})$, and $|\psi'|\le1/4$ as for EB.
SD-DFQuAD, attack: $\psi(y)=w/((2-C)+Cy)$ and $|\psi'(y)|=wC/((2-C)+Cy)^2\le wC\le1$, as $(2-C)+Cy\ge1$.
SD-DFQuAD, support: with $C:=\prod(1-\fs(\argz))$ over the other supporters, the aggregate is $\alpha=1-C(1-y)\ge0$ and
$1-\psi(y)=\frac{1-w}{(2-C)+Cy}$, so $|\psi'(y)|=(1-w)C/((2-C)+Cy)^2\le1$.
QE: with $h(z)=z^2/(1+z^2)$ and $c\ge0$ the sum of the other parents' FS, $\psi(y)=w-w\,h(c+y)$ (attack) or
$\psi(y)=w+(1-w)\,h(c+y)$ (support); $0\le h'(z)=2z/(1+z^2)^2\le h'(1/\sqrt3)=3\sqrt3/8<1$ for $z\ge0$, so
$|\psi'|\le3\sqrt3/8$.
\end{proof}

\begin{lemma}[EBT, depth one]\label{lem:b2b-ebt}
Let $\fs$ be EBT and $G$ attack-only, in the situation of Lemma~\ref{lem:b2b-chains} with $p=q=1$. If $\argt$ has no
attacker other than $b$, or $\argtt$ has none, or both have the same attackers other than $b$, there is no strong
pseudo-nonmonotonic effect for $(\argx,\argt,\argtt)$.
\end{lemma}
\begin{proof}
Let $E_w(y):=1-(1-w^2)/(1+we^{-y})$ and $y:=\varphi_b(s)$. For $w_1,w_2\in\interval$ and $v=e^{-y}$,
$(1+w_1v)(1+w_2v)(E_{w_1}(y)-E_{w_2}(y))=(w_1-w_2)(w_1+w_2+v(1+w_1w_2))$, so
$\mathrm{sign}(E_{w_1}(y)-E_{w_2}(y))=\mathrm{sign}(w_1-w_2)$ for all $y$.
Same other attackers, with Top value $c$: $\Delta=E_{w_{\argt}}(\max(y,c))-E_{w_{\argtt}}(\max(y,c))$ has the constant
sign of $w_{\argt}-w_{\argtt}$; no strong pattern.
$\argtt$ without other attackers and $\argt$ with Top value $c$ of its other attackers (the other case is symmetric):
$\Delta(y)=E_{w_{\argt}}(c)-E_{w_{\argtt}}(y)$ for $y\le c$, which is non-decreasing in $y$, and
$\Delta(y)=E_{w_{\argt}}(y)-E_{w_{\argtt}}(y)$ for $y\ge c$, which has a constant sign $\varepsilon\in\{-1,0,1\}$.
Suppose $y_1<y_2<y_3$ is a strong pattern of $\Delta$ as a function of $y$.
If $\Delta(y_2)<0<\Delta(y_1),\Delta(y_3)$: $y_2\le c$ contradicts monotonicity on $[0,c]$ (as $y_1<y_2$), and
$y_2>c$ gives $\varepsilon=-1$, contradicting $\Delta(y_3)>0$.
If $\Delta(y_2)>0>\Delta(y_1),\Delta(y_3)$: $y_2\ge c$ gives $\varepsilon=1$, contradicting $\Delta(y_3)<0$;
$y_2<c$ and $y_3\le c$ contradicts monotonicity on $[0,c]$; $y_2<c<y_3$ gives $\Delta(c)\ge\Delta(y_2)>0$, so
$\varepsilon=1$ (the point $c$ belongs to both pieces), contradicting $\Delta(y_3)<0$.
So $\Delta$ has no strong pattern as a function of $y$, and Lemma~\ref{lem:b2b-reparam}(i) with $m=\varphi_b$ concludes.
\end{proof}

\begin{lemma}[SD-DFQuAD, two short chains]\label{lem:b2b-sd}
Let $\fs$ be SD-DFQuAD and $G$ multitree-like, in the situation of Lemma~\ref{lem:b2b-chains}.
(S2) If $G$ is attack-only or support-only, $p=q=2$, and the two arguments following $b$ have the same constant
$C:=\prod(1-\fs(\argz))$ over their other parents (e.g.\ none, or the same ones), there is no strong effect for
$(\argx,\argt,\argtt)$.
(S3) If $G$ is attack-only, $\{p,q\}=\{1,3\}$ and no argument after $b$ has an attacker other than its predecessor on
the path, there is no strong effect for $(\argx,\argt,\argtt)$.
(S4) If $G$ is support-only, $\{p,q\}=\{1,2\}$ and no argument after $b$ has a supporter other than its predecessor on
the path, there is no strong effect for $(\argx,\argt,\argtt)$.
\end{lemma}
\begin{proof}
Use the map $y\mapsto w/((2-C)+Cy)$ of Lemma~\ref{lem:b2b-d1}(c) and $y:=\varphi_b(s)\in\interval$.
(S2) Let $w_a,w_b$ be the IS of the two arguments after $b$ and $z:=(2-C)+Cy\ge1$. Their FS are $w_a/z$, $w_b/z$, and
$\varphi_{\argt}=\frac{w_{\argt}}{(2-C_{\argt})+C_{\argt}w_a/z}=\frac{w_{\argt}z}{(2-C_{\argt})z+C_{\argt}w_a}$, likewise for
$\argtt$. Hence
$\Delta=z\cdot\frac{w_{\argt}((2-C_{\argtt})z+C_{\argtt}w_b)-w_{\argtt}((2-C_{\argt})z+C_{\argt}w_a)}{((2-C_{\argt})z+C_{\argt}w_a)((2-C_{\argtt})z+C_{\argtt}w_b)}$,
positive factors times a function affine in $z$, hence in $y$. Conclude as in Lemma~\ref{lem:b2b-d1}.
Support-only: with the map $1-\psi(y)=\frac{1-w}{(2-C)+Cy}$ (Lemma~\ref{lem:b2b-nested}) and $z:=(2-C)+Cy\ge1$, the two
first-level arguments have $1-\fs=(1-w_a)/z$, $(1-w_b)/z$, so
$1-\varphi_{\argt}=\frac{1-w_{\argt}}{(2-C_{\argt})+C_{\argt}(1-(1-w_a)/z)}=\frac{(1-w_{\argt})z}{2z-C_{\argt}(1-w_a)}$, likewise for $\argtt$,
and $\Delta=(1-\varphi_{\argtt})-(1-\varphi_{\argt})=z\cdot\frac{(1-w_{\argtt})(2z-C_{\argt}(1-w_a))-(1-w_{\argt})(2z-C_{\argtt}(1-w_b))}{(2z-C_{\argt}(1-w_a))(2z-C_{\argtt}(1-w_b))}$,
again positive factors (as $2z-C(1-w)\ge1$) times a function affine in $z$.
(S3) Say $p=1$, $q=3$, with IS $w$ at $\argt$ and $v_1,v_2,v_3$ along $b\to\dots\to\argtt$; all $C=1$. With
$z:=1+y\in[1,2]$, $\varphi_{\argt}=w/z$, and composing $y\mapsto v/(1+y)$ three times,
$\varphi_{\argtt}=\frac{v_3(z+v_1)}{(1+v_2)z+v_1}$. Then
$z\,((1+v_2)z+v_1)\,\Delta=Q(z):=-v_3z^2+(w(1+v_2)-v_1v_3)z+wv_1$, with a positive prefactor. If $v_3=0$, $Q$ is
affine. If $v_3>0$, $Q$ is a concave parabola with $Q(0)=wv_1\ge0$, so it has at most one root in $(0,\infty)$ and at
most one sign change on $[1,2]$; a function with at most one sign change has no strong pattern.
(S4) Say $p=1$, $q=2$, IS $w$ at $\argt$ and $v_1,v_2$ on $b\to\dots\to\argtt$; all $C=1$, so a support step is
$1-\psi(y)=(1-w)/(1+y)$. With $z:=1+y\in[1,2]$: $1-\varphi_{\argt}=(1-w)/z$, $\fs$ of the middle argument is
$1-(1-v_1)/z$, and $1-\varphi_{\argtt}=\frac{(1-v_2)z}{2z-1+v_1}$. Then
$z\,(2z-1+v_1)\,\Delta=Q(z):=a z^2-2bz+b(1-v_1)$ with $a:=1-v_2\ge0$, $b:=1-w\ge0$, and a positive prefactor. If $a=0$,
$Q$ is affine. If $a>0$, $Q$ is convex, so a strong pattern must be $+,-,+$ with two roots $1<r_1<r_2<2$; then
$Q(1)>0$ and the vertex $b/a\in(r_1,r_2)$, so $b>a$; but $Q(1)=a-b(1+v_1)>0$ gives $a>b(1+v_1)\ge b$, a contradiction.
\end{proof}

\begin{lemma}[QE, depth one without co-parents]\label{lem:b2b-qe}
Let $\fs$ be QE and $G$ attack-only or support-only, in the situation of Lemma~\ref{lem:b2b-chains} with $p=q=1$, and
let $b$ be the only parent of $\argt$ and of $\argtt$. Then there is no strong effect for $(\argx,\argt,\argtt)$.
\end{lemma}
\begin{proof}
With $y=\varphi_b(s)$ and $h(y)=y^2/(1+y^2)$: attack, $\varphi_{\argt}=w_{\argt}-w_{\argt}h(y)$; support,
$\varphi_{\argt}=w_{\argt}+(1-w_{\argt})h(y)$. In both cases $\Delta=(w_{\argt}-w_{\argtt})(1-h(y))$, whose sign is constant.
\end{proof}

\begin{theorem}[minimal sizes in multitree-like QBAGs]\label{thm:b2b-min}
(a) Under EB and under EBT, no attack-only multitree-like QBAG with at most $4$ arguments has a strong
pseudo-nonmonotonic effect. The QBAG $G_5$ with $\Args=\{\argx,a,\argt,b,\argtt\}$,
$\Att=\{(\argx,a),(a,\argt),(\argx,b),(b,\argtt)\}$, $\is(a)=0.15$, $\is(\argt)=0.37$, $\is(b)=0.72$, $\is(\argtt)=0.45$
has one under both semantics: for $\is(\argx)=0,\ 0.42,\ 1$,
$\fs(\argt)-\fs(\argtt)\approx-4.22\cdot10^{-4},\ +3.36\cdot10^{-4},\ -3.35\cdot10^{-4}$.
(b) Under SD-DFQuAD, no attack-only multitree-like QBAG with at most $5$ arguments has one.
(c) Under SD-DFQuAD, no support-only multitree-like QBAG with at most $4$ arguments has one. Under QE, no attack-only
or support-only multitree-like QBAG with at most $3$ arguments has one.
\end{theorem}
\begin{proof}
Suppose a strong effect for $(\argx,\argt,\argtt)$. If $\argx$ reaches neither topic, $\Delta$ is constant. If it
reaches only $\argt$, then $\Delta=\varphi_{\argt}-\mathrm{const}$ has a strong pattern, so $\varphi_{\argt}$ is not
monotone: a nonmonotonic effect in the derivative-free sense, impossible in multitree-like QBAGs
(Lemma~\ref{lemma:no-nmn-multitree}, proved derivative-free for the five semantics in T2). So $\argx$ reaches both, and Lemma~\ref{lem:b2b-chains} applies with
branch lengths $p,q$; the two paths contain $1+r+p+q$ distinct arguments.
If $p=0$ or $q=0$: Lemma~\ref{lem:b2b-nested}. If $p\not\equiv q\pmod 2$: Lemma~\ref{lem:b2b-parity}. If $p=q=1$:
Lemma~\ref{lem:b2b-d1} for EB and SD-DFQuAD; for EBT with at most $4$ arguments there is at most one argument outside the
two paths, so the hypothesis of Lemma~\ref{lem:b2b-ebt} holds (that argument attacks $\argt$, $\argtt$, both, or neither).
Otherwise $p,q\ge1$, $p\equiv q$ and $(p,q)\ne(1,1)$, so $p+q\ge4$ and there are at least $5$ arguments. This proves
the first claim of (a). For (b) with exactly $5$ arguments, $r=0$, $\{p,q\}=\{2,2\}$ or $\{1,3\}$, and there is no
argument outside the paths, so Lemma~\ref{lem:b2b-sd} applies.
(c) As before $\argx$ reaches both topics. SD-DFQuAD, support-only, at most $4$ arguments: $p=0$ or $q=0$, Lemma
nested; $p=q=1$, Lemma~\ref{lem:b2b-d1}(c); otherwise $\{p,q\}=\{1,2\}$, $r=0$ and there is no further argument, Lemma S4.
QE with $3$ arguments: the arguments are $\argx,\argt,\argtt$; either both topics are children of $\argx$ without other
parents (Lemma Q1), or one topic lies on the path to the other (Lemma nested).
The witness in (a) is checked numerically (CERTIFIED, mpmath at 60 digits and QBAF-Py, margin $3.35\cdot10^{-4}$).
Under EBT every argument of $G_5$ has at most one attacker, where Top and Sum aggregation coincide, so the EB values apply.
\end{proof}
```

Status: Lemmas reparametrisation, reduction, two chains, parity, depth one, nested, EBT depth one, SD-DFQuAD (S2,
S3, S4), QE depth one, and Theorem (a) first claim, (b), (c): PROVED (derivative-free except one mean-value step in Lemma nested, applied to smooth
maps). Theorem (a), witness: CERTIFIED. The algebraic identities are checked with sympy, and every ingredient gets a
random sanity check [nb 1.3]. Lean notes: reparametrisation, parity, depth one, EBT and SD are finite algebra and order
reasoning; reduction and two chains are induction over a topological order; nested needs one derivative bound
(or the elementary bound $|e^{-a}-e^{-b}|\le|a-b|$ for $a,b\ge0$).

```latex
\begin{lemma}[linearisation]\label{lem:b2b-lin}
Let $\Theta\subseteq\mathbb{R}^d$ be open and $F:[0,1]\times\Theta\to\mathbb{R}$ such that $F(u,\cdot)$ is $C^2$ with
second derivatives bounded on $[0,1]\times K$ for every compact $K\subset\Theta$. Let $\theta_0\in\Theta$ and
$S_i(u):=\partial_{\theta_i}F(u,\theta_0)$. If $S_1,\dots,S_d$ span a space of dimension $\ge3$, there are
$\theta_A,\theta_B\in\Theta$ such that $F(\cdot,\theta_A)-F(\cdot,\theta_B)$ has a strong pattern on $[0,1]$.
\end{lemma}
\begin{proof}
Three linearly independent functions in the span have a nonsingular $3\times3$ matrix of values at some points
$u_1<u_2<u_3$, so $d\mapsto(\sum_id_iS_i(u_j))_{j=1}^3$ maps onto $\mathbb{R}^3$; take $d$ with image $(1,-1,1)$. For
small $\varepsilon>0$, $\theta_0\pm\varepsilon d\in\Theta$, and by Taylor's theorem
$F(u_j,\theta_0+\varepsilon d)-F(u_j,\theta_0-\varepsilon d)=2\varepsilon(1,-1,1)_j+O(\varepsilon^3)$.
\end{proof}
```
Applied to two copies of the same branch shape ($F$ = chain map, $\theta$ = IS values and co-attacker offsets), this
explains why strong effects appear once a branch family has a sensitivity span of dimension at least 3. Depth-1 EB maps
have a 2-dimensional span, and Lemma depth one is the sharp form. Depth-2 EB chains with offsets have numerical rank 4
(singular values about $10$, $4\cdot10^{-2}$, $2\cdot10^{-3}$, $10^{-6}$). Under DFQuAD in attack-only multitrees all FS
are affine in $\is(\argx)$ (T1, C1), so the span has dimension at most 2, consistent with impossibility. Status: the
lemma is PROVED. Its application to EB is numerical (the rank) and only guided the search. The 9-argument witness it
produced is CERTIFIED [nb 1.2] (margin $6.8\cdot10^{-6}$).

## 4. Suggestions for the draft (for T5/B3; to be marked orange there)

* Table 1, strong PNM, EB, attack-only multitree: replace "???" (or the unbacked checkmark) by a checkmark backed by
  `T3B2b-EB-AOMT-strong-n5-nice`. In the appendix proof of Prop 4.6 (PNM in multitrees), EB part: "Consider the QBAG
  with $\Att=\{(x,a),(a,t),(x,b),(b,t')\}$, $\tau(a)=0.15$, $\tau(t)=0.37$, $\tau(b)=0.72$, $\tau(t')=0.45$; set
  $\tau(x)=0$, then $0.42$, then $1$." The same graph serves EBT.
* The strong-PNM effect under EB is small ($3.4\cdot10^{-4}$). The discussion may say that in attack-only multitrees it
  needs branches of equal attack parity (PROVED, Lemma parity), not both of length 1 (PROVED, Lemma depth one), and
  apparently no branch of length 1 at all (CONJECTURE, sec. 1.4).
* Optional: Theorem `thm:b2b-min` (with Lemmas reduction, two chains, parity, depth one, nested) as a proposition
  "minimal size of strong pseudo-nonmonotonic effects in multitree-like QBAGs". Its parity lemma holds for all five
  semantics and all multitrees and may be useful on its own: strong effects in a multitree need the two branches
  after the branch point to have the same attack parity.
* B3 should pick figures from: `T3B2b-QE-SOMT-strong-n5-1dec` (rational, hand-checkable; replaces Fig 11's 6-argument
  example, margin 11×), `T3B2b-SD-SOMT-strong-n5-1dec` (rational; Fig 12 alternative, margin 4.5×),
  `T3B2b-DFQuAD-MT-strong-n4-1dec` (4 arguments, $\Delta=-0.13,+0.08,-0.07$; Fig 6 alternative, margin 3.5×),
  `T3B2b-SD-AO-strong-n4-1dec` (4 arguments, $\Delta=-1/30,+0.0297,-1/30$), `T3B2b-QE-SO-strong-n4-1dec`, and for EB the
  5-argument `T3B2b-EB-AOMT-strong-n5-nice` and `T3B2b-EB-SO-strong-n5-nice` (5 arguments, Fig 13 replacement candidate:
  margin $3.35\cdot10^{-3}$ vs the 23-argument plot's $3.5\cdot10^{-3}$).

## 5. Reproducibility, budgets, limits

* Every search ran as a background script with one process (two at a time). Runs and wall times: EB AOMT shapes
  $n\le6$ 1,271 s, $n=7$ 2,484 s; chain model v2 1,802 s (v1 stopped after 13 configurations, superseded); 8
  exhaustive core searches of about 520-620 s each (52M pairs) and 3 of 9 s each (1M pairs); 13 further shape searches of
  550-890 s each. The harness stopped the two queue runners after 2 h; the jobs they had not started were relaunched by
  hand. Every log ends in `done` (`t3_data/b2b/log_*.txt`).
* The notebook does no searching; it loads the cached JSON and re-certifies (`nmelib.certify_strong_pnm`, mpmath 60
  digits and QBAF-Py) every featured witness and every polished candidate in `selected.json`.
* Witness margins are min over the three points of $|\Delta|$; mpmath and QBAF-Py agree to $\le10^{-16}$ in every
  case. No reported witness is below $10^{-6}$ except the structural (5,5) chain example, which is certified in the
  notebook (2.2e-7) and is not in the JSON.
* Grid artefacts: a positive grid margin below $10^{-9}$ is never counted as found (provably impossible shapes reach
  $1.1\cdot10^{-16}$ from rounding).
* The shape enumeration is complete for reduced shapes (generation of all cores in topological order with all
  attachment sets; isomorphism dedupe cross-checked with networkx: 0 duplicates). Lemma reduction makes it complete for
  all QBAGs of the class. The random cross-check ([nb 1.3], 373 random attack-only multitrees) found every reduced
  shape in the enumeration.
* DE is a heuristic: "no witness found" for an open shape is EVIDENCE only. Shapes excluded by a lemma are PROVED
  impossible, and no lemma-excluded shape ever produced a witness (checked for all searches, [nb Table 2c]).
* Weak PNM: every strong witness here also gives a weak PNM for the same $(x,t,t')$ by Prop 3.2(ii) (PROVED in T2);
  no separate weak records were written. Not done: a weak-PNM search (B2a's job); EBT SO/SOMT, QE AOMT and the gen rows of QE/EBT were not re-searched (not on the brief's
  list, already good witnesses); the EB support-only (1,2) shape at $n=4$ and the length-1-branch conjecture are open.

## 6. Orchestrator review (2026-10-02)

The agent returned this file as text (it believed subagents may not write report `.md` files). The orchestrating
session saved it unchanged except for this section.

* **The CONJECTURE of §1.4 / §0 item 3 ("no branch of length 1" under EB, attack-only multitrees) is REFUTED.**
  Agent B1's constructive search (`t3_b1_eb_constructive.py`, record `m1=3, m2=1` in
  `nme-nb/claude/t3_data/b1/eb_shapes.json`) has branch lengths (3,1). It needs a co-attack sum of about 4.52 on the
  length-1 topic, outside this search's offset cap of 2. The orchestrator realised it as a 13-argument
  attack-only multitree, with ⌈A⌉ source co-attackers of IS A/⌈A⌉ per offset A, as in B1's Prop E. It then
  certified the strong PNM with its own mpmath EB code, with QBAF-Py called directly, and with
  `nmelib.certify_strong_pnm`: points (0, 0.4135, 1), Δ = −9.097e-5, +9.098e-5, −9.098e-5, margin 9.10e-5 (below 1e-4;
  flagged). The record is `T3orch-EB-AOMT-strong-branch31` in `findings/T3_witnesses.json`. B1 also certifies (5,1) and
  (7,1) (margins 1.9e-6 and 4.0e-8). The parity and (1,1) parts of the statement stay PROVED.
* The 5-argument witness `T3B2b-EB-AOMT-strong-n5-nice` was found independently by B1 (`T3B1-EB-AOMT-strong-1`, same
  numbers). The orchestrator re-checked it with its own EB code and QBAF-Py, without nmelib: Δ = −4.2230e-4, +3.3562e-4,
  −3.3518e-4; the τ(t) window [0.36966, 0.37033] was reproduced.
* The proofs of §3 were read against B1's independent versions (T3_B1.md §3: Lemma C = reduction/two chains,
  Lemma P = parity, Prop F = depth one / EBT, Thm D = nested, Prop F2 = S2–S4). The statements agree, and so do the minimal
  sizes. B1's Prop H (EB support-only, a branch of length 1) upgrades this file's "EB/SOMT n = 4: EVIDENCE" to
  PROVED: the minimum is 5.
