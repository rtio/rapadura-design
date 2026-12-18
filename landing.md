Last updated: 2026-12-18 02:02

# Jangada landing page

The PHP Com Rapadura community runs this network of project and event sites. Visitors can find a site or learn how to publish one. The [LandingScreen example](/components/screens/#landingscreen) shows the selected composition. The archived specimen records the earlier proposal.

## Composition

1. Keep the brand, section navigation, language choice and dashboard in the header. On narrow screens keep the dashboard beside the brand and give the section links a second row. Use a hairline under that row.
2. Set “Feita pela comunidade, para a comunidade.” as a single heading. Start its second phrase on a new line in caramel. The English heading follows the same rule. Put the explanation, the publishing guide and the shortcut to the directory below it. A downward arrow marks the jump to the directory.
3. Place the three jangadas beside the introduction. Use the [coastal illustration](/assets/jangada.svg) at its original 620 by 460 aspect ratio. Keep the sun and horizon fixed. The static example shows the complete scene at rest.
4. Separate the directory with a hairline. Put the site count beside the heading. Each project gets one whole-card link with a decorative mark, outward arrow, name, description and domain. Preserve the order and let long names and addresses wrap.
5. Put the documentation link below the publishing heading on the cane band. Explain membership, agent publishing and version recovery in the second column. Close with the brand and community, documentation and legal links.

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
  --rp-text-secondary: var(--rp-sand-300);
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

| Source color pairing | Calculated contrast | Rule |
|---|---:|---|
| Cane on molasses | 13.14:1 | Default dark-surface text |
| Caramel on molasses | 6.40:1 | Second phrase of the heading |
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

Use self-hosted Lexend. Display type uses weight 500, line height 1.06 and tracking of −0.04em. Body text uses 400. See the [type scale](/foundations/typography/).

| Role | Size | Measure |
|---|---|---|
| Community heading | `clamp(2.75rem, 5.25vw, 4.875rem)` | Limit the two phrases to 7.5em beside the boats |
| Directory heading | `clamp(1.875rem, 3vw, 2.75rem)` | Let the count wrap below |
| Publishing heading | `clamp(2rem, 3.8vw, 3.5rem)` | Left column, up to 11em |
| Introduction | `clamp(1rem, 1.28vw, 1.1875rem)` | Balance up to 47ch and leave at least 24px before the drawing |
| Project names | `clamp(1.125rem, 1.65vw, 1.5rem)` | Weight 500, line height 1.25 |
| Descriptions and domains | 0.875rem | Body weight for descriptions, 500 for domains |

### Spacing, shape and layout

The content fills 89% of the viewport up to 77.5rem. Card gaps and corners are 14px. Actions use 12px corners. Give all sites equal width and allow each row to grow with the longest description.

| Viewport | Directory | Other sections |
|---|---|---|
| Above 62.5rem | Three columns | Two-column introduction, publishing band and footer |
| Above 45rem through 62.5rem | Two columns | Keep the artwork beside the text |
| Through 45rem | One column | Use 90% width. Put the artwork after the actions. Stack the publishing band and footer. |

On phones the Portuguese heading uses `clamp(1.625rem, 8.35vw, 3.375rem)`. The longer English introduction uses `clamp(1.5rem, 7.65vw, 3.375rem)`. The publishing heading uses `clamp(1.75rem, 8.5vw, 2.5rem)`. Keep actions together when space permits and allow wrapping at large text sizes.

On phones, place each project name between its mark and the outward arrow. Through 24rem the marks are 28px with 16px card padding. Give the community address room in the first footer column. When Explore is enabled, put it on its own row.

## Component contracts

| Component | Anatomy and behavior | Required states / constraints |
|---|---|---|
| Brand link | Existing rounded caramel mark plus Rapadura Network wordmark | Link to home; decorative SVG hidden from assistive technology |
| Section navigation | Sites, Como publicar, Comunidade | Visible hover and focus; wrap naturally; no menu dependency |
| Primary action | Caramel fill, molasses text, clear verb | Default, caramel-400 hover, visible focus, pressed feedback; use an anchor for navigation |
| Quiet action | Transparent fill, cane text, inset outline | Hover strengthens outline; focus remains distinct from hover |
| Inverse action | Molasses fill, cane text, on the cane band | Default, molasses-900 hover, molasses focus outline |
| Site card | Decorative mark, arrow, name, description and domain inside one anchor | Default, hover, focus, active; whole card is one target; no nested buttons |
| Publishing explanation | Heading, membership guidance, short steps, documentation link | Plain HTML; no artificial progress indicator |
| Editorial label (proposed) | Text such as “Edição de 2025” | Describes content age; never implies availability or service health |
| Footer | Community identity and useful external destinations | Readable grouping, visible focus, descriptive links |

The three card colors are brand treatments, not categories or success/warning
states. Use caramel sparingly for editorial emphasis. Use explicit text for
“Edição de 2025”; do not communicate archival status through color alone.
Only call a site “upcoming” when a maintainer has verified the event's date.

## Accessibility, motion and validation

Keep the skip link, labelled navigation, page language, visible focus and 44px targets. Hide decorative artwork and icons from assistive technology. Test keyboard access, both languages, 320px reflow, text enlargement and all nine links without JavaScript. Reduced motion disables the animation and hover lift. In forced colors and print, omit the sunset and give the text the full width.

Keep the boats and water still until the pointer passes over the drawing. While it hovers, the breeze continues. On touch screens without hover, scrolling supplies the breeze. A tap alone leaves the water still. Let the wind build over 240ms. After the pointer leaves or scrolling stops, let the swell subside over about two seconds. A second gust should catch the boats mid-roll.

In the wind, the main jangada rises and rolls around its waterline over 5.6 seconds. Offset the smaller boats at 4.8 and 6.4 seconds. Let the reflection travel toward the viewer. The sky moves independently. The birds glide across the sun and bank with a fine pointer. Keep the stars anchored as they brighten. One shooting star crosses the upper sky every 17 seconds.

Use a 44px pause toggle outside the decorative SVG. Keep its accessible name stable (“Pausar animação” or “Pause animation”) and set `aria-pressed` while paused. Preserve the current frame when paused, offscreen or in a hidden tab. Resume only when visible and allowed. Without scripts or with reduced motion, show the static scene without the toggle.

Before release, compare the page with the component example at both sides of the 45rem and 62.5rem breakpoints. Verify the published page separately after rollout.
