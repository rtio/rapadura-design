# Disclosure

A disclosure is a native `details` element that keeps detail available without crowding the summary.

## Classes

`rp-disclosure` on `details`; its `summary` is the 44px trigger; `rp-disclosure__body` holds the content.

## States

Closed, open, focus.

## Rules

- Native `details` and `summary`. It works without JavaScript.
- Details remain available: digests, plans, timestamps and refusal reasons go here rather than being removed.
- Context that a decision depends on is visible before the approve button, not hidden in a closed disclosure. Open the plan by default on a review.
- The summary is a sentence fragment naming the content, weight 500.
