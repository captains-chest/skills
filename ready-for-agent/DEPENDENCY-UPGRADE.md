# Dependency upgrade job

The Dependabot branch of [WORK.md](WORK.md): a semver-major update PR labeled by the repo's Dependabot workflow. It replaces WORK.md steps 2–4; then continue at step 5 on the same PR, since the PR already exists (skip step 6).

## 1. Scope

`gh pr checkout <n> -R <repo>` in this worktree. Read the PR body for each updated package and its from and to versions. A grouped PR can carry several majors; treat each one separately below.

## 2. Measure

Install and run the repo's checks on the PR head.

## 3. Read the breaking changes

For each major, read the upstream release notes, changelog, and migration guide for every version between from and to. Use the GitHub releases, the package's `CHANGELOG`, and the official docs, in that order. Search the repo for every API each breaking change names.

Done when each breaking change is marked _hits_ (with file:line) or _does not hit_ (with the search that shows it).

## 4. Migrate

Apply every _hits_ migration, preferring the project's official codemod when one exists. Commit on the Dependabot branch and push to it. Two consequences:

- Dependabot stops rebasing a PR that carries other commits. Rebase it yourself when it goes BEHIND.
- The Dependabot auto-merge workflow fails `fetch-metadata` on non-Dependabot commits. That red run is expected; ignore it.

When the checks are green and no _hits_ remain, continue at WORK.md step 5.

## 5. When it cannot land

If a migration needs a decision, an unavailable resource, or more than the job's scope, push what is done and comment a **migration plan** on the PR, then stop with `ready-for-human`. The plan lists each breaking change that hits, with file:line, the steps to migrate it, open questions, and a rough size.

If Dependabot closes the PR because a newer version superseded it, the job ends there; the new PR gets labeled and queued on its own.
