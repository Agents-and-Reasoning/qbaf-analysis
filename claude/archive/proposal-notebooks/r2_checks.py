"""R2: checks behind the clean version of nme-supp/proposals (KC's decisions of 2026-10-05).  [Written by Claude, revision R2]

R2 applies the proposals in place (old text kept as "% OLD (P<k>): ..." comments in preview/main.tex), fixes
R(x) as the set of outgoing edges, merges KC's red TO CHECK notes into one, and adds small fixes to the draft.
Checked here:
1. marking: every difference between the Overleaf snapshot and preview/main.tex is inside an orange span, a
   \\KC span, a red TO CHECK note or a figure whose caption starts with \\claude{Claude}, or is a comment; and
   every piece of the snapshot that the preview drops is kept in an "% OLD" comment (or, for KC's move, in a
   \\KC span); the snapshot here is the authors' draft of 2026-10-01, the base of all blocks; the authors' own
   edits in Overleaf (block P51, kind "overleaf", Overleaf sync of 2026-10-05) are counted apart and not checked;
2. the effect sizes now quoted in the captions of the draft's Figures 9 and 10 (EB, EBT, attack-only);
3. the example of Proposition `incoming-R`(ii) (P48: CE1 of findings/T2_C2.md sec. 6.3), with its own
   mpmath code, and its record T2C2-CE1 with nmelib/QBAF-Py;
4. every witness cited in proposals.tex exists and certifies (t6_worker_checks.check_cited: the T6 critic's
   exact/interval code and nmelib, mpmath + QBAF-Py);
5. (Overleaf sync) preview/main.tex equals the newest Overleaf download, overleaf-snapshot/<date>/main.tex.

R3 (2026-10-06): in check 1, a \\label that Claude added counts as marked if its line carries a "% Claude:" comment
(a label cannot be orange; block P53). Until R3 is made in Overleaf, check 5 reports a difference.

Run:  python r2_checks.py   (writes nme-supp/findings/R2_checks.json)
"""
from __future__ import annotations

import difflib
import json
import re
from pathlib import Path

import mpmath as mp
import numpy as np

from nmelib import QBAG, qbafpy_fs

HERE = Path(__file__).resolve().parent
SUPP = HERE / "supp"
SNAP = SUPP / "overleaf-snapshot" / "main.tex"
PREV = SUPP / "proposals" / "preview" / "main.tex"
FIND = SUPP / "findings"

MARKS = [r"\claude{", r"\textcolor{orange}{", r"{\color{orange}", r"\KC{", r"\textcolor{red}{TO CHECK"]


# ------------------------------------------------------------------ 1. marking
def close(s, i):
    """s[i] == '{' (unescaped): index after the matching '}'; escaped braces \\{ \\} are skipped."""
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    raise ValueError(f"unbalanced brace at {i}")


def strip_comments(s):
    """Drop full-line comments and trailing comments (unescaped %); keep line structure otherwise."""
    out = []
    for ln in s.split("\n"):
        if ln.lstrip().startswith("%"):
            continue
        m = re.search(r"(?<!\\)%", ln)
        out.append(ln[:m.start()] if m else ln)
    return "\n".join(out)


def marked_mask(s):
    """Boolean array: character inside a marked span."""
    mask = np.zeros(len(s), dtype=bool)
    for mk in MARKS:
        off = mk.index("{TO") if "TO CHECK" in mk else (0 if mk[0] == "{" else len(mk) - 1)  # the brace of the content
        for m in re.finditer(re.escape(mk), s):
            mask[m.start():close(s, m.start() + off)] = True
    for env in ("figure", "table"):                                    # floats captioned \claude{Claude}
        for m in re.finditer(r"\\begin\{%s\}" % env, s):
            e = s.index(r"\end{%s}" % env, m.start()) + len(r"\end{%s}" % env)
            if r"\caption{\claude{Claude}" in s[m.start():e]:
                mask[m.start():e] = True
    for m in re.finditer(re.escape(r"\footnote{\claude{"), s):        # a footnote that holds only Claude's text
        mask[m.start():close(s, m.start() + len(r"\footnote"))] = True
    return mask


STRUCTURAL = set("{}$\\.,;")          # lone braces etc.: artefacts of the character alignment around marked spans


def authors_edits():
    """Blocks of kind "overleaf" in proposals.tex (Overleaf sync, 2026-10-05): edits the authors made in Overleaf,
    mirrored verbatim. Returns their new texts and the draft's texts they replace."""
    import sys
    sys.path.insert(0, str(SUPP / "proposals"))
    from apply_proposals import parse
    parts = [p for b in parse(SUPP / "proposals" / "proposals.tex") if b.kind.startswith("overleaf") for p in b.parts]
    return [strip_comments(p.body).strip() for p in parts], [p.a for p in parts]


def check_marking():
    old_raw, new_raw = SNAP.read_text(encoding="utf-8"), PREV.read_text(encoding="utf-8")
    old_comments = " ".join(ln.split(":", 1)[1] for ln in new_raw.split("\n") if ln.startswith("% OLD (P"))
    norm = lambda x: re.sub(r"\s+", " ", x).strip()
    old_comments = norm(old_comments)
    old, new = strip_comments(old_raw), strip_comments(new_raw)
    mask = marked_mask(new)
    # R3: a \label that Claude added carries a "% Claude:" comment on its line (it cannot be orange)
    claude_labels = re.findall(r"(\\label\{[^}]+\}) *% Claude: ", new_raw)
    for lab in claude_labels:
        assert new.count(lab) == 1, lab
        mask[new.index(lab):new.index(lab) + len(lab)] = True
    kc_text = norm(" ".join(new[m.start():close(new, m.end() - 1)] for m in re.finditer(r"\\KC\{", new)))
    # the authors' own edits in Overleaf (block P51) need no marking: where they sit in the preview and in the draft
    bodies, anchors = authors_edits()
    by_authors_new, by_authors_old = np.zeros(len(new), dtype=bool), np.zeros(len(old), dtype=bool)
    for b in bodies:
        assert new.count(b) == 1, b
        by_authors_new[new.index(b):new.index(b) + len(b)] = True
    for a in anchors:
        assert old.count(a) == 1, a
        by_authors_old[old.index(a):old.index(a) + len(a)] = True
    def authors_chunk(s, span, lo, hi):
        """The chunk overlaps an edit of the authors, and outside it holds only whitespace and alignment artefacts."""
        rest = "".join(s[k] for k in range(lo, hi) if not span[k] and not s[k].isspace())
        return span[lo:hi].any() and set(rest) <= STRUCTURAL

    unmarked, lost, n_ins, n_del, n_authors = [], [], 0, 0, 0
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        ins, dele = new[j1:j2], old[i1:i2]
        if ins.strip():
            if authors_chunk(new, by_authors_new, j1, j2):
                n_authors += 1
                continue
            n_ins += 1
            bad = "".join(new[k] for k in range(j1, j2) if not mask[k] and not new[k].isspace())
            if bad and not set(bad) <= STRUCTURAL:
                unmarked.append({"at": j1, "unmarked chars": bad, "text": new[max(0, j1 - 40):j2 + 40]})
        if dele.strip():
            if authors_chunk(old, by_authors_old, i1, i2):
                n_authors += 1
                continue
            n_del += 1
            d = norm(dele)
            if d not in old_comments and d not in kc_text:
                lost.append({"at": i1, "deleted": dele, "context": old[max(0, i1 - 40):i2 + 40]})
    return {"inserted chunks": n_ins, "deleted chunks": n_del, "unmarked insertions": len(unmarked),
            "deletions not kept in an OLD comment": len(lost),
            "labels added by Claude (with a % Claude: comment, R3)": claude_labels, "OLD comment lines":
            sum(ln.startswith("% OLD (P") for ln in new_raw.split("\n")),
            "chunks inside the authors' own Overleaf edits (P51, not checked)": n_authors,
            "unmarked": unmarked[:20], "lost": lost[:20]}


def check_overleaf():
    """preview/main.tex equals the newest Overleaf download, overleaf-snapshot/<date>/main.tex (Overleaf sync)."""
    downloads = sorted((SUPP / "overleaf-snapshot").glob("20??-??-??*/main.tex"))
    if not downloads:
        return {"download": None}
    now = downloads[-1].read_text(encoding="utf-8").replace("\r\n", "\n")
    return {"download": downloads[-1].relative_to(SUPP).as_posix(),
            "identical to preview/main.tex": now == PREV.read_text(encoding="utf-8").replace("\r\n", "\n")}


# ------------------------------------------------------------------ 2. Figures 9 and 10 of the draft
FIG9 = QBAG({"x": "0.5", "a": "0.015", "b": "0.015", "d": "0.5", "c": "0.5", "t": "0.5"},
            att=[("a", "t"), ("b", "t"), ("c", "t"), ("d", "c"), ("x", "a"), ("x", "b"), ("x", "d")])
FIG10 = QBAG({"x": "0.5", "b": "0.55", "a": "0.5", "c": "0.6", "t": "0.5"},
             att=[("a", "c"), ("b", "a"), ("b", "t"), ("c", "t"), ("x", "b"), ("x", "a")])


def rise_fall(y):
    return float(np.max(y - np.minimum.accumulate(y))), float(np.max(np.maximum.accumulate(y) - y))


def check_figs_9_10():
    xs = np.linspace(0, 1, 200001)
    out = {}
    for name, G, sem, printed in [("Fig 9 (EB)", FIG9, "EulerBased", (1.7e-4, 1.6e-4)),
                                  ("Fig 10 (EBT)", FIG10, "EulerBasedTop", (1.3e-3, 1.0e-3))]:
        y = G.sweep(sem, "x", xs)["t"]
        rise, fall = rise_fall(y)
        k = int(np.argmax(y))
        assert float(np.argmin(y[:k + 1])) == 0.0 and k < len(xs) - 1     # rise from s = 0, fall to s = 1
        peak = float(xs[k])
        # the three points again in mpmath (60 digits) and QBAF-Py
        mpv = [G.fs_mp(sem, "x", s)["t"] for s in ("0", repr(peak), "1")]
        lib = [qbafpy_fs(G, sem, "x", s)["t"] for s in (0.0, peak, 1.0)]
        out[name] = {"peak at s": peak, "rise (grid)": rise, "fall (grid)": fall,
                     "rise, fall (mpmath at 0, peak, 1)": (float(mpv[1] - mpv[0]), float(mpv[1] - mpv[2])),
                     "rise, fall (QBAF-Py)": (lib[1] - lib[0], lib[1] - lib[2]),
                     "printed": printed,
                     "printed values are the rounded rise and fall": (f"{rise:.1e}" == f"{printed[0]:.1e}"
                                                                      and f"{fall:.1e}" == f"{printed[1]:.1e}")}
    return out


# ------------------------------------------------------------------ 3. Proposition incoming-R (ii)
def euler(w, a):
    return 1 - (1 - w * w) / (1 + w * mp.e ** a)


def ce1_fs_t(s):
    """x and y support t, tau(y) = 1, tau(t) = 1/2; aggregate N - 2 max(0, N - 1)^2 (N = supports - attacks)."""
    s = mp.mpf(s)
    fx = euler(s, 0)                   # sources keep their IS
    fy = euler(mp.mpf(1), 0)
    N = fx + fy
    agg = N - 2 * max(mp.mpf(0), N - 1) ** 2
    return fx, fy, agg, euler(mp.mpf("0.5"), agg)


def check_incoming_R():
    with mp.workdps(60):
        vals = {s: ce1_fs_t(s) for s in ("0", "0.25", "1")}
        sources_keep = all(abs(euler(mp.mpf(w), 0) - mp.mpf(w)) < mp.mpf(10) ** -50 for w in ("0", "0.3", "0.7", "1"))
        grid = [mp.mpf(k) / 400 for k in range(401)]
        aggs = [ce1_fs_t(s)[2] for s in grid]
        poly_ok = max(abs(a - (1 + s - 2 * s * s)) for a, s in zip(aggs, grid)) < mp.mpf(10) ** -50
        incr = all(aggs[k + 1] > aggs[k] for k in range(100))           # [0, 1/4]
        decr = all(aggs[k + 1] < aggs[k] for k in range(100, 400))      # [1/4, 1]
        w_monotone = all(euler(mp.mpf(k + 1) / 50, a) >= euler(mp.mpf(k) / 50, a)
                         for k in range(50) for a in (mp.mpf(-3), mp.mpf(0), mp.mpf("1.125"), mp.mpf(3)))
    rec = next(r for f in sorted(FIND.glob("T2_witnesses.json")) for r in json.load(open(f, encoding="utf-8"))
               if r["id"] == "T2C2-CE1")
    fs = {s: float(v[3]) for s, v in vals.items()}
    return {"FS of t at s = 0, 1/4, 1": fs, "printed 0.682, 0.705, 0.5": [round(fs["0"], 3), round(fs["0.25"], 3),
                                                                          round(fs["1"], 3)] == [0.682, 0.705, 0.5],
            "aggregate of t = 1 + s - 2 s^2 (401 points)": poly_ok, "aggregate increasing on [0, 1/4]": incr,
            "aggregate decreasing on [1/4, 1]": decr, "sources keep their IS": sources_keep,
            "Euler influence non-decreasing in the IS (grid)": w_monotone,
            "violates monotonicity with outgoing R ((iv): raising tau(x) from 1/4 to 1 lowers FS of t)": fs["1"] < fs["0.25"],
            "record T2C2-CE1": {k: rec.get(k) for k in ("points", "margin_mp", "margin_qbafpy", "topology")}}


# ------------------------------------------------------------------ 4. cited witnesses
def check_cited():
    import t6_worker_checks as w
    res = w.check_cited()
    return {k: v for k, v in res.items() if k != "rows"}


CHECKS = [("marking", check_marking), ("figs_9_10", check_figs_9_10), ("incoming_R", check_incoming_R),
          ("cited_witnesses", check_cited), ("overleaf", check_overleaf)]

if __name__ == "__main__":
    out = {}
    for name, fn in CHECKS:
        out[name] = fn()
        print(name, json.dumps({k: v for k, v in out[name].items() if k not in ("unmarked", "lost")}, default=str)[:600])
    json.dump(out, open(FIND / "R2_checks.json", "w", encoding="utf-8"), indent=1, default=str)
