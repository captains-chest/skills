# CSS Standards

Apply these conventions to every work area that renders web UI, in any framework, including when the change so far is only JavaScript or TypeScript.

## CSS before JavaScript

When CSS can do the job, use CSS. This covers layout, sizing, positioning, visual state, motion, and scroll effects. Less code or more familiarity on the JavaScript side is not a reason to deviate.

Before writing JavaScript that measures, positions, styles, or animates elements, look for the CSS feature that replaces it:

| Instead of JavaScript that… | Use |
| --- | --- |
| Listens to `resize` or uses `ResizeObserver` to switch layouts | Media queries, container queries |
| Toggles a class on a parent because of a child's state | `:has()`, `:focus-within` |
| Tracks scroll position for sticky, snapping, or progress effects | `position: sticky`, scroll snap, `animation-timeline` |
| Measures an anchor to place a tooltip or menu | Anchor positioning |
| Adds a class on the next frame to animate an element in | `@starting-style` |
| Resizes a textarea to fit its content | `field-sizing: content` |

JavaScript still owns application state, data, and semantics. It may set a class, attribute, or custom property that reflects state; CSS decides what that looks like. Where CSS has no feature for the behavior, JavaScript is the normal choice and needs no approval.

Apply this to new and changed behavior. Preserve existing JavaScript implementations unless replacing them is in scope.

### Deviating needs approval

Very bad browser support is the only reason to choose JavaScript over an available CSS feature. Look up current support on MDN or Can I Use instead of relying on memory, and compare it with the browsers the project targets.

Support is very bad when a targeted browser lacks the feature **and** the UI is broken or unusable there. If the UI still works and only loses polish, use the CSS feature with a plain fallback, behind `@supports` when needed.

When support is very bad, pause and ask the user for explicit approval before writing the JavaScript version. State:

- The CSS feature, and which targeted browsers lack it.
- What breaks in those browsers, and why a CSS fallback does not cover it.
- The JavaScript you propose instead.

Without that approval, stay with CSS.

The decision is complete when each presentational behavior in the change is done in CSS, has no CSS feature that covers it, or has the user's approval to deviate.
