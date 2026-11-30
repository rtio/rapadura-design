# StatusList

A status list reports availability only from current evidence, with its observation age.

## Classes

`rp-status-list` (a `ul`) of `rp-status-row` items: the service name and a Badge. `rp-history` is the 14-interval strip: `i[data-state="up"]` full and solid, `i[data-state="down"]` short and solid, a bare `i` dashed and empty.

## You provide

The observation time and coverage for each service, a text total for the period, and an `aria-label` on the history that states the counts.

## Rules

- Evidence before success: no current observation means "Sem dados", never a green fill.
- Unknown intervals stay empty and are excluded from the observed percentage.
- The three interval states differ in shape as well as colour.
- Only the production allowlist appears. Never a private hostname, an owner or token identifier, or a secret-bearing URL.
- Registration state, release state and service health are separate; this component shows health only.
