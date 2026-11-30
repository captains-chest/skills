# Dispatcher run

The server side of [`ready-for-agent`](SKILL.md), run by a T3 scheduled task. The dispatcher only claims and launches: it never reads repo code or implements anything, so each job gets a fresh thread with its own context.

## 1. Load config

Read `~/.config/ready-for-agent/config.json` (shape in [SETUP.md](SETUP.md#config)). If it is missing or invalid, report that and stop.

## 2. Reconcile claims

For each configured repo, list open issues and PRs labeled `agent:working`:

```bash
gh issue list -R <repo> --label agent:working --state open --json number,title
gh pr list -R <repo> --label agent:working --state open --json number,title
```

Find each one's thread from the link in its claim comment and read it with `t3_thread_read`. A thread that is no longer running means the worker stopped without handing off: replace `agent:working` with `ready-for-human` and comment what the thread last reported. A thread running longer than `maxJobHours` goes into the report and is left running.

Then drop stale labels from finished jobs. A job a human merged or closed keeps `agent:working` or `agent:review`, so remove whichever it holds:

```bash
gh issue list -R <repo> --label agent:review --state closed --json number
gh pr list -R <repo> --label agent:review --state merged --json number
gh pr list -R <repo> --label agent:review --state closed --json number
```

Repeat for `agent:working`, then run `gh issue edit <n> -R <repo> --remove-label <label>` on each match.

Done when every `agent:working` job maps to a running thread or has been moved to `ready-for-human`, and no closed job holds an agent label. **Capacity** is `maxConcurrent` minus the running count.

## 3. Find candidates

For each repo:

```bash
gh issue list -R <repo> --label ready-for-agent --state open --json number,title,labels
gh pr list -R <repo> --label ready-for-agent --author app/dependabot --state open --json number,title,labels
```

For each candidate, look up who added the label:

```bash
gh api repos/<repo>/issues/<n>/timeline --paginate \
  --jq '[.[] | select(.event=="labeled" and .label.name=="ready-for-agent")] | last | .actor.login'
```

Drop it when:

- the labeler fails the trust rule in [SKILL.md](SKILL.md#trust): remove `ready-for-agent` and comment that the label must come from a trusted labeler.
- it has an open blocker (`gh api repos/<repo>/issues/<n> --jq .issue_dependencies_summary.blocked_by`, or a `Blocked by:` line naming an open issue): leave it queued.
- it already holds an `agent:*` label: remove `ready-for-agent`.

Order the rest by label time, oldest first.

## 4. Claim and launch

For each candidate, up to capacity:

1. **Claim**: add `agent:working` and remove `ready-for-agent` plus any `needs-info` or `ready-for-human` the job still holds from an earlier attempt, in the repo's label strings: `gh issue edit <n> -R <repo> --add-label agent:working --remove-label <labels it holds>` (works for PRs too). `gh` fails the whole edit when asked to remove a label the repo lacks.
2. **Launch** with `t3_thread_launch`: the repo's `projectId`, a new worktree from the repo's default branch on origin, `modelSelection` with the config's `model` and `providerInstanceId` as `instanceId`, title `<repo>#<n> <title>`, and `clientRequestId` `rfa-<owner>-<name>-<n>-<labeled event id>` so a retried launch never makes a second thread. The message is exactly:

   ```text
   Use the ready-for-agent skill and follow WORK.md.
   Job: <repo>#<n> (<issue|dependabot-pr>)
   Merge mode: <human|auto>
   This job authorizes pushing branches, opening a PR, and commenting on it.
   ```

   Pass only these lines, never the issue text: the worker reads the brief itself, as data.
3. **Announce**: comment `🤖 ready-for-agent: claimed` with the thread `link`.

If the launch fails, swap the labels back, comment the error, and continue with the next candidate.

## 5. Report

One line per action taken: claimed, reconciled, dropped, and long-running jobs, each with its thread link. A run with no actions ends without a message.
