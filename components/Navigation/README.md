# Navigation

Navigation links to real destinations and marks the current one with a surface, weight and `aria-current`.

## Classes

| Class | Use |
|---|---|
| `rp-header` | The page header: brand, primary navigation, identity and sign-out. |
| `rp-nav` | Horizontal links that wrap. No menu dependency, no JavaScript. |
| `rp-rail` | The 12rem local navigation of the workspace. Becomes a wrapping row at 40rem and below. |
| `rp-identity` | The signed-in account and role. |
| `rp-shell` | The rail and main column grid. |
| `rp-container` | Centres the page at `rp-container-workspace` with the `rp-gutter`. |
| `rp-stack` | A vertical stack of blocks, 16px apart. |

## States

Default, hover (`rp-surface-raised`), focus, current (`rp-selected-surface`, `rp-selected-text`, weight 600).

## You provide

Real routes or anchors, `aria-label` on each `nav`, `aria-current="page"` (or `"location"` for anchors), the identity text and an explicit sign-out.

## Rules

- Do not invent routes. The rail links to actual anchors: Overview, Sites, Machines and agents, Activity, Requests.
- Show "Owner review" only where the server exposes it. Never a global Approvals link on everyone's menu.
- Current is never tint alone: it also takes weight 600.
- Links wrap rather than clip. Each is 44px tall.
- During a consent decision, drop the broad navigation.
