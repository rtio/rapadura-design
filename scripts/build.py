#!/usr/bin/env python3
"""Build the static site for https://design.rapadura.net/ using stdlib only."""
import argparse
import html
import json
from pathlib import Path
import re
import shutil
import sys

BASE_URL = "https://design.rapadura.net"
REPO_URL = "https://github.com/rtio/rapadura-design"
BRAND_SVG = (
    '<svg width="32" height="32" viewBox="0 0 64 64" aria-hidden="true">'
    '<rect width="64" height="64" rx="15" fill="#e8884a"/>'
    '<path d="M25 23h14l5 18H20z" fill="#2b1a10" stroke="#2b1a10" '
    'stroke-width="6" stroke-linejoin="round"/></svg>'
)

LINK_REWRITES = {
    "application.md": "/application/",
    "landing.md": "/landing/",
    "README.md": "/",
    "application-design-system.html": "/specimens/application.html",
    "landing-design-system.html": "/specimens/landing.html",
}

SHARED_FONT_CSS = (
    "@font-face{font-family:Lexend;font-style:normal;font-weight:300 800;font-display:swap;"
    "src:url('/assets/fonts/lexend-latin.woff2') format('woff2');}"
    "@font-face{font-family:Lexend;font-style:normal;font-weight:300 800;font-display:swap;"
    "src:url('/assets/fonts/lexend-latin-ext.woff2') format('woff2');"
    "unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,"
    "U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,"
    "U+2113,U+2C60-2C7F,U+A720-A7FF;}"
)

FOUNDATIONS = [
    ("logo", "Logo", "The block mark, the lockup, clear space and what never to do."),
    ("color", "Color", "Palette, themes, surfaces, caramel rules, feedback pairs and measured contrast."),
    ("typography", "Typography", "Lexend, the weight ladder, the scale, setting type and case."),
    ("shape-space-layout", "Shape, space and layout", "Radii, hairlines instead of shadows, spacing, density, shells and breakpoints."),
    ("motion-layers", "Motion and layers", "Brief response transitions, reduced motion and the one layer ladder."),
    ("voice", "Voice", "Portuguese, sentence case, buttons that name the outcome and exact outcome vocabulary."),
    ("accessibility", "Accessibility", "Contrast, keyboard and focus, targets, forms, status messages, reflow and motion."),
]

HOME_ROLE_TOKENS = [
    "rp-surface-page",
    "rp-surface-raised",
    "rp-surface-shell",
    "rp-text-primary",
    "rp-text-secondary",
    "rp-link",
    "rp-link-strong",
    "rp-focus",
]

HOME_TYPE_STYLES = [
    "text-hero-title",
    "text-page-title",
    "text-section-title",
    "text-body",
    "text-label",
    "text-code",
]

EXAMPLE_CSS_BASE = (
    "html,body{margin:0}"
    ".demo{padding:24px;background:var(--rp-surface-page);color:var(--rp-text-primary);font-family:var(--rp-font-sans)}"
)

EXAMPLE_CSS_RULES = (
    ("demo-rows", ".demo-rows{display:grid;gap:20px}"),
    ("demo-row", ".demo-row{display:flex;flex-wrap:wrap;align-items:center;gap:12px}"),
    ("demo-cols", ".demo-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(15rem,100%),1fr));gap:16px;align-items:start}"),
    ("demo-label", ".demo-label{margin:0 0 8px;font:400 0.8rem/1.4 var(--rp-font-sans);color:var(--rp-text-secondary)}"),
    ("demo-raised", ".demo-raised{padding:16px;border-radius:var(--rp-radius-card);background:var(--rp-surface-raised)}"),
)


def example_css(source: str) -> str:
    return EXAMPLE_CSS_BASE + "".join(rule for cls, rule in EXAMPLE_CSS_RULES if re.search(rf"\b{cls}\b", source))

EXAMPLE_RESIZE_JS = (
    "document.querySelectorAll('iframe.example').forEach(f=>{const r=()=>{try{const b=f.contentDocument?.body;"
    "if(b)f.style.height=Math.ceil(b.getBoundingClientRect().height)+'px';}catch{}};"
    "const w=()=>{r();const d=f.contentDocument;if(d&&!d._rpFrag){d._rpFrag=1;"
    "d.addEventListener('click',e=>{const E=d.defaultView?.Element,n=e.target;"
    "const el=E&&n instanceof E?n:n&&n.parentElement,a=el&&el.closest('a[href^=\"#\"]');"
    "if(!a)return;e.preventDefault();const id=a.getAttribute('href').slice(1),t=id&&d.getElementById(id);"
    "if(t){if(!t.hasAttribute('tabindex'))t.setAttribute('tabindex','-1');t.focus();t.scrollIntoView();}});}"
    "if(window.ResizeObserver&&d?.body)new ResizeObserver(r).observe(d.body);};"
    "f.onload=w;if(f.contentDocument?.readyState==='complete')w();});"
)

TOKEN_FAMILIES = [
    ("spacing", "Spacing"),
    ("radius", "Radius"),
    ("size", "Sizes"),
    ("border", "Lines and focus"),
    ("shadow", "Inset hairlines"),
    ("zIndex", "Layers"),
    ("breakpoint", "Breakpoints"),
]


def load_tokens(root: Path) -> dict:
    return json.loads((root / "tokens.json").read_text(encoding="utf-8"))


def theme_ids(tokens: dict) -> list[str]:
    return [theme["id"] for theme in tokens["color"]["themes"]]


def token_value(token: dict, theme: str, first: str) -> str:
    value = token["value"]
    return value if isinstance(value, str) else value.get(theme, value[first])


def css_value(value: str) -> str:
    alias = re.fullmatch(r"\{([^}]+)\}", value)
    return f"var(--{alias.group(1)})" if alias else value


def resolve_color(tokens: dict, name: str, theme: str) -> str:
    """Follow aliases until a literal colour is reached."""
    first = theme_ids(tokens)[0]
    by_name = {token["name"]: token for token in tokens["color"]["tokens"]}
    value = token_value(by_name[name], theme, first)
    for _ in range(16):
        alias = re.fullmatch(r"\{([^}]+)\}", value)
        if not alias:
            return value
        value = token_value(by_name[alias.group(1)], theme, first)
    raise ValueError(f"alias chain too deep for {name}")


def text_styles(tokens: dict) -> dict[str, dict]:
    styles: dict[str, dict] = {}
    for group in tokens["type"]["groups"]:
        for style in group["styles"]:
            styles[style["name"]] = {**style, "family": style.get("family", group["family"])}
    return styles


def style_css(style: dict) -> str:
    css = (
        f"font-family:var(--rp-font-{style['family']});font-size:{style['fontSize']};"
        f"line-height:{style['lineHeight']};font-weight:{style['fontWeight']}"
    )
    if "letterSpacing" in style:
        css += f";letter-spacing:{style['letterSpacing']}"
    return css


def style_spec(style: dict) -> str:
    spec = f"{style['fontSize']} / {style['lineHeight']} · {style['fontWeight']}"
    if "letterSpacing" in style:
        spec += f" · {style['letterSpacing']}"
    return spec


def render_tokens_css(tokens: dict) -> str:
    """Compile tokens.json into the custom properties every page and component reads."""
    themes = theme_ids(tokens)
    first = themes[0]
    colors = tokens["color"]["tokens"]
    shadows = tokens.get("shadow", {}).get("tokens", [])
    lines: list[str] = ["/* Generated from tokens.json by scripts/build.py. Do not edit. */"]

    for font in tokens["type"]["fonts"]:
        face = (
            f"@font-face{{font-family:{font['family']};font-style:{font.get('style', 'normal')};"
            f"font-weight:{font['weight']};font-display:swap;"
            f"src:url('/{font['file']}') format('woff2');"
        )
        if "unicodeRange" in font:
            face += f"unicode-range:{font['unicodeRange'].replace(', ', ',')};"
        lines.append(face + "}")

    def declarations(theme: str, only_themed: bool) -> list[str]:
        decl = []
        for token in colors + shadows:
            if only_themed and isinstance(token["value"], str):
                continue
            decl.append(f"  --{token['name']}: {css_value(token_value(token, theme, first))};")
        return decl

    root = ["  color-scheme: light;"] + declarations(first, only_themed=False)
    for key, family in tokens.items():
        if key in ("color", "type", "shadow") or not isinstance(family, dict) or "tokens" not in family:
            continue
        root += [f"  --{token['name']}: {token['value']};" for token in family["tokens"]]
    root += [f"  --rp-font-{key}: {stack};" for key, stack in tokens["type"]["families"].items()]
    lines.append(":root {\n" + "\n".join(root) + "\n}")

    schemes = {"light": "light"}
    for theme in themes[1:]:
        schemes[theme] = "dark"
    if "dark" in themes:
        dark = "\n".join("  " + d for d in ["  color-scheme: dark;"] + declarations("dark", only_themed=True))
        lines.append("@media (prefers-color-scheme: dark) {\n  :root {\n" + dark + "\n  }\n}")
    for theme in themes:
        block = [f"  color-scheme: {schemes[theme]};"] + declarations(theme, only_themed=True)
        lines.append(f'[data-rp-theme="{theme}"] {{\n' + "\n".join(block) + "\n}")
    return "\n".join(lines) + "\n"


def contrast_ratio(foreground: str, background: str) -> float:
    """WCAG 2 contrast of two hex colours. An 8-digit foreground is composited over the background."""

    def channels(value: str) -> list[float]:
        value = value.lstrip("#")
        return [int(value[i : i + 2], 16) for i in (0, 2, 4)]

    fg, bg = channels(foreground), channels(background)
    if len(foreground.lstrip("#")) == 8:
        alpha = int(foreground.lstrip("#")[6:8], 16) / 255
        fg = [fg[i] * alpha + bg[i] * (1 - alpha) for i in range(3)]
    lum = [relative_luminance("#" + "".join(f"{round(c):02x}" for c in colour)) for colour in (fg, bg)]
    return (max(lum) + 0.05) / (min(lum) + 0.05)


def relative_luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")[:6]
    channels = []
    for i in (0, 2, 4):
        c = int(value[i : i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def slugify(text: str, seen: dict[str, int]) -> str:
    clean = re.sub(r"`([^`]+)`", r"\1", text)
    clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
    slug = re.sub(r"[^a-z0-9]+", "-", clean.lower()).strip("-") or "section"
    count = seen.get(slug, 0)
    seen[slug] = count + 1
    return slug if count == 0 else f"{slug}-{count + 1}"


def render_inline(text: str) -> str:
    tokens: list[str] = []

    def stash(fragment: str) -> str:
        idx = len(tokens)
        tokens.append(fragment)
        return f"\x00T{idx}\x00"

    def repl_code(match: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(match.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, text)

    def repl_link(match: re.Match[str]) -> str:
        label = render_inline(match.group(1))
        href = match.group(2).strip()
        href = LINK_REWRITES.get(href, href)
        return stash(f'<a href="{html.escape(href, quote=True)}">{label}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)

    for idx, fragment in enumerate(tokens):
        escaped = escaped.replace(f"\x00T{idx}\x00", fragment)
    return escaped


def parse_table_row(line: str) -> list[str]:
    trimmed = line.strip()
    if trimmed.startswith("|"):
        trimmed = trimmed[1:]
    if trimmed.endswith("|"):
        trimmed = trimmed[:-1]
    return [cell.strip() for cell in trimmed.split("|")]


def is_table_sep(line: str) -> bool:
    cells = parse_table_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def render_markdown(md_text: str) -> tuple[str, str, str, list[tuple[int, str, str]]]:
    """Return (title, last_updated, body_html, toc_entries)."""
    lines = md_text.splitlines()
    last_updated = ""
    start = 0
    if lines and lines[0].startswith("Last updated:"):
        last_updated = lines[0].split(":", 1)[1].strip()
        start = 1
        while start < len(lines) and not lines[start].strip():
            start += 1

    title = "Specification"
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    seen_slugs: dict[str, int] = {}
    i = start
    n = len(lines)
    table_count = 0
    last_heading = ""

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1
            lang_attr = f' class="language-{html.escape(lang, quote=True)}"' if lang else ""
            code_label = f"{last_heading} code example" if last_heading else "Code example"
            out.append(
                f'<pre tabindex="0" role="region" aria-label="{html.escape(code_label, quote=True)}">'
                f"<code{lang_attr}>{html.escape(chr(10).join(code_lines))}</code></pre>"
            )
            continue

        heading = re.match(r"^(#{1,4})\s+(.*)$", line)
        if heading:
            level = len(heading.group(1))
            raw_text = heading.group(2).strip()
            if level == 1 and title == "Specification":
                title = raw_text
                last_heading = raw_text
                i += 1
                continue
            sid = slugify(raw_text, seen_slugs)
            last_heading = re.sub(r"`([^`]+)`", r"\1", raw_text)
            if level in (2, 3):
                toc.append((level, sid, raw_text))
            out.append(f'<h{level} id="{sid}">{render_inline(raw_text)}</h{level}>')
            i += 1
            continue

        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            headers = parse_table_row(line)
            i += 2
            rows: list[list[str]] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                rows.append(parse_table_row(lines[i]))
                i += 1
            table_count += 1
            th_html = "".join(f'<th scope="col">{render_inline(h)}</th>' for h in headers)
            body_rows = []
            for row in rows:
                padded = row + [""] * (len(headers) - len(row))
                tds = "".join(f"<td>{render_inline(c)}</td>" for c in padded[: len(headers)])
                body_rows.append(f"<tr>{tds}</tr>")
            table_label = (
                f"{last_heading} table {table_count}"
                if last_heading and last_heading != title
                else f"Specification table {table_count}"
            )
            out.append(
                f'<div class="table-wrap" tabindex="0" role="region" aria-label="{html.escape(table_label, quote=True)}">'
                f"<table><thead><tr>{th_html}</tr></thead><tbody>{''.join(body_rows)}</tbody></table></div>"
            )
            continue

        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n:
                cur = lines[i]
                m = re.match(r"^[-*]\s+(.*)$", cur.strip())
                if m:
                    buf = [m.group(1).strip()]
                    i += 1
                    while i < n and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^[-*]\s+", lines[i].strip()):
                        buf.append(lines[i].strip())
                        i += 1
                    items.append(f"<li>{render_inline(' '.join(buf))}</li>")
                else:
                    break
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n:
                cur = lines[i]
                m = re.match(r"^\d+\.\s+(.*)$", cur.strip())
                if m:
                    buf = [m.group(1).strip()]
                    i += 1
                    while i < n and lines[i].startswith("  ") and lines[i].strip() and not re.match(r"^\d+\.\s+", lines[i].strip()):
                        buf.append(lines[i].strip())
                        i += 1
                    items.append(f"<li>{render_inline(' '.join(buf))}</li>")
                else:
                    break
            out.append(f"<ol>{''.join(items)}</ol>")
            continue

        if stripped.startswith(">"):
            quote_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{render_inline(' '.join(quote_lines))}</p></blockquote>")
            continue

        para_lines: list[str] = []
        while i < n:
            cur = lines[i]
            cs = cur.strip()
            if (
                not cs
                or cs.startswith("```")
                or re.match(r"^#{1,4}\s+", cur)
                or re.match(r"^[-*]\s+", cs)
                or re.match(r"^\d+\.\s+", cs)
                or cs.startswith(">")
                or ("|" in cur and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(cs)
            i += 1
        out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return title, last_updated, "\n".join(out), toc


def page_head(title: str, description: str, canonical_path: str) -> str:
    canonical = BASE_URL + canonical_path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{html.escape(canonical)}">
<link rel="icon" href="/assets/icons/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="/assets/icons/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/tokens.css">
<link rel="stylesheet" href="/assets/header.css">
<link rel="stylesheet" href="/assets/style.css">
</head>"""


def page_header(current: str, marketing: bool = False) -> str:
    def nav_link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if current == key else ""
        text = html.escape(label)
        return f'<a href="{href}"{cur} data-label="{text}">{text}</a>'

    theme = ' data-rp-theme="marketing"' if marketing else ""
    return f"""<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header" aria-label="Design system header"{theme}>
  <div class="container header-inner">
    <a class="brand" href="/">{BRAND_SVG}<span>Rapadura Network <span class="brand-sub">/ design</span></span></a>
    <button class="nav-toggle" type="button" hidden aria-expanded="false" aria-controls="design-nav">Menu</button>
    <nav class="site-nav" id="design-nav" aria-label="Design system">
      {nav_link('/', 'Overview', 'home')}
      {nav_link('/foundations/', 'Foundations', 'foundations')}
      {nav_link('/components/', 'Components', 'components')}
      {nav_link('/application/', 'Application', 'application')}
      {nav_link('/landing/', 'Landing', 'landing')}
    </nav>
  </div>
</header>
<script>(()=>{{const b=document.querySelector('.nav-toggle'),n=b.nextElementSibling,s='aria-expanded',g=()=>b.getAttribute(s)==='true';b.hidden=false;b.onclick=()=>b.setAttribute(s,!g());n.parentNode.onkeydown=e=>{{if(e.key==='Escape'&&b.offsetWidth&&g()){{b.setAttribute(s,false);b.focus();}}}};document.addEventListener('click',e=>{{if(g()&&!n.parentNode.contains(e.target))b.setAttribute(s,false);}});}})();</script>"""


def page_footer() -> str:
    return f"""<footer class="site-footer">
  <div class="container footer-inner">
    <div>Rapadura Network visual design system · PHP Com Rapadura · Lexend under <a href="/assets/fonts/OFL.txt">SIL OFL 1.1</a>.</div>
    <ul class="footer-links">
      <li><a href="{REPO_URL}">GitHub repository</a></li>
      <li><a href="https://rapadura.net/">rapadura.net</a></li>
      <li><a href="https://agents.rapadura.net/docs/">Documentation</a></li>
      <li><a href="/llms.txt">llms.txt</a></li>
    </ul>
  </div>
</footer>"""


def color_cell(value: str) -> str:
    if value.startswith("#") or value.startswith("rgb("):
        return f'<span class="token-dot" style="background:{html.escape(value)}" aria-hidden="true"></span><code>{html.escape(value)}</code>'
    return html.escape(value)


def color_swatches(tokens: dict, names: list[str]) -> str:
    swatches = []
    for token in tokens["color"]["tokens"]:
        if token["name"] not in names:
            continue
        bg = resolve_color(tokens, token["name"], theme_ids(tokens)[0])
        fg = "#221a13" if relative_luminance(bg) > 0.3 else "#f3e2c9"
        use = token["usage"].removeprefix("Palette. ")
        swatches.append(
            f'<div class="swatch">'
            f'<div class="swatch-chip" style="background:{bg};color:{fg}"><span>{bg}</span></div>'
            f'<div class="swatch-meta"><code>--{token["name"]}</code><span>{html.escape(use)}</span></div>'
            f'</div>'
        )
    return "".join(swatches)


def palette_names(tokens: dict) -> list[str]:
    return [t["name"] for t in tokens["color"]["tokens"] if t["usage"].startswith("Palette.")]


def role_table(tokens: dict, *, with_usage: bool, names: list[str] | None = None) -> str:
    themes = tokens["color"]["themes"]
    palette = set(palette_names(tokens))
    rows = []
    for token in tokens["color"]["tokens"]:
        if token["name"] in palette:
            continue
        if names is not None and token["name"] not in names:
            continue
        cells = "".join(f"<td>{color_cell(resolve_color(tokens, token['name'], t['id']))}</td>" for t in themes)
        usage = f"<td>{html.escape(token['usage'])}</td>" if with_usage else ""
        rows.append(f"<tr><td><code>--{html.escape(token['name'])}</code></td>{cells}{usage}</tr>")
    head = "".join(f'<th scope="col">{html.escape(t["name"])}</th>' for t in themes)
    usage_head = '<th scope="col">Use</th>' if with_usage else ""
    return (
        '<div class="table-wrap" tabindex="0" role="region" aria-label="Semantic color roles across themes">'
        f'<table><thead><tr><th scope="col">Role token</th>{head}{usage_head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
    )


def type_rows(tokens: dict, names: list[str] | None = None) -> str:
    rows = []
    for name, style in text_styles(tokens).items():
        if names is not None and name not in names:
            continue
        sample = style.get("sample") or "Rapadura Network"
        rows.append(
            '<div class="type-row">'
            f'<div class="type-label">{html.escape(style["usage"].split(".")[0])}<br>'
            f'<code>{html.escape(name)} · {html.escape(style_spec(style))}</code></div>'
            f'<div class="type-sample" style="{style_css(style)}">{html.escape(sample)}</div>'
            '</div>'
        )
    return "".join(rows)


def render_home(tokens: dict) -> str:
    swatches = color_swatches(tokens, palette_names(tokens))
    roles = role_table(tokens, with_usage=True, names=HOME_ROLE_TOKENS)
    home_type = type_rows(tokens, HOME_TYPE_STYLES)

    return f"""{page_head(
        'Rapadura Design System — design.rapadura.net',
        'Visual design system specifications, tokens, typography, and interactive specimens for Rapadura Network.',
        '/',
    )}
<body>
{page_header('home', marketing=True)}
<main id="main" aria-label="Design system overview">
  <section class="hero" data-rp-theme="marketing">
    <div class="container">
      <h1>One identity across expressive landing and calm workspace.</h1>
      <p class="hero-lead">Molasses, cane, caramel and self-hosted Lexend adapted for community discovery, readable documentation and high-trust operational surfaces.</p>
      <div class="actions">
        <a class="btn" href="/components/">Browse components</a>
        <a class="btn secondary" href="/foundations/">Read the foundations</a>
        <a class="btn secondary" href="{REPO_URL}">Source on GitHub</a>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-head">
        <h2>Start here</h2>
        <p>Tokens in <code>tokens.json</code> feed two compatible implementations: reference HTML/CSS (<code>rp-</code>) documented here, and adapted React/Catalyst components under <code>frontend/src/ui/</code> in <code>rtio/rapadura</code>.</p>
      </div>
      <div class="card-grid card-grid--balanced">
        <article class="card">
          <h3>Foundations</h3>
          <p>Logo, color, typography, shape and space, motion and layers, voice and accessibility, plus every token compiled from <code>tokens.json</code>.</p>
          <div class="card-links">
            <a href="/foundations/">Read foundations</a>
            <a href="/foundations/tokens/">All tokens</a>
          </div>
        </article>
        <article class="card">
          <h3>Components</h3>
          <p>Reference HTML and CSS for buttons, status, forms, surfaces, data, navigation and code, shown live in light and dark themes beside composed screens.</p>
          <div class="card-links">
            <a href="/components/">Browse components</a>
            <a href="/components/screens/">See the screens</a>
          </div>
        </article>
        <article class="card">
          <h3>Application specification</h3>
          <p>Light and dark workspace roles, shell architecture, account inventory, approvals, write-only secrets, OAuth consent, errors and public status contracts.</p>
          <div class="card-links">
            <a href="/application/">Read specification</a>
            <a href="/components/screens/#workspacescreen">WorkspaceScreen</a>
          </div>
        </article>
        <article class="card">
          <h3>Landing foundations</h3>
          <p>Rapadura Network brand primitives, measured contrast, expressive display type scale, cane publishing band and community directory layout rules.</p>
          <div class="card-links">
            <a href="/landing/">Read foundations</a>
            <a href="/components/screens/#landingscreen">LandingScreen</a>
          </div>
        </article>
      </div>
      <p class="section-more">Machine files &amp; prototypes: <a href="/assets/tokens.css">tokens.css</a> · <a href="{REPO_URL}/blob/main/tokens.json">tokens.json</a> · <a href="{REPO_URL}/blob/main/DESIGN.md">DESIGN.md</a> · <a href="/specimens/application.html">App specimen (archive)</a> · <a href="/specimens/landing.html">Landing specimen (archive)</a></p>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-head">
        <h2>Principles</h2>
        <p>Visual clarity serves operational honesty. Every screen names the target, the actor, the confirmed outcome and the next supported step.</p>
      </div>
      <ul class="principles">
        <li><strong>One identity, three layouts</strong><span>Expressive dark landing, quiet light/dark workspace, and readable documentation share tokens without collapsing into one layout.</span></li>
        <li><strong>Context before action</strong><span>Show the signed-in account, exact resource target and relevant role before a decision, secret write or revocation.</span></li>
        <li><strong>Evidence before success</strong><span>A held build is not live; approved is not applied; missing availability data is never presented as healthy.</span></li>
        <li><strong>Details remain available</strong><span>Summaries improve scanning while digests, plans, timestamps, recovery limits and refusal reasons stay accessible.</span></li>
        <li><strong>People decide consequential changes</strong><span>Agents request work within server-enforced grants; visual chrome never suggests an agent can decide approvals.</span></li>
        <li><strong>Native HTML first</strong><span>Use semantic links, buttons, forms, tables and disclosures; keep critical paths usable without client JavaScript.</span></li>
      </ul>
    </div>
  </section>

  <section class="section" id="palette">
    <div class="container">
      <div class="section-head">
        <h2>Palette primitives</h2>
        <p>Fixed brand shades prefixed with <code>--rp-</code>. A primitive never changes value with the theme; components consume semantic roles mapped from these shades.</p>
      </div>
      <div class="swatch-grid">
        {swatches}
      </div>
    </div>
  </section>

  <section class="section" id="roles">
    <div class="container">
      <div class="section-head">
        <h2>Core semantic roles</h2>
        <p>Workspace surfaces follow the visitor's OS light/dark preference. Marketing surfaces apply <code>data-rp-theme="marketing"</code>.</p>
      </div>
      {roles}
      <p class="section-more"><a href="/foundations/tokens/#roles">View all 34 semantic color roles across themes</a></p>
      <h3 class="notice-heading">Semantic feedback</h3>
      <div class="notice-grid" role="group" aria-label="Semantic feedback samples">
        <div class="notice success"><strong>✓ Success · applied &amp; verified</strong><p>Use only when an authoritative receipt confirms the change is live.</p></div>
        <div class="notice warning"><strong>◷ Attention · waiting</strong><p>Pending approvals, held builds and queued work keep distinct labels.</p></div>
        <div class="notice error"><strong>! Error · refused or expired</strong><p>State what failed, whether anything changed, and the supported next step.</p></div>
        <div class="notice info"><strong>i Information · context</strong><p>Neutral guidance and non-blocking operational facts.</p></div>
        <div class="notice neutral"><strong>? Unknown · no data</strong><p>Missing observations stay neutral and never count as healthy.</p></div>
      </div>
    </div>
  </section>

  <section class="section" id="typography">
    <div class="container">
      <div class="section-head">
        <h2>Typography</h2>
        <p>Self-hosted Lexend for all prose, navigation and controls. The larger the type, the lighter it is set: 500 for display, 600 for headings and buttons, 500 for labels, 400 for reading. Nothing above 600. System monospace strictly for commands, digests, keys and code.</p>
      </div>
      <div class="type-list">
        {home_type}
      </div>
      <p class="section-more"><a href="/foundations/typography/">Typography rules</a> · <a href="/foundations/tokens/#type">All text styles</a></p>
    </div>
  </section>
</main>
{page_footer()}
</body>
</html>
"""


_BLOCK_RE = re.compile(
    r"(</?(?:!doctype|html|head|body|header|footer|main|nav|section|article|aside|div|ul|ol|li|dl|dt|dd|table|thead|tbody|tfoot|tr|th|td|caption|colgroup|col|figure|figcaption|details|summary|h[1-6]|p|iframe|meta|link|title|form|fieldset|legend|select|option|optgroup|svg|g|path|rect|circle|line|polyline|polygon)\b[^>]*>)",
    re.I,
)


def compact_css(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"[ \t]*\n[ \t]*", "", css)
    css = re.sub(r"\s*([{};,])\s*", r"\1", css)
    css = re.sub(r":\s+(?!dark\))", ":", css)
    css = re.sub(r";\}", "}", css)
    return css


def compact_js(js: str) -> str:
    lines = [re.sub(r"^\s*//.*$", "", ln).strip() for ln in js.splitlines()]
    return " ".join(ln for ln in lines if ln)


def compact_html(doc: str) -> str:
    parts = re.split(r'(<pre\b[^>]*>.*?</pre>|<script\b[^>]*>.*?</script>|<style\b[^>]*>.*?</style>|srcdoc="[^"]*")', doc, flags=re.S | re.I)
    out = []
    for part in parts:
        low = part.lower()
        if low.startswith(("<pre", "srcdoc=")):
            out.append(part)
        elif low.startswith("<style"):
            m = re.match(r"(<style\b[^>]*>)(.*?)(</style>)$", part, flags=re.S | re.I)
            out.append(m.group(1) + compact_css(m.group(2)) + m.group(3) if m else part)
        elif low.startswith("<script"):
            m = re.match(r"(<script\b[^>]*>)(.*?)(</script>)$", part, flags=re.S | re.I)
            out.append(m.group(1) + compact_js(m.group(2)) + m.group(3) if m else part)
        else:
            p = re.sub(r"<!--.*?-->", "", part, flags=re.S)
            p = re.sub(r"[ \t]+", " ", p)
            p = re.sub(r"[ \t]*\n+[ \t]*", "\n", p)
            p = re.sub(_BLOCK_RE.pattern + r"\n+", r"\1", p, flags=re.I)
            p = re.sub(r"\n+(?=" + _BLOCK_RE.pattern + r")", "", p, flags=re.I)
            p = p.replace("\n", " ")
            out.append(p)
    return "".join(out)


MOBILE_TOC_JS = (
    "(()=>{const l=document.querySelector('.doc-toc ul'),a=document.querySelector('.doc-article');"
    "if(!l||!a||a.querySelector('.component-jumps'))return;"
    "const k=a.querySelector('.specimen-banner')||a.querySelector('.doc-meta')||a.querySelector('h1');"
    "if(!k)return;const m=document.createElement('nav');m.className='component-jumps mobile-toc';"
    "m.setAttribute('aria-label','On this page');const d=document.createElement('details'),"
    "s=document.createElement('summary');s.textContent='On this page';d.append(s,l.cloneNode(true));"
    "m.appendChild(d);k.after(m);})();"
)


SETUP_COPY_JS = (
    "document.querySelectorAll('[data-copy-code]').forEach(c=>{"
    "const b=c.querySelector('[data-copy-target]'),k=c.querySelector('code'),s=c.querySelector('[role=status]');"
    "const fb=()=>{k.parentElement.focus();s.textContent='Select text and copy.';};"
    "b.hidden=false;b.onclick=()=>{if(!navigator.clipboard?.writeText){fb();return;}"
    "navigator.clipboard.writeText(k.textContent).then(()=>s.textContent='Stylesheet links copied.',fb);};});"
)


def render_spec_page(
    md_text: str,
    *,
    nav_key: str,
    canonical_path: str,
    crumb: str,
    description: str,
    screen_href: str,
    screen_label: str,
    specimen_href: str,
    specimen_label: str,
) -> str:
    title, last_updated, body_html, toc = render_markdown(md_text)
    toc_items = "\n".join(
        f'<li class="toc-h{level}"><a href="#{sid}">{html.escape(label)}</a></li>'
        for level, sid, label in toc
    )
    meta_html = (
        f'<p class="doc-meta">Last updated: {html.escape(last_updated)}</p>'
        if last_updated
        else ""
    )
    return f"""{page_head(f'{title} — Rapadura Design System', description, canonical_path)}
<body>
{page_header(nav_key)}
<main id="main" aria-label="{html.escape(title, quote=True)}" class="container doc-shell">
  <article class="doc-article">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      <a href="/">Design System</a>
      <span aria-hidden="true">/</span>
      <span>{html.escape(crumb)}</span>
    </nav>
    <h1>{html.escape(title)}</h1>
    {meta_html}
    <div class="specimen-banner">
      <div>
        <strong>Reference screen components</strong>
        <p>Inspect the canonical light and dark screen markup, or compare with the archived prototype.</p>
      </div>
      <div class="specimen-banner__actions">
        <a class="btn" href="{screen_href}">{html.escape(screen_label)}</a>
        <a href="{specimen_href}">{html.escape(specimen_label)}</a>
      </div>
    </div>
    {body_html}
  </article>
  <aside class="doc-toc" aria-label="On this page">
    <p class="doc-toc-title">On this page</p>
    <ul>
      {toc_items}
    </ul>
  </aside>
</main>
{page_footer()}
{f"<script>{MOBILE_TOC_JS}</script>" if toc_items else ""}
</body>
</html>
"""


def transform_specimen(
    raw_html: str,
    *,
    nav_key: str,
    canonical_path: str,
    crumb: str,
    canonical_target: str,
    canonical_label: str,
) -> str:
    """Adapt a standalone HTML specimen for serving from design.rapadura.net."""
    updated = re.sub(r"/\*[^*]*Embedded Lexend font license.*?\*/\s*", "", raw_html, count=1, flags=re.S)
    updated = re.sub(
        r'@font-face\{[^}]*data:font/woff2;base64,[^}]*\}',
        SHARED_FONT_CSS,
        updated,
        count=1,
    )

    head_inject = (
        f'\n<link rel="canonical" href="{BASE_URL}{canonical_path}">'
        '\n<link rel="icon" href="/assets/icons/favicon.svg" type="image/svg+xml">'
        '\n<link rel="icon" href="/assets/icons/favicon-32.png" sizes="32x32" type="image/png">'
        '\n<link rel="icon" href="/assets/icons/favicon.ico" sizes="any">'
        '\n<link rel="apple-touch-icon" href="/assets/icons/apple-touch-icon.png">'
        '\n<link rel="stylesheet" href="/assets/tokens.css">'
        '\n<link rel="stylesheet" href="/assets/header.css">'
        '\n<style>'
        ':root{--font-sans:Lexend,system-ui,-apple-system,sans-serif;'
        '--font-mono:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;'
        '--foreground:#221a13;--muted-foreground:#6f6357;--border:#d8ccbb;'
        '--ring:#b5541c;--primary:#b5541c;--radius:14px;color-scheme:light;background:#fcfaf6}'
        '@media(prefers-color-scheme:dark){:root{color-scheme:dark;background:#171310;'
        '--foreground:#efe7db;--muted-foreground:#a69886;--border:#3d322a;'
        '--ring:#e8884a;--primary:#e8884a}}'
        'html,body{background:inherit}'
        'body{min-height:100vh;display:flex;flex-direction:column}'
        'main{flex:1;width:100%;max-width:var(--rp-container-reading);margin:0 auto;padding:2rem 1.25rem 3.5rem}'
        '.specimen-crumb{display:flex;flex-wrap:wrap;align-items:center;gap:0 .4rem;font-size:.875rem;color:var(--rp-text-secondary);margin-bottom:1rem}'
        '.specimen-crumb a{display:inline-flex;align-items:center;min-height:36px;color:var(--rp-link)}'
        '.specimen-archive{margin:0 0 1.25rem;padding:.9rem 1rem;border:1px solid var(--rp-border-subtle);border-radius:var(--rp-radius-input);background:var(--rp-surface-raised);color:var(--rp-text-secondary);font-size:.9rem}'
        '.specimen-archive strong{color:var(--rp-text-primary);font-weight:600}'
        '.specimen-archive a{color:var(--rp-link-strong);font-weight:500}'
        '.site-footer{border-top:1px solid var(--rp-border-subtle);background:var(--rp-surface-shell);padding:1.75rem 0;font-size:.875rem;color:var(--rp-text-secondary)}'
        '.site-footer .container{width:100%;max-width:var(--rp-container-reading);margin:0 auto;padding:0 1.25rem}'
        '.footer-inner{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.75rem 1.5rem}'
        '.footer-links{display:flex;flex-wrap:wrap;gap:.5rem 1.25rem;list-style:none;margin:0;padding:0}'
        '.footer-links a{color:var(--rp-link-strong);min-height:44px;min-width:44px;display:inline-flex;align-items:center;text-decoration:underline;text-underline-offset:.2em}'
        '.site-footer a{color:var(--rp-link-strong)}'
        '</style>'
    )
    updated = updated.replace("</head>", head_inject + "\n</head>", 1)
    # The same header as every other page, so nothing moves when navigating to a specimen.
    updated = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + page_header(nav_key), updated, count=1)
    archive_intro = (
        '<nav class="specimen-crumb" aria-label="Breadcrumb"><a href="/">Design System</a>'
        f'<span aria-hidden="true">/</span><span>{html.escape(crumb)}</span></nav>'
        '<aside class="specimen-archive" aria-label="Archive prototype notice">'
        '<strong>Archived pre-component prototype (November 2026).</strong> '
        'Retained for design context; canonical tokens and markup live in '
        f'<a href="{canonical_target}">{html.escape(canonical_label)}</a>.</aside>'
    )
    updated = re.sub(
        r"<main(?![^>]*\bid=)",
        f'<main id="main" aria-label="{html.escape(crumb, quote=True)}"',
        updated,
        count=1,
    )
    updated = re.sub(r"(<main[^>]*>)", lambda m: m.group(1) + "\n" + archive_intro, updated, count=1)
    updated = updated.replace("</body>", page_footer() + "\n</body>", 1)
    return updated


def render_doc_page(
    *,
    title: str,
    body_html: str,
    toc: list[tuple[int, str, str]],
    nav_key: str,
    canonical_path: str,
    crumbs: list[tuple[str, str | None]],
    description: str,
    wide: bool = False,
    script: str = "",
    sibling_nav: str = "",
    mobile_toc: bool = True,
) -> str:
    """A reading page: breadcrumb, one h1, body and an optional table of contents."""
    crumb_html = '<a href="/">Design System</a>'
    for label, href in crumbs:
        crumb_html += '\n      <span aria-hidden="true">/</span>\n      '
        crumb_html += (
            f'<a href="{href}">{html.escape(label)}</a>' if href else f"<span>{html.escape(label)}</span>"
        )
    toc_items = "\n".join(
        f'<li class="toc-h{level}"><a href="#{sid}">{html.escape(label)}</a></li>'
        for level, sid, label in toc
    )
    aside = (
        f"""
  <aside class="doc-toc" aria-label="On this page">
    <p class="doc-toc-title">On this page</p>
    <ul>
      {toc_items}
    </ul>
  </aside>"""
        if toc
        else ""
    )
    shell_class = "container doc-shell" + (" doc-shell-wide" if wide else "") + ("" if toc else " doc-shell-full")
    toc_script = MOBILE_TOC_JS if toc and mobile_toc else ""
    combined_script = "\n".join(part for part in (toc_script, script) if part)
    script_html = f"\n<script>{combined_script}</script>" if combined_script else ""
    return f"""{page_head(f'{title} — Rapadura Design System', description, canonical_path)}
<body>
{page_header(nav_key)}
<main id="main" aria-label="{html.escape(title, quote=True)}" class="{shell_class}">
  <article class="doc-article">
    <nav class="breadcrumb" aria-label="Breadcrumb">
      {crumb_html}
    </nav>
    <h1>{html.escape(title)}</h1>
    {body_html}{sibling_nav}
  </article>{aside}
</main>
{page_footer()}{script_html}
</body>
</html>
"""


def card(title: str, text: str, links: list[tuple[str, str]]) -> str:
    link_html = "".join(f'<a href="{href}">{html.escape(label)}</a>' for href, label in links)
    return (
        f'<article class="card"><h2>{html.escape(title)}</h2><p>{html.escape(text)}</p>'
        f'<div class="card-links">{link_html}</div></article>'
    )


def render_foundations_index() -> str:
    cards = [card(title, text, [(f"/foundations/{slug}/", f"Read {title.lower()}")]) for slug, title, text in FOUNDATIONS]
    cards.append(
        card(
            "Tokens",
            "Every color, text style, space, radius, size, layer and breakpoint, rendered from tokens.json.",
            [("/foundations/tokens/", "See all tokens")],
        )
    )
    body = (
        '<p class="doc-lead">The rules behind every Rapadura surface: one identity, three layouts, '
        "set in Lexend on warm browns and one caramel.</p>"
        f'<div class="card-grid">{"".join(cards)}</div>'
    )
    return render_doc_page(
        title="Foundations",
        body_html=body,
        toc=[],
        nav_key="foundations",
        canonical_path="/foundations/",
        crumbs=[("Foundations", None)],
        description="Logo, color, typography, shape, motion, voice and accessibility foundations of the Rapadura design system.",
        wide=True,
    )


def foundation_visual(slug: str, tokens: dict) -> str:
    if slug == "logo":
        return (
            '<div class="foundation-visual" aria-label="Brand lockup specimens"><div class="foundation-visual-grid">'
            '<div class="foundation-specimen-card"><span class="type-label">Light &amp; dark reading ground</span>'
            f'<div class="foundation-specimen-brand">{BRAND_SVG}<span>Rapadura Network <span class="brand-sub">/ design</span></span></div></div>'
            '<div class="foundation-specimen-card" data-rp-theme="marketing"><span class="type-label">Marketing ground</span>'
            f'<div class="foundation-specimen-brand">{BRAND_SVG}<span>Rapadura Network</span></div></div>'
            '<div class="foundation-specimen-card" style="background:var(--rp-surface-inverse);color:var(--rp-text-inverse)"><span class="type-label" style="color:var(--rp-text-inverse-secondary)">Inverse Cane band</span>'
            f'<div class="foundation-specimen-brand">{BRAND_SVG}<span>Rapadura Network</span></div></div>'
            '</div></div>'
        )
    if slug == "color":
        dots = "".join(
            f'<span class="foundation-swatch-pill"><span class="token-dot" style="background:{html.escape(resolve_color(tokens, t["name"], theme_ids(tokens)[0]))}" aria-hidden="true"></span><code>--{html.escape(t["name"])}</code></span>'
            for t in tokens["color"]["tokens"]
            if t["name"] in palette_names(tokens)
        )
        return f'<div class="foundation-visual" aria-label="Brand palette primitives"><div class="foundation-swatch-row">{dots}</div></div>'
    if slug == "typography":
        return f'<div class="foundation-visual" aria-label="Weight ladder and type scale specimens"><div class="type-list">{type_rows(tokens, ["text-display", "text-page-title", "text-section-title", "text-body", "text-code"])}</div></div>'
    if slug == "shape-space-layout":
        radii = "".join(
            f'<div class="foundation-specimen-card"><div class="token-box" style="border-radius:{html.escape(t["value"])}" aria-hidden="true"></div>'
            f'<code>--{html.escape(t["name"])}</code><span class="type-label">{html.escape(t["value"])}</span></div>'
            for t in tokens["radius"]["tokens"]
        )
        return f'<div class="foundation-visual" aria-label="Shape radius scale"><div class="foundation-visual-grid">{radii}</div></div>'
    return ""


def render_sibling_nav(items: list[tuple[str, str]], current_href: str) -> str:
    idx = next((i for i, (href, _) in enumerate(items) if href == current_href), -1)
    if idx < 0:
        return ""
    prev_link = f'<a href="{items[idx - 1][0]}">← {html.escape(items[idx - 1][1])}</a>' if idx > 0 else "<span></span>"
    next_link = (
        f'<a href="{items[idx + 1][0]}">{html.escape(items[idx + 1][1])} →</a>'
        if idx + 1 < len(items)
        else ""
    )
    return f'<nav class="sibling-nav" aria-label="Adjacent chapters">{prev_link}{next_link}</nav>'


def render_foundation_page(md_text: str, slug: str, description: str, tokens: dict, chapters: list[tuple[str, str]]) -> str:
    title, _, body_html, toc = render_markdown(md_text)
    visual = foundation_visual(slug, tokens)
    return render_doc_page(
        title=title,
        body_html=visual + body_html,
        toc=toc,
        nav_key="foundations",
        canonical_path=f"/foundations/{slug}/",
        crumbs=[("Foundations", "/foundations/"), (title, None)],
        description=description,
        sibling_nav=render_sibling_nav(chapters, f"/foundations/{slug}/"),
    )


def token_table(family: dict, label: str, visual) -> str:
    rows = "".join(
        f"<tr><td><code>--{html.escape(t['name'])}</code></td><td>{visual(t)}<code>{html.escape(str(token_value(t, 'light', 'light')))}</code></td>"
        f"<td>{html.escape(t.get('usage', ''))}</td></tr>"
        for t in family["tokens"]
    )
    return (
        f'<div class="table-wrap" tabindex="0" role="region" aria-label="{html.escape(label)} tokens">'
        '<table><thead><tr><th scope="col">Token</th><th scope="col">Value</th><th scope="col">Use</th></tr></thead>'
        f"<tbody>{rows}</tbody></table></div>"
    )


def render_tokens_page(tokens: dict, chapters: list[tuple[str, str]]) -> str:
    toc = [(2, "palette", "Palette"), (2, "roles", "Semantic roles"), (2, "type", "Text styles")]
    parts = [
        '<p class="doc-lead">Generated from <code>tokens.json</code>, the single source for every value on this site. '
        "Components read these as <code>--rp-</code> custom properties from <code>/assets/tokens.css</code>.</p>",
        '<h2 id="palette">Palette</h2><p>Fixed shades. A primitive never changes with the theme; components consume the semantic roles.</p>'
        f'<div class="swatch-grid">{color_swatches(tokens, palette_names(tokens))}</div>',
        '<h2 id="roles">Semantic roles</h2><p>Values per theme. Set <code>data-rp-theme</code> to <code>light</code>, <code>dark</code> or <code>marketing</code> on any band; without it the page follows the OS preference.</p>'
        + role_table(tokens, with_usage=True),
        '<h2 id="type">Text styles</h2>',
    ]
    for group in tokens["type"]["groups"]:
        names = [style["name"] for style in group["styles"]]
        note = f"<p>{html.escape(group['note'])}</p>" if group.get("note") else ""
        parts.append(f'<h3 id="type-{slugify(group["name"], {})}">{html.escape(group["name"])}</h3>{note}')
        parts.append(f'<div class="type-list">{type_rows(tokens, names)}</div>')

    def visual_for(key: str):
        if key == "spacing":
            return lambda t: f'<span class="token-bar" style="width:{t["value"]}" aria-hidden="true"></span>'
        if key == "radius":
            return lambda t: f'<span class="token-box" style="border-radius:{t["value"]}" aria-hidden="true"></span>'
        return lambda t: ""

    for key, label in TOKEN_FAMILIES:
        family = tokens.get(key)
        if not family:
            continue
        toc.append((2, key.lower(), label))
        note = f"<p>{html.escape(family['note'])}</p>" if family.get("note") else ""
        parts.append(f'<h2 id="{key.lower()}">{html.escape(label)}</h2>{note}{token_table(family, label, visual_for(key))}')
    return render_doc_page(
        title="Tokens",
        body_html="\n".join(parts),
        toc=toc,
        nav_key="foundations",
        canonical_path="/foundations/tokens/",
        crumbs=[("Foundations", "/foundations/"), ("Tokens", None)],
        description="Every Rapadura design token: palette, semantic roles per theme, text styles, spacing, radius, sizes, layers and breakpoints.",
        wide=True,
        sibling_nav=render_sibling_nav(chapters, "/foundations/tokens/"),
    )


def load_components(root: Path) -> tuple[list[str], list[dict]]:
    registry = json.loads((root / "components" / "index.json").read_text(encoding="utf-8"))
    components = []
    for entry in registry["components"]:
        folder = root / "components" / entry["name"]
        script_path = folder / "example.js"
        components.append(
            {
                **entry,
                "readme": (folder / "README.md").read_text(encoding="utf-8"),
                "example": (folder / "example.html").read_text(encoding="utf-8"),
                "script": script_path.read_text(encoding="utf-8") if script_path.exists() else "",
            }
        )
    return registry["groups"], components


def example_frame(component: dict) -> str:
    js = compact_js(component["script"]) if component["script"] else ""
    script = f"<script>{js}</script>" if js else ""
    body = compact_html(component["example"])
    document = (
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="color-scheme" content="light dark">'
        f"<title>{component['name']}</title>"
        '<link rel="stylesheet" href="/assets/tokens.css">'
        '<link rel="stylesheet" href="/assets/components.css">'
        f"<style>{example_css(body + chr(10) + js)}</style></head><body>{body}{script}</body></html>"
    )
    return (
        f'<iframe class="example" title="{html.escape(component["name"])} live example" loading="lazy" '
        f'height="{int(component["height"])}" srcdoc="{html.escape(document, quote=True)}"></iframe>'
    )


def component_section(component: dict) -> str:
    slug = component["name"].lower()
    text = re.sub(r"^# .*\n+", "", component["readme"], count=1)
    summary, _, rest = text.partition("\n## ")
    rest = ("## " + rest) if rest else ""
    rest = re.sub(r"^### ", "#### ", rest, flags=re.M)
    rest = re.sub(r"^## ", "### ", rest, flags=re.M)
    _, _, summary_html, _ = render_markdown(summary)
    _, _, rest_html, _ = render_markdown(rest)
    rest_html = re.sub(r'<h(\d) id="', rf'<h\1 id="{slug}-', rest_html)
    rest_html = re.sub(
        r'<div class="table-wrap" tabindex="0" role="region" aria-label="([^"]+)"',
        rf'<div class="table-wrap" tabindex="0" role="region" aria-label="{html.escape(component["name"], quote=True)} — \1"',
        rest_html,
    )
    source = component["example"].rstrip()
    if component["script"]:
        source += "\n<script>\n" + component["script"].rstrip() + "\n</script>"
    source_html = (
        '<details class="example-source"><summary>View HTML</summary>'
        '<div class="source-actions"><button type="button" data-copy-example hidden>Copy HTML</button>'
        '<button type="button" data-download-example hidden>Download full example</button>'
        '<span role="status"></span></div>'
        f'<pre tabindex="0" aria-label="{html.escape(component["name"])} HTML"><code>{html.escape(source, quote=False)}</code></pre>'
        '<p>Use the markup with the <a href="/components/#stylesheet-setup">component stylesheets</a>. '
        'The downloaded page includes the example layout and loads its stylesheets from design.rapadura.net.</p>'
        '</details>'
    )
    fixed_attr = ' data-fixed-theme="marketing"' if component["name"] in ("SiteCard", "LandingScreen") else ""
    return (
        f'<section class="component" aria-labelledby="{slug}"{fixed_attr}>'
        f'<h2 id="{slug}">{html.escape(component["name"])}</h2>'
        f"{summary_html}\n{example_frame(component)}\n{source_html}\n{rest_html}</section>"
    )


def component_summary(component: dict) -> str:
    text = re.sub(r"^# .*\n+", "", component["readme"], count=1)
    return text.split("\n", 1)[0].strip()


def component_jumps(label: str, destinations: list[tuple[str, str]], *, cls: str = "component-jumps") -> str:
    links = "".join(f'<li><a href="#{slug}">{html.escape(name)}</a></li>' for slug, name in destinations)
    return (
        f'<nav class="{cls}" aria-label="{html.escape(label, quote=True)}">'
        f'<details><summary>{html.escape(label)}</summary><ul>{links}</ul></details></nav>'
    )


def render_components_index(groups: list[str], components: list[dict]) -> str:
    families = []
    for group in groups:
        slug = group.lower()
        items = "".join(
            f'<li><a href="/components/{slug}/#{c["name"].lower()}">{html.escape(c["name"])}</a>'
            f'<span>{render_inline(component_summary(c))}</span></li>'
            for c in components if c["group"] == group
        )
        families.append(
            f'<section class="component-group"><h2 id="{slug}" tabindex="-1">'
            f'<a href="/components/{slug}/">{html.escape(group)}</a></h2>'
            f'<ul class="component-list">{items}</ul></section>'
        )
    styles = ('<link rel="stylesheet" href="/assets/tokens.css">\n'
              '<link rel="stylesheet" href="/assets/components.css">')
    setup = (
        '<section class="component-setup"><h2 id="stylesheet-setup">Stylesheet setup</h2>'
        '<p>Save <a href="/assets/tokens.css" download>tokens.css</a> and '
        '<a href="/assets/components.css" download>components.css</a> in your site’s '
        '<code>/assets/</code> directory. Add these lines to your page head in order.</p>'
        '<div data-copy-code>'
        f'<pre tabindex="0" role="region" aria-label="Stylesheet links"><code>{html.escape(styles, quote=False)}</code></pre>'
        '<div class="setup-actions"><button type="button" data-copy-target hidden>Copy HTML links</button>'
        '<span role="status"></span></div></div>'
        '<p>For Lexend, put the <a href="/assets/fonts/lexend-latin.woff2" download>Latin</a> and '
        '<a href="/assets/fonts/lexend-latin-ext.woff2" download>extended Latin</a> fonts and '
        '<a href="/assets/fonts/OFL.txt" download>their license</a> in <code>/assets/fonts/</code>.</p>'
        '<p>Components use <code>rp-</code> classes. Interactive examples include their own script. '
        'The application’s React components live in <code>rtio/rapadura</code>.</p></section>'
    )
    body = (
        '<p class="doc-lead">Browse live HTML and CSS examples by component family. '
        '<a href="#stylesheet-setup">Set up the stylesheets</a>.</p>'
        + component_jumps("Jump to family", [(g.lower(), g) for g in groups])
        + '<div class="component-families">' + "".join(families) + '</div>' + setup
    )
    return render_doc_page(
        title="Components", body_html=body, toc=[], nav_key="components", canonical_path="/components/",
        crumbs=[("Components", None)],
        description="Live reference components of the Rapadura design system, grouped by family.",
        wide=True, script=SETUP_COPY_JS,
    )


def render_component_group(group: str, groups: list[str], components: list[dict], example_tools: str) -> str:
    members = [c for c in components if c["group"] == group]
    destinations = [(c["name"].lower(), c["name"]) for c in members]
    body = component_jumps("Jump to component", destinations) if len(members) > 1 else ""
    body += "\n".join(component_section(c) for c in members)
    group_links = [(f"/components/{g.lower()}/", g) for g in groups]
    return render_doc_page(
        title=group,
        body_html=body,
        toc=[(2, slug, label) for slug, label in destinations] if len(members) > 1 else [],
        nav_key="components",
        canonical_path=f"/components/{group.lower()}/",
        crumbs=[("Components", f"/components/#{group.lower()}"), (group, None)],
        description=f"{group} components of the Rapadura design system, shown live with their guidelines: "
        + ", ".join(c["name"] for c in members) + ".",
        wide=True, script=EXAMPLE_RESIZE_JS + " " + example_tools,
        sibling_nav=render_sibling_nav(group_links, f"/components/{group.lower()}/"),
        mobile_toc=False,
    )


def render_404() -> str:
    return f"""{page_head(
        'Page not found — Rapadura Design System',
        'Requested page was not found on design.rapadura.net.',
        '/404.html',
    )}
<body>
{page_header('')}
<main id="main" aria-label="Page not found" class="container doc-shell doc-shell-full">
  <article class="doc-article">
    <h1>Page not found</h1>
    <p class="doc-lead">This page does not exist or moved during a specification update.</p>
    <div class="actions">
      <a class="btn" href="/">Design System Overview</a>
      <a class="btn secondary" href="/foundations/">Foundations</a>
      <a class="btn secondary" href="/components/">Components</a>
    </div>
  </article>
</main>
{page_footer()}
</body>
</html>
"""


def build(root: Path, out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "application").mkdir()
    (out / "landing").mkdir()
    (out / "specimens").mkdir()
    shutil.copytree(root / "assets", out / "assets")
    (out / "assets" / "style.css").write_text(
        compact_css((root / "site" / "style.css").read_text(encoding="utf-8")), encoding="utf-8"
    )
    (out / "assets" / "header.css").write_text(
        compact_css((root / "site" / "header.css").read_text(encoding="utf-8")), encoding="utf-8"
    )
    (out / "assets" / "components.css").write_text(
        compact_css((root / "components" / "components.css").read_text(encoding="utf-8")), encoding="utf-8"
    )

    tokens = load_tokens(root)
    (out / "assets" / "tokens.css").write_text(compact_css(render_tokens_css(tokens)), encoding="utf-8")

    def write_html(path: Path, content: str) -> None:
        path.write_text(compact_html(content), encoding="utf-8")

    write_html(out / "index.html", render_home(tokens))

    pages = ["/foundations/", "/foundations/tokens/", "/components/"]
    chapters = [(f"/foundations/{slug}/", title) for slug, title, _ in FOUNDATIONS] + [("/foundations/tokens/", "Tokens")]
    (out / "foundations").mkdir()
    write_html(out / "foundations" / "index.html", render_foundations_index())
    (out / "foundations" / "tokens").mkdir()
    write_html(out / "foundations" / "tokens" / "index.html", render_tokens_page(tokens, chapters))
    for slug, _, description in FOUNDATIONS:
        md_text = (root / "foundations" / f"{slug}.md").read_text(encoding="utf-8")
        (out / "foundations" / slug).mkdir()
        write_html(
            out / "foundations" / slug / "index.html",
            render_foundation_page(md_text, slug, description, tokens, chapters),
        )
        pages.append(f"/foundations/{slug}/")

    groups, components = load_components(root)
    (out / "components").mkdir()
    example_tools = compact_js((root / "site" / "example-tools.js").read_text(encoding="utf-8"))
    write_html(out / "components" / "index.html", render_components_index(groups, components))
    for group in groups:
        (out / "components" / group.lower()).mkdir()
        write_html(
            out / "components" / group.lower() / "index.html",
            render_component_group(group, groups, components, example_tools),
        )
        pages.append(f"/components/{group.lower()}/")

    app_md = (root / "application.md").read_text(encoding="utf-8")
    write_html(
        out / "application" / "index.html",
        render_spec_page(
            app_md,
            nav_key="application",
            canonical_path="/application/",
            crumb="Application specification",
            description="Application-wide visual design system specification for Rapadura Network first-party surfaces.",
            screen_href="/components/screens/#workspacescreen",
            screen_label="Explore WorkspaceScreen",
            specimen_href="/specimens/application.html",
            specimen_label="Open archived prototype",
        ),
    )

    landing_md = (root / "landing.md").read_text(encoding="utf-8")
    write_html(
        out / "landing" / "index.html",
        render_spec_page(
            landing_md,
            nav_key="landing",
            canonical_path="/landing/",
            crumb="Landing foundations",
            description="Visual foundations, palette measurements, and typography rules for the Rapadura Network landing page.",
            screen_href="/components/screens/#landingscreen",
            screen_label="Explore LandingScreen",
            specimen_href="/specimens/landing.html",
            specimen_label="Open archived prototype",
        ),
    )

    app_spec_html = (root / "application-design-system.html").read_text(encoding="utf-8")
    write_html(
        out / "specimens" / "application.html",
        transform_specimen(
            app_spec_html,
            nav_key="application",
            canonical_path="/specimens/application.html",
            crumb="App specimen (archive)",
            canonical_target="/components/screens/#workspacescreen",
            canonical_label="WorkspaceScreen",
        ),
    )

    landing_spec_html = (root / "landing-design-system.html").read_text(encoding="utf-8")
    write_html(
        out / "specimens" / "landing.html",
        transform_specimen(
            landing_spec_html,
            nav_key="landing",
            canonical_path="/specimens/landing.html",
            crumb="Landing specimen (archive)",
            canonical_target="/components/screens/#landingscreen",
            canonical_label="LandingScreen",
        ),
    )

    write_html(out / "404.html", render_404())

    (out / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )

    urls = [
        f"{BASE_URL}/",
        *(f"{BASE_URL}{path}" for path in pages),
        f"{BASE_URL}/application/",
        f"{BASE_URL}/landing/",
        f"{BASE_URL}/specimens/application.html",
        f"{BASE_URL}/specimens/landing.html",
    ]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
        + "</urlset>\n"
    )
    (out / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    foundation_links = "\n".join(f"- [{title}]({BASE_URL}/foundations/{slug}/)" for slug, title, _ in FOUNDATIONS)
    component_links = "\n".join(f"- [{g}]({BASE_URL}/components/{g.lower()}/)" for g in groups)
    (out / "llms.txt").write_text(
        f"""# Rapadura Design System

> Visual design system specifications, brand tokens, typography, and interactive visual specimens for Rapadura Network (PHP Com Rapadura).

## Core Pages

- [Overview]({BASE_URL}/)
- [Foundations: logo, color, typography, shape, motion, voice, accessibility]({BASE_URL}/foundations/)
- [All tokens]({BASE_URL}/foundations/tokens/)
- [Components, live with guidelines]({BASE_URL}/components/)
- [Application-wide specification]({BASE_URL}/application/)
- [Landing visual foundations]({BASE_URL}/landing/)
- [Application interactive specimen (archived prototype)]({BASE_URL}/specimens/application.html)
- [Landing interactive specimen (archived prototype)]({BASE_URL}/specimens/landing.html)

## Foundations Chapters

{foundation_links}

## Component Families

{component_links}

## Source repository

- [rtio/rapadura-design]({REPO_URL})
- [DESIGN.md]({REPO_URL}/blob/main/DESIGN.md)
- [PRODUCT.md]({REPO_URL}/blob/main/PRODUCT.md)
- [Tokens (JSON)]({REPO_URL}/blob/main/tokens.json)
- [Component styles (CSS)]({REPO_URL}/blob/main/components/components.css)
- [Application specification (Markdown)]({REPO_URL}/blob/main/application.md)
- [Landing foundations (Markdown)]({REPO_URL}/blob/main/landing.md)
""",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "dist")
    args = parser.parse_args()
    build(args.root, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
