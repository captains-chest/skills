# Authoring a job

The writing side of [`ready-for-agent`](SKILL.md): turning a request into a brief that passes the gate, then queuing it. Nobody on the server can ask a follow-up before it starts, so the brief carries everything.

## 1. Shape

Check the request against the gate in [SKILL.md](SKILL.md#gate). Split work with more than one outcome into one issue per outcome, and link the order with GitHub's native issue dependencies (`blocked_by`). Each issue must stand on its own.

Done when every planned issue passes the gate on its own text.

## 2. Write the brief

Use this body, every section filled:

```markdown
## Goal
One or two sentences: the outcome and who it is for.

## Context
Why now, links to related issues, PRs, or docs, and the files or modules involved.

## Acceptance criteria
- [ ] Each item checkable by a command, a test, or an observable behavior.

## Out of scope
What a reasonable agent might also touch and must leave alone.

## Verification
Commands to run, or steps to see the result.

## Decisions
Choices already made (names, API shape, UX), or "Agent decides: <what>".
```

Write in the repo's domain vocabulary (`CONTEXT.md` when present). Name files and symbols exactly. Put the request in the brief itself; the agent reads comments too, but the body is the brief.

Done when someone with only the repo and this issue could finish the work without asking a question.

## 3. Queue

Show the brief to the human. Add `ready-for-agent` only when they say to queue it: the label is the trust grant, and it must come from an account in the server's `trustedLabelers`. Edit the body before labeling; once `agent:working` appears, the thread has read the brief, and changes go into a comment instead.

To cancel a job, close the issue. To retry after `needs-info` or `ready-for-human`, answer the questions in the body and add `ready-for-agent` again.
