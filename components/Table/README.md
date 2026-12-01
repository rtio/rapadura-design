# Table

A table lists an inventory with a caption, column headers and a stable identifier in each row.

## Classes

`rp-table-wrap` (the bordered, locally scrolling region) around `rp-table`. `small` inside a cell is the secondary line. `rp-table__num` right-aligns numbers with tabular numerals.

## Density

Put `data-density="compact"` on the wrapper, or on any region around several tables, for long inventories and logs: 0.875rem cells, tighter rows, 36px row actions that never wrap. About 30% more single-line rows fit. Compact applies to data only; forms, notices and page actions keep their size. When a table needs more than five or six columns, use a RecordList instead of adding columns.

## States

Filled, empty, partial, error. An empty table is replaced by a PageState.

## You provide

A `caption`, `scope="col"` headers, a row header (`th scope="row"`) that identifies the row, and an accessible name on the wrapper when it can scroll.

## Rules

- Keep the data: host, kind, state, current version, retained versions, last publication with actor and channel, bytes. Summaries never remove a field a decision needs.
- A registration state is not service health. A version number is not a health check.
- Missing is "Not available" or "Never published", not zero. A deleted site keeps its label and its quota impact.
- At 320px the page does not scroll sideways: the wrapper scrolls locally, or the rows become labelled records. Never shrink the text to fit.
- Row actions keep their target visible: "Revogar acesso de Agente X", not a bare "Revoke".
- Never offer inert "Publish" or "Edit variables" actions.
