# work-smart

Engineering common sense about cost, in every area and not only in tests. Agents pick the cheapest approach that does the job, and question waste instead of working around it.

## What it covers

- Questions to ask before building: does it have to exist, what does it really depend on, what does it cost each time, and who shares the resource
- Testing your own logic against a local or in-memory database instead of a third party, with a few checks on the real service for what only it can show
- Finding the cause of something slow, flaky or expensive, before raising a timeout, adding a retry or using a bigger machine
- Speaking up about waste outside the task, with a number, without hunting for tiny gains

`SKILL.md` is the authoritative source.

## Install

```bash
npx skills@latest add captains-chest/skills \
  --skill work-smart -y
```
