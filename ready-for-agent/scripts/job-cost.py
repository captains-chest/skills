#!/usr/bin/env python3
"""Print a Markdown issue comment estimating a ready-for-agent job's API cost per run.

Reads Copilot CLI usage records for every session started in the job's worktree.
A session whose main model is Sol is the Sol loop, helpers included. In any other
session, Sol-model calls are the Sol loop and every other call is the implementation run.
Given its arguments, always exits 0: on any failure it prints a "cost unavailable" notice instead.
"""
import argparse
import glob
import json
import os
from collections import defaultdict
from datetime import datetime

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
START, MODEL, USAGE = "session.start", "session.model_change", "session.usage_record"
TOKENS = ("inputTokens", "outputTokens", "cacheReadTokens", "cacheWriteTokens")
NO_USAGE = "no Copilot usage found; another provider?"


def status(text):
    return [f"🤖 ready-for-agent: {text}", ""]


def is_sol(model):
    return "-sol" in model


def in_worktree(cwd, worktree):
    cwd = os.path.realpath(cwd)
    return cwd == worktree or cwd.startswith(worktree + os.sep)


def load(line):
    try:
        event = json.loads(line)
    except ValueError:
        return None
    return event if isinstance(event, dict) else None


def field(value, key):
    return value.get(key) if isinstance(value, dict) else None


def usage(event):
    u = field(field(event, "data"), "usage")
    model = field(u, "model")
    if not isinstance(model, str):
        return None
    tokens = [u.get(k) for k in TOKENS]
    if not all(type(n) is int and n >= 0 for n in tokens):
        return None
    inp, _, cache_read, cache_write = tokens
    if cache_read + cache_write > inp:
        return None
    usage_id = field(field(u, "accounting"), "usageId")
    return model, usage_id if isinstance(usage_id, str) else None, tokens


def started_at(event):
    value = field(field(event, "data"), "startTime")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return None


def read_session(path, worktree):
    """Return (cwd, start, main model, usage records, skipped records), or None for another worktree.

    cwd is None when the log has no readable session.start.
    """
    cwd = start = main = None
    records, skipped = [], 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if cwd is None and f'"{START}"' in line:
                event = load(line)
                if field(event, "type") == START:
                    c = field(field(field(event, "data"), "context"), "cwd")
                    if isinstance(c, str):
                        if not in_worktree(c, worktree):
                            return None
                        cwd = c
                        start = started_at(event)
            elif main is None and f'"{MODEL}"' in line:
                event = load(line)
                if field(event, "type") == MODEL:
                    m = field(field(event, "data"), "newModel")
                    main = m if isinstance(m, str) else None
            elif f'"{USAGE}"' in line:
                event = load(line)
                if event is not None and event.get("type") != USAGE:
                    continue
                record = usage(event)
                if record:
                    records.append(record)
                else:
                    skipped += 1
    if main is None and records:
        main = records[0][0]
    return cwd, start, main, records, skipped


def collect(worktree, sessions_dir):
    totals = defaultdict(lambda: defaultdict(int))
    seen = set()
    sessions = skipped = unreadable = 0
    starts, orphans = [], []
    for path in glob.glob(os.path.join(sessions_dir, "*", "events.jsonl")):
        try:
            mtime = os.path.getmtime(path)
            session = read_session(path, worktree)
        except OSError:
            unreadable += 1
            continue
        if session is None:
            continue
        cwd, start, main, records, bad = session
        if cwd is None:
            if records or bad:
                orphans.append(mtime)
            continue
        if start is not None:
            starts.append(start)
        sessions += 1
        skipped += bad
        for model, usage_id, (inp, out, cache_read, cache_write) in records:
            if usage_id in seen:
                continue
            if usage_id:
                seen.add(usage_id)
            run = "Sol loop" if is_sol(main) or is_sol(model) else "Implementation"
            t = totals[(run, model)]
            t["input"] += inp - cache_read - cache_write
            t["output"] += out
            t["cache_read"] += cache_read
            t["cache_write"] += cache_write
            t["calls"] += 1
    unattributable = sum(m >= min(starts) for m in orphans) if starts else 0
    return totals, sessions, (skipped, unreadable, unattributable)


def cost(model, t):
    price = PRICES.get(model)
    if price is None:
        return None
    tokens = (t["input"], t["output"], t["cache_read"], t["cache_write"])
    return sum(n * p for n, p in zip(tokens, price)) / 1_000_000


def money(amount, partial):
    return f"**${amount:,.2f}**" + (" (partial)" if partial else "")


def gaps(skipped, unreadable, unattributable):
    notes = []
    if skipped:
        notes.append(f"skipped {skipped} malformed usage record(s)")
    if unreadable:
        notes.append(f"could not read {unreadable} session log(s)")
    if unattributable:
        notes.append(f"{unattributable} session log(s) with usage but no readable start ignored")
    return notes


def render(totals, missed):
    lines = status("estimated API cost") + [
        "| Run | Model | Calls | Input | Output | Cache read | Cache write | Est. cost |",
        "| --- | --- | --: | --: | --: | --: | --: | --: |",
    ]
    total, unpriced, missing = 0.0, set(), []
    for run in RUNS:
        models = sorted(m for r, m in totals if r == run)
        if not models:
            missing.append(run)
            lines.append(f"| {run} | – | 0 | – | – | – | – | unavailable ({NO_USAGE}) |")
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
    notes = [f"no Copilot usage for {run}" for run in missing]
    if unpriced:
        notes.append(f"no list price for {', '.join(sorted(unpriced))}")
    notes += gaps(*missed)
    lines.append(f"| **Total** | | | | | | | {money(total, bool(notes))} |")
    lines += [
        "",
        f"Estimate at public API list prices from {PRICES_AS_OF}: standard tier, "
        f"short-context rates, shortest cache-write TTL ({PRICE_SOURCES}). "
        "Covers Copilot CLI runs only, from the usage records of the sessions started in "
        "this job's worktree. A Sol-led session counts as the Sol loop, helpers included; "
        "elsewhere, Sol-model calls count as the Sol loop.",
    ]
    if notes:
        lines.append(f"Partial: {'; '.join(notes)}.")
    return lines


def report(worktree, sessions_dir):
    try:
        totals, sessions, missed = collect(worktree, sessions_dir)
    except Exception as e:
        reason = f"could not read usage records ({type(e).__name__}: {e})"
        return status("cost unavailable") + [reason + "."]
    if not totals:
        found = f"{sessions} session(s)" if sessions else "no sessions"
        notes = [f"{found} in `{worktree}` under `{sessions_dir}`"] + gaps(*missed)
        return status("cost unavailable") + [f"Unavailable: {NO_USAGE} ({'; '.join(notes)})."]
    return render(totals, missed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worktree", default=os.getcwd())
    parser.add_argument("--sessions-dir", default=os.path.expanduser("~/.copilot/session-state"))
    parser.add_argument("--link", required=True, help="T3 thread link, printed as the last line")
    args = parser.parse_args()
    lines = report(os.path.realpath(args.worktree), args.sessions_dir)
    print("\n".join(lines + ["", args.link]))


if __name__ == "__main__":
    main()
