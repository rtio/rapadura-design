# Notice

A notice states an outcome, its target and the next step, on a flat tinted ground.

## Classes

`rp-notice` (neutral), plus one of `rp-notice--info`, `rp-notice--success`, `rp-notice--warning`, `rp-notice--error`. Inside: `rp-notice__title` (a `strong`), one paragraph, and at most one link.

## You provide

- The title: what happened, as a sentence ending in a full stop.
- The body: the target and whether anything changed.
- The next step, as a link, when there is one.
- The live-region role: `role="status"` for non-blocking updates, `role="alert"` only for an error the person must act on now.

## Rules

- Flat tint, no shadow, no accent stripe. The neutral notice keeps a hairline.
- The one link is a 44px target on its own line and takes the notice text colour, underlined.
- Important results persist. A notice that matters never disappears on a timer.
- Green is only for an applied, confirmed result. "Approved" is attention, not success.
- Colour never implies the change was applied: say "Waiting for approval; nothing changed", "Saved for the next publish", "Applied and checked".
- The marketing theme has no light feedback grounds; notices there use the dark pairs.
