#!/usr/bin/env python3
"""Build _site/index.html, a self-contained full-text search over the tracked notes.

Only files tracked by Git are indexed, so ignored folders are never published.
"""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {'.obsidian', 'vendor', '.trash', '.git', '.github', '__pycache__'}
MAX_BYTES = 1_000_000


def tracked_files():
    out = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-z'],
                         check=True, capture_output=True).stdout
    return sorted(p for p in out.decode('utf-8').split('\0') if p)


def read_text(path):
    """Return the file's text, or None for missing, large or binary files."""
    if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_BYTES:
        return None
    data = path.read_bytes()
    if b'\0' in data:
        return None
    try:
        return data.decode('utf-8-sig')
    except UnicodeDecodeError:
        return None


def main():
    docs = []
    for name in tracked_files():
        if name in ('.gitignore', 'private.html') or SKIP_DIRS.intersection(Path(name).parts[:-1]):
            continue
        text = read_text(ROOT / name)
        if text is not None:
            docs.append({'p': name, 't': text})

    config = {
        'repo': os.environ.get('GITHUB_REPOSITORY', 'LikeACodingStone/DailyMarkdownNotes'),
        'branch': os.environ.get('GITHUB_REF_NAME', 'main'),
        'docs': docs,
    }
    # Escape "<" so that note text cannot close the <script> element.
    payload = json.dumps(config, ensure_ascii=False).replace('<', '\\u003c')
    template = (ROOT / 'scripts' / 'search_template.html').read_text(encoding='utf-8')
    target = ROOT / '_site' / 'index.html'
    target.parent.mkdir(exist_ok=True)
    target.write_text(template.replace('__DATA__', payload), encoding='utf-8')
    locked = ROOT / 'private.html'
    if locked.is_file():
        (target.parent / 'private.html').write_bytes(locked.read_bytes())
    print(f'Indexed {len(docs)} files -> {target}')


if __name__ == '__main__':
    main()
