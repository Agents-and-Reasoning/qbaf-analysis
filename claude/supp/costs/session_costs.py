"""Cost log for the Claude Code sessions behind the NME paper work.

Reads the Claude Code transcripts of the Research workspace
(~/.claude/projects/C--Users-kcyra-Desktop-git-Research/<session>.jsonl and
<session>/subagents/agent-*.jsonl) and writes, next to this script:

  calls.csv     one row per model call (tokens only, no conversation content)
  sessions.csv  one row per session, with Claude Code's own cost record ("cost-state")
  agents.csv    one row per session x agent (orchestrator = "main")
  COSTS.md      the summary, regenerated from the three CSVs

Run it at the end of every session (it is cheap and idempotent):
  .venv/Scripts/python nme-supp/costs/session_costs.py

Claude Code deletes transcripts after `cleanupPeriodDays` (default 30). Rows of sessions whose
transcript is gone are kept from the previous CSVs, so the log survives the cleanup.
Session labels live in sessions_labels.json; unlabelled sessions are flagged in COSTS.md.

Costs are Anthropic API list prices (USD), as Claude Code computes them, not the amount billed
under a subscription plan. See "Method" in COSTS.md.
"""
import csv
import glob
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.expanduser("~/.claude/projects/C--Users-kcyra-Desktop-git-Research")

# USD per million tokens (Anthropic list prices; checked 2026-10-02 against Claude Code's own
# cost-state records, which they reproduce to the cent).
PRICES = {
    "claude-opus-5-5": dict(input=4.00, output=20.00, cw5m=5.00, cw1h=8.00, cr=0.20),
    "claude-opus-5": dict(input=5.00, output=25.00, cw5m=6.25, cw1h=10.00, cr=0.50),
    "claude-haiku-4-5-20251001": dict(input=1.00, output=5.00, cw5m=1.25, cw1h=2.00, cr=0.10),
}
FAST_MULTIPLIER = 2.0          # fast mode: 2x standard price
WEB_SEARCH_USD = 10.0 / 1000   # per search request

CALL_FIELDS = ["session", "agent", "msg_id", "time", "model", "effort", "speed", "final_usage",
               "input", "cache_write_5m", "cache_write_1h", "cache_read", "output", "thinking",
               "web_search", "web_fetch", "visible_out_chars"]
SESSION_FIELDS = ["session", "task", "label", "start", "end", "wall_h", "api_h", "status",
                  "reported_cost_usd", "lines_added", "lines_removed", "model_usage"]
AGENT_FIELDS = ["session", "task", "agent", "description", "model", "effort", "calls", "input",
                "cache_write", "cache_read", "output", "output_estimated", "cost_usd"]


def price(model, speed, inp=0, cw5m=0, cw1h=0, cr=0, out=0, web_search=0):
    p = PRICES.get(model)
    if p is None:
        return None
    mult = FAST_MULTIPLIER if speed == "fast" else 1.0
    usd = (inp * p["input"] + cw5m * p["cw5m"] + cw1h * p["cw1h"] + cr * p["cr"]
           + out * p["output"]) / 1e6
    return usd * mult + web_search * WEB_SEARCH_USD


def read_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def parse_calls(path, session, agent):
    """One record per API message id. Streaming writes one line per content block; only the
    last block of a message carries the final usage (the one with "iterations"). Subagent
    transcripts often lack it, so their output_tokens are partial: flagged final_usage=0."""
    recs = {}
    for d in read_jsonl(path):
        if d.get("type") != "assistant" or not isinstance(d.get("message"), dict):
            continue
        m = d["message"]
        u = m.get("usage")
        if not u or m.get("model") in (None, "<synthetic>"):
            continue
        mid = m.get("id") or d.get("uuid")
        r = recs.get(mid)
        if r is None:
            r = recs[mid] = dict(session=session, agent=agent, msg_id=mid,
                                 time=d.get("timestamp", ""), model=m.get("model"),
                                 effort=d.get("effort") or "", speed="", final_usage=0,
                                 visible_out_chars=0)
        for block in m.get("content") or []:
            if block.get("type") == "text":
                r["visible_out_chars"] += len(block.get("text", ""))
            elif block.get("type") == "tool_use":
                r["visible_out_chars"] += len(json.dumps(block.get("input", {})))
        final = "iterations" in u
        if final or not r["final_usage"]:
            cc = u.get("cache_creation") or {}
            st = u.get("server_tool_use") or {}
            cw_total = u.get("cache_creation_input_tokens", 0) or 0
            cw1h = cc.get("ephemeral_1h_input_tokens", 0) or 0
            cw5m = cc.get("ephemeral_5m_input_tokens", cw_total - cw1h) or 0
            r.update(speed=u.get("speed") or "", final_usage=int(final),
                     input=u.get("input_tokens", 0) or 0, cache_write_5m=cw5m,
                     cache_write_1h=cw1h, cache_read=u.get("cache_read_input_tokens", 0) or 0,
                     output=max(u.get("output_tokens", 0) or 0, r.get("output", 0)),
                     thinking=(u.get("output_tokens_details") or {}).get("thinking_tokens", 0) or 0,
                     web_search=st.get("web_search_requests", 0) or 0,
                     web_fetch=st.get("web_fetch_requests", 0) or 0)
    return list(recs.values())


def parse_session(path):
    """Session-level facts: time span and Claude Code's last cost-state record."""
    first = last = None
    cost_state = None
    for d in read_jsonl(path):
        ts = d.get("timestamp")
        if ts:
            first = first or ts
            last = ts
        if d.get("type") == "cost-state":
            cost_state = d
    return first, last, cost_state


def load_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def hours(ms):
    return round(num(ms) / 3.6e6, 2)


def main():
    labels = json.load(open(os.path.join(HERE, "sessions_labels.json"), encoding="utf-8"))
    agent_desc = {}

    fresh_calls, fresh_sessions = [], {}
    for path in sorted(glob.glob(os.path.join(PROJECT_DIR, "*.jsonl"))):
        sid = os.path.basename(path)[:-6]
        first, last, cs = parse_session(path)
        calls = parse_calls(path, sid, "main")
        for sub in sorted(glob.glob(os.path.join(PROJECT_DIR, sid, "subagents", "agent-*.jsonl"))):
            aid = os.path.basename(sub)[:-6]
            meta_path = sub[:-6] + ".meta.json"
            if os.path.exists(meta_path):
                meta = json.load(open(meta_path, encoding="utf-8"))
                agent_desc[(sid, aid)] = f'{meta.get("agentType", "")}: {meta.get("description", "")}'
            calls += parse_calls(sub, sid, aid)
            for d in read_jsonl(sub):
                if d.get("timestamp"):
                    last = max(last or "", d["timestamp"])
        if not calls:
            continue
        fresh_calls += calls
        lab = labels.get(sid, {})
        row = dict(session=sid, task=lab.get("task", "?"), label=lab.get("label", "(unlabelled)"),
                   start=first or "", end=last or "", status="in progress (no cost-state yet)")
        if cs:
            row.update(status="closed", reported_cost_usd=round(cs.get("totalCostUSD", 0), 4),
                       wall_h=hours(cs.get("totalDuration")), api_h=hours(cs.get("totalAPIDuration")),
                       lines_added=cs.get("totalLinesAdded", ""),
                       lines_removed=cs.get("totalLinesRemoved", ""),
                       model_usage=json.dumps(cs.get("modelUsage", {}), sort_keys=True))
        fresh_sessions[sid] = row

    # Merge with the stored CSVs: fresh rows win, rows of deleted transcripts are kept.
    calls_path = os.path.join(HERE, "calls.csv")
    sessions_path = os.path.join(HERE, "sessions.csv")
    agents_path = os.path.join(HERE, "agents.csv")
    fresh_sids = set(fresh_sessions)
    calls = [r for r in load_csv(calls_path) if r["session"] not in fresh_sids] + fresh_calls
    sessions = {r["session"]: r for r in load_csv(sessions_path)}
    sessions.update(fresh_sessions)
    for r in load_csv(agents_path):  # keep agent descriptions of deleted transcripts
        agent_desc.setdefault((r["session"], r["agent"]), r["description"])
    for sid, r in sessions.items():  # labels may have been edited since the last run
        if sid in labels:
            r["task"], r["label"] = labels[sid].get("task", "?"), labels[sid].get("label", "")
    calls.sort(key=lambda r: (r["time"], r["session"], r["agent"]))
    write_csv(calls_path, CALL_FIELDS, calls)

    # Per agent. Output tokens of calls without final usage are unknown; the session's total
    # output per model is known from cost-state, so the residual is spread over those calls in
    # proportion to the visible output they produced (text + tool inputs). Marked as estimated.
    by_session = defaultdict(list)
    for r in calls:
        by_session[r["session"]].append(r)
    agents = []
    for sid, rows in by_session.items():
        srow = sessions.get(sid, {})
        mu = json.loads(srow.get("model_usage") or "{}")
        est_out = {}
        for model in {r["model"] for r in rows}:
            mrows = [r for r in rows if r["model"] == model]
            partial = [r for r in mrows if not int(num(r["final_usage"]))]
            if not partial:
                continue
            known = sum(num(r["output"]) for r in mrows if int(num(r["final_usage"])))
            reported = num(mu.get(model, {}).get("outputTokens"))
            floor = sum(num(r["output"]) for r in partial)
            residual = max(reported - known, floor) if mu else floor
            chars = sum(num(r["visible_out_chars"]) for r in partial) or 1.0
            for r in partial:
                est_out[r["msg_id"]] = residual * num(r["visible_out_chars"]) / chars
        groups = defaultdict(list)
        for r in rows:
            groups[(r["agent"], r["model"])].append(r)
        for (aid, model), grp in sorted(groups.items()):
            out_exact = sum(num(r["output"]) for r in grp if r["msg_id"] not in est_out)
            out_est = sum(est_out.get(r["msg_id"], 0) for r in grp)
            cost = sum(price(r["model"], r["speed"], num(r["input"]), num(r["cache_write_5m"]),
                             num(r["cache_write_1h"]), num(r["cache_read"]),
                             est_out.get(r["msg_id"], num(r["output"])), num(r["web_search"])) or 0
                       for r in grp)
            efforts = sorted({r["effort"] for r in grp if r["effort"]})
            agents.append(dict(
                session=sid, task=srow.get("task", "?"), agent=aid, model=model,
                description="orchestrator" if aid == "main" else agent_desc.get((sid, aid), ""),
                effort="/".join(efforts), calls=len(grp), input=int(sum(num(r["input"]) for r in grp)),
                cache_write=int(sum(num(r["cache_write_5m"]) + num(r["cache_write_1h"]) for r in grp)),
                cache_read=int(sum(num(r["cache_read"]) for r in grp)),
                output=int(round(out_exact + out_est)), output_estimated=int(round(out_est)),
                cost_usd=round(cost, 4)))
        # Claude Code's small-model calls (titles, summaries, fetch processing) are only in cost-state.
        for model, u in mu.items():
            if model not in {r["model"] for r in rows}:
                agents.append(dict(session=sid, task=srow.get("task", "?"), agent="(background)",
                                   model=model, description="Claude Code background calls", effort="",
                                   calls="", input=u.get("inputTokens", 0),
                                   cache_write=u.get("cacheCreationInputTokens", 0),
                                   cache_read=u.get("cacheReadInputTokens", 0),
                                   output=u.get("outputTokens", 0), output_estimated=0,
                                   cost_usd=round(u.get("costUSD", 0), 4)))
        tally = sum(a["cost_usd"] for a in agents if a["session"] == sid)
        srow["transcript_cost_usd"] = round(tally, 4)
        # Calls Claude Code counts in cost-state but does not write to any transcript. On
        # 2026-10-02 the gap was input-side only (cache reads, 5-minute cache writes) and grew
        # with the number of background agents.
        gap = num(srow.get("reported_cost_usd")) - tally
        if srow.get("reported_cost_usd") not in (None, "") and gap > 0.005:
            agents.append(dict(session=sid, task=srow.get("task", "?"), agent="(not in transcripts)",
                               model="", description="side calls not in the transcripts",
                               effort="", calls="", input="", cache_write="", cache_read="",
                               output="", output_estimated=0, cost_usd=round(gap, 4)))
    write_csv(agents_path, AGENT_FIELDS, agents)

    srows = sorted(sessions.values(), key=lambda r: r["start"])
    write_csv(sessions_path, SESSION_FIELDS + ["transcript_cost_usd"], srows)
    write_report(srows, agents)
    total = sum(num(r.get("reported_cost_usd")) or num(r.get("transcript_cost_usd")) for r in srows)
    print(f"{len(srows)} sessions, {len(calls)} calls, total ${total:,.2f} -> {HERE}")


def write_report(srows, agents):
    def cost(r):
        rep = r.get("reported_cost_usd")
        return num(rep) if rep not in (None, "") else num(r.get("transcript_cost_usd"))

    def tok(n):
        n = num(n)
        return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else f"{n:.0f}"

    by_task = defaultdict(float)
    for r in srows:
        by_task[r["task"]] += cost(r)
    total = sum(by_task.values())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    L = ["# Compute costs of the Claude sessions (NME paper)", "",
         f"Generated by `costs/session_costs.py` on {now}. Do not edit by hand; edit "
         "`sessions_labels.json` and re-run.", "",
         f"**Total so far: ${total:,.2f}** (Anthropic API list prices, USD), "
         f"{len(srows)} Claude Code sessions.", "",
         "## By task", "", "| Task | Cost (USD) | Share |", "|---|---:|---:|"]
    for t in sorted(by_task, key=lambda t: (t != "S0", t)):
        L.append(f"| {t} | {by_task[t]:,.2f} | {100 * by_task[t] / total:.0f}% |")
    L += ["", "S0 = the earlier supplementary results (2026-09-20) that produced "
          "`nonmonotonic_semantics.tex`; T0–T6 as in `plan/README.md`.", "",
          "## By session", "",
          "| Start (UTC) | Task | Session | What | Model | Wall h | API h | Cost (USD) | Status |",
          "|---|---|---|---|---|---:|---:|---:|---|"]
    for r in srows:
        mu = json.loads(r.get("model_usage") or "{}")
        models = sorted({a["model"] for a in agents if a["session"] == r["session"]
                         and a["agent"] != "(background)"}) or sorted(mu)
        L.append(f'| {r["start"][:16].replace("T", " ")} | {r["task"]} | `{r["session"][:8]}` | '
                 f'{r["label"]} | {", ".join(models)} | {r.get("wall_h", "")} | {r.get("api_h", "")} | '
                 f'{cost(r):,.2f} | {r["status"]} |')
    L += ["", "## By agent", "",
          "Output tokens marked * are partly estimated (see Method).", "",
          "| Session | Task | Agent | Effort | Calls | Input + cache write | Cache read | Output | Cost (USD) |",
          "|---|---|---|---|---:|---:|---:|---:|---:|"]
    order = {r["session"]: i for i, r in enumerate(srows)}
    rank = {"main": 0, "(background)": 2, "(not in transcripts)": 3}
    for a in sorted(agents, key=lambda a: (order.get(a["session"], 0), rank.get(a["agent"], 1))):
        if a["agent"] == "(not in transcripts)":
            L.append(f'| `{a["session"][:8]}` | {a["task"]} | side calls not in the transcripts | | | | | | '
                     f'{num(a["cost_usd"]):,.2f} |')
            continue
        desc = a["description"] if a["agent"] in ("main", "(background)") else a["description"].split(": ", 1)[-1]
        star = "*" if num(a["output_estimated"]) > 0 else ""
        L.append(f'| `{a["session"][:8]}` | {a["task"]} | {desc} ({a["model"]}) | {a["effort"]} | '
                 f'{a["calls"]} | {tok(num(a["input"]) + num(a["cache_write"]))} | {tok(a["cache_read"])} | '
                 f'{tok(a["output"])}{star} | {num(a["cost_usd"]):,.2f} |')
    unl = [r["session"] for r in srows if r["label"] == "(unlabelled)"]
    if unl:
        L += ["", "**Unlabelled sessions** (add them to `sessions_labels.json`): "
              + ", ".join(f"`{s}`" for s in unl)]
    L += ["", "## Method", "",
          "- Source: the Claude Code transcripts of the `Research` workspace, i.e. every session started "
          "there (all of them belong to this project), including the subagents each session spawned.",
          "- **Session totals** are Claude Code's own cost record (`cost-state`, written when a session "
          "closes). It covers the orchestrator, its subagents and Claude Code's background calls to a "
          "small model (titles, summaries). A session that is still open is counted from its "
          "transcript until it closes.",
          "- **Prices** (USD per million tokens): Opus 5.5 input 4, output 20, cache write 5 (5 min) / "
          "8 (1 h), cache read 0.20; Opus 5 input 5, output 25, cache write 6.25 / 10, cache read 0.50; "
          "Haiku 4.5 input 1, output 5. Thinking tokens are billed as output. These reproduce Claude "
          "Code's recorded totals.",
          "- **Per-agent split:** input and cache tokens are exact for every call in a transcript. Subagent "
          "transcripts often store only a partial output count; for those calls the session's known output "
          "total (from `cost-state`) minus the exactly known part is spread in proportion to the visible "
          "output (text and tool inputs). The per-agent output and cost of subagents are therefore "
          "estimates; the session totals are not.",
          "- **Side calls not in the transcripts:** Claude Code also makes calls that it counts in "
          "`cost-state` but writes to no transcript. The row \"side calls not in the transcripts\" is "
          "the session total minus everything attributed above. On 2026-10-02 this gap was input-side "
          "only (cache reads and 5-minute cache writes) and grew with the number of background agents "
          "(likely progress summaries and permission checks; the transcripts do not say).",
          "- **What the numbers are not:** the sessions ran under a Claude subscription, so these are "
          "API-equivalent list prices, not the amount billed. Human time and local compute (numpy/mpmath "
          "searches) are not included.",
          "- Raw data: `calls.csv` (one row per model call: time, model, effort, token counts; no "
          "conversation content), `sessions.csv`, `agents.csv`.", ""]
    with open(os.path.join(HERE, "COSTS.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        PROJECT_DIR = sys.argv[1]
    main()
