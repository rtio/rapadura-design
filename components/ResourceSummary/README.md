# ResourceSummary

A resource summary gives a quantity with its unit, its denominator and what it retains.

## Classes

`rp-stats` (the grid) holds `rp-stat` items: `rp-stat__figure`, `rp-stat__label`, and an optional `rp-meter` whose inner `i` carries the width. `rp-meter--near` and `rp-meter--full` mark the thresholds.

## You provide

The figure with its denominator, the unit and retention context in the label, and an `aria-label` on the meter that says the same in words.

## Rules

- The figure carries the meaning; the meter is decorative support (`role="img"` with a label).
- Zero, unavailable and unlimited are three different states. Never invent a percentage when there is no limit.
- Near and full never rely on the bar colour: the label says "perto do limite" or "limite atingido".
- Live bytes, retained bytes, action volume and availability are different measures. Do not mix them in one figure.
- Quota numbers are a compact summary, not the dominant content of the screen.
