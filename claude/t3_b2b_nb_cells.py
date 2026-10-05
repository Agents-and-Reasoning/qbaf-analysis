"""Cell sources for T3_B2b.ipynb (built by t3_b2b_build_nb.py).  [Added by Claude]"""

CELLS = []


def md(s):
    CELLS.append(("md", s.strip("\n")))


def code(s):
    CELLS.append(("code", s.strip("\n")))


md(r"""
# Notebook by Claude (task T3, agent B2b)

**Topic: strong pseudo-nonmonotonic effects (strong PNM), Table 1 of the journal draft.**

1. **EB, attack-only multitree** (the only open Table 1 cell after T1/T2): strong PNM **exists**. The smallest
   witness has 5 arguments, two attack chains of length 2 from $x$ (CERTIFIED). No attack-only multitree with at
   most 4 arguments has one, under EB or EBT (PROVED: Theorem `thm:b2b-min` in `findings/T3_B2b.md`, with Lemmas
   reduction, two chains, parity, depth one, nested, EBT depth one; SD-DFQuAD needs 6, Lemmas S2, S3).
2. Better witnesses for the other strong-PNM cells (smaller, 1-2 decimals, larger margins), with the minimal number of
   arguments found per (class, semantics), the lemma coverage of the multitree shapes, and the negative counts.
3. Writes `nme-supp/findings/T3_B2b_witnesses.json`.

**Conventions.** $\Delta(s)=\sigma(t)-\sigma(t')$ with $\tau(x)=s$. Strong PNM: points $s_1<s_2<s_3$ with signs
$+,-,+$ or $-,+,-$ of $\Delta$; margin $=\min_i|\Delta(s_i)|$. **CERTIFIED** = `nmelib.certify_strong_pnm`: mpmath at
60 digits *and* QBAF-Py, both margins $>0$. **PROVED**, **EVIDENCE** (search found nothing; counts given),
**CONJECTURE** as in the plan README. Heavy searches ran as scripts `t3_b2b_*.py`; their results are cached in
`t3_data/b2b/` and only *loaded* here. Every witness reported below is re-certified live in this notebook.
Grid margins below $10^{-9}$ are treated as floating-point noise and never counted as found.
""")

code(r"""
import json, os, sys, math, itertools, random
import numpy as np, mpmath as mp, pandas as pd
%matplotlib inline
import matplotlib
import matplotlib.pyplot as plt
sys.path.insert(0, os.getcwd())
import nmelib as L
import t3_b2b_helpers as H
DATA = os.path.join("t3_data", "b2b")
FIND = os.path.join("..", "..", "nme-supp", "findings")
pd.set_option("display.width", 200); pd.set_option("display.max_colwidth", 80)
RECORDS = []   # witness records for the JSON file

def certify_and_record(rid, G, sem, pts, paper_ref="", notes="", x="x", t="t", t2="t'"):
    c = L.certify_strong_pnm(G, sem, x, t, t2, list(pts), dps=60)
    rec = H.witness_record(rid, G, sem, x, t, t2, pts, c, paper_ref=paper_ref, notes=notes,
                           cells=H.cells_for(G, sem))
    assert c["certified"], (rid, c)
    RECORDS.append(rec)
    print(f"{rid}: n={rec['n_args']} points={list(pts)} margin_mp={rec['margin_mp']:.4e} "
          f"margin_qbafpy={rec['margin_qbafpy']:.4e} nice={rec['nice']} topology={rec['topology']}")
    print("   Delta at the points (mpmath):", c["delta_mp"])
    return rec
print("ok")
""")

md(r"""
## 1. EB, attack-only multitree

### 1.1 The smallest witness (5 arguments)

$\mathrm{Att}=\{(x,a),(a,t),(x,b),(b,t')\}$: two attack chains of length 2 from $x$, no other arguments.
2-decimal version (best 2-decimal IS values for this graph, exhaustive over all $101^4$ assignments with the witness
points on the 0.01 grid, Section 1.5) and the raw optimum (DE + Nelder-Mead).
""")

code(r"""
def eb_n5(ta, tt, tb, tt2, tx=0.5):
    return L.QBAG({"x": tx, "a": ta, "t": tt, "b": tb, "t'": tt2},
                  att=[("x", "a"), ("a", "t"), ("x", "b"), ("b", "t'")])
FEAT = json.load(open(os.path.join(DATA, "featured.json")))
f = FEAT["EB_AOMT_n5_nice"]
G5 = eb_n5(*f["tau"])
r5 = certify_and_record("T3B2b-EB-AOMT-strong-n5-nice", G5, "EulerBased", f["points"],
                        paper_ref="Table 1, strong PNM, attack-only multitree, EB (open cell); proof of Prop 4.6 / App. Prop 5.3 (EB)",
                        notes="smallest EB attack-only multitree with strong PNM (n=5 is minimal, Theorem thm:b2b-min(a) in "
                              "T3_B2b.md); best 2-decimal IS for this graph (exhaustive over 101^4). Margin < 1e-3: EB is flat.")
f = FEAT["EB_AOMT_n5_raw"]
G5r = eb_n5(*f["tau"])
r5r = certify_and_record("T3B2b-EB-AOMT-strong-n5-raw", G5r, "EulerBased", f["points"],
                         notes="raw optimum (DE + Nelder-Mead) for the 5-argument graph")
fs = L.qbafpy_fs(G5, "EulerBased")
print("FS at tau(x)=0.5 (QBAF-Py):", {k: round(v, 4) for k, v in fs.items()})
""")

code(r"""
# Delta on [0,1], exact sign structure of the 2-decimal witness on a fine grid
xs = np.linspace(0, 1, 2001)
sig = G5.sweep("EulerBased", "x", xs)
D = sig["t"] - sig["t'"]
zc = xs[1:][np.sign(D[1:]) != np.sign(D[:-1])]
print("sign changes of Delta near s =", np.round(zc, 4), "  min Delta =", D.min(), " max Delta =", D.max())
print("range of FS(t):", sig["t"].min(), sig["t"].max(), "  range of FS(t'):", sig["t'"].min(), sig["t'"].max())
fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
ax[0].plot(xs, sig["t"], label="FS of t, given IS of x"); ax[0].plot(xs, sig["t'"], "--", label="FS of t', given IS of x")
ax[0].set_xlabel("IS of x"); ax[0].legend(fontsize=8)
ax[1].plot(xs, D * 1e3, color="k"); ax[1].axhline(0, color="gray", lw=0.5)
ax[1].set_xlabel("IS of x"); ax[1].set_ylabel(r"$\Delta=\sigma(t)-\sigma(t')$  [$10^{-3}$]")
for s in FEAT["EB_AOMT_n5_nice"]["points"]:
    ax[1].axvline(s, color="tab:red", lw=0.5, ls=":")
fig.suptitle("[Claude] EB, attack-only multitree, 5 arguments: strong PNM", fontsize=9)
fig.tight_layout()
os.makedirs(os.path.join(FIND, "fig"), exist_ok=True)
fig.savefig(os.path.join(FIND, "fig", "T3B2b_EB_AOMT_strong_n5.pdf"))
plt.show()
""")

md(r"""
### 1.2 How the witness was found: the linearisation argument (Lemma L), and a 9-argument example

If both branches have the same shape and the same parameters $\theta$, $\Delta\equiv0$. Perturbing branch A by
$\varepsilon d^+$ and branch B by $\varepsilon d^-$ ($d=d^+-d^-$) gives $\Delta(u)=\varepsilon\sum_i d_iS_i(u)+O(\varepsilon^2)$
with the sensitivities $S_i=\partial g/\partial\theta_i$. If the $S_i$ span a space of dimension $\ge3$, some
combination takes the values $1,-1,1$ at three points, hence strong PNM for small $\varepsilon$. For EB chains of
length 2 with co-attacker offsets the four sensitivities have numerical rank $\ge3$ (singular values below); for depth 1
the span has dimension 2 (consistent with Lemma D1). The resulting 9-argument witness (margin $\approx7\cdot10^{-6}$) was
the first one found; DE then found the much better 5-argument one.
""")

code(r"""
def chain_g(u, th):
    for w, c in th.reshape(-1, 2):
        u = H.eb_phi(u, w, c)
    return u
uu = np.linspace(0, 1, 201); th0 = np.array([0.6, 0.5, 0.6, 0.5]); h = 1e-6
S = np.array([(chain_g(uu, th0 + h * e) - chain_g(uu, th0 - h * e)) / (2 * h) for e in np.eye(4)])
print("singular values of the 4 sensitivities (depth 2):", np.linalg.svd(S, compute_uv=False))
S1 = np.array([(H.eb_phi(uu, *(np.array([0.6, 0.5]) + h * e)) - H.eb_phi(uu, *(np.array([0.6, 0.5]) - h * e))) / (2 * h) for e in np.eye(2)])
print("singular values of the 2 sensitivities (depth 1):", np.linalg.svd(S1, compute_uv=False))
d = np.linalg.lstsq(S[:, [0, 100, 200]].T, np.array([1., -1., 1.]), rcond=None)[0]
eps = 1e-5
tA = th0 + eps * np.maximum(d, 0); tB = th0 + eps * np.maximum(-d, 0)
tau9 = {"x": 0.5, "a": tA[0], "t": tA[2], "b": tB[0], "t'": tB[2], "z_a": tA[1], "z_t": tA[3], "z_b": tB[1], "z_t'": tB[3]}
G9 = L.QBAG(tau9, att=[("x", "a"), ("a", "t"), ("x", "b"), ("b", "t'"), ("z_a", "a"), ("z_t", "t"), ("z_b", "b"), ("z_t'", "t'")])
w9 = L.find_strong_pnm(G9, "EulerBased", "x", "t", "t'")
c9 = L.certify_strong_pnm(G9, "EulerBased", "x", "t", "t'", list(w9))
print("9-argument perturbative witness:", w9, {k: c9[k] for k in ("margin_mp", "margin_qbafpy", "certified")}, G9.topology())
""")

md(r"""
### 1.3 Why at least 5 arguments: numerical sanity checks of the lemmas

Statements and proofs: `findings/T3_B2b.md` (Lemma R reduction, Lemma B two chains, Lemma P parity, Lemma D1 depth one,
Lemma N nested topics, Theorem A). Below, random checks of each ingredient (these are sanity checks, not the proofs).
""")

code(r"""
rng = np.random.default_rng(0)
xs = np.linspace(0, 1, 401)
def sign_changes(D, tol=1e-13):
    s = np.sign(np.where(np.abs(D) < tol, 0, D)); s = s[s != 0]
    return int((s[1:] != s[:-1]).sum())
def chain_any(u, ws, cs):
    for w, c in zip(ws, cs):
        u = H.eb_phi(u, w, c)
    return u
res = {}
# D1: depth one, prefix of random length 0-2, random constant offsets
mx = 0
for _ in range(20000):
    r = rng.integers(0, 3); u = chain_any(xs, rng.random(r), 2 * rng.random(r))
    D = H.eb_phi(u, rng.random(), 2 * rng.random()) - H.eb_phi(u, rng.random(), 2 * rng.random())
    mx = max(mx, sign_changes(D))
res["D1 (EB depth one, 20000 random)"] = mx
# N: nested, t on the path to t' (q = 1..4 further attack steps)
mx = 0; lip = 0
for _ in range(20000):
    r = rng.integers(1, 3); u = chain_any(xs, rng.random(r), 2 * rng.random(r))
    q = rng.integers(1, 5); hu = chain_any(u, rng.random(q), 2 * rng.random(q))
    mx = max(mx, sign_changes(u - hu))
    w = rng.random(); c = 2 * rng.random(); y = np.linspace(0, 1, 2001)
    lip = max(lip, np.abs(np.diff(H.eb_phi(y, w, c)) / np.diff(y)).max())
res["N (EB nested, 20000 random)"] = mx
print("max |psi'| over 20000 random EB attack maps:", lip, " bound 3-2*sqrt(2) =", 3 - 2 * math.sqrt(2))
# P: parity mismatch
mx = 0
for _ in range(20000):
    p, q = rng.integers(1, 5), rng.integers(1, 5)
    if (p - q) % 2 == 0: q += 1
    D = chain_any(xs, rng.random(p), 2 * rng.random(p)) - chain_any(xs, rng.random(q), 2 * rng.random(q))
    mx = max(mx, sign_changes(D))
res["P (EB parity mismatch, 20000 random)"] = mx
print("max number of sign changes of Delta (strong PNM needs 2):", res)
""")

code(r"""
# Lemma R (reduction) on random attack-only multitrees: Delta_G = Delta_{G^r} o m, and G^r is an enumerated shape
keys = {s.key() for s in H.reduced_shapes(6, "a", True)}
rg = random.Random(1); ok = miss = big = 0; err = 0.0; ntr = 0; xs21 = np.linspace(0, 1, 21)
for it in range(400):
    G = L.random_dag(rg.randint(4, 9), p_edge=0.5, rng=rg, multitree=True, kind="attack")
    pp = G.path_parities()
    tr = [(x, t, t2) for x in G.args for t in G.args for t2 in G.args if t < t2 and (x, t) in pp and (x, t2) in pp]
    if not tr: continue
    x, t, t2 = rg.choice(tr); ntr += 1
    S, R = H.reduce_qbag(G, "EulerBased", x, t, t2)
    if S.n <= 6:
        ok += S.key() in keys; miss += S.key() not in keys
    else:
        big += 1
    so = G.sweep("EulerBased", x, xs21); sr = R.sweep("EulerBased", x, so[x])
    err = max(err, np.abs((so[t] - so[t2]) - (sr[t] - sr[t2])).max())
    assert R.topology()["multitree"] and R.topology()["attack_only"]
print(f"{ntr} random (G,x,t,t'): reduced shape found in the enumeration {ok}, missing {miss}, reduced n>6 {big}; "
      f"max |Delta_G - Delta_Gr o m| = {err:.1e}")
""")

code(r"""
# Symbolic identities used in the proofs (sympy)
import sympy as sp
u, v, w, c, y = sp.symbols("u v w c y", real=True)
wA, wB, kA, kB, w1, w2 = sp.symbols("w_A w_B k_A k_B w_1 w_2", real=True)
# D1 (EB): (1+k_A v)(1+k_B v) Delta = (w_A^2-w_B^2) + v (k_A(1-w_B^2) - k_B(1-w_A^2)),  v = e^{-y}
E = lambda w, k: 1 - (1 - w**2) / (1 + k * v)
lhs = sp.simplify((E(wA, kA) - E(wB, kB)) * (1 + kA * v) * (1 + kB * v))
print("D1 :", sp.expand(lhs - ((wA**2 - wB**2) + v * (kA * (1 - wB**2) - kB * (1 - wA**2)))) == 0)
# T (EBT, no offsets): factorisation with constant sign w1 - w2
print("T  :", sp.factor(sp.simplify((E(w1, w1) - E(w2, w2)) * (1 + w1 * v) * (1 + w2 * v))))
# N (EB): |psi'| = (1-w^2) z/(1+z)^2, z = w e^{-c-y} in [0,w]; bound w(1-w)/(1+w) <= 3-2 sqrt 2
psi = 1 - (1 - w**2) / (1 + w * sp.exp(-c - y)); z = w * sp.exp(-c - y)
print("N  : psi' + (1-w^2) z/(1+z)^2 =", sp.simplify(sp.diff(psi, y) + (1 - w**2) * z / (1 + z)**2))
b = w * (1 - w) / (1 + w); wc = sp.sqrt(2) - 1
print("     d/dw bound zero at sqrt2-1:", sp.simplify(sp.diff(b, w).subs(w, wc)) == 0, "; max =", sp.nsimplify(sp.simplify(b.subs(w, wc))))
# SD-DFQuAD attack map w/((2-C)+C y); S2: (2,2) with equal first-level C
C, Ca, Ct, Ct2, wa, wb, wt, wt2, v1, v2, v3 = sp.symbols("C C_a C_t C_tp w_a w_b w_t w_tp v1 v2 v3", real=True)
P = C * (1 - y); al = P - 1
print("SD : attack map =", sp.factor(sp.simplify(w - w * (-al) / (1 - al))))
sd = lambda w, C, y: w / ((2 - C) + C * y)
num, den = sp.fraction(sp.factor(sp.together(sd(wt, Ct, sd(wa, Ca, u)) - sd(wt2, Ct2, sd(wb, Ca, u)))))
print("S2 : numerator =", sp.factor(num))
num, den = sp.fraction(sp.factor(sp.together(sd(wt, 1, u) - sd(v3, 1, sd(v2, 1, sd(v1, 1, u))))))
print("S3 : numerator in y=1+u:", sp.collect(sp.expand(num.subs(u, y - 1)), y), "; denominator:", sp.factor(den))
# S4: SD-DFQuAD support map 1 - sigma = (1-w)/((2-C)+C y); branches (1,2), no co-supporters
al = 1 - C * (1 - y)
print("SDs: 1 - sigma =", sp.factor(sp.simplify(1 - (w + (1 - w) * al / (1 + al)))))
sds = lambda w, y: 1 - (1 - w) / (1 + y)
num, den = sp.fraction(sp.factor(sp.together(sds(wt, u) - sds(v2, sds(v1, u)))))
print("S4 : numerator in z=1+u:", sp.collect(sp.expand(num.subs(u, y - 1)), y), "; denominator:", sp.factor(den))
oms = lambda w, C, y: (1 - w) / ((2 - C) + C * y)   # S2 for supports: 1 - sigma of an SD support step
num, den = sp.fraction(sp.factor(sp.together(oms(wt2, Ct2, 1 - oms(wb, Ca, u)) - oms(wt, Ct, 1 - oms(wa, Ca, u)))))
print("S2s: numerator =", sp.factor(num), "; denominator =", sp.factor(den))
# QE: h(y) = y^2/(1+y^2); sup of h' on y >= 0 (Lemma nested for QE), and depth one without co-parents (Q1)
hq = y**2 / (1 + y**2); dh = sp.diff(hq, y)
print("QE : h' max at y=1/sqrt3:", sp.simplify(sp.diff(dh, y).subs(y, 1 / sp.sqrt(3))) == 0, "; value", sp.nsimplify(dh.subs(y, 1 / sp.sqrt(3))))
print("Q1 : attack", sp.factor((wA - wA * hq) - (wB - wB * hq)), "; support", sp.factor((wA + (1 - wA) * hq) - (wB + (1 - wB) * hq)))
""")

md(r"""
### 1.4 The largest margin found

Over all searched EB attack-only multitrees (all 399 reduced shapes with $n\le7$; chain model with branch lengths up
to 5 and co-attacker offsets up to 2), the best margin is the raw optimum of the 5-argument graph, $3.6347\cdot10^{-4}$
(it equioscillates: $|\Delta|$ is the same at the three points). Co-attackers, prefixes and longer chains do not
increase it (tables in 1.5).
""")

code(r"""
if "EB_AOMT_best" in FEAT:
    f = FEAT["EB_AOMT_best"]
    Gb = L.QBAG(f["tau"], att=f["att"], sup=f.get("sup", []))
    rb = certify_and_record(f["id"], Gb, "EulerBased", f["points"], notes=f["notes"])
else:
    print("largest margin found = the raw optimum of the 5-argument graph (T3B2b-EB-AOMT-strong-n5-raw):",
          f"{r5r['margin_mp']:.4e}")
""")

md(r"""
### 1.5 Search accounting (cached results)

* **(b) shapes**: all reduced attack-only multitree shapes (Lemma R) with $3\le n\le7$ arguments and $x$ reaching
  $t,t'$: per shape 2000 random IS assignments, DE on the scale-free ratio margin$/\max|\Delta|$, DE on the margin
  (incl. a run started at the best ratio point), and DE on the 2-decimal grid; margins on the 0.01 grid of $\tau(x)$.
* **(a) chain model** (brief §2): closed-form EB chains, branch lengths $1\le Q\le P\le5$, prefix $r\in\{0,1\}$, with and
  without co-attacker offsets $c\in[0,2]$.
* **exhaustive**: all $101^4$ 2-decimal IS assignments of the 5-argument core (pairs of chain curves).
""")

code(r"""
def shape_table(tag):
    rows, d = H.summarize_shapes(os.path.join(DATA, tag + ".json"))
    df = pd.DataFrame(rows)[["n", "shapes", "found", "found_nice", "best", "best_nice", "evals", "best_desc"]]
    return df, d
tabs = []
for tag in ["eb_aomt_shapes_n3-6", "eb_aomt_shapes_n7"]:
    if os.path.exists(os.path.join(DATA, tag + ".json")):
        df, d = shape_table(tag); tabs.append(df)
        print(tag, ": seeds", d["seeds"], "maxiter", d["maxiter"], "popsize", d["popsize"], "random/shape", d["n_rand"],
              "total evals", d["total_evals"], f"time {d['seconds']:.0f}s")
eb_tab = pd.concat(tabs)
eb_tab
""")

code(r"""
# which shapes have a witness, n <= 7
for tag in ["eb_aomt_shapes_n3-6", "eb_aomt_shapes_n7"]:
    p = os.path.join(DATA, tag + ".json")
    if not os.path.exists(p): continue
    d = H.load_json(p)
    for r in sorted(d["shapes"], key=lambda r: -r["margin_best"]):
        if max(r["margin_best"], r["rand_best"]) > H.NOISE:
            print(f"n={r['n']} margin={r['margin_best']:.3e} ratio={r['ratio_best']:.3f} nice={r['nice_best']:.3e}  {r['desc']}")
""")

code(r"""
p = os.path.join(DATA, "eb_chain_model_v2.json")
if os.path.exists(p):
    cm = H.load_json(p)
    df = pd.DataFrame(cm["runs"])[["offsets", "r", "P", "Q", "dim", "parity_ok", "ratio_best", "margin_de", "margin_polished_2001", "n_evals"]]
    print("chain model v2: total evals", cm["total_evals"], f"time {cm['seconds']:.0f}s; CMAX", cm["CMAX"])
else:
    df = None; print("missing", p)
df
""")

code(r"""
# realise every positive chain-model optimum (no offsets; with offsets the optima coincide) as a QBAG and certify it
rows = []
for run in cm["runs"]:
    if run["offsets"] or run["margin_polished_2001"] <= H.NOISE:
        continue
    r, P, Q = run["r"], run["P"], run["Q"]; ws = np.array(run["x"])
    G, _, _, _ = H.chain_qbag(list(ws[r:r + P]), [0] * P, list(ws[r + P:]), [0] * Q, prefix=[(w, 0.0) for w in ws[:r]])
    m, pts = H.refine_points(G, "EulerBased", "x", "t", "t'")
    c = L.certify_strong_pnm(G, "EulerBased", "x", "t", "t'", [round(p, 5) for p in pts])
    rows.append({"r": r, "P": P, "Q": Q, "n_args": len(G.args), "points": [round(p, 5) for p in pts],
                 "margin_mp": c["margin_mp"], "margin_qbafpy": c["margin_qbafpy"], "certified": c["certified"],
                 "multitree": G.is_multitree(), "attack_only": G.is_attack_only(),
                 "flag": "margin < 1e-6" if c["margin_mp"] < 1e-6 else ("margin < 1e-4" if c["margin_mp"] < 1e-4 else "")})
pd.DataFrame(rows)
""")

code(r"""
ex = H.load_json(os.path.join(DATA, "exh_EB_aa_aa.json"))
print(f"exhaustive 2-decimal, EB, 5-argument core: {ex['pairs_tested']:,} pairs tested, {ex['pairs_positive']:,} with a strong "
      f"PNM on the 0.01 grid; best:", ex["top"][0])
""")


md(r"""
## 2. The other strong-PNM cells

Searches (cached): all reduced shapes (Lemma R) of the class with $n\le6$ (multitree classes; EB attack-only: $n\le7$)
or $n\le5$ (attack-only / support-only, not necessarily multitree), and exhaustive 2-decimal searches for the
5-argument two-chain cores (attack-only: $x\to a\to t$, $x\to b\to t'$; support-only: the same with supports).
Table 2a: per (class, semantics), number of shapes and number with a witness found, per $n$.
""")

code(r"""
RUNS = [("AOMT", "EulerBased", ["eb_aomt_shapes_n3-6", "eb_aomt_shapes_n7"]),
        ("AOMT", "SquaredDFQuAD", ["sd_aomt_shapes_n3-6"]), ("AOMT", "EulerBasedTop", ["ebt_aomt_shapes_n3-6"]),
        ("SOMT", "QuadraticEnergy", ["qe_somt_shapes_n3-6"]), ("SOMT", "SquaredDFQuAD", ["sd_somt_shapes_n3-6"]),
        ("SOMT", "EulerBased", ["eb_somt_shapes_n3-6"]),
        ("MT", "EulerBased", ["eb_mt_shapes_n3-5"]), ("MT", "DFQuAD", ["dfquad_mt_shapes_n3-5"]),
        ("AO", "EulerBased", ["eb_ao_shapes_n3-5"]), ("AO", "SquaredDFQuAD", ["sd_ao_shapes_n3-5"]),
        ("AO", "EulerBasedTop", ["ebt_ao_shapes_n3-5"]),
        ("SO", "QuadraticEnergy", ["qe_so_shapes_n3-5"]), ("SO", "SquaredDFQuAD", ["sd_so_shapes_n3-5"]),
        ("SO", "EulerBased", ["eb_so_shapes_n3-5"])]
rows = []
for cls, sem, tags in RUNS:
    for tag in tags:
        p = os.path.join(DATA, tag + ".json")
        if not os.path.exists(p):
            print("missing", tag); continue
        rr, d = H.summarize_shapes(p)
        for r in rr:
            rows.append({"class": cls, "sem": H.SEM_SHORT[sem], "n": r["n"], "shapes": r["shapes"], "found": r["found"],
                         "found_nice": r["found_nice"], "best_grid_margin": r["best"], "best_nice": r["best_nice"],
                         "evals": r["evals"], "seeds": d["seeds"], "maxiter": d["maxiter"], "best_shape": r["best_desc"]})
T2a = pd.DataFrame(rows)
T2a
""")

code(r"""
# Table 2b: minimal n with a witness found, and the negative counts below it
mins = []
for (cls, sem), g in T2a.groupby(["class", "sem"], sort=False):
    f = g[g.found > 0]
    nmin = int(f.n.min()) if len(f) else None
    below = g[g.n < nmin] if nmin else g
    mins.append({"class": cls, "sem": sem, "n_min_found": nmin,
                 "shapes_below_without_witness": int(below.shapes.sum()), "evals_below": int(below.evals.sum()),
                 "searched_up_to_n": int(g.n.max())})
T2b = pd.DataFrame(mins)
T2b
""")

code(r"""
# Table 2c: lemma coverage of the reduced multitree shapes (Section 3 of the findings) vs. search results
rows = []
for cls, sem, tags in RUNS:
    if cls not in ("AOMT", "SOMT"):
        continue
    pol = "a" if cls == "AOMT" else "s"
    for tag in tags:
        p = os.path.join(DATA, tag + ".json")
        if not os.path.exists(p): continue
        for r in H.load_json(p)["shapes"]:
            k = json.loads(r["key"])
            sh = H.Shape(k[0], [tuple(e) for e in k[1]], k[2], k[3], [frozenset(tuple(q) for q in z) for z in k[4]])
            lem = H.classify_mt(sh, sem, pol)
            found = max(r["margin_best"], r["rand_best"]) > H.NOISE
            rows.append({"class": cls, "sem": H.SEM_SHORT[sem], "n": r["n"], "lemma": lem or "-",
                         "excluded_by_lemma": lem is not None, "found": found})
cov = pd.DataFrame(rows)
assert not (cov.excluded_by_lemma & cov.found).any(), "a lemma-excluded shape has a witness!"
T2c = cov.groupby(["class", "sem", "n"]).agg(shapes=("found", "size"), excluded_by_lemma=("excluded_by_lemma", "sum"),
                                             open=("excluded_by_lemma", lambda v: int((~v).sum())), found=("found", "sum"))
T2c["open_without_witness"] = T2c["open"] - T2c["found"]
T2c
""")

code(r"""
# exhaustive 2-decimal searches of the 5-argument two-chain cores
rows = []
for fn in sorted(os.listdir(DATA)):
    if fn.startswith("exh_") and fn.endswith(".json"):
        ex = H.load_json(os.path.join(DATA, fn))
        t0 = ex["top"][0] if ex["top"] else {}
        rows.append({"file": fn, "sem": ex["sem"], "A": ex["A"], "B": ex["B"], "n": ex["n_args"],
                     "pairs": ex["pairs_tested"], "positive": ex["pairs_positive"],
                     "best_margin": t0.get("margin_grid"), "tauA": t0.get("tauA"), "tauB": t0.get("tauB"),
                     "points": t0.get("points")})
pd.DataFrame(rows)
""")

code(r"""
# 1-decimal exhaustive searches (all IS in {0,...,1} step 0.1) for the featured shapes (t3_b2b_onedec_runs.py)
od = H.load_json(os.path.join(DATA, "onedec.json"))
pd.DataFrame([{"shape": r["label"], "sem": H.SEM_SHORT[r["sem"]], "assignments": r["n_assignments"], "free": r["free"],
               "best (0.1 grid of tau(x))": r["best_g1"], "best (0.01 grid)": r["best_g01"]} for r in od])
""")

md(r"""
### 2.1 Featured witnesses, re-certified live

For each cell of the strong-PNM block treated here: the selected witnesses (smallest $n$ found, 2-decimal where
possible, and the largest margin found), chosen in `t3_b2b_select.py` / `featured.json` from the cached searches and
polished (2-decimal hill-climb or Nelder-Mead). Each is certified here and written to the witness file.
""")

code(r"""
for fid, f in FEAT.items():
    if fid in ("EB_AOMT_n5_nice", "EB_AOMT_n5_raw", "EB_AOMT_best"):
        continue
    G = L.QBAG(f["tau"], att=f["att"], sup=f.get("sup", []))
    certify_and_record(f["id"], G, f["sem"], f["points"], paper_ref=f.get("paper_ref", ""), notes=f["notes"])
""")

md(r"""
### 2.2 All polished candidates from the searches (re-certified)

`t3_data/b2b/selected.json` holds every candidate the selection script polished (minimal-$n$ and best shapes of every
search file, top exhaustive pairs). They are re-certified here (not all are written to the witness file).
""")

code(r"""
sel = H.load_json(os.path.join(DATA, "selected.json"))
rows = []
for r in sel:
    G = L.QBAG(r["tau"], att=[tuple(e) for e in r["att"]], sup=[tuple(e) for e in r["sup"]])
    c = L.certify_strong_pnm(G, r["sem"], "x", "t", "t'", r["points"])
    rows.append({"source": r["source"], "kind": r["kind"], "sem": H.SEM_SHORT[r["sem"]], "n": r["n"],
                 "points": r["points"], "margin_mp": c["margin_mp"], "margin_qbafpy": c["margin_qbafpy"],
                 "certified": c["certified"], "multitree": G.topology()["multitree"],
                 "AO": G.topology()["attack_only"], "SO": G.topology()["support_only"]})
SEL = pd.DataFrame(rows)
print("candidates:", len(SEL), " certified:", int(SEL.certified.sum()))
SEL
""")

md(r"""
## 3. Witness file
""")

code(r"""
ids = [r["id"] for r in RECORDS]
assert len(ids) == len(set(ids))
for r in RECORDS:
    assert r["margin_mp"] > 0 and r["margin_qbafpy"] > 0 and r["x_reaches_both"]
out = os.path.join(FIND, "T3_B2b_witnesses.json")
with open(out, "w") as fh:
    json.dump(RECORDS, fh, indent=1)
print("wrote", out, len(RECORDS), "records; min margin", min(min(r["margin_mp"], r["margin_qbafpy"]) for r in RECORDS))
pd.DataFrame([{k: r[k] for k in ("id", "semantics", "n_args", "points", "margin_mp", "margin_qbafpy", "nice")} |
              {"cells": ", ".join(c.split("/")[1] for c in r["cells"])} for r in RECORDS])
""")
