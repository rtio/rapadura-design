# Confirmation

A confirmation names the exact target and impact, with an explicit cancel beside the action.

## Two presentations

- **Inline** (default): a Disclosure whose body holds the consequence and an `rp-actions` row. Cancel closes it and returns focus to the summary.
- **Modal**: a native `<dialog class="rp-dialog">` opened with `showModal()`, over `rp-overlay`. `rp-dialog__title`, `rp-dialog__body`, then a `<form method="dialog" class="rp-actions">` aligned to the end, so either button closes it and returns its value.

## You provide

The target's name, the consequence in one or two sentences, and what does not happen ("Isso não encerra sua sessão neste navegador").

## Rules

- Name exactly which machine, agent, secret or site is affected. Say when the effect is immediate.
- Cancel comes first, as a secondary button; the action is last and repeats the verb and object.
- Never present a removal as reversible.
- A modal traps focus, closes on Escape and on Cancel, and restores focus to the control that opened it. There is no hidden background interaction. The native `dialog` element does this; do not rebuild it with `div`s.
- No drop shadow: the dialog is set apart by the scrim and a hairline.
- Use the inline form unless the action is reached from a dense row with no room to expand.
