"""Apply proposals.tex to a copy of the Overleaf snapshot and build the preview.  [Written by Claude, task T5]

    python apply_proposals.py            # parse, check, write preview/main.tex (no compile)
    python apply_proposals.py --compile  # also run pdflatex/bibtex (MiKTeX) and check the PDF

Anchor rules (see the header of proposals.tex): every anchor must be found exactly once in the
snapshot's main.tex, edits must not overlap, blocks must be in main.tex order, and every part must
carry an orange marking (\\claude{...}, \\textcolor{orange}{...} or \\color{orange}), KC's
\\KC{...}, or a red "TO CHECK" note. The one exception is a deletion in a block of kind "move" (revision R1):
its body is a LaTeX comment starting with "% KC:", and the moved text appears, marked, at its new place.
Any violation aborts with a message. The snapshot itself is never modified.

Revision R2 (clean version): every replaced piece of the authors' text is kept in preview/main.tex as a
LaTeX comment "% OLD (P<k>): ...": for a replaced string, on a comment line after the line that contains it;
for replaced lines, as commented-out lines in front of the new text (not for blocks of kind "move").

Overleaf sync (2026-10-05): KC uploaded preview/main.tex to Overleaf and then edited it there. Blocks of kind
"overleaf" mirror such edits by the authors verbatim: they need no marking and leave no "% OLD" comment. The base
stays the authors' draft of 2026-10-01 (overleaf-snapshot/main.tex); the newest Overleaf download sits in a dated
folder (overleaf-snapshot/<date>/main.tex), and the script reports whether preview/main.tex equals it.

Revision R3 (2026-10-06): a \\label cannot be orange. A part of a block of kind "label" may therefore hold only
"\\label{...} % Claude: <why>", and needs no other marking.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE.parent / "overleaf-snapshot"          # main.tex here: the authors' draft of 2026-10-01 (the base)
OVERLEAF = sorted(SNAPSHOT.glob("20??-??-??*/main.tex"))  # later Overleaf downloads; the newest one is last
PREVIEW = HERE / "preview"
FIGURES = HERE / "figures"
SKIP_IN_SNAPSHOT = {"build", "2026-10-02-2117"}

HEADER = re.compile(r"^%% ---- (P\d+): (.*?)\s+\[status: (.*?)\]\s+source: (.*)$")
LOCATION = re.compile(r'^%% Location: (after|before|replace) (line|lines|text) "(.*?)"'
                      r'(?: (to|following) "(.*?)")?\s*(?:\((.*)\))?\s*$')
MARKS = ("\\claude{", "\\textcolor{orange}", "\\color{orange}", "\\KC{", "\\textcolor{red}{TO CHECK")
LABEL_PART = re.compile(r"\\label\{[^}]+\} *% Claude: .+")   # R3: a part of kind "label" holds only this


class ProposalError(Exception):
    pass


@dataclass
class Part:
    op: str
    target: str
    a: str
    rel: str | None
    b: str | None
    where: str
    body_lines: list = field(default_factory=list)

    @property
    def body(self):
        lines = list(self.body_lines)
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        return "\n".join(lines)


@dataclass
class Block:
    pid: str
    title: str
    status: str
    source: str
    kind: str = ""
    witnesses: list = field(default_factory=list)
    parts: list = field(default_factory=list)


def parse(path):
    blocks, cur, part = [], None, None
    for raw in open(path, encoding="utf-8").read().splitlines():
        m = HEADER.match(raw)
        if m:
            cur = Block(*m.groups())
            blocks.append(cur)
            part = None
            continue
        if cur is None:
            continue
        if raw.startswith("%% Location:"):
            m = LOCATION.match(raw)
            if not m:
                raise ProposalError(f"{cur.pid}: cannot parse location line: {raw}")
            op, target, a, rel, b, where = m.groups()
            if target == "lines" and (op != "replace" or rel != "to"):
                raise ProposalError(f"{cur.pid}: 'lines' needs 'replace ... to ...': {raw}")
            if target == "line" and rel == "to":
                raise ProposalError(f"{cur.pid}: use 'lines' with 'to': {raw}")
            part = Part(op, target, a, rel, b, where or "")
            cur.parts.append(part)
            continue
        if raw.startswith("%% Kind:"):
            cur.kind = raw.split(":", 1)[1].strip()
            continue
        if raw.startswith("%% Witnesses:"):
            ws = raw.split(":", 1)[1].strip()
            cur.witnesses = [] if ws == "none" else [w for w in re.split(r"[,\s]+", ws) if w]
            continue
        if raw.startswith("%%"):
            continue                       # %% Old: and other block comments
        if part is not None:
            part.body_lines.append(raw)
    return blocks


def line_spans(text):
    spans, pos = [], 0
    for ln in text.splitlines(keepends=True):
        spans.append((pos, pos + len(ln), ln))
        pos += len(ln)
    return spans


def unique_line(spans, a, pid):
    hits = [i for i, (_, _, ln) in enumerate(spans) if a in ln]
    if len(hits) != 1:
        raise ProposalError(f"{pid}: line anchor {a!r} found in {len(hits)} lines (must be exactly 1)")
    return hits[0]


def next_line(spans, start, b, pid, inclusive):
    for i in range(start if inclusive else start + 1, len(spans)):
        if b in spans[i][2]:
            return i
    raise ProposalError(f"{pid}: anchor {b!r} not found after line {start + 1}")


def old_comment(pid, old):
    """The replaced text as LaTeX comment lines (R2)."""
    return "".join(f"% OLD ({pid}): {ln}\n" for ln in old.rstrip("\n").split("\n"))


def resolve(part, text, spans, pid, keep_old=True):
    """Return (start, end, replacement, first_line_number, extra) where extra is None or an
    insertion (pos, text) that records replaced text as a comment (R2)."""
    body = part.body
    if part.target == "text":
        n = text.count(part.a)
        if n != 1:
            raise ProposalError(f"{pid}: text anchor {part.a!r} occurs {n} times (must be exactly 1)")
        i = text.index(part.a)
        lineno = text.count("\n", 0, i) + 1
        if "\n" in body:
            raise ProposalError(f"{pid}: inline (text) parts must be one line")
        if part.op == "after":
            return i + len(part.a), i + len(part.a), body, lineno, None
        if part.op == "before":
            return i, i, body, lineno, None
        extra = (spans[lineno - 1][1], old_comment(pid, part.a)) if keep_old else None
        return i, i + len(part.a), body, lineno, extra
    if part.rel == "following":                     # line "A" following "B": B unique, then next A
        i = next_line(spans, unique_line(spans, part.b, pid), part.a, pid, inclusive=False)
    else:
        i = unique_line(spans, part.a, pid)
    if part.target == "lines":
        j = next_line(spans, i, part.b, pid, inclusive=True)
        old = text[spans[i][0]:spans[j][1]]
        return spans[i][0], spans[j][1], (old_comment(pid, old) if keep_old else "") + body + "\n", i + 1, None
    start, end, ln = spans[i]
    if part.op == "before":
        return start, start, body + "\n", i + 1, None
    if not ln.endswith("\n"):
        raise ProposalError(f"{pid}: anchor line {i + 1} is the last line without a newline")
    if part.op == "after":
        return end, end, body + "\n", i + 1, None
    return start, end, (old_comment(pid, ln) if keep_old else "") + body + "\n", i + 1, None  # replace line


def build(blocks, text):
    spans = line_spans(text)
    edits, last_pos, report = [], -1, []
    for k, blk in enumerate(blocks):
        if not blk.parts:
            raise ProposalError(f"{blk.pid}: no location")
        first = None
        for j, part in enumerate(blk.parts):
            if not part.body.strip():
                raise ProposalError(f"{blk.pid} part {j + 1}: empty body")
            moved = blk.kind.startswith("move") and all(ln.startswith(("% KC:", "% OLD (")) for ln in part.body.splitlines())
            authors = blk.kind.startswith("overleaf")      # an edit the authors made in Overleaf, mirrored verbatim
            label = blk.kind.startswith("label") and LABEL_PART.fullmatch(part.body.strip())   # R3: invisible \label
            if not moved and not authors and not label and not any(mk in part.body for mk in MARKS):
                raise ProposalError(f"{blk.pid} part {j + 1}: no orange marking")
            keep_old = not blk.kind.startswith(("move", "overleaf"))
            s, e, rep, lineno, extra = resolve(part, text, spans, blk.pid, keep_old=keep_old)
            edits.append((s, e, rep, k, j, blk.pid))
            if extra is not None:                    # comment line with the replaced string, after its line
                edits.append((extra[0], extra[0], extra[1], k, j + 0.5, blk.pid))
            if first is None:
                first = s
            report.append({"id": blk.pid, "part": j + 1, "op": f"{part.op} {part.target}",
                           "main_tex_line": lineno, "where": part.where})
        if first < last_pos:
            raise ProposalError(f"{blk.pid}: block is out of main.tex order")
        last_pos = first
    edits.sort(key=lambda x: (x[0], x[1] > x[0], x[3], x[4]))   # at one position, insertions first
    for (s1, e1, _, _, _, p1), (s2, e2, _, _, _, p2) in zip(edits, edits[1:]):
        if e1 > s2:
            raise ProposalError(f"edits of {p1} and {p2} overlap")
    out = text
    for s, e, rep, *_ in reversed(edits):
        out = out[:s] + rep + out[e:]
    return out, report


def copy_snapshot():
    if PREVIEW.exists():
        for p in PREVIEW.iterdir():
            if p.name in {".gitignore"}:
                continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    PREVIEW.mkdir(exist_ok=True)
    for p in SNAPSHOT.iterdir():
        if p.name in SKIP_IN_SNAPSHOT or p.is_dir():
            continue
        shutil.copy2(p, PREVIEW / p.name)
    for p in FIGURES.glob("*.pdf"):
        shutil.copy2(p, PREVIEW / p.name)


def run(cmd):
    r = subprocess.run(cmd, cwd=PREVIEW, capture_output=True, text=True, encoding="latin-1")
    return r.returncode, r.stdout


def compile_preview():
    latex = ["pdflatex", "-interaction=nonstopmode", "-jobname=main",
             r"\PassOptionsToPackage{dvipsnames}{xcolor}\input{main}"]
    logs = []
    for cmd in (latex, ["bibtex", "main"], latex, latex):
        rc, out = run(cmd)
        logs.append((" ".join(cmd[:1]), rc))
    log = open(PREVIEW / "main.log", encoding="latin-1").read()
    errors = []
    lines = log.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("! "):
            ctx = next((l for l in lines[i + 1:i + 6] if l.startswith("l.")), "")
            errors.append(f"{ln}  [{ctx.strip()}]")
    undefined = sorted(set(re.findall(r"Reference `([^']+)' on page \d+ undefined", log)))
    multiply = sorted(set(re.findall(r"Label `([^']+)' multiply defined", log)))
    pages = re.search(r"Output written on main\.pdf \((\d+) pages", log)
    return {"passes": logs, "errors": errors, "undefined_refs": undefined, "multiply_defined": multiply,
            "pages": int(pages.group(1)) if pages else None}


BREAK = re.compile(r"\$[^$]*\$|\\[A-Za-z]+\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})?|[{}\[\]~`'\"]|\\.")


def probe(body):
    """The first run of five consecutive plain words in the first orange span (to find in the PDF)."""
    i = body.find("\\claude{")
    if i >= 0:
        seg = body[i + len("\\claude{"):]
        if seg.startswith("Claude}"):                       # caption prefix: probe the caption text
            seg = seg[len("Claude}"):]
        for chunk in BREAK.split(seg[:1500]):               # text between LaTeX commands, math, quotes
            words = re.findall(r"[A-Za-z][A-Za-z\-]*", chunk)
            if len(words) >= 5 and re.fullmatch(r"[\sA-Za-z\-,;:.()]*", chunk):
                return " ".join(words[:5])
        return None
    m = re.search(r"\\textcolor\{orange\}\{([0-9.]+)\}", body)
    return m.group(1) if m else None


def squash(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def check_pdf(blocks):
    txt = subprocess.run(["pdftotext", str(PREVIEW / "main.pdf"), "-"], capture_output=True,
                         text=True, encoding="utf-8", errors="replace").stdout
    flat = squash(txt)
    rows = []
    for blk in blocks:
        for j, part in enumerate(blk.parts):
            p = probe(part.body)
            rows.append({"id": blk.pid, "part": j + 1, "probe": p,
                         "found": None if p is None else squash(p) in flat})
    return rows, txt.count("[Claude]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--compile", action="store_true")
    args = ap.parse_args()
    blocks = parse(HERE / "proposals.tex")
    text = open(SNAPSHOT / "main.tex", encoding="utf-8").read()
    try:
        out, report = build(blocks, text)
    except ProposalError as e:
        sys.exit(f"ERROR: {e}")
    copy_snapshot()
    open(PREVIEW / "main.tex", "w", encoding="utf-8", newline="\n").write(out)
    result = {"blocks": len(blocks), "parts": sum(len(b.parts) for b in blocks), "edits": report,
              "witness_ids": sorted({w for b in blocks for w in b.witnesses})}
    print(f"{result['blocks']} blocks, {result['parts']} parts applied -> {PREVIEW / 'main.tex'}")
    if OVERLEAF:
        now = OVERLEAF[-1].read_text(encoding="utf-8").replace("\r\n", "\n")
        same = now == out
        a, b = now.split("\n"), out.split("\n")
        diff = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))
        result["overleaf"] = {"download": str(OVERLEAF[-1].relative_to(HERE.parent)), "identical": same,
                              "differing_lines_approx": diff}
        print(f"preview/main.tex vs Overleaf ({OVERLEAF[-1].parent.name}): "
              + ("identical" if same else f"DIFFERENT (about {diff} lines)"))
    if args.compile:
        c = compile_preview()
        result["compile"] = c
        print("pages:", c["pages"], "| errors:", len(c["errors"]), "| undefined refs:", c["undefined_refs"],
              "| multiply defined:", c["multiply_defined"])
        for e in c["errors"]:
            print("  ", e)
        rows, n_claude = check_pdf(blocks)
        result["pdf_probes"] = rows
        result["claude_caption_prefixes_in_pdf"] = n_claude
        missing = [r for r in rows if r["found"] is False]
        print(f"orange spans probed in the PDF text: {sum(r['found'] is True for r in rows)} found, "
              f"{len(missing)} missing, {sum(r['found'] is None for r in rows)} not probed; "
              f"[Claude] caption prefixes: {n_claude}")
        for r in missing:
            print("   missing:", r)
    json.dump(result, open(HERE / "apply_report.json", "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
