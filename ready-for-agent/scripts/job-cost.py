#!/usr/bin/env python3
"""Print a Markdown issue comment estimating a ready-for-agent job's API cost per run.

Reads Copilot CLI usage records for every session started in the job's worktree.
Calls made by a Sol model are the Sol loop; every other call is the implementation run.
Always exits 0: on any failure it prints a "cost unavailable" notice instead.
"""
import argparse
import glob
import json
import os
from collections import defaultdict

PRICES_AS_OF = "2026-12-02"
PRICE_SOURCES = (
    "https://platform.claude.com/docs/en/about-claude/pricing, "
    "https://developers.openai.com/api/docs/pricing"
)
# USD per 1M tokens: input, output, cache read, cache write.
# Standard tier, short context, shortest cache-write TTL.
PRICES = {
    "claude-opus-5.5": (4.00, 20.00, 0.20, 5.00),
    "claude-sonnet-5.5": (2.00, 10.00, 0.10, 2.50),
    "claude-haiku-5.5": (0.10, 0.50, 0.01, 0.125),
    "gpt-6.2-sol": (2.00, 10.00, 0.10, 2.50),
    "gpt-6.1-sol": (2.00, 10.00, 0.10, 2.50),
    "gpt-6-sol": (2.00, 10.00, 0.20, 2.50),
    "gpt-6-luna": (0.10, 0.50, 0.01, 0.125),
}
RUNS = ("Implementation", "Sol loop")
HEADING = "**Estimated API cost**"


def session_cwd(f):
    for line in f:
        if '"session.start"' in line:
            try:
                return json.loads(line)["data"]["context"]["cwd"]
            except (ValueError, KeyError, TypeError):
                return None
    return None


def in_worktree(cwd, worktree):
    if not cwd:
        return False
    cwd = os.path.realpath(cwd)
    return cwd == worktree or cwd.startswith(worktree + os.sep)


def collect(worktree, sessions_dir):
    totals = defaultdict(lambda: defaultdict(int))
    seen, sessions, skipped = set(), 0, 0
    for path in glob.glob(os.path.join(sessions_dir, "*", "events.jsonl")):
        with open(path, encoding="utf-8", errors="replace") as f:
            if not in_worktree(session_cwd(f), worktree):
                continue
            sessions += 1
            for line in f:
                if '"session.usage_record"' not in line:
                    continue
                try:
                    u = json.loads(line)["data"]["usage"]
                    model = u["model"]
                except (ValueError, KeyError, TypeError):
                    skipped += 1
                    continue
                usage_id = (u.get("accounting") or {}).get("usageId")
                if usage_id in seen:
                    continue
                if usage_id:
                    seen.add(usage_id)
                run = "Sol loop" if "-sol" in model else "Implementation"
                t = totals[(run, model)]
                cache_read = u.get("cacheReadTokens", 0)
                cache_write = u.get("cacheWriteTokens", 0)
                t["input"] += u.get("inputTokens", 0) - cache_read - cache_write
                t["output"] += u.get("outputTokens", 0)
                t["cache_read"] += cache_read
                t["cache_write"] += cache_write
                t["calls"] += 1
    return totals, sessions, skipped


def cost(model, t):
    price = PRICES.get(model)
    if price is None:
        return None
    tokens = (t["input"], t["output"], t["cache_read"], t["cache_write"])
    return sum(n * p for n, p in zip(tokens, price)) / 1_000_000


def money(amount, partial):
    return f"**${amount:,.2f}**" + (" (partial)" if partial else "")


def render(totals, skipped):
    lines = [
        HEADING,
        "",
        "| Run | Model | Calls | Input | Output | Cache read | Cache write | Est. cost |",
        "| --- | --- | --: | --: | --: | --: | --: | --: |",
    ]
    total, unpriced = 0.0, set()
    for run in RUNS:
        models = sorted(m for r, m in totals if r == run)
        if not models:
            lines.append(f"| {run} | – | 0 | – | – | – | – | no usage found |")
            continue
        subtotal, partial = 0.0, False
        for model in models:
            t = totals[(run, model)]
            c = cost(model, t)
            if c is None:
                unpriced.add(model)
                partial = True
                shown = "no price"
            else:
                subtotal += c
                shown = f"${c:,.2f}"
            lines.append(
                f"| {run} | {model} | {t['calls']} | {t['input']:,} | {t['output']:,} "
                f"| {t['cache_read']:,} | {t['cache_write']:,} | {shown} |"
            )
        total += subtotal
        lines.append(f"| **{run} subtotal** | | | | | | | {money(subtotal, partial)} |")
    lines.append(f"| **Total** | | | | | | | {money(total, bool(unpriced))} |")
    lines += [
        "",
        f"Estimate at public API list prices from {PRICES_AS_OF} ({PRICE_SOURCES}). "
        "Tokens come from Copilot CLI usage records of the sessions in this job's worktree; "
        "Sol-model calls count as the Sol loop.",
    ]
    if unpriced:
        lines.append(f"Partial: no list price for {', '.join(sorted(unpriced))}.")
    if skipped:
        lines.append(f"Skipped {skipped} unreadable usage record(s).")
    return lines


def unavailable(reason):
    return [HEADING, "", f"Cost unavailable: {reason}."]


def report(worktree, sessions_dir):
    try:
        totals, sessions, skipped = collect(worktree, sessions_dir)
    except Exception as e:
        return unavailable(f"could not read usage records ({type(e).__name__}: {e})")
    if not totals:
        found = f"{sessions} session(s)" if sessions else "no sessions"
        reason = f"no usage records found ({found} in `{worktree}` under `{sessions_dir}`"
        return unavailable(reason + (f", {skipped} unreadable record(s))" if skipped else ")"))
    return render(totals, skipped)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worktree", default=os.getcwd())
    parser.add_argument("--sessions-dir", default=os.path.expanduser("~/.copilot/session-state"))
    parser.add_argument("--link", default="", help="T3 thread link, printed as the last line")
    args = parser.parse_args()
    lines = report(os.path.realpath(args.worktree), args.sessions_dir)
    if args.link:
        lines += ["", args.link]
    print("\n".join(lines))


if __name__ == "__main__":
    main()
