#!/usr/bin/env python3
"""Copy movie notes and the latest bookmarks from folders into Sean/.

  python3 scripts/import_to_sean.py <folder> [<folder> ...]

- every movies_details folder under them is copied to Sean/movies_details
- the newest export in FreeDark_0004_All_Weblinks/bookmarks is copied to Sean/bookmarks
  and turned into Sean/bookmarks.md
Both are replaced on every run, so edit the originals, not the copies.
Then lock_private.py asks for the password and rebuilds private.html.
"""
import os
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path

SEAN = Path(__file__).resolve().parent.parent / 'Sean'
SKIP = {'.git', '.trash', '.obsidian', 'node_modules', '__pycache__', 'Sean'}


def scan(root):
    """Return the movies_details folders and bookmark exports found under root."""
    movies, exports = [], []
    for folder, names, files in os.walk(root):
        names[:] = sorted(n for n in names if n not in SKIP)
        path = Path(folder)
        if path.name == 'movies_details':
            movies.append(path)
            names.clear()
        elif path.name == 'bookmarks' and path.parent.name == 'FreeDark_0004_All_Weblinks':
            exports += [path / f for f in files if f.lower().endswith('.html')]
    return movies, exports


def age(path):
    """Sort key: the date in the file name, else the oldest; then modification time."""
    date = re.search(r'\d{4}-\d{2}-\d{2}', path.name)
    return (date.group() if date else '', path.stat().st_mtime)


class Bookmarks(HTMLParser):
    """Read a browser's bookmark export into nested folders."""

    def __init__(self):
        super().__init__()
        self.root = {'name': '', 'links': [], 'folders': []}
        self.stack = [self.root]
        self.pending = None   # folder whose <DL> has not started yet
        self.tag, self.text, self.href = None, [], ''

    def handle_starttag(self, tag, attrs):
        if tag in ('a', 'h3'):
            self.tag, self.text, self.href = tag, [], dict(attrs).get('href') or ''
        elif tag == 'dl':
            self.stack.append(self.pending or self.stack[-1])
            self.pending = None

    def handle_endtag(self, tag):
        if tag == 'dl' and len(self.stack) > 1:
            self.stack.pop()
        elif tag == self.tag:
            title = ' '.join(''.join(self.text).split())
            if tag == 'h3':
                self.pending = {'name': title, 'links': [], 'folders': []}
                self.stack[-1]['folders'].append(self.pending)
            elif self.href:
                self.stack[-1]['links'].append((title or self.href, self.href))
            self.tag = None

    def handle_data(self, data):
        if self.tag:
            self.text.append(data)


def escape(text):
    return re.sub(r'([\\`*_\[\]<>#|=%~])', r'\\\1', text)


def to_markdown(folder, level, lines):
    """Append a folder's links, then its subfolders, as headings and lists."""
    for title, href in folder['links']:
        url = href.replace(' ', '%20').replace('<', '%3C').replace('>', '%3E')
        lines.append(f'- [{escape(title)}](<{url}>)')
    for sub in folder['folders']:
        lines += ['', f'{"#" * min(level, 6)} {escape(sub["name"])}', '']
        to_markdown(sub, level + 1, lines)


def copy_movies(folders):
    target = SEAN / 'movies_details'
    if target.exists():
        shutil.rmtree(target)
    for folder in folders:
        # Keep them apart if there is more than one movies_details.
        sub = target / folder.parent.name if len(folders) > 1 else target
        shutil.copytree(folder, sub, dirs_exist_ok=True)
        print(f'Copied {folder} -> Sean/{sub.relative_to(SEAN).as_posix()}')


def copy_bookmarks(exports):
    latest = max(exports, key=age)
    target = SEAN / 'bookmarks'
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    shutil.copyfile(latest, target / latest.name)

    parser = Bookmarks()
    parser.feed(latest.read_text(encoding='utf-8-sig', errors='replace'))
    parser.close()
    lines = ['# Bookmarks', '', f'Source: `{latest.name}`', '']
    to_markdown(parser.root, 2, lines)
    text = re.sub(r'\n{3,}', '\n\n', '\n'.join(lines)) + '\n'
    (SEAN / 'bookmarks.md').write_text(text, encoding='utf-8')
    count = sum(line.startswith('- [') for line in lines)
    print(f'{latest.name} -> Sean/bookmarks.md ({count} links)')


def main(folders):
    movies, exports = [], []
    for folder in folders:
        root = Path(folder).expanduser().resolve()
        if not root.is_dir():
            sys.exit(f'Not a folder: {root}')
        found = scan(root)
        movies += [p for p in found[0] if p not in movies]
        exports += [p for p in found[1] if p not in exports]
    SEAN.mkdir(exist_ok=True)
    if movies:
        copy_movies(movies)
    else:
        print('No movies_details folder found; Sean/movies_details left as it was.')
    if exports:
        copy_bookmarks(exports)
    else:
        print('No bookmark export found; Sean/bookmarks.md left as it was.')

    if movies or exports:
        # Imported here so that the copying above works even without cryptography.
        import lock_private
        lock_private.lock()


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
