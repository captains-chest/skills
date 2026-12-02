# ready-for-agent

The contract between the machines that write issues and the agent server that works them. A trusted human labels an issue `ready-for-agent`; a T3 Code server claims it, gates the brief, builds it in its own thread, reviews it with sol-loop, and opens a PR. A human merges until a repo is trusted with auto-merge. Dependabot majors take the same path, while patch and minor updates auto-merge on green CI.

## What it covers

- The shared contract: what counts as a job, the label state machine, the trust rule, the gate a brief must pass, and the merge gate
- Writing a brief that passes the gate, and queuing it (`AUTHORING.md`)
- The scheduled dispatcher that claims jobs and launches one T3 thread each (`DISPATCH.md`)
- The worker thread: gate, build, verify, sol-loop, PR, babysit, hand off, and an estimated API cost per run on the issue (`WORK.md`, `scripts/job-cost.py`)
- Major dependency upgrades: breaking-change audit, migrations, or a migration plan (`DEPENDENCY-UPGRADE.md`)
- One-time server and repo setup, including the semver-aware Dependabot workflow (`SETUP.md`)

The worker chains into `sol-loop`, `file-pr`, `babysit-pr`, and `leaving-pr-comments` from `t3dotgg/tstack`.

## Install

Issue-writing machines and the agent server both install it:

```bash
npx skills@latest add captains-chest/skills \
  --skill ready-for-agent -y
```
