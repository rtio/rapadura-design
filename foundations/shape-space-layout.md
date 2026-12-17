# Shape, space and layout

Soft corners, hairlines instead of shadows, a 4px rhythm and containers that keep a readable measure.

## Radius

| Token | Value | Use |
|---|---|---|
| `rp-radius-card` | 14px | Cards, site cards, table wrappers, banners, dialogs |
| `rp-radius-action` | 12px | Buttons, the skip link |
| `rp-radius-input` | 8px | Inputs, notices, disclosures, code blocks, navigation items, empty states |
| `rp-radius-chip` | 6px | Badges, inline code |
| `rp-radius-pill` | 9999px | Meter tracks only |

Controls are rounded rectangles, never pills. A nested shape takes the next radius down.

## Depth

- There are no drop shadows, decorative or functional.
- A surface is raised by tint (`rp-surface-raised`) and a 1px `rp-border-subtle`.
- On the marketing ground a raised card takes the inset hairline `rp-ring-raised`; the quiet action takes `rp-ring-quiet`.
- A modal confirmation is set apart by the `rp-overlay` scrim and a hairline.
- Empty regions use a dashed `rp-border-control` outline.

## Lines

`rp-border-width` (1px) for separators, cards and inputs; `rp-border-width-strong` (1.5px) for the button outline; 2px for an invalid field. Focus is `rp-focus-width` (3px) at `rp-focus-offset` (3px).

## Spacing

A 4px base: `rp-space-1` 4, `rp-space-2` 8, `rp-space-3` 12, `rp-space-4` 16, `rp-space-6` 24, `rp-space-8` 32, `rp-space-12` 48, `rp-space-16` 64, `rp-space-20` 80, `rp-space-22` 88. `rp-space-5` (20px) is the card padding, the one deliberate optical exception.

| Relationship | Space |
|---|---|
| Title to its supporting line | `rp-space-1` |
| Symbol to word; inside a control | `rp-space-2` |
| Buttons in a row | `rp-space-3` |
| Cards in a grid; blocks in a section | `rp-space-4` |
| Card padding; page gutter | `rp-space-5` |
| Section title to content | `rp-space-6` |
| Between page sections | `rp-space-12` |
| Between landing bands | `rp-space-20` to `rp-space-22` |

Use whitespace and dividers before putting every paragraph in its own card. Do not snap optical values (button padding 0.65rem by 1.15rem) to the scale.

## Sizes

- `rp-control-height` 44px for buttons, inputs, selects and navigation links, so neighbours line up, and in both dimensions on standalone and footer links. `rp-control-height-compact` 36px only for row actions in a compact data region and the copy button in a code bar.
- `rp-target-min` 24px is the hard floor for anything clickable.
- `rp-field-max` 30rem for a form field.

## Density

Data-heavy workspace pages fit more by three moves, in this order.

1. **Width.** The workspace container is 86rem, not 76rem, so tables keep their columns beside the rail.
2. **Compact data.** `data-density="compact"` on a data region sets tables, record lists and facts at 0.875rem with tighter rows and 36px row actions. About 30% more single-line rows fit.
3. **Lean list, rich detail.** When a record has more fields than fit as five or six columns, use a RecordList: scan columns in the row, everything else in the opened record.

| Property | Default | Compact |
|---|---|---|
| Cell text | `text-table-cell` 0.92rem / 1.5 | `text-table-cell-compact` 0.875rem / 1.4 |
| Header text | `text-table-head` 0.84rem | `text-table-head-compact` 0.8rem |
| Cell padding | 0.7rem by 0.9rem | 0.45rem by 0.75rem |
| Row action | 44px | 36px |

- Compact is for data only. Page titles, notices, forms, confirmations and a page's primary action keep their size.
- Never shrink type globally, and never go below 0.8rem.
- Never make sideways scrolling the default answer to a wide table; rank the columns and move the rest into the record.
- 36px is below the 44px preference and above the 24px floor; keep at least 8px between neighbouring row actions.

## Shells

| Shell | Container | Structure |
|---|---|---|
| Workspace | `rp-container-workspace` 86rem | `rp-rail` 12rem and a flexible main column |
| Documentation | `rp-container-docs` 86rem | 15rem sidebar, 46rem measure, 14rem table of contents |
| Design site article | `rp-container-reading` 76rem | `rp-measure-article` 48rem and an `rp-sidebar` 15rem table of contents |
| Focused task | `rp-container-task` 38 to 44rem | One column, no broad navigation |
| Landing | `rp-container-landing` 77.5rem | Hero, site wall, cane band, footer |
| Public status | Narrow, independent | Summary, service groups, history, incidents |

## Breakpoints

| Token | Value | What changes |
|---|---|---|
| `rp-bp-reflow` | 20rem | The floor: no page-wide horizontal scroll |
| `rp-bp-phone` | 40rem | The workspace rail becomes a wrapping row |
| `rp-bp-docs-nav` | 52rem | Documentation becomes one column |
| `rp-bp-tablet` | 56rem | Tablet layouts |
| `rp-bp-desktop` | 64rem | The reading shell's table of contents moves into the flow |
| `rp-bp-docs-toc` | 75rem | The documentation table of contents moves into the content |

The landing uses its own breakpoints. The site wall has one column through 45rem, two through 62.5rem and three on wider screens. At 45rem the hero, publishing band and footer stack.

Keep DOM order equal to visual order at every width. Tables and code may scroll inside a labelled local region; the page never does.
