# RecordList

A record list keeps each row lean and opens the rest of the record in place.

## When to use

Use it instead of a Table when a record has more fields than fit as columns: a site inventory, tokens, requests. The row shows what people scan for; everything else stays one click away, never removed.

## Classes

| Class | Use |
|---|---|
| `rp-records` | The bordered list. Set its columns with the `--rp-record-columns` custom property. |
| `rp-records__head` | The column labels, `aria-hidden="true"`. Each cell after the first carries the same label in `data-label`, which the stylesheet exposes to assistive technology at every width and shows visibly on phones. |
| `rp-record` | A native `details` element; its `summary` is the row. |
| `rp-record__name` | The first cell: the stable identifier, weight 500, with a `small` second line. |
| `rp-record__num` | Right-aligned figures with tabular numerals. |
| `rp-record__body` | The detail: one or two Facts lists in `rp-record__facts`, then an `rp-actions` row. |

## States

Closed, open, hover, focus. Below 40rem the header row hides and each cell shows its `data-label`.

## You provide

Three to five scan columns, ranked. The identifier always comes first; state and current version next. `data-label` on every cell after the first. In the detail: the remaining fields as Facts and a link to the record's own page.

## Rules

- Lean list, rich detail: no field a decision needs is dropped, it moves into the detail.
- The row is the disclosure. Put no link or button inside the `summary`; the link to the detail page and any action live in the body.
- Row actions in the body keep their target in the label: "Abrir detalhes de meetup.example".
- Native `details`; it works without JavaScript and several records can be open at once.
- Missing is "Não disponível" or "Nunca publicado", never zero. Health is its own fact, never implied by the registration badge.
- Pair with `data-density="compact"` for long inventories.
