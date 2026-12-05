Last updated: 2026-11-30 20:30

# Application-wide visual design system

## Current implementation

The Catalyst unification replaces the historical renderer paths listed in this
specification. Author Rapadura-owned controls and headings through
`frontend/src/ui`: Button, ButtonLink, Link, Heading, Input, Select, Textarea,
Checkbox, Table and Badge adapt the licensed Catalyst source. Use explicit
button variants (`primary`, `secondary`, `danger`, `plain`), heading levels and
native form attributes. Keep layout in Tailwind utilities and the brand palette,
typography and light/dark roles in `ui/theme.css` tokens. Avoid separate CSS
implementations of shared controls.

PageShell, Card, Field and inline Notice are first-party semantic compositions;
Catalyst has no Card, and its modal Alert does not replace a live status/alert
region. See `frontend/src/ui/catalyst/NOTICE.md` for provenance and adaptations.

Application, landing, public profile, Explore, docs, status and hosted trivia
sources live under `frontend/src/`. Critical native pages are authored under
`frontend/src/server-pages/` and compiled into `internal/gateway/webui/`; Go
supplies escaped request data and retains native authorization/POST handling.
The optional native secret module only clears password fields and confirms
removal. It does not fetch, persist or transmit secret values.

The old Go-authored page templates and UI selection flags are retired. GET
legacy bookmarks redirect to canonical routes; retired writes are refused.
Missing client assets provide canonical recovery, while critical native forms
remain complete without them. Exported tenant recipes retain independent
customizable designs and must never include licensed Catalyst source.

The sections below preserve the original design analysis and historical source
baseline. Current build/deployment contracts are in the `rtio/rapadura` repository
(`README.md`, "Browser releases").
No source update here establishes production deployment or human acceptance.

## Intent and scope

Extend the landing's identity across Rapadura's first-party browser surfaces.
Help members recognize where they are, understand an agent's request, and act
on their own resources with clear outcomes. Retain Lexend and the cane-sugar
palette. Use calmer reading and workspace layouts for dense information.

This is a design specification and synthetic visual reference, not a product
implementation. The user approved application-wide visual coverage. Specific
layout, component, localization and token choices below are recommendations
made during this review, not separately approved product decisions.

Excluded: new backend capabilities, changed authorization, a web publishing
editor, redesigns of hosted tenant apps, protocol changes, deployment and
changes to status-service behavior. Future browser workflows need
their own feature design and API review.

## Source baseline and coverage

Reviewed 2026-11-02, refreshed to `15cc9a9` during finalization after the public
status feature merged. The initial source review was at `460a783`. Source
existence is not deployment evidence.
The original landing observations in [landing.md](landing.md) are dated
2026-11-01 and remain historical.

| Surface | Source and route | Existing behavior | Design specification |
|---|---|---|---|
| Community landing | `landing/site/index.html`, `rapadura.net/` | Curated sites and publishing/docs handoffs | Original landing treatment and recommendations |
| Docs home | `internal/docsite/layout.html`, `style.css` | Shared PT/EN introduction, agent prompts and entry links | Landing identity, reading hierarchy, language controls |
| Docs article | Same renderer, `/docs/…` | Sidebar, table of contents, code, output, prompts, copy/disclosure | Reading shell, component and accessibility contracts |
| Personal workspace | `internal/gateway/web/me.html`, `/me` | Quotas, sites, tokens, activity, own requests, authorized decisions | Prioritized sections, readable inventory and outcome states |
| Owner review | `web/approvals.html`, `/approvals` | Access requests, pending/recent decisions and aggregate usage | Plan-review layout, action hierarchy and usage presentation |
| Secrets | `web/secrets.html`, `/apps/{host}/secrets` | Set/remove secrets; key/fingerprint metadata | Write-only form, contextual impact and result patterns |
| OAuth consent | `web/consent.html`, `/oauth/authorize` | Identify client/person/return host, approve or deny | Focused consent shell and explicit consequences |
| Sign-in and errors | `web/error.html`, `web.go`, `oauth.go` | GitHub redirects, callback errors, session/form/access failures | Consistent failure/recovery presentation |
| Public status | `infra/monitor/status-page.js`, `status.css` and `public-status.js` | Production-only availability/history UI merged in source; deployment not checked | Health, freshness, coverage and unknown-state contracts |

Supporting contracts were checked in `web.go`, `web_secrets.go`, `oauth.go`,
`internal/api/types.go`, `operations.go` and the docs copy/language script.
No live private account, credentials or production actions were used.

No standalone web site editor, publish wizard, variables editor, operation
detail page, token-creation form or role-management screen exists in this
baseline. The design covers site management through the current inventory,
secret page, request views and CLI/docs handoffs. It does not advertise those
missing browser controls as existing functionality.

## Principles

- **One identity, three layouts.** Expressive landing, quiet workspace, readable
  documentation. Status can reuse the brand without sharing operational state.
- **Context before action.** Show the account, exact target and relevant role
  before a decision, secret change or credential revocation.
- **Evidence before success.** A held build is not live; approved is not applied;
  an unavailable observation is not a healthy service.
- **Details remain available.** Summaries improve scanning; digests, plans,
  timestamps, recovery limitations and refusal reasons remain accessible.
- **People decide consequential changes.** Agents can request work according to
  existing grants; the visual system must not suggest they can decide approvals.
- **Native HTML first.** Use links, buttons, forms, tables and disclosures. Keep
  the landing script-free; add enhancement only where it helps an existing task.

## Foundations and themes

### Palette primitives

Use the fixed brand primitives from [landing.md](landing.md):
`molasses-950 #2b1a10`, `molasses-900 #3b2416`, `caramel-500 #e8884a`,
`caramel-400 #f0a26f`, `cane-100 #f3e2c9`, `sand-300 #c9b8a4`,
`ink-950 #221a13`, `ink-700 #4f4338` and `ink-600 #6f6357`.
Prefix shared CSS names with `--rp-`. A primitive never changes with a theme.

Keep the existing docs light/dark surfaces as the workspace starting point.
Theme selection follows the OS preference initially; a new persistent theme
picker is optional product work, not a requirement introduced by this spec.
The specimen's local switch is only a comparison tool.

### Semantic roles

Proposed mappings below are complete for these components. Consumers should
resolve role tokens; no component should depend on undefined `--side` or assume
that the accent is also a safe button foreground/background pair.

| Role (`--rp-` prefix) | Workspace/reading light | Workspace/reading dark | Marketing dark |
|---|---|---|---|
| `surface-page` | `#fcfaf6` | `#171310` | `#2b1a10` |
| `surface-raised` | `#f5efe6` | `#1d1814` | `#3b2416` |
| `text-primary` | `#221a13` | `#efe7db` | `#f3e2c9` |
| `text-secondary` | `#6f6357` | `#a69886` | cane at 78% |
| `border-subtle` | `#d8ccbb` | `#3d322a` | cane at 18% |
| `border-control` | `#8c7b68` | `#857461` | `#c9b8a4` |
| `surface-code` | `#f3ece2` | `#1b1613` | `#3b2416` |
| `link` | `#b5541c` | `#e8884a` | `#f0a26f` |
| `focus` | `#b5541c` | `#e8884a` | `#e8884a` |
| `action-fill` | `#e8884a` | `#e8884a` | `#e8884a` |
| `action-hover` | `#f0a26f` | `#f0a26f` | `#f0a26f` |
| `action-text` | `#2b1a10` | `#2b1a10` | `#2b1a10` |
| `selected-surface` | `#f3e2c9` | `#3b2416` | `#3b2416` |
| `selected-text` | `#221a13` | `#f3e2c9` | `#f3e2c9` |

`border-subtle` is for separators, not the only outline of an input. The
stronger `border-control` distinguishes controls. On cane/caramel-colored
brand blocks, use ink for text, molasses for focus and a separately checked
link color. Do not reuse the docs light accent on cane for normal text:
that pair is only 3.89:1. Body text on cane uses ink/ink-700.

### Semantic feedback colors

The following are proposed additions for notices and status text, paired with
the listed tinted surfaces. Text and an optional symbol always identify the
meaning; do not use a dot or hue alone.

| Meaning | Light text / surface | Dark text / surface | Suggested symbol |
|---|---|---|---|
| Success | `#28613e` / `#e9f2e9` | `#a2d5ac` / `#203126` | Check |
| Attention / waiting | `#875000` / `#fff1d5` | `#f1ca79` / `#352b19` | Clock or exclamation |
| Error / destructive | `#9e352a` / `#fbece7` | `#ffb4a7` / `#39221d` | Exclamation |
| Information | `#245e78` / `#e9f1f5` | `#9dcfe5` / `#1e2d34` | Information |
| Unknown / neutral | Secondary text / raised surface | Secondary text / raised surface | Question or dash |

Do not turn brand-card colors into health categories. `pending`, `approved` and
`queued` can share an attention color but keep their own labels and next steps.
Never collapse them into one generic “success” badge.

### Type, spacing and density

Keep self-hosted Lexend. Weight falls as size rises: display type of 2.5rem
and up is 500, headings and actions 600, interface labels and navigation 500,
body 400. Nothing is set above 600; the docs' former 700-weight h1 is retired.
Use the system monospace stack for code, commands, digests and fingerprints
only. Every text style is defined in `tokens.json` and shown on
[the tokens page](https://design.rapadura.net/foundations/tokens/).

| Role | Recommended workspace/reading size | Use |
|---|---|---|
| Page title | 1.8–2.2rem / 1.15 | One h1; preserve heading order |
| Section title | 1.3–1.45rem / 1.3 | Major account/docs sections |
| Subheading | 1.05–1.12rem / 1.35 | Review details, grouped controls |
| Body | 1rem / 1.55–1.6 | Explanations and forms |
| Table content | .9–.95rem / 1.5 | Dense but readable inventory |
| Supporting metadata | .8–.85rem / 1.5 | Supplementary dates and channels |
| Interactive labels | At least .875rem | Plain verbs; no all-caps status labels |

Landing display type stays on the landing. Quota numbers are a compact summary,
not the dominant screen content. Do not shrink essential mobile data to fit a
desktop table. Keep the 4px spacing base and landing's 14px card/12px action
radii; use 8px inputs and disclosures. Use whitespace/dividers rather than
placing every paragraph inside its own card.

### Density for data-heavy pages

Account and owner pages must fit their information without shrinking type
globally or scrolling tables sideways by default. Apply these in order:

1. **Width.** The workspace container is 86rem.
2. **Compact data.** `data-density="compact"` on a data region sets tables,
   record lists and facts at .875rem with tighter rows and 36px row actions.
   Titles, notices, forms and a page's primary action keep their size.
3. **Lean list, rich detail.** When a record has more fields than fit as five
   or six columns, use a RecordList: scan columns in the row and the rest of
   the record opened in place, with the link to its own page.

36px is below the 44px preference and above the 24px WCAG AA floor. See the
[components](https://design.rapadura.net/components/data/) and the composed
[workspace screen](https://design.rapadura.net/components/screens/).

## Layout and information architecture

### Workspace shell

Use the current logged-in identity in the header, a documentation link and an
explicit sign-out action. Proposed section navigation links to actual `/me`
anchors: Overview (top), Sites, Machines and agents, Activity, Requests. Show
“Owner review” only where the server-authorized view exposes it. Do not put a
global Approvals link on every person's menu.

At wide sizes use a compact 12rem local navigation rail and a flexible main
column inside a proposed 86rem outer container (raised from 76rem so data
tables keep their columns). This rail is a presentation
recommendation using existing anchors, not new routes. On small screens, use
wrapping links or a native disclosure above the content; preserve useful access
without JavaScript. Prefer one page title and one primary action per section.

Do not infer ownership from the logged-in person's name. Show personal and
shared app context wherever the server supplies it. The platform owner can
have broader access; continue to explain whose resource is being changed.

### Documentation shell

Retain the current 86rem reading layout, 15rem sidebar, 14rem table of contents
and 46rem content measure. At 75rem or below move the TOC into the content flow;
at 52rem or below expose the mobile navigation control and a single column.
Maintain language labels, active-page indication, markdown links and TOC anchors.
The current renderer uses enhancement for navigation/copy; preserve a usable
reading path if that enhancement fails.

### Focused task shell

OAuth consent, session/access errors and consequential confirmations use a
single readable column (roughly 38–44rem). Keep the identity and target visible.
Avoid the workspace's broad navigation during a consent decision. A confirmation
may be inline, a separate server page or an accessible dialog; it is a proposed
presentation change, not a current route.

### Public status shell

The public status page lives outside the account workspace. Its current renderer
is in `frontend/src/status/` and its public data comes from
`infra/monitor/public-status.js`. Show only services on the production
allowlist. Keep private hostnames, owner and token identifiers, secret-bearing
URLs and unapproved tenant inventory out of the page.

Place the last observation time and check cadence beside the overall summary
on wide screens and below it on phones. Let the summary copy use the full
card width on phones. Put a refresh failure or a notice about a static
observation immediately before the overview so readers know how fresh it is.

Group the 30- and 90-day history links together and mark the selected period.
Keep the links usable without JavaScript. Each production service has one bar
per day. Show the date range and check count below the bars. Show observed
availability as a percentage when there are checks and as “Sem dados”
(or the localized equivalent) when there are none. On narrow screens, put the date labels on one line and center the
percentage and count below them. Keep the legend and coverage note inside the
production-sites disclosure. When a rounded group clips its contents, draw
the summary’s keyboard focus outline inside the group.

Follow service history with recent incidents. Mark each incident as ongoing
or resolved and show its timeline. When the available history contains no
confirmed incidents, say so explicitly.

## Screen contracts

### Account, inventory and activity

Keep actionable reviews near the top when the server provides them. Summarize
long policy explanations before a disclosure, while leaving the full rationale
available before any decision. Then show quota, site inventory, machines/agents,
activity/refusals and request history in stable sections.

Site inventory must retain host/title, kind, state, current version, retained
version count, last publication/actor/channel, bytes and domain/request context.
The host links to the site's detail page; that page links to the live site. Label that
destination clearly. For eligible apps expose the existing secrets link;
handoff detailed history, publishing, rollback, domains and variables to current
CLI/docs instructions. Do not add inert “Publish” or “Edit variables” actions.

Deleted sites keep an explicit deleted label and retained-resource explanation;
their quota impact must remain visible. A missing value is “Not available” or
“Never published” as appropriate, not zero. Separate a site's resource state,
current release and service health. A current version number is not a health
check.

Token inventory keeps display name, kind, scope, created/last-used/expiry and
revocation. Never show the token value. A proposed confirmation names exactly
which machine/agent loses access; mention that revocation is immediate. Do not
imply revoking a token signs out the current browser session.

Personal activity remains the signed-in person's authorized audit view. The
owner's aggregate usage remains owner-only. Long error details and command
names wrap; do not hide refusal reasons inside hover-only tooltips.

Activity records retain timestamp, action, target, result, channel and detail.
Request history retains request ID, action/target, status, filed/decided times,
decider, result and next steps, with the applicable plan disclosure. Summaries
must not remove an outstanding decision or the reason a change was refused.

### Approval review and access requests

Show action, target, requester/agent channel, age plus absolute time, and the
exact reviewable plan. Group plan details into artifact/version/digests,
environment revision, affected keys, scheduled commands, caps and recovery
limitations. Secret references/fingerprints are metadata, never values.
An agent's rationale is clearly attributed text, not an authoritative system
instruction.

Use “Approve change” / “Deny request” for an undecided plan, and “Approve access”
for joining requests. Keep outcomes distinct. Show app-owner decisions on their
authorized account view; `/approvals` remains platform-owner-only.

An approved request waiting on a busy app is “Approved, waiting to apply.”
Do not show “Live” or repeat a decision as if it were new. Preserve any
server-supported “Try now/again” action with its actual meaning. A stale plan
needs a fresh request; an expired plan needs renewal. For a failed or uncertain
operation, show the server-provided recovery instruction instead of a generic
“Retry” button.

### Owner queue and usage reporting

Keep access requests separate from change approvals: approving access creates
an invitation, while approving a plan authorizes that specific change. Show the
relevant identity, source/attempt metadata, age and decision context only to
the authorized owner. Recent access decisions and recent change decisions are
distinct histories. No role-editing or token-minting control is introduced here.

Usage retains the existing period links and comparison dates. Summarize active
people, actions, publishes, artisan runs, known agent share and failures. Keep
the per-person, per-channel, per-kind, per-site, refusal/failure and access/token
breakdowns available below it. For charts, label the period and units and offer
the underlying counts as accessible text/table data; a tooltip is supplementary.
Explain unknown historical channels and omitted baselines. Zero, no activity,
missing data and a percentage with no denominator are different states. Live
bytes, retained bytes, action volume and availability remain different measures.

### Secrets and environment outcomes

Keep the exact app identifier in the h1 and beside the submit action. Label
the name/value inputs explicitly. The name rule currently is uppercase letter
followed by uppercase letters, digits or underscores, max 64 characters; value
is required and capped at 4096 in the form. Use the existing server validators
as the authority rather than treating the HTML constraints as enforcement.

A saved secret has no reveal or copy-value control. Entering a replacement
never pre-populates the old value. Show key, fingerprint, setter and timestamp
afterward. The app runtime may use a secret; people and agents cannot read it
back through the management UI. Do not offer secret-bearing downloads, log
snippets, analytics events or clipboard exports. Non-secret variables remain
separate and can have visible values according to current permissions.

Before set/replace/remove, explain the effect for the actual target:

- Container app: runtime-only secret; build does not receive it. Result can
  indicate redeployed version, inclusion in an in-flight publish, or next publish.
- Laravel community app: a member's request can wait for owner approval; an
  applied revision can run config cache and health checks, with recovery behavior
  reported by the server. Do not reuse the container-only promise universally.

After submission, use the actual outcome returned by `web_secrets.go`: “Waiting
for approval; nothing changed”, “Applied and checked”, “Included in the current
publish”, or “Saved for the next publish”. The green styling of a flash message
alone must not imply immediate application. If the result is unknown, show
uncertainty and the next inspection step instead.

On validation failure preserve safe context such as the key name; clear the
secret value. On an expired form/session reauthenticate/reload before entering
it again. Show a focused confirmation before replacing/removing where the
consequence warrants it; never pretend removal is reversible by revealing the
old value.

### Documentation, code, prompts and language

Keep code, output and agent prompts visually distinct. Copy only executable
code/prompt text, preserving its intended line breaks; do not copy caption,
button or disclosure labels. Output-only blocks have no copy action. A collapsed
prompt still offers its existing copy control. Clipboard feedback confirms
success only after the write resolves; on failure reveal/selectable text and
explain the manual path. Use the renderer's existing localization behavior.

PT/EN navigation identifies the actual destination language; an untranslated
English page is labeled as such. Proposed workspace UI copy uses Portuguese
to align with the community landing, with English equivalents during migration.
This does not claim the current English gateway templates are translated or
require adding a language preference feature. Do not change CLI commands, API
codes, env names or digests when translating labels.

### OAuth, sign-in and errors

GitHub handles identity. Use an honest handoff rather than adding password or
email login fields. Consent names the registered client, signed-in account,
authorized scope/target model, return host, duration/revocation path and the
decisions that remain human-only. Exact grants still come from the server;
do not broaden them through generalized marketing copy.

The return host is a destination label, not an arbitrary navigable link. Keep
Approve and Deny distinct, with neither auto-selected or auto-submitted. “Not
your account?” returns through the supported sign-out/start-again path. Preserve
CSRF and validated OAuth fields when implementing; client text never bypasses
redirect validation.

Errors identify what failed, whether anything changed, and the supported next
step. Distinguish not invited, permission denied, expired login/session/form,
not found, validation, rate/capacity refusal and unavailable/uncertain result.
Use the server's `retry_after` where supplied. Do not retry a mutation simply
because its answer was lost. Keep recovery instructions and correlation IDs
available without exposing secrets or other people's resources.

## Shared component contracts

All controls require a clear accessible name, logical reading order, keyboard
operation and a visible focus state. These are proposed shared contracts; they
do not assert that today's markup already implements every state.

| Component | Contract | States and mobile behavior |
|---|---|---|
| Navigation/breadcrumb | Real destination, active marker plus text, resource context | Current/hover/focus; wrap without clipping; don't invent routes |
| Button/link | Button changes state, anchor navigates; label the outcome | Default/hover/active/focus; unavailable action has a nearby reason; pending only with real work |
| Text/select/textarea | Visible label, hint and optional error linked by IDs | Empty/filled/focus/invalid/read-only/disabled; 44px preferred target, full-width on narrow forms |
| Secret input | Empty password field; no saved-value reveal | Required/error/submitting/cleared; no persistence or automatic old-value restoration |
| Checkbox/radio | Native control with clickable label | Unchecked/checked/focus/disabled; identify any destructive choice explicitly |
| Table | Caption/context, column headers, stable identifier and row actions | Empty/partial/error; scroll locally only when necessary or render labeled mobile records |
| Resource summary | Compact quantity, unit, denominator and retention context | Zero differs from unavailable/unlimited; don't invent a percentage for no limit |
| Badge/status | Text label, optional symbol, category distinct from health | Pending/applied/failed/unknown etc.; never use color alone |
| Notice | Outcome, target, next step; persistent for important results | Info/success/attention/error; no disappearing-only critical result |
| Disclosure | Native details/summary where possible | Open/closed/focus; action-critical context is visible before approval |
| Confirmation/dialog | Name exact target and impact; explicit cancel and action | Focus enters/restores; modal traps focus, Escape/cancel closes; no hidden background interaction |
| Code/prompt block | Copyable input separated from non-copyable output | Idle/copying/copied/copy-failed; text stays available with JS failure |
| Progress/operation summary | Phase, target, actor, timestamps, reason and next action | Queued/running/final/uncertain; no made-up completion percentage |
| Timeline/usage chart | Text summary, period/units and accessible underlying values | Zero/no-data/partial; comparisons include baseline, never mix usage with health |
| Empty/error state | State what is absent and give an authorized next step | No resources, none pending, filtered empty, unavailable and access denied remain distinct |

The specimen's confirmation is inline; it does not implement a modal focus
trap. If a modal is later chosen, follow
[W3C APG Dialog](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/), including
focus containment, Escape, a visible cancel action and focus restoration.

## Outcome vocabulary and state matrix

Request status, operation status, release state and service health are separate
fields. Derive presentation from the authoritative state plus its reason and
receipt; never infer “live” from a successful HTTP response alone.

| State or event | User-facing meaning | Allowed recovery/presentation |
|---|---|---|
| Initial document load | Page is arriving | Render server content; no fabricated persistent spinner |
| In-flight enhanced action | Request sent, answer pending | Busy label with preserved context; prevent accidental duplicate submission |
| No sites/tokens/activity | Authorized list is empty | Explain the real CLI/agent/connection entry point |
| No pending reviews | Nothing requires a decision | Reassure briefly; keep recent results accessible |
| Validation failure | Input refused | Field text plus summary; preserve safe input, clear secret |
| Not invited / forbidden | Login exists but access is missing | Explain the appropriate approval/owner path; don't leak a private target |
| Session/CSRF expired | Old form cannot be replayed | Sign in/reload and review again; don't silently resubmit |
| Request pending | Human decision needed | “Waiting for approval”; no applied/live claim |
| Request approved, not applied | Decision exists, execution still waiting | Show wait/conflict/result and server-supported next steps |
| Request stale/expired/denied | This approval cannot authorize the desired work | Explain new-plan/renewal/denial path; no blind retry |
| Operation `awaiting_approval` | Stored operation is held for a human decision | Show its approval reference and current release separately; no running/live claim |
| Operation queued/running | Accepted or underway | Named phase and timestamps; show cancellation only when supported for that actor |
| Operation succeeded with reason held | Work completed but artifact waits for approval | “Built, waiting for approval”; never “Published” |
| Operation succeeded with applied receipt | Authoritative result confirms applied change | Name version/revision and checks only when present |
| Failed/cancelled | Work failed or stopped at a safe point | Explain actual residual state; don't promise that all prior effects were undone |
| `needs_attention` / `uncertain_result` | Outcome requires inspection | Persistent attention notice; follow receipt's owner/recovery instructions before retry |
| Health unknown/stale/unverified | No current evidence of availability | “Sem dados” with observation age/coverage; no healthy green fill |
| Clipboard write resolved/rejected | Copy succeeded/failed locally | Announce success only after resolution; offer manual selection on failure |

Dynamic non-blocking status updates use an appropriate polite live region.
Errors can use a focused summary or carefully scoped alert; do not announce
every history row as it loads. Full-page redirects are context changes and
need a clear heading/outcome, not an extra noisy live region. See
[WCAG 4.1.3](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html).

## Responsive and accessibility acceptance

- At 320 CSS pixels, primary page content reflows without page-wide horizontal
  scrolling. Wrap long domains, fingerprints and plans with meaningful grouping.
  Tables/code that need two dimensions can scroll in a labeled local region;
  keep row identity, action context and column headings available.
- On mobile, prefer a site name/state/version summary with labeled secondary
  fields. Preserve all data and available actions. Avoid duplicated accessible
  tables/cards; use one semantic representation or hide the inactive one from
  both layout and the accessibility tree.
- Keep DOM order equal to visual order. Headers/sticky chrome must not cover
  focused controls, anchor headings or validation summaries.
- Prefer 44px controls. Verify actual target geometry/spacing against WCAG AA;
  44px is a design recommendation, not the AA minimum of 24px with exceptions.
- Recheck normal text at 4.5:1, large text and required non-text indicators at
  their applicable thresholds in every skin/state. Do not reuse low-contrast
  decorative separators as input boundaries or the only selected indicator.
- Labels, text and shapes communicate states in addition to color; follow
  [WCAG 1.4.1](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).
- Add skip links, proper landmarks and sequential headings. Use native form
  semantics, visible required/error text and `aria-describedby`/`aria-invalid`
  as appropriate. Do not remove the browser outline without an equivalent.
- Respect reduced motion. No animation is required for understanding status.
  Preserve understandable output with zoom, text enlargement and high-contrast
  settings; never rely on a hover-only tooltip for required information.
- For public status history/charts, provide equivalent textual observations,
  period totals and explicit gaps; do not count unknown intervals as success.

## Source-backed improvements

| Priority | Observation at baseline | Proposed improvement |
|---|---|---|
| First | `.btn.approve` uses white on caramel in dark mode (2.61:1) | Explicit action fill/text pair; verify all contexts |
| First | `.btn`, `.notice`, `.card` reference undefined `--side` | One defined semantic surface role and explicit overrides |
| First | Account reviews and secrets can be approved/held without being applied | Persistent outcome language derived from request + operation + receipt |
| Next | `/me` mixes long policy text, reviews and many table columns | Prioritize actionable reviews; use disclosures and responsive record layouts |
| Next | Similar navigation/buttons/radii vary between surfaces | Shared contracts and primitives, with distinct layout skins |
| Next | Gateway English differs from Portuguese public surfaces | Review PT/EN UI copy together; preserve actual docs language destinations |
| Next | Consequential row actions are generic (“Approve”, “Remove”, “Revoke”) | Keep target context visible; add contextual labels/confirmations where needed |
| Later | The status module already uses these brand token names | Coordinate semantic roles during workspace adoption; preserve its evidence model |

These are source-backed design opportunities, not measured user-research or
conversion findings. Existing automatic tests protect behavior; they do not
establish a complete visual/accessibility result.

## Adoption boundaries and validation

Keep this proposal separate from product implementation. A future implementation
can introduce shared CSS primitives and component styles without requiring a
JavaScript framework, new package, theme service, component generator or router.
Leave exact file organization/class naming to the implementer. Treat changes
to the independent status service as separate implementation work.

The change author updates affected views without changing authorization or
receipt semantics. A reviewer verifies conditional navigation, held/stale/error
paths, secret privacy and CLI/agent handoffs. The release operator uses normal
repository procedures and separately checks deployed pages.

For implementation, preserve meaningful tests under `internal/gateway` (web,
cookies, secrets, approval/auth and operation cases), `internal/docsite`, and
`landing`; run `scripts/check.sh`. Exercise fake/loopback fixtures for authorized
and refused roles. Inspect rendered desktop/mobile light/dark, keyboard/focus,
zoom, copy failure and form/session errors. No real owner token, production
mutation, real secret or live artisan command is needed for visual validation.

The standalone [visual reference](application-design-system.html) uses synthetic
data and illustrates the contracts. It is not a browser test of production
templates, an accessibility certification, or evidence that the proposed
layouts are live.
