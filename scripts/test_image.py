#!/usr/bin/env python3
"""Verify what goes into the design.rapadura.net image, and the image itself.

The context tests run everywhere. The image tests drive the real nginx image
through its port on loopback; they run when DESIGN_IMAGE names a built image
(CI builds one) and are skipped otherwise.
"""
from http.client import HTTPConnection
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest

import build as builder
import image

ROOT = Path(__file__).resolve().parent.parent


class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.site = Path(tmp.name) / 'dist'
        builder.build(ROOT, cls.site)

    def copy_site(self, directory):
        # Each refusal mutates its own copy, including each subtest.
        return shutil.copytree(self.site, Path(directory) / 'dist', symlinks=True,
                               copy_function=shutil.copyfile)

    def test_context_holds_the_build_byte_for_byte_and_the_image_files(self):
        with tempfile.TemporaryDirectory() as directory:
            dist = self.site
            target = Path(directory) / 'context'
            count = image.context(dist, target)
            files = sorted(p.relative_to(dist).as_posix() for p in dist.rglob('*') if p.is_file())
            self.assertEqual(count, len(files))
            self.assertEqual(files, sorted(p.relative_to(target / 'public').as_posix()
                                           for p in (target / 'public').rglob('*') if p.is_file()))
            for rel in files:
                self.assertEqual((target / 'public' / rel).read_bytes(), (dist / rel).read_bytes(), rel)
                self.assertEqual((target / 'public' / rel).stat().st_mode & 0o777, 0o644, rel)
            for name in ('Dockerfile', 'nginx.conf'):
                self.assertEqual((target / name).read_bytes(), (ROOT / 'image' / name).read_bytes())

    def test_anything_a_design_build_does_not_make_is_refused(self):
        def script(dist): (dist / 'assets' / 'tracker.js').write_text('alert(1)')
        def root_script(dist): (dist / 'app.js').write_text('alert(1)')
        def hidden(dist): (dist / '.env').write_text('TEST_SECRET')
        def deep_page(dist):
            (dist / 'components' / 'actions' / 'more').mkdir()
            (dist / 'components' / 'actions' / 'more' / 'index.html').write_text('x')
        def other_page(dist): (dist / 'admin.html').write_text('x')
        def missing(dist): (dist / 'llms.txt').unlink()
        def symlink(dist): (dist / 'assets' / 'link.svg').symlink_to(dist / 'index.html')
        def special(dist): os.mkfifo(dist / 'assets' / 'pipe.png')
        for change in (script, root_script, hidden, deep_page, other_page, missing, symlink, special):
            with self.subTest(change=change.__name__), tempfile.TemporaryDirectory() as directory:
                dist = self.copy_site(directory)
                change(dist)
                target = Path(directory) / 'context'
                with self.assertRaises(ValueError) as refused:
                    image.context(dist, target)
                self.assertNotIn('TEST_SECRET', str(refused.exception))
                self.assertFalse(target.exists(), 'a refused build left a context')

    def test_context_is_never_inside_the_build_or_over_something(self):
        with tempfile.TemporaryDirectory() as directory:
            dist = self.site
            with self.assertRaises(ValueError):
                image.context(dist, dist / 'context')
            existing = Path(directory) / 'existing'
            existing.mkdir()
            with self.assertRaises(ValueError):
                image.context(dist, existing)

    def test_command_line_says_refused_and_exits_1(self):
        with tempfile.TemporaryDirectory() as directory:
            dist = self.copy_site(directory)
            (dist / 'app.js').write_text('alert(1)')
            run = subprocess.run(['python3', str(ROOT / 'scripts/image.py'), '--source', str(dist),
                                  '--context', str(Path(directory) / 'context')], capture_output=True, text=True)
            self.assertEqual(run.returncode, 1)
            self.assertIn('design image refused: unexpected artifact file: app.js', run.stderr)


@unittest.skipUnless(os.environ.get('DESIGN_IMAGE'), 'DESIGN_IMAGE names no built image')
class ImageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dist = Path(os.environ.get('DESIGN_DIST', ROOT / 'dist'))
        container = subprocess.check_output(['docker', 'run', '--rm', '-d', '--read-only', '--tmpfs', '/tmp',
                                             '-p', '127.0.0.1::8080', os.environ['DESIGN_IMAGE']], text=True).strip()
        cls.addClassCleanup(subprocess.run, ['docker', 'stop', container], check=True, stdout=subprocess.DEVNULL)
        binding = subprocess.check_output(['docker', 'port', container, '8080/tcp'], text=True).strip()
        cls.port = int(binding.rsplit(':', 1)[1])
        for _ in range(50):
            try:
                if cls.get('/readyz')[0] == 200:
                    return
            except OSError:
                pass
            time.sleep(.1)  # nginx is starting: the next request says whether it is up
        raise RuntimeError('nginx did not become ready')

    @classmethod
    def get(cls, path, host='design.rapadura.net'):
        conn = HTTPConnection('127.0.0.1', cls.port, timeout=3)
        try:
            conn.request('GET', path, headers={'Host': host})
            response = conn.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            conn.close()

    def test_every_built_page_and_asset_is_served_as_built(self):
        for path in sorted(p for p in self.dist.rglob('*') if p.is_file()):
            rel = path.relative_to(self.dist).as_posix()
            url = '/' + rel
            if rel == 'index.html':
                url = '/'
            elif rel.endswith('/index.html'):
                url = '/' + rel[:-len('index.html')]
            with self.subTest(url=url):
                status, headers, body = self.get(url)
                self.assertEqual(status, 200)
                self.assertEqual(body, path.read_bytes())
                self.assertEqual(headers.get('X-Content-Type-Options'), 'nosniff')
                self.assertEqual(headers.get('Cache-Control'),
                                 'public, max-age=604800' if rel.startswith('assets/') else 'public, max-age=300')

    def test_routes_redirects_and_refusals(self):
        for path, want in [
                ('/application', 301), ('/landing', 301), ('/components', 301), ('/components/actions', 301),
                ('/foundations', 301), ('/readyz', 200), ('/livez', 200),
                ('/components/actions/index.html', 404), ('/components/missing/', 404),
                ('/components/Actions/', 404), ('/components/actions/more/', 404),
                ('/foundations/color/index.js', 404), ('/admin/', 404), ('/.env', 404), ('/index.html', 404),
                ('/specimens/other.html', 404), ('/assets/missing.png', 404)]:
            with self.subTest(path=path):
                status, headers, _ = self.get(path)
                self.assertEqual(status, want)
                if want == 301:
                    self.assertEqual(headers['Location'], path + '/')


if __name__ == '__main__':
    unittest.main()
