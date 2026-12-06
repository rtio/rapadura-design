# StatusList

A status list reports availability only from current evidence, with its observation age.

## Classes

`rp-status-list` (a `ul`) of `rp-status-row` items, each keeping its `rp-status-row__head` (service name and Badge), `rp-history`, `rp-history-caption` and key note inside the item so multi-service lists remain paired. `rp-history` has one bar per day of the selected 30- or 90-day period: `i[data-state="up"]` full and solid, `i[data-state="down"]` short and solid, a bare `i` dashed and empty.

Place the range endpoints and observed total in `rp-history-caption` below the bars. The total moves to its own line on phones.

## You provide

Supply the observation time, coverage, and the number of successful and failed checks. Label the history with its service, period, check counts and gaps in observation. Keep the date range and check count visible below the chart. Show the observed percentage when the period contains checks. For an empty period, show the localized no-data label and a zero count, for example “Sem dados · 0 verificações” in Portuguese.

## Rules

- Evidence before success: no current observation means "Sem dados", never a green fill.
- Divide successful checks by all observed checks. A day with any failed check uses the short warning bar. Days without observations stay empty and contribute nothing to the denominator.
- Keep the key and coverage note inside the service group that owns the history. Collapsing the group hides the explanation with the chart.
- The three interval states differ in shape as well as color.
- Only the production allowlist appears. Never a private hostname, an owner or token identifier, or a secret-bearing URL.
- Registration state, release state and service health are separate; this component shows health only.
