"""T3 / agent B3: write T3_table1.tex and T3_B3_snippets.tex from t3_data/b3/build.json.  [Added by Claude]

Run after t3_b3_build.py (which calls it). All numbers come from build.json.
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t3_b3_helpers as H  # noqa: E402
from t3_b3_build import SRC, fig_number_hint, table1_tex  # noqa: E402

PROPS = {"supp": "prop:dfquad-support-no-strong", "mt": "prop:dfquad-onepolarity-multitree",
         "lem": "lemma:dfquad-onepolarity"}


def load():
    return json.load(open(os.path.join(H.DATA, "build.json"), encoding="utf-8"))


def sci(v, digits=1):
    m, e = f"{v:.{digits}e}".split("e")
    return f"{m}\\cdot 10^{{{int(e)}}}"


def gset(s):
    return f"$G_{{\\leftarrow \\is(\\argx) = {s:g}}}$"


def fig_by_key(B):
    return {f["key"]: f for f in B["figures"]}


# ----------------------------------------------------------------------------- appendix sentences
def weak_sentence(f, sem):
    c = f["per_sem"][sem]["ctrb"]
    return (f"e.g., set {gset(c['s_neg'])}, then {gset(c['s_pos'])}")


def strong_sentence(f, sem, lead="For the strong effect, set"):
    v = f["per_sem"][sem]["strong"]
    p = v["points"]
    d = [float(x) for x in v["delta_mp"]]
    rel = (lambda x: "\\fs(\\argt) > \\fs(\\argtt)" if x > 0 else "\\fs(\\argt) < \\fs(\\argtt)")
    tail = "" if d[0] > 0 else " (Definition~\\ref{def:nonmonotonic-effect} with $\\argt$ and $\\argtt$ exchanged)"
    dd = ", ".join(f"{x:+.2g}".replace("e-0", "e-") for x in d)
    dd = ", ".join(_fmt_delta(x) for x in d)
    return (f"{lead} {gset(p[0])}, then {gset(p[1])}, then {gset(p[2])}: "
            f"${rel(d[0])}$, then ${rel(d[1])}$, then ${rel(d[2])}${tail}; "
            f"$\\fs(\\argt)-\\fs(\\argtt) = {dd}$, respectively")


def _fmt_delta(x):
    a = abs(x)
    if a >= 1e-2:
        s = f"{x:+.3f}"
    elif a >= 1e-3:
        s = f"{x:+.4f}"
    else:
        m, e = f"{x:+.1e}".split("e")
        s = f"{m}\\cdot 10^{{{int(e)}}}"
    return s


# ----------------------------------------------------------------------------- figures
def figure_env(f, caption, label=None, plot=None):
    label = label or f["label"]
    stem = label.split("fig:")[1]
    plot = plot or f["pdf"]
    tz = f["tikz"]
    return "\n".join([
        "\\begin{figure}[ht]",
        "\\centering",
        "\\subfloat[QBAG $G$.]{",
        f"\\label{{fig:graph-{stem}}}",
        tz,
        "}",
        "\\subfloat[",
        "FS of $\\argt$ and $\\argtt$, given IS of $\\argx$.",
        "]{",
        f"\\label{{fig:{stem}-plot}}",
        f"\\includegraphics[width=0.55\\columnwidth]{{{plot}}}}}",
        f"\\caption{{\\claude{{Claude}} {caption}}}",
        f"\\label{{{label}}}",
        "\\end{figure}",
    ])


def block(sid, title, status, source, location, body):
    return "\n".join([f"%% ---- {sid}: {title}  [{status}]  source: {source}", f"%% Location: {location}", body, ""])


# ----------------------------------------------------------------------------- snippets
LEMMA = r"""\begin{lemma}\label{lemma:dfquad-onepolarity}
Let $G = \QBAG$ be acyclic, let $\fs$ be DFQuAD, and let $\argy \in \Args$ (empty products are $1$).
\begin{enumerate*}[label=(\roman*)]
\item If $\Supp(\argy) = \emptyset$, then $\fs(\argy) = \is(\argy) \prod_{\argz \in \Att(\argy)} (1 - \fs(\argz))$.
\item If $\Att(\argy) = \emptyset$, then $1 - \fs(\argy) = (1 - \is(\argy)) \prod_{\argz \in \Supp(\argy)} (1 - \fs(\argz))$.
\end{enumerate*}
\end{lemma}
\begin{proof}
Final strengths lie in $[0,1]$, so $P := \prod_{\argz \in \Att(\argy)} (1 - \fs(\argz))$ and $P' := \prod_{\argz \in \Supp(\argy)} (1 - \fs(\argz))$ lie in $[0,1]$, and the product aggregation is $\alpha = P - P'$.
(i) Here $P' = 1$, so $\alpha = P - 1 \leq 0$ and Linear(1) gives $\fs(\argy) = \is(\argy) - \is(\argy)(1 - P) = \is(\argy) P$.
(ii) Here $P = 1$, so $\alpha = 1 - P' \geq 0$ and $\fs(\argy) = \is(\argy) + (1 - \is(\argy))(1 - P')$, i.e., $1 - \fs(\argy) = (1 - \is(\argy)) P'$.
\end{proof}"""

PROP_SUPP = r"""\begin{proposition}\label{prop:dfquad-support-no-strong}
Let $G = \QBAG$ be an acyclic support-only QBAG, let $\fs$ be DFQuAD, and let $\argx, \argt, \argtt \in \Args$. As $s$ increases from $0$ to $1$, the difference $\fs_{G_{\leftarrow \is(\argx) = s}}(\argt) - \fs_{G_{\leftarrow \is(\argx) = s}}(\argtt)$ changes its strict sign at most once. In particular, no strong pseudo-nonmonotonic effect occurs in $G$.
\end{proposition}
\begin{proof}
Put $y := 1 - s$ and $g_{\argz}(y) := 1 - \fs_{G_{\leftarrow \is(\argx) = 1 - y}}(\argz)$ for $\argz \in \Args$. Let $k_{\argz}$ be the number of paths from $\argx$ to $\argz$, where the path of length $0$ counts for $\argz = \argx$ (so $k_{\argx} = 1$).
We show by induction along a topological order that $g_{\argz}(y) = c_{\argz} y^{k_{\argz}}$ for a constant $c_{\argz} \in [0,1]$ (with $y^0 := 1$), using Lemma~\ref{lemma:dfquad-onepolarity}(ii).
For $\argz = \argx$, no supporter of $\argx$ is reachable from $\argx$ (acyclicity), so $g_{\argx}(y) = y\, P'$ with a constant $P' \in [0,1]$.
For $\argz \neq \argx$, $g_{\argz}(y) = (1 - \is(\argz)) \prod_{\argu \in \Supp(\argz)} c_{\argu} y^{k_{\argu}} = c_{\argz} y^{\sum_{\argu \in \Supp(\argz)} k_{\argu}}$, and $\sum_{\argu \in \Supp(\argz)} k_{\argu} = k_{\argz}$, because every path from $\argx$ to $\argz \neq \argx$ ends with exactly one edge $(\argu, \argz)$.
Hence $\Delta := \fs(\argt) - \fs(\argtt) = c' y^{k'} - c\, y^{k}$ with $c = c_{\argt}$, $c' = c_{\argtt}$, $k = k_{\argt}$, $k' = k_{\argtt}$. Exchanging $\argt$ and $\argtt$ only negates $\Delta$, so we may assume $k \leq k'$.
If $k = k'$, every non-zero value of $\Delta$ has the sign of $c' - c$ (for $k \geq 1$, $\Delta = 0$ at $y = 0$).
If $k < k'$, put $B(y) := c' y^{k' - k} - c$, which is non-decreasing on $[0,1]$. If $k = 0$, then $\Delta = B$; if $k \geq 1$, then $\Delta(0) = 0$ and $\Delta = y^k B(y)$ with $y^k > 0$ for $y > 0$. In both cases, wherever $\Delta \neq 0$, its sign is that of $B$.
A monotone function changes its strict sign at most once, and so does $\Delta$, in $y$ and hence in $s = 1 - y$. A strong pseudo-nonmonotonic effect needs two changes (Definition~\ref{def:nonmonotonic-effect}).
\end{proof}"""

PROP_MT = r"""\begin{proposition}\label{prop:dfquad-onepolarity-multitree}
Let $G = \QBAG$ be an acyclic multitree-like QBAG that is attack-only or support-only, and let $\fs$ be DFQuAD. For all $\argx, \argy \in \Args$, the map $s \mapsto \fs_{G_{\leftarrow \is(\argx) = s}}(\argy)$ is affine on $\interval = [0,1]$. Consequently, no nonmonotonic, weak pseudo-nonmonotonic, or strong pseudo-nonmonotonic effect occurs in $G$.
\end{proposition}
\begin{proof}
Fix $\argx$ and write $f_{\argy}(s) := \fs_{G_{\leftarrow \is(\argx) = s}}(\argy)$. Call $\argz$ \emph{$\argx$-dependent} if $\argz = \argx$ or there is a path from $\argx$ to $\argz$. We show by induction along a topological order that every $f_{\argy}$ is affine.
If $\argy$ is not $\argx$-dependent, $f_{\argy}$ is constant, since a modular semantics computes $\fs(\argy)$ from the initial strengths of $\argy$ and its ancestors only.
If $\argy = \argx$, no parent of $\argx$ is $\argx$-dependent (acyclicity), so Lemma~\ref{lemma:dfquad-onepolarity} gives $f_{\argx}(s) = s P$ or $f_{\argx}(s) = 1 - (1 - s) P'$ with constants $P, P'$.
Otherwise, some parent of $\argy$ is $\argx$-dependent. If two distinct parents $\argz \neq \argz'$ were, a path from $\argx$ to $\argz$ followed by $(\argz, \argy)$ and a path from $\argx$ to $\argz'$ followed by $(\argz', \argy)$ would be two distinct paths from $\argx$ to $\argy$, contradicting multitree-likeness. So exactly one parent $\argz$ is $\argx$-dependent and all other parents have constant final strengths. As all parents of $\argy$ are attackers, or all are supporters, Lemma~\ref{lemma:dfquad-onepolarity} gives $f_{\argy}(s) = \is(\argy)\, C\, (1 - f_{\argz}(s))$ or $f_{\argy}(s) = 1 - (1 - \is(\argy))\, C' (1 - f_{\argz}(s))$ with constants $C, C'$, which is affine by the induction hypothesis.
Now let $\argt, \argtt \in \Args$. Then $f_{\argt}$ and $\Delta := f_{\argt} - f_{\argtt}$ are affine, so $\ctrbg{\argx}{\argt}{G_{\leftarrow \is(\argx) = s}} = f_{\argt}'$ and the difference of the two contributions, $\Delta'$, are constant in $s$; neither takes both signs. For $s < s' < s''$, write $s' = \lambda s + (1 - \lambda) s''$ with $\lambda \in (0,1)$; then $\Delta(s') = \lambda \Delta(s) + (1 - \lambda) \Delta(s'')$, so $\Delta(s) > 0$ and $\Delta(s'') > 0$ imply $\Delta(s') > 0$. Hence the sign pattern of a strong pseudo-nonmonotonic effect is impossible.
\end{proof}"""


def snippets(B):
    F = fig_by_key(B)
    out = ["% T3 / agent B3 (Claude), 2026-10-02: LaTeX proposals for the journal draft.",
           "% One block per item. Every addition is orange (\\claude{...}, or \\textcolor{orange} where \\claude",
           "% cannot be used). Numbers: nme-nb/claude/t3_data/b3/build.json, notebook T3_B3.ipynb, findings T3_B3.md.",
           "% Figure PDFs to upload to Overleaf: nme-supp/findings/fig/T3B3_*.pdf (not the *_delta.pdf companions).",
           "% Preamble: nothing new is needed (uses \\claude, \\cmark, \\xmark, enumitem's enumerate*, subfig).",
           ""]
    # S1 Table 1
    tab = table1_tex(B["table1"])
    cap = ("\\caption{Occurrence of nonmonotonic and (strong and weak) pseudo-nonmonotonic effects across "
           "argumentation semantics and graph topologies (all for acyclic graphs), assuming modular semantics "
           "satisfying monotonicity. \\claude{Orange marks replace former ``???'' cells: the crosses are "
           "Propositions~\\ref{prop:dfquad-support-no-strong} and~\\ref{prop:dfquad-onepolarity-multitree}, the "
           "ticks Figure~\\ref{fig:tree-like-dfquad}.}}")
    body = "\n".join(["\\begin{table}", "\\centering", cap, "\\label{table:effects-overview}", tab, "\\end{table}"])
    out.append(block("S1", "Table 1 completed (7 former ??? cells resolved, orange)", "CERTIFIED / PROVED",
                     "T3_table1.tex; T3_B3.md sec. 2", "the table environment with \\label{table:effects-overview} "
                     "(replace the whole table environment)", body))
    # S2 DFQuAD support-only strong
    f5 = F["Fig5"]
    body = "\n".join([
        "\\claude{Replace ``As we could not find a corresponding example for DFQuAD semantics, we leave this property "
        "for future research.'' and the following \\texttt{\\textbackslash tnote} by: For DFQuAD semantics, no such "
        "example exists: in a support-only QBAG, increasing the IS of a contributor reverses the FS-based ranking of "
        "two topics at most once (Proposition~\\ref{prop:dfquad-support-no-strong} below).}",
        "",
        "% Insert after the restatable Proposition prop:pnonmon-supportonly (before the figure fig:support-only-dfquad):",
        "\\claude{",
        LEMMA,
        "%",
        PROP_SUPP,
        "%",
        "In Figure~\\ref{fig:support-only-dfquad}, $\\fs(\\argt) = 1 - 0.5(1 - s)$ and $\\fs(\\argtt) = 1 - 0.675(1 - s)^2$ "
        "for $s = \\is(\\argx)$: the ranking of $\\argt$ and $\\argtt$ reverses once, at $s = 7/27$, and the two "
        "contributions swap their order once, at $s = 17/27$.",
        "}",
    ])
    out.append(block("S2", "DFQuAD, support-only: no strong PNM (Lemma + Proposition + proof; Fig 5 remark)",
                     "PROVED", "T1_audit.md sec. 4 C1(lemma)/C2; T3_B1.md sec. 1.2 Thm A, sec. 2 (Fig 5: 7/27, 17/27)",
                     "main.tex sec. 4.2, the sentence ``As we could not find a corresponding example for DFQuAD "
                     "semantics, ...'' and the restatable Proposition with \\label{prop:pnonmon-supportonly}", body))
    # S3 DFQuAD one-polarity multitrees
    body = "\n".join([
        "% Insert after the figure fig:tree-like-dfquad (end of sec. 4.2):",
        "\\claude{",
        "Table~\\ref{table:effects-overview} also distinguishes attack-only and support-only multitree-like QBAGs. "
        "Given QE, SD-DFQuAD, EB, and EBT semantics, weak and strong pseudo-nonmonotonic effects occur in both special "
        "cases (Figures~\\ref{fig:support-only-qe}, \\ref{fig:support-only-sddfquad}, \\ref{fig:support-only-eb}, "
        "\\ref{fig:support-only-ebt} are support-only and multitree-like; Figures~\\ref{fig:attack-only-multitree-qe}, "
        "\\ref{fig:attack-only-multitree-sddfquad}, \\ref{fig:attack-only-multitree-eb}, "
        "\\ref{fig:attack-only-multitree-ebt} are attack-only and multitree-like). Given DFQuAD semantics, they do not "
        "occur; the strong effect in Figure~\\ref{fig:tree-like-dfquad} needs both attacks and supports.",
        "%",
        PROP_MT,
        "}",
    ])
    out.append(block("S3", "DFQuAD, attack-only / support-only multitrees: no weak or strong PNM", "PROVED",
                     "T1_audit.md sec. 4 C1; re-checked T3_B1.md sec. 1.1 (NB-1f)",
                     "main.tex sec. 4.2, after the figure with \\label{fig:tree-like-dfquad}", body))
    # S4 appendix proof Prop 4.5
    f11, f12, f13, f14 = F["Fig11"], F["Fig12"], F["F13new"], F["Fig14"]
    QE, SD, EB, EBT = "QuadraticEnergy", "SquaredDFQuAD", "EulerBased", "EulerBasedTop"

    def item(f, sem, ref):
        return (f"\\claude{{Consider Figure~\\ref{{{ref}}}; {weak_sentence(f, sem)}. "
                f"{strong_sentence(f, sem)}.}}")
    body = "\n".join([
        "\\propnonmonsupportonly*",
        "\\begin{proof}",
        "    \\begin{description}",
        f"        \\item[QE.] {item(f11, QE, 'fig:support-only-qe')}",
        "        \\item[DFQuAD.] Consider Figure~\\ref{fig:support-only-dfquad}; e.g., set $G_{\\leftarrow \\is(\\argx) = 0}$, "
        "then $G_{\\leftarrow \\is(\\argx) = 0.9}$.",
        f"        \\item[SD-DFQuAD.] {item(f12, SD, 'fig:support-only-sddfquad')}",
        f"        \\item[EB.] {item(f13, EB, 'fig:support-only-eb')}",
        f"        \\item[EBT.] {item(f14, EBT, 'fig:support-only-ebt')}",
        "    \\end{description}",
        "\\end{proof}",
    ])
    out.append(block("S4", "Appendix proof of Prop 4.5 (support-only): QE, SD-DFQuAD, EB, EBT items, weak + strong",
                     "CERTIFIED", "T3_B3_witnesses.json: T3B3-Fig11-QE-*, T3B3-Fig12-SD-DFQuAD-*, T3B3-Fig13new-EB-SOMT-*, T3B3-Fig14-EBT-*",
                     "main.tex appendix, the proof after \\propnonmonsupportonly* (replace the TODO items; the "
                     "DFQuAD item is unchanged)", body))
    # S5 appendix proof Prop 4.6
    fq, fs_, fe, fet = F["AOMT-QE"], F["AOMT-SD"], F["AOMT-EB"], F["AOMT-EBT"]

    def mt_item(fso, sem, ref, fao, refao):
        return (f"\\claude{{Consider Figure~\\ref{{{ref}}}, which is multitree-like (and support-only); the values "
                f"of $\\is(\\argx)$ given in the proof of Proposition~\\ref{{prop:pnonmon-supportonly}} apply. "
                f"For an attack-only multitree-like QBAG, consider Figure~\\ref{{{refao}}}; {weak_sentence(fao, sem)}. "
                f"{strong_sentence(fao, sem)}.}}")
    body = "\n".join([
        "\\proppnonmonmultitree*",
        "\\begin{proof}",
        "\\begin{description}",
        "",
        f"    \\item[QE.] {mt_item(f11, QE, 'fig:support-only-qe', fq, 'fig:attack-only-multitree-qe')}",
        "    \\item[DFQuAD.]  Consider Figure~\\ref{fig:tree-like-dfquad}; e.g., set $G_{\\leftarrow \\is(\\argx) = 0.1}$, "
        "then $G_{\\leftarrow \\is(\\argx) = 0.9}$. \\claude{" + strong_sentence(F["Fig6"], "DFQuAD") + ".}",
        f"    \\item[SD-DFQuAD.] {mt_item(f12, SD, 'fig:support-only-sddfquad', fs_, 'fig:attack-only-multitree-sddfquad')}",
        f"    \\item[EB.] {mt_item(f13, EB, 'fig:support-only-eb', fe, 'fig:attack-only-multitree-eb')}",
        f"    \\item[EBT.] {mt_item(f14, EBT, 'fig:support-only-ebt', fet, 'fig:attack-only-multitree-ebt')} "
        "\\claude{Figure~\\ref{fig:attack-only-multitree-eb} also works for EBT, with the same values.}",
        "\\end{description}",
        "\\end{proof}",
    ])
    out.append(block("S5", "Appendix proof of Prop 4.6 (multitree): QE, SD-DFQuAD, EB, EBT items (+ attack-only multitrees, + DFQuAD strong)",
                     "CERTIFIED", "T3_B3_witnesses.json: T3B3-AOMT-*, T3B3-Fig6-DFQuAD-strong and the S4 records",
                     "main.tex appendix, the proof after \\proppnonmonmultitree* (replace the TODO / empty items; "
                     "the DFQuAD item keeps its text)", body))
    # S6 Fig 13
    body = "% CLAUDE: replaces the whole figure. The old graph was a copy of Fig 5 (DFQuAD values) and the old\n" \
           "% plot came from a 23-argument QBAG (notebook cell 81); the \\tnote{TODO: Update the graph} goes.\n" + \
        figure_env(f13, "Weak and strong pseudo-nonmonotonic effect in a support-only multitree-like QBAG, given EB semantics.")
    out.append(block("S6", "Figure 13 (EB, support-only) replaced: new 5-argument graph and plot", "CERTIFIED",
                     "T3B2b-EB-SOMT-strong-n5-nice -> T3B3-Fig13new-EB-SOMT-weak/strong; plot fig/T3B3_SOMT_EB.pdf",
                     "main.tex appendix, the figure with \\label{fig:support-only-eb}", body))
    # S7 Fig 12 typo
    body = ("% In the TikZ of fig:support-only-sddfquad replace the line\n"
            "%     \\node[unanode]    (tt)    at(4,0)  {\\argnode{\\argtt}{0.524}{683}};\n"
            "% by:\n"
            "    \\node[unanode]    (tt)    at(4,0)  {\\argnode{\\argtt}{0.524}{\\textcolor{orange}{0.683}}}; % CLAUDE: was 683")
    out.append(block("S7", "Figure 12: label typo 683 -> 0.683", "CERTIFIED (value 0.682667 at tau(x)=0.5)",
                     "T1_audit.md sec. 1", "main.tex appendix, figure with \\label{fig:support-only-sddfquad}", body))
    # S8 new AOMT figures
    caps = {"AOMT-QE": "Weak and strong pseudo-nonmonotonic effect in an attack-only multitree-like QBAG, given QE semantics.",
            "AOMT-SD": "Weak and strong pseudo-nonmonotonic effect in an attack-only multitree-like QBAG, given SD-DFQuAD semantics.",
            "AOMT-EB": "Weak and strong pseudo-nonmonotonic effect in an attack-only multitree-like QBAG, given EB semantics. "
                       "No argument has more than one attacker, so EBT gives the same final strengths.",
            "AOMT-EBT": "Weak and strong pseudo-nonmonotonic effect in an attack-only multitree-like QBAG, given EBT semantics."}
    body = "\n%\n".join(figure_env(F[k], caps[k]) for k in ("AOMT-QE", "AOMT-SD", "AOMT-EB", "AOMT-EBT"))
    out.append(block("S8", "New figures: attack-only multitree-like QBAGs for QE, SD-DFQuAD, EB, EBT", "CERTIFIED",
                     "T3B3-AOMT-*; sources: t3_b3_refine.py QE_AOMT_6b, T3B2b-SD-AOMT-strong-n6-nice, "
                     "T3B2b-EB-AOMT-strong-n5-nice, T3B2b-EBT-AOMT-strong-n6-nice",
                     "main.tex appendix, at the comment ``%%%% Attack-only multitree-like: QE, SD-DFQuAD, EB, EBT''", body))
    # S9 optional Fig 11
    fo = F["F11opt"]
    body = "\n".join([
        "% OPTIONAL. Fig 11 is correct but hard to read: its strong effect has margin 1.0e-3 (6 arguments, 3-decimal IS),",
        "% and the first crossing near tau(x)=0.14 is barely visible. This 5-argument, 1-decimal QBAG has margin 1.1e-2;",
        "% all its FS at tau(x) = 0, 0.5, 1 are rational. If used, it replaces the figure fig:support-only-qe (same label),",
        "% and the QE item of the proof of Prop 4.5 becomes:",
        "%   \\item[QE.] " + (f"\\claude{{Consider Figure~\\ref{{fig:support-only-qe}}; {weak_sentence(fo, QE)}. "
                             f"{strong_sentence(fo, QE)}.}}"),
        figure_env(fo, "Weak and strong pseudo-nonmonotonic effect in a support-only multitree-like QBAG, given QE semantics.",
                   label="fig:support-only-qe"),
    ])
    out.append(block("S9", "OPTIONAL replacement of Figure 11 (QE, support-only)", "CERTIFIED",
                     "T3B2b-QE-SOMT-strong-n5-1dec -> T3B3-Fig11opt-QE-SOMT-*; plot fig/T3B3_SOMT_QE_optional.pdf",
                     "main.tex appendix, the figure with \\label{fig:support-only-qe}", body))
    return "\n".join(out)


# ----------------------------------------------------------------------------- T3_table1.tex
def justification(B):
    thm = dict(SRC)
    thm["T1C1+T1C2"] = SRC["T1C1"] + "; also T1\\_audit \\S4 C2 (SOMT $\\subseteq$ SO)"
    bl = {"NM": "NM", "weakPNM": "weak", "strongPNM": "strong"}
    rows = []
    for e in B["table1"]:
        pm = {"cmark": "\\cmark", "xmark": "\\xmark", "???": "???"}[e["paper"]]
        fm = "\\cmark" if e["findings"] == "cmark" else "\\xmark"
        if e["findings"] == "xmark":
            just = thm[e["theorem"]]
        else:
            m = min(e["live_margin_mp"], e["live_margin_qbafpy"])
            wid = e["witness"].replace("_", "\\_")
            fig = fig_number_hint(e["figure"])
            just = f"\\texttt{{{wid}}}; $n={e['n']}$; ${sci(m)}$; Fig.~{fig} (\\texttt{{{e['figure']}}})"
            if e["how"].startswith("Cor"):
                just += "; via Cor.~4.4 (Prop.~3.2(i) applied to that NM figure)"
            if e["witness"].startswith("T1-Fig3fixed"):
                just += "; needs the Fig.~3 label fix"
            if m < 1e-4:
                just += "; \\textbf{margin $<10^{-4}$}"
            bk = e.get("best_known")
            if bk and bk[0] != e["witness"] and bk[1] > 1.5 * m:
                just += f". Best known: \\texttt{{{bk[0]}}}, $n={bk[2]}$, ${sci(bk[1])}$"
        flag = " \\textbf{(was ???)}" if e["resolved"] else (" \\textbf{(disagrees)}" if e["disagree"] else "")
        rows.append(f"{bl[e['block']]} & {e['row']} & {e['sem']} & {pm} & {fm}{flag} & {e['status']} & {just} \\\\ \\hline")
    return rows


def table1_file(B):
    tab = table1_tex(B["table1"])
    rows = justification(B)
    n_res = sum(e["resolved"] for e in B["table1"])
    n_dis = sum(e["disagree"] and not e["resolved"] for e in B["table1"])
    pre = r"""% T3_table1.tex -- written by Claude (task T3, agent B3), 2026-10-02. Generated by nme-nb/claude/t3_b3_latex.py.
% Part (i): paste-ready replacement of the tabular of Table 1 (between the BEGIN/END markers).
% Part (ii): one row per cell (105) with its justification. Compiles standalone (pdflatex T3_table1.tex).
\documentclass[10pt]{article}
\usepackage[a4paper,margin=1.6cm,landscape]{geometry}
\usepackage[dvipsnames]{xcolor}
\usepackage{amsmath,amssymb,longtable,tikz}
\newcommand{\claude}[1]{{\color{orange}{[#1]}}}
\newcommand{\xmark}{%
\tikz[scale=0.23] {
    \draw[line width=0.7,line cap=round] (0,0) to [bend left=6] (1,1);
    \draw[line width=0.7,line cap=round] (0.2,0.95) to [bend right=3] (0.8,0.05);
}}
\newcommand{\cmark}{%
\tikz[scale=0.23] {
    \draw[line width=0.7,line cap=round] (0.25,0) to [bend left=10] (1,1);
    \draw[line width=0.8,line cap=round] (0,0.35) to [bend right=1] (0.23,0);
}}
\begin{document}
\section*{Table 1, completed (T3, agent B3)}
Part (i): the replacement for the paper's Table~1. Orange marks are the former ``???'' cells.
"""
    mid = (f"\n\\section*{{Justification of every cell}}\n{n_res} cells were ``???'' in the snapshot; "
           f"{n_dis} other cells disagree with the findings. "
           "Status: CERTIFIED = witness re-certified live in mpmath (60 digits) and QBAF-Py (margin = the smaller of "
           "the two; weak cells backed by a strong witness are certified for the weak effect at their own points); "
           "PROVED = theorem in the cited findings file. Figure numbers are those of the 2026-10-01 build; "
           "``new'' = a figure proposed in \\texttt{T3\\_B3\\_snippets.tex}. Witness ids refer to "
           "\\texttt{T1\\_witnesses.json}, \\texttt{T2\\_witnesses.json}, \\texttt{T3\\_witnesses.json} and "
           "\\texttt{T3\\_B3\\_witnesses.json}.\n\n"
           "{\\scriptsize\n\\begin{longtable}{|l|l|l|c|l|l|p{13.2cm}|}\n\\hline\n"
           "Block & Row & Sem. & Paper & New & Status & Backing: witness id; $n$ = arguments; margin; figure "
           "(or theorem) \\\\ \\hline\n\\endhead\n")
    return (pre + "%% BEGIN paste-ready tabular (Table 1)\n" + tab + "\n%% END paste-ready tabular\n" + mid
            + "\n".join(rows) + "\n\\end{longtable}\n}\n\\end{document}\n")


def main():
    B = load()
    open(os.path.join(H.FIND, "T3_B3_snippets.tex"), "w", encoding="utf-8").write(snippets(B))
    open(os.path.join(H.FIND, "T3_table1.tex"), "w", encoding="utf-8").write(table1_file(B))


if __name__ == "__main__":
    main()
