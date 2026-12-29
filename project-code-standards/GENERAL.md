# General Standards

Apply these conventions to every affected work area in a way that is idiomatic for its language and consistent with the project's established architecture.

## Keep it simple

Start from the simplest solution that fully meets the requirement: the fewest moving parts, the least new code, and a structure a reader follows on the first pass. Look for it before designing anything larger.

- Solve the problem at hand. Leave out options, layers, and abstractions that only a possible future need would use.
- Prefer what the language, platform, and project already provide over something new.
- Simple still means correct, secure, and accessible. Following the other standards in this skill does not count as added complexity.

Sometimes the more complex solution is the better one. That is the user's decision, every time. When you would recommend it over a simple solution that works, pause and ask before building it. State:

- The simple solution, and where it falls short.
- The more complex solution, what it gains, and what it costs to build and maintain.
- Which one you recommend.

An approval covers that one decision and does not carry over to the next. Without it, build the simple solution.

When nothing simpler meets the requirement, there is no choice to put to the user. Go ahead, and name the simpler solution you ruled out and why in your summary.

## Functional-first design

- Prefer pure functions for domain logic when practical.
- Place pure logic in the nearest idiomatic, domain-local module. Follow the language and project's existing structure rather than introducing a technology-specific file pattern.
- Keep side effects at system boundaries such as framework integration, API calls, persistence, I/O, and UI wiring.
- Keep domain logic out of components and service classes when a pure domain abstraction expresses it more clearly.

For example, separate a price calculation from the operation that loads or saves an order. The calculation belongs in a pure domain abstraction; persistence remains at the boundary.

## Intention-revealing control flow

- Prefer declarative composition when it is idiomatic and at least as clear as imperative flow.
- Prefer data-driven mappings over long conditional chains when behavior is selected by data.
- Use imperative flow when it improves clarity, performance, resource handling, or framework integration.
- Let ordinary idiomatic control flow speak for itself. Before writing, keeping, or removing a comment, load the `code-comments` skill; it decides whether the comment belongs.

## Meaningful numeric literals

Name a numeric literal when the name adds domain meaning, units, policy context, or protocol meaning. Typical candidates include:

- Timeouts and durations
- Limits and thresholds
- Retry policies
- Rates and percentages
- Protocol or status values

Include units in names when relevant, such as `sessionTimeoutMs` or `MaxRetryCount`.

Keep a literal inline when its meaning is locally obvious and extraction would reduce readability. Apply the same test in production code and tests.

## Boy Scout cleanup

- Leave the directly affected area cleaner when a nearby improvement is safe and relevant.
- Keep cleanup proximal to files and domains already involved in the task.
- Track and summarize cleanup separately from the primary change.
- When the user requests commits, put cleanup in a separate commit using the dedicated commit skill.
- When commits are not requested, leave the changes uncommitted.
