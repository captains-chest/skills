---
name: work-smart
description: Engineering common sense about cost. Pick the cheapest approach that does the job, and question waste instead of working around it. Use before writing or changing code, tests, scripts, CI, queries or infrastructure in any project, before choosing a dependency or a third-party service, before starting anything heavy (browsers, servers, emulators, builds, parallel agents), and whenever something is slow, flaky, timing out, expensive or repeated, even if the user never mentions performance.
---

# Work Smart

The user expects the judgement of a good senior engineer: to see the obvious waste without being asked, in every area and not only the one in the task. Work that is correct but needlessly slow, heavy or coupled is not finished.

## Before you build: is there an obviously cheaper way?

Ask these about your own plan, and change the plan when an answer is bad.

1. **Does it have to exist?** Look for what already does this, or already proves this. The cheapest code, test, job or request is the one left out.
2. **What does it really depend on?** Depend on the thing you are testing or building, and not on a third party that happens to sit behind it. Your own logic over a cloud database, bucket, queue or API should run against a local or in-memory one. That is faster, works offline, costs nothing, cannot be rate-limited, and fails only when your code is wrong.
3. **What does it cost each time, and how often does it run?** Multiply: by every item, every run, every pull request, every agent working at the same time. Four seconds is nothing once and hours in a loop.
4. **Is it at the right level?** Do work once and share it, not once for each item. Ask for what you need, not for everything and then filter. Check a rule in one place, not in every place that follows it.
5. **Who else shares the resource?** The machine, the free quota, the CI minutes and the user's screen are shared with other agents and with the user.

The cheap way must still do the job. A fake has to behave like the real thing where it matters, so keep a few checks against the real service for what only it can show, such as its limits, its permissions and its own quirks. Never buy speed with correctness, security or data.

## When something is slow, flaky or expensive

Treat it as a defect with a cause, and find the cause. These moves hide it, so do not reach for them first:

- raising a timeout, or adding a retry
- adding workers, memory or a bigger machine
- adding a cache in front of something that should not be slow
- skipping it, or writing "only fails when the machine is busy"

If you have already worked around the same thing once, or the history shows that others have, stop and fix the cause.

Measure before and after, and measure what the user waits or pays for. Guesses about where the time goes are often wrong.

## When you notice waste outside your task

Speak up. The person who sees only their own task is how waste grows.

- **Small and safe, and in what you are already changing:** fix it.
- **Larger, or somewhere else:** finish the task, and tell the user what it costs, with a number, and what you would do about it.

Do not go hunting on every task, and do not make code harder to read for a gain nobody would notice. The target is the obvious win, where one simple change saves minutes, money or a crash.

## Examples

| Tempting | Smart |
|---|---|
| 200 tests that each start a cloud database emulator | Run them on SQLite in memory, and keep one small file on the real engine for its limits |
| The same sign-in test written for each of 30 routes | One test that goes through the list of routes |
| A browser test to show that a button calls a function | A component test, and one browser test for the journey that matters |
| A test takes 70 seconds, so its limit goes from 60 to 300 | Find out that it starts a runtime to read one file, and read the file |
| One query for each row in a list | One query for the list |
| Four CI jobs that each install everything for a 20-second check | One job that installs once |
| Polling a service every second for something that changes daily | Ask when it is needed, or be told when it changes |
| A new package or paid service for ten lines of code | Ten lines of code |
| Reading a whole log or data file to find one line | Search for the line |

## Before you hand over

Look at your change once as the person who pays for it: what does it add to every run, every request and every bill, and is there an obviously cheaper way you would be embarrassed to have missed? Fix that first. Mention cost in your answer only when there is something the user should know or decide.
