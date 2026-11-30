#!/usr/bin/env python3
"""Verify the generated design.rapadura.net static site."""
import base64
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest

import build as builder

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_FILES = {
    "index.html",
    "application/index.html",
    "landing/index.html",
    "specimens/application.html",
    "specimens/landing.html",
    "robots.txt",
    "sitemap.xml",
    "llms.txt",
    "assets/style.css",
    "assets/tokens.css",
    "assets/header.css",
    "assets/components.css",
    "foundations/index.html",
    "foundations/tokens/index.html",
    "foundations/typography/index.html",
    "components/index.html",
    "components/actions/index.html",
    "components/screens/index.html",
    "assets/fonts/lexend-latin.woff2",
    "assets/fonts/lexend-latin-ext.woff2",
    "assets/fonts/OFL.txt",
    "assets/icons/favicon.svg",
    "assets/icons/favicon.ico",
    "assets/icons/favicon-32.png",
    "assets/icons/apple-touch-icon.png",
}


def snapshot(directory: Path) -> dict[str, bytes]:
    return {
        p.relative_to(directory).as_posix(): p.read_bytes()
        for p in sorted(directory.rglob("*"))
        if p.is_file()
    }


class DesignSiteBuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "dist"
        builder.build(ROOT, self.out)

    def tearDown(self):
        self.tmp.cleanup()

    def test_required_files_and_determinism(self):
        files = snapshot(self.out)
        self.assertTrue(REQUIRED_FILES.issubset(files.keys()), REQUIRED_FILES - set(files.keys()))

        second = Path(self.tmp.name) / "dist2"
        builder.build(ROOT, second)
        self.assertEqual(files, snapshot(second))

    def test_internal_links_and_assets_resolve(self):
        html_files = [p for p in self.out.rglob("*.html") if p.is_file()]
        self.assertEqual(len(html_files), 25)

        for page in html_files:
            content = page.read_text(encoding="utf-8")
            self.assertNotIn("fonts.googleapis.com", content)
            self.assertNotIn("fonts.gstatic.com", content)
            self.assertIn("https://design.rapadura.net/", content)
            for attr, target in re.findall(r'\b(href|src)="([^"]+)"', content):
                if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                    continue
                path_only = target.split("#", 1)[0].split("?", 1)[0]
                if not path_only:
                    continue
                if path_only.startswith("/"):
                    resolved = self.out / path_only.lstrip("/")
                else:
                    resolved = (page.parent / path_only).resolve()
                if path_only.endswith("/"):
                    resolved = resolved / "index.html"
                self.assertTrue(
                    resolved.is_file(),
                    f"broken {attr}={target!r} in {page.relative_to(self.out)}",
                )

    def test_specimens_share_hosted_fonts_and_keep_standalone_sources(self):
        for rel in ("specimens/application.html", "specimens/landing.html"):
            built = (self.out / rel).read_text(encoding="utf-8")
            self.assertNotIn("data:font/woff2;base64,", built)
            self.assertIn("/assets/fonts/lexend-latin.woff2", built)
            self.assertIn('<header class="site-header">', built)
            self.assertIn('href="/assets/header.css"', built)
            self.assertNotIn("rp-specimen-bar", built)
            self.assertIn("max-width:76rem;margin:0 auto;padding:2rem 1.25rem 3.5rem", built)
            self.assertIn('aria-current="page"', built)
            self.assertIn("prefers-color-scheme:dark", built)

        for rel in ("application-design-system.html", "landing-design-system.html"):
            source = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("data:font/woff2;base64,", source)

    def test_pages_have_semantic_landmarks_and_spec_anchors(self):
        for rel in (
            "index.html",
            "application/index.html",
            "landing/index.html",
            "foundations/index.html",
            "foundations/tokens/index.html",
            "foundations/color/index.html",
            "components/index.html",
            "components/data/index.html",
        ):
            text = (self.out / rel).read_text(encoding="utf-8")
            self.assertEqual(len(re.findall(r"<main\b", text)), 1, rel)
            self.assertEqual(len(re.findall(r"<h1\b", text)), 1, rel)
            self.assertIn('href="#main"', text, rel)
            self.assertIn('aria-current="page"', text, rel)

        app_page = (self.out / "application/index.html").read_text(encoding="utf-8")
        self.assertIn("Palette primitives", app_page)
        self.assertIn("Shared component contracts", app_page)
        self.assertNotIn("../README.md", app_page)

    def test_every_page_shares_one_header(self):
        """Specimens and generated pages must not drift apart: same markup, same stylesheet."""
        header_css = (self.out / "assets" / "header.css").read_text(encoding="utf-8")
        header_css = re.sub(r"/\*.*?\*/", "", header_css, flags=re.S)
        for selector in re.findall(r"^([^{}/@\n][^{}]*)\{", header_css, flags=re.M):
            for part in selector.split(","):
                part = part.strip()
                self.assertTrue(
                    part.startswith((".site-header", ".skip-link", "html")),
                    f"unscoped selector in header.css: {part!r}",
                )
        nav_shapes = set()
        for page in self.out.rglob("*.html"):
            text = page.read_text(encoding="utf-8")
            header = re.search(r'<header class="site-header"[^>]*>.*?</header>', text, flags=re.S)
            self.assertIsNotNone(header, page.relative_to(self.out))
            self.assertIn('href="/assets/tokens.css"', text)
            self.assertIn('href="/assets/header.css"', text)
            self.assertEqual(len(re.findall(r'aria-current="page"', header.group(0))), 1, page.relative_to(self.out))
            shape = re.sub(r' aria-current="page"| data-rp-theme="marketing"', "", header.group(0))
            nav_shapes.add(shape)
        self.assertEqual(len(nav_shapes), 1, "header markup differs between pages")

    def test_tokens_compile_for_every_theme(self):
        tokens = json.loads((ROOT / "tokens.json").read_text(encoding="utf-8"))
        css = (self.out / "assets" / "tokens.css").read_text(encoding="utf-8")
        for key, family in tokens.items():
            if key == "type" or not isinstance(family, dict) or "tokens" not in family:
                continue
            for token in family["tokens"]:
                self.assertIn(f"--{token['name']}:", css, token["name"])
        for theme in tokens["color"]["themes"]:
            self.assertIn(f'[data-rp-theme="{theme["id"]}"]', css)
        self.assertIn("prefers-color-scheme: dark", css)
        self.assertNotIn("{rp-", css)

    def test_text_styles_follow_the_weight_ladder(self):
        tokens = json.loads((ROOT / "tokens.json").read_text(encoding="utf-8"))
        for group in tokens["type"]["groups"]:
            for style in group["styles"]:
                self.assertLessEqual(style["fontWeight"], 600, style["name"])
                size = float(style["fontSize"].removesuffix("rem"))
                if size >= 2.5:
                    self.assertEqual(style["fontWeight"], 500, style["name"])

    def test_components_use_defined_tokens_and_have_examples(self):
        defined = set(re.findall(r"--(rp-[a-z0-9-]+):", (self.out / "assets" / "tokens.css").read_text(encoding="utf-8")))
        component_css = (self.out / "assets" / "components.css").read_text(encoding="utf-8")
        defined |= set(re.findall(r"--(rp-[a-z0-9-]+):", component_css))
        used = set(re.findall(r"var\(--(rp-[a-z0-9-]+)\)", component_css))
        used |= set(re.findall(r"var\(--(rp-[a-z0-9-]+)\)", (self.out / "assets" / "style.css").read_text(encoding="utf-8")))
        self.assertFalse(used - defined, sorted(used - defined))

        groups, components = builder.load_components(ROOT)
        self.assertEqual({c["group"] for c in components}, set(groups))
        classes = set(re.findall(r"\.(rp-[a-z0-9_-]+)", component_css))
        for component in components:
            self.assertTrue(component["readme"].startswith(f"# {component['name']}\n"), component["name"])
            page = (self.out / "components" / component["group"].lower() / "index.html").read_text(encoding="utf-8")
            self.assertIn(f'id="{component["name"].lower()}"', page)
            for attr in re.findall(r'class="([^"]+)"', component["example"]):
                for name in attr.split():
                    if name.startswith("rp-"):
                        self.assertIn(name, classes, f"{component['name']} uses undefined class {name}")

    def test_artifact_fits_kubernetes_configmap_budget(self):
        binary_data = {}
        for path in sorted(self.out.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(self.out).as_posix()
            key = hashlib.sha256(rel.encode()).hexdigest()
            binary_data[key] = base64.b64encode(path.read_bytes()).decode()
            self.assertLessEqual(path.stat().st_size, 675000, rel)
        payload = json.dumps({"binaryData": binary_data}).encode()
        self.assertLessEqual(len(payload), 900000, f"ConfigMap payload {len(payload)} bytes exceeds budget")


if __name__ == "__main__":
    unittest.main()
