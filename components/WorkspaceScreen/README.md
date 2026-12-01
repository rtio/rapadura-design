# WorkspaceScreen

The workspace screen composes the quiet layout: header, local rail, one page title and stable sections, built to fit a full account on one screen.

It is the `/me` account view from the application specimen, built only from the components in this system: Navigation, Notice, ResourceSummary, RecordList and Table.

## How it fits the information

1. **Wider container.** `rp-container-workspace` is 86rem, so tables keep their columns beside the 12rem rail.
2. **Compact data.** The inventory, tokens and activity sit in one `data-density="compact"` region: 0.875rem cells, tighter rows, 36px row actions. The title, notice and summary above it keep their normal size.
3. **Lean list, rich detail.** Sites are a RecordList: five scan columns per row; retained versions, actor, channel, domain, open request and health open in place, with the link to the site's own page.

## Order

1. Actionable reviews first, when the server provides them.
2. Quota and count summary.
3. Site inventory.
4. Machines and agents.
5. Activity and refusals, then request history.

## Rules

- 86rem container, 12rem rail, flexible main column. Below 40rem the rail becomes a wrapping row and records show labelled cells.
- One h1. No primary action on this screen: its consequential actions are secondary row buttons that lead to a Confirmation naming the target.
- Light or dark theme, following the OS. Never the marketing theme.
- All data is synthetic.
