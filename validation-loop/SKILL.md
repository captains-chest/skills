---
name: validation-loop
description: Run an iterative, model-agnostic code review loop with a second model before or after opening a PR. Use when the user says "validation loop" or asks to validate a diff with another model.
---

# Validation Loop

Have an independent second model validate your diff in a tight, bounded loop before or after opening a PR.

Make the smallest change that fixes a real issue. Push back on scope creep. If the diff grows meaningfully from review changes, stop and check with the user before continuing.

## Budget

- Up to 3 rounds by default (up to 5 for security, auth, permissions, data loss, concurrency, or when the user asks).
- Stop early when a round yields only nits, or when your edits are limited to docs, comments, formatting, or deleting redundant tests.

## 1. Reviewer

- Use the reviewer model the user named.
- If no model was stated, ask the user which model should validate the diff before starting round 1. When the host exposes available models, present them as options while allowing the user to name any model.
- Dispatch one read-only reviewer at a time (for example `delegate_task` with `role: "review"` for another provider or model, or a native review subagent when supported). The reviewer must not start subagents.
- If the requested model is unavailable, stop and ask the user to pick another rather than silently substituting one.

Done when the reviewer model is confirmed and available.

## 2. Scope and baseline

- Check `git status --short` and keep unrelated changes out of scope; stop and ask if they overlap.
- Find the base commit (`git merge-base HEAD origin/<base-branch>` after `git fetch origin`, or `HEAD` for uncommitted work only).
- Run the relevant checks before round 1.

Done when the base commit is known, scope is clean, and baseline checks have run.

## 3. Review brief

Send this brief in round 1:

```
Review only. Do not edit, commit, push, comment on PRs, or start subagents.
Repo: <abs path>
Base: <sha> (diff with `git diff <base> [-- <paths>]`, plus untracked files in `git status --short`)
Intent: <1-2 sentences>
Out of scope: <scope>
Checks: <results; note missing or pre-failing>

Read surrounding code. Find real bugs, broken callers, or mismatches with intent.
Skip style unless it hides a bug. Favor the smallest change.
Flag unneeded code, guards, or low-value tests (say whether to delete, trim, or fold).
Only ask for a test if you name the realistic regression and why existing checks miss it; skip tests for rare edge cases, UI polish, or nits.

Severity: blocker (intent is broken), should (real bug callers will hit), nit (everything else).
Reply format:
VERDICT: APPROVE or CHANGES
F1 [blocker|should|nit] <file>:<line> <issue>. Fix: <suggestion>
```

## 4. Handle findings

Verify every finding and its severity yourself. Rare edge cases, unrelated paths, or bare "add a test" requests are nits regardless of how they are labeled.

- **Agree:** Make the smallest fix (prefer deleting or narrowing code over adding helpers, caches, or options) and prove it works. Keep a permanent test only if it clears the repo's testing bar.
- **Disagree:** Reply with concrete evidence (`file:line`, test, or command output).
- **Nit or out of scope:** Decline in one line and note it as a follow-up.

Re-run checks and `git diff --shortstat <base>`. If the diff grew meaningfully from review changes, stop and check with the user before doing more.

## 5. Follow-up rounds

Run another round only if a `blocker` or `should` finding is still open, or if behavior code changed after the last review.

Start a fresh review task with the original brief, what you fixed or disputed (with evidence), and the diff since the last round. Ask the reviewer to check only open findings and changed code, marking each prior ID as `resolved` or `still open: <reason>`.

## 6. Finish

- **Approved:** No open `blocker` or `should` findings on the current diff.
- **Stuck or out of rounds:** Summarize both sides in 2-3 lines each and let the user decide. Hitting the round limit is not approval.

Keep changes local during the loop; push after approval only if asked. When pushing to a PR, add above the model blurb:

`Validated with validation-loop: <N> rounds with <model>. Verdict: approved.`

Summarize: rounds, model used, diff size before/after, what changed, declined findings, and whether changes were pushed.
