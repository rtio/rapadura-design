Last updated: 2026-12-06 13:20

# Landing visual foundations and recommendations

Original landing review: 2026-11-01. The scope has since expanded; start with
[the application-wide system](application.md) or [the design index](README.md).
The live/source observations below are historical and require a fresh check
before implementation.

Status: proposed landing design specification, based on the reviewed landing
page. It documents the existing visual language and recommends refinements. It
does not change or deploy the landing page. Open `landing-design-system.html`
beside this file for a visual specimen. The specimen illustrates the proposal;
it is not a screenshot of production.

## Purpose and direction

Help people discover the PHP Com Rapadura network and understand how to publish
their own site. Keep the community's identity: raw cane sugar, warm browns,
caramel blocks, generous Lexend typography, and real community projects.

The landing serves two audiences: visitors looking for a community project and
members looking to publish. The directory is the central content; publishing is
the primary action. Documentation and account pages can share the foundations
without adopting the landing's large type or directory layout.

These are design recommendations, not user-approved implementation decisions.
The scope excludes a service architecture redesign, new hosting capabilities,
automatic site discovery, and changes to authorization.

## Evidence and boundaries

Reviewed on 2026-11-01 against repository baseline `a2638b9`:

- `landing/site/index.html`: palette, typography, components, content, layout
  and motion. Nine curated links; no runtime JavaScript.
- `internal/docsite/style.css`: existing light/dark documentation skins using
  Lexend and the same brand colors.
- `internal/gateway/web/layout.html`: account-page components reuse the docs
  stylesheet with local overrides.
- `landing/landing_test.go`: metadata, assets, site links and the script-free
  page are existing requirements.
- `docs/pt/comecando.md`: publishing requires invitation approval.
- Read-only retrieval of [the live landing](https://rapadura.net/) confirmed
  the same layout/CSS, with one copy difference: live says “Sites estáticos ou
  WordPress”; source says “Sites estáticos, com cada versão guardada.” Resolve
  the supported public promise before the next landing release. This review
  does not establish which hosting capabilities are enabled in production.

The color ratios below come from source sRGB values. They do not constitute a
browser, screen-reader, performance or complete accessibility audit. The proposed
layout and copy changes have not been tested with community members.

## Foundations

### Color

Retain these existing palette primitives. Use fixed shade names so a primitive
never changes value with the page or theme.

| Proposed primitive | Existing name | Value | Intended use |
|---|---|---|---|
| `--rp-molasses-950` | `--molasses` on landing | `#2b1a10` | Landing canvas, text on caramel |
| `--rp-molasses-900` | `--molasses-2` on landing | `#3b2416` | Raised dark surfaces, inverse hover |
| `--rp-caramel-500` | `--caramel` | `#e8884a` | Primary action, occasional featured block |
| `--rp-caramel-400` | `--caramel-2` | `#f0a26f` | Primary action hover |
| `--rp-cane-100` | `--cane` | `#f3e2c9` | Dark-surface text, light section background |
| `--rp-sand-300` | `--sand` | `#c9b8a4` | Secondary text on raised dark surfaces |
| `--rp-ink-950` | `--ink` | `#221a13` | Text on cane |
| `--rp-ink-700` | `--ink-2` | `#4f4338` | Body copy on cane |
| `--rp-ink-600` | `--ink-3` | `#6f6357` | Supporting text on cane |

Components consume semantic roles, rather than raw palette names. Proposed
landing mapping:

```css
:root {
  --rp-surface-page: var(--rp-molasses-950);
  --rp-surface-raised: var(--rp-molasses-900);
  --rp-surface-inverse: var(--rp-cane-100);
  --rp-text-primary: var(--rp-cane-100);
  --rp-text-secondary: rgb(243 226 201 / 78%);
  --rp-text-inverse: var(--rp-ink-950);
  --rp-text-inverse-secondary: var(--rp-ink-700);
  --rp-action-fill: var(--rp-caramel-500);
  --rp-action-hover: var(--rp-caramel-400);
  --rp-action-text: var(--rp-molasses-950);
  --rp-focus: var(--rp-caramel-500);
}
```

The cane section locally maps its primary/secondary text to ink and its action
to molasses with cane text. Focus uses molasses on cane/caramel, cane on raised
dark cards, and caramel on the page canvas. Keep these context overrides with
the component instead of relying on a global accent alone.

The docs retain their existing light/dark semantic palettes and denser reading
layout. Today `--molasses` changes meaning across those skins. Introduce shared
primitives before migrating consumers; do not blindly replace every accent with
caramel. No new build step or token package is necessary for this design.

| Source color pairing | Calculated contrast | Rule |
|---|---:|---|
| Cane on molasses | 13.14:1 | Default dark-surface text |
| 78% cane on flat molasses | 8.46:1 | Supporting landing text; recheck over gradients |
| Molasses on caramel | 6.40:1 | Primary button text |
| Ink-600 on cane | 4.59:1 | Existing small card text; do not lower opacity |
| Sand on molasses-900 | 7.50:1 | Supporting dark-card text |
| `#4a2e1c` on caramel | 4.74:1 | Existing caramel-card supporting text |
| White on caramel | 2.61:1 | Avoid for normal text, including shared buttons |
| Docs light accent `#b5541c` on cane | 3.89:1 | Avoid for normal text on cane |

Normal text requires at least 4.5:1 under
[WCAG 2.2 SC 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).
Passing these pairs alone does not establish page conformance.

### Typography

Keep self-hosted Lexend with the current system sans-serif fallback. Use 400 for
body, 500 for navigation, 600 for headings up to 2rem and for actions, and 500
for the display, section heading and other type of 2.5rem and up: the larger the
type, the lighter it is set. No additional display font is needed; monospace
belongs to code examples in documentation.

| Role | Existing size | Line height / use |
|---|---|---|
| Display | `clamp(2.25rem, 6.1vw, 4.5rem)` | 1.06; landing h1 only; max 22ch |
| Section heading | `clamp(2rem, 3.6vw, 2.7rem)` | 1.12; publishing band; max 20ch |
| Directory heading | 1.45rem | Retain current hierarchy above the wall |
| Card title | 1.2rem | 1.2; short project names |
| Lead | `clamp(1.1rem, 1.6vw, 1.3rem)` | 1.5; max 36rem |
| Body | 1rem | 1.55; explanations and controls |
| Card description | .95rem | 1.4; supporting project information |
| Metadata | .8rem | 1.2; secondary domains, never the only link label |

Keep Portuguese content and sentence case. The community name is
**PHP Com Rapadura**. Use natural Portuguese in examples, not placeholder copy.
Retain balanced headings and comfortable reading measures. Permit long names
and domains to wrap without clipping; prefer `overflow-wrap:anywhere` over
breaking every domain character by default.

### Spacing, shape and layout

Formalize a 4px spacing base: 4, 8, 12, 16, 24, 32, 48, 64, 80 and 88px. Existing
optical values such as 20px card padding and 14px corner radii remain deliberate
exceptions. Do not mechanically change every margin to fit the scale.

- Outer page: 72rem maximum, including its horizontal padding.
- Gutters: 1.5rem, reduced to 1rem at 40rem and below.
- Site wall gap: .75rem. Card radius: 14px. Action radius: 12px. Focus radius:
  6px. Avoid decorative shadows; the raised dark card uses its existing inset
  border to distinguish its surface.
- Above 56rem: four columns, selected editorial cards span two.
- Above 40rem through 56rem: two columns, first card spans both.
- At 40rem and below: one column, all cards have natural width, and the hero action pair stacks at full width.
- The directory heading carries zero bottom margin inside its spaced header row.
- The publishing explanation and footer collapse at 56rem. Preserve DOM reading
  order; avoid CSS reordering that disagrees with keyboard navigation.
- Card heights are minimums (11rem desktop, 9.5rem mobile), not clipping limits.

## Component contracts

| Component | Anatomy and behavior | Required states / constraints |
|---|---|---|
| Brand link | Existing rounded caramel mark plus Rapadura Network wordmark | Link to home; decorative SVG hidden from assistive technology |
| Section navigation | Sites, Como publicar, Comunidade | Visible hover and focus; wrap naturally; no menu dependency |
| Primary action | Caramel fill, molasses text, clear verb | Default, caramel-400 hover, visible focus, pressed feedback; use an anchor for navigation |
| Quiet action | Transparent fill, cane text, inset outline | Hover strengthens outline; focus remains distinct from hover |
| Inverse action | Molasses fill, cane text, on the cane band | Default, molasses-900 hover, molasses focus outline |
| Site card | Name, description, optional editorial label, domain; one wrapping anchor | Default, hover, focus, active; whole card is one target; no nested buttons |
| Publishing explanation | Heading, invitation prerequisite, short steps, documentation link | Plain HTML; no artificial progress indicator |
| Editorial label (proposed) | Text such as “Edição de 2025” | Describes content age; never implies availability or service health |
| Footer | Community identity and useful external destinations | Readable grouping, visible focus, descriptive links |

The three card colors are brand treatments, not categories or success/warning
states. Use caramel sparingly for editorial emphasis. Use explicit text for
“Edição de 2025”; do not communicate archival status through color alone.
Only call a site “upcoming” when a maintainer has verified the event's date.

The landing has no form, async task or disabled action today. Do not add fake
loading, error or disabled states to it. Future transactional components should
define those states in their own feature spec; an unavailable navigation link
should become explanatory text rather than a disabled-looking anchor.

## Recommended landing composition

Retain the current header, hero, directory, cane publishing band and footer.
Improve their content hierarchy within that structure:

1. **Hero:** keep the community headline. Shorten the supporting explanation;
   let the directory demonstrate what the network hosts. Keep “Publicar um
   site” as the primary action and “Conhecer a comunidade” as the quiet action.
   Add “Publicação para membros com convite aprovado.” next to the publishing
   action, rather than surprising someone after GitHub login.
2. **Directory:** show ongoing projects prominently. Give dated past events an
   “Edições anteriores” group or an explicit year label. Keep every existing
   destination discoverable. The exact grouping is an editorial decision for
   the community maintainer; a year label does not mean the site is offline.
3. **Publishing band:** explain the actual sequence: invitation approval,
   connecting an agent, then publishing and receiving an address. Example
   heading: “Seu próximo site começa aqui.” Keep version rollback as supporting
   reassurance, with its scope aligned to the supported publishing lane.
4. **Documentation handoff:** send the Portuguese publishing action to
   [Começando](https://agents.rapadura.net/docs/pt/comecando.html), with a secondary
   [Conectando seu agente](https://agents.rapadura.net/docs/pt/agentes.html) link
   where relevant. Both destinations returned HTTP 200 during this review.
5. **Footer:** retain community links. Consider “Minha conta” only if members
   report difficulty finding their account; it need not compete with the main
   publishing action.

The HTML specimen shows proposed hero copy, invitation helper text, existing
site-card treatments, and a proposed historical-event label. It is a component
board, not the complete nine-site landing or a new product interface.

## Suggested improvements, in priority order

| Priority | Improvement | Evidence / expected benefit | Review criterion |
|---|---|---|---|
| First | Make invitation approval explicit and deep-link PT onboarding | Landing omits a documented prerequisite; new publishers get a clearer next step | A newcomer can explain who can publish and where to start |
| First | Reconcile WordPress/static wording between live and source | Confirmed one-line content drift | Deployed copy matches the supported public promise |
| Next | Separate ongoing projects from past editions | Directory mixes community projects with 2019/2025 events | Visitors distinguish a past edition without opening every site |
| Next | Standardize semantic tokens and component contrast | Existing docs/landing names differ; white on caramel is only 2.61:1 | Each shared component has verified foreground/background pairs in its actual skin |
| Next | Improve mobile targets and domain wrapping | Navigation has no explicit minimum target height; long domains use `break-all` | Easy taps, no clipping or horizontal page scrolling at 320px |
| Later | Remove the hardcoded “Nove hoje” or derive it when generating the static HTML | Count is maintained separately from the nine links | Adding a site cannot silently make the count wrong |

These are hypotheses about usability, not measured conversion findings. Keep
the identity and script-free delivery. Nine curated links do not justify a
search interface, filters, a front-end framework, or a token-management service.

## Accessibility, motion and validation

Preserve the existing labeled navigation, semantic landmarks, visible keyboard
focus and reduced-motion handling. Add a skip-to-content link. Keep DOM order
logical and consider headings within site cards if testing shows navigation by
headings would help directory visitors.

For explicit controls, prefer a 44px usable target height, and hold 44 by 44px
in both dimensions on standalone and footer links so narrow labels (such as `X`)
stay comfortable to tap. WCAG AA's
[SC 2.5.8 minimum](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
is 24 by 24 CSS pixels with exceptions, including spacing; the source alone
does not prove a target-size failure. Keep focus outlines unclipped on cards.

Retain brief response transitions (150–180ms); use the existing 700ms settling
animation only for the landing introduction. Do not carry a stagger into every
documentation page. Reduced-motion users get no animation or smooth scrolling.

Before implementing or releasing a landing change, validate keyboard order and
focus, 320px reflow, large text/zoom, long Portuguese names, mobile taps, and the
actual rendered contrast of every state. The 320px requirement comes from
[SC 1.4.10](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html).
Run the existing landing tests and `scripts/check.sh` for implementation work;
use the real-nginx checks if routing/templates change. Re-read the deployed
page after release. A design specimen preview does not establish any of these
production results.

## Ownership

- Community maintainer: approves page wording, site grouping, links and the
  supported publishing promise.
- Front-end implementer: owns tokens, component states and responsive behavior.
- Reviewer: checks accessibility in rendered landing/docs/account contexts and
  verifies existing tests remain meaningful.
- Release operator: uses the repository release/deploy procedures and confirms
  the live page after deployment.

The implementer may choose CSS file organization and class names. Adopting the
proposed copy, sharing CSS between surfaces, or changing production markup is
separate implementation work after design review.
