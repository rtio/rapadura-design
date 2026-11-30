# UsageChart

A usage chart pairs simple bars with the same values as text, labelled with period and units.

## Classes

`rp-chart` on a `figure`: `figcaption` (period and units), `rp-chart__bars` (decorative, `aria-hidden="true"`, one `i` per interval with its height) and `rp-chart__values` (the values as a list or, for more than a few, a Table).

## Rules

- Always label the period and the units. Offer the underlying counts as text; a tooltip is supplementary at most.
- An interval with no data is a dashed empty bar (`data-empty`), never a zero bar. Zero, no activity, missing data and a percentage with no denominator are different states.
- Never mix usage with health in one chart.
- Comparisons name their baseline.
- One series in `rp-link`. There is no multi-colour chart palette.
