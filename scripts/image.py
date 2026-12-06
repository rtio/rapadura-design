#!/usr/bin/env python3
"""Prepare the build context of the design.rapadura.net image from a built site.

    python3 scripts/image.py --source dist --context DIR

The context is the site's files under public/, with image/Dockerfile and
image/nginx.conf beside them. Only files a design build is known to make are
accepted: the site is public, so nothing else may ride along with it.
"""
import argparse
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = {
    'index.html',
    '404.html',
    'application/index.html',
    'landing/index.html',
    'specimens/application.html',
    'specimens/landing.html',
    'robots.txt',
    'sitemap.xml',
    'llms.txt',
    'assets/style.css',
    'assets/fonts/OFL.txt',
}
# A component or foundation page is added without a change here: the
# section's index and one page per lowercase slug, nothing deeper.
SECTION_PAGE = re.compile(r'(components|foundations)/([a-z0-9]+(-[a-z0-9]+)*/)?index\.html')
# No script: the site has none, and one would run in every visitor's browser.
ASSET_SUFFIXES = {'.png', '.svg', '.css', '.woff', '.woff2', '.txt', '.ico'}


def artifact(root):
    """The files of a design build, or ValueError for anything else in it."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError('artifact must be a real directory')
    files, total = [], 0
    for path in sorted(root.rglob('*')):
        if path.is_symlink():
            raise ValueError('artifact symlinks are forbidden')
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError('artifact special files are forbidden')
        rel = path.relative_to(root).as_posix()
        allowed = (rel in REQUIRED or SECTION_PAGE.fullmatch(rel)
                   or (rel.startswith('assets/') and path.suffix in ASSET_SUFFIXES))
        if not allowed or any(part.startswith('.') for part in path.relative_to(root).parts):
            raise ValueError('unexpected artifact file: ' + rel)
        total += path.stat().st_size
        if path.stat().st_size > 10 * 1024 ** 2 or total > 64 * 1024 ** 2 or len(files) >= 2000:
            raise ValueError('artifact exceeds its bounded budget')
        files.append((rel, path))
    if not REQUIRED.issubset({rel for rel, _ in files}):
        raise ValueError('artifact is missing required pages')
    return files


def context(source, destination):
    files = artifact(source)
    if destination.exists() or destination.is_symlink():
        raise ValueError('build context must not already exist')
    src, dst = source.resolve(), destination.resolve()
    if src.is_relative_to(dst) or dst.is_relative_to(src):
        raise ValueError('source and build context must be separate')
    public = destination / 'public'
    public.mkdir(parents=True)
    for rel, path in files:
        target = public / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        target.chmod(0o644)
    for directory in [public, *(p for p in public.rglob('*') if p.is_dir())]:
        directory.chmod(0o755)
    for name in ('Dockerfile', 'nginx.conf'):
        shutil.copyfile(ROOT / 'image' / name, destination / name)
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--context', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(f'{context(args.source, args.context)} files')
    except ValueError as error:
        print('design image refused: ' + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
