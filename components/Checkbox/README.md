# Checkbox

A checkbox or radio is the native control with a clickable label, grouped under a legend.

## Classes

`rp-choice-group` on the `fieldset` (its `legend` is the group label), `rp-choice` on each `label`, `rp-choice__hint` for the second line.

## States

Unchecked, checked, focus, disabled.

## Rules

- Native `input` only; the tick takes `rp-link` through `accent-color`.
- The whole row is the target, 44px tall.
- Name a destructive choice explicitly in its label. Nothing consequential is pre-selected: in a consent screen neither Approve nor Deny is.
- A disabled choice says why in its hint.
