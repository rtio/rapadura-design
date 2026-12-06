# PageState

A page state says what is absent and gives one authorized next step.

## Classes

`rp-state` holds `rp-state__title` (a `strong`), `rp-state__body` (one sentence or two) and, optionally, one `rp-actions` row with a single secondary button.

## The five states stay distinct

| State | Say |
|---|---|
| No resources yet | What does not exist, and the real entry point (CLI, agent, connection). |
| None pending | That nothing needs a decision; recent results stay reachable. |
| Filtered empty | That resources exist but none match. |
| Unavailable | What failed to load and that nothing changed. |
| Access denied | That the login exists but access is missing, and who can grant it. Never leak a private target. |

## Rules

- Dashed outline in `rp-border-control`. No illustration, no shadow.
- The next step is a secondary button; the page's primary action stays in the header.
- Missing is not zero. Write "Not available" or "Never published", never 0.
- No fabricated spinner on initial load: render the server content.
