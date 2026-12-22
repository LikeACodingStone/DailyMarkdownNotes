#!/usr/bin/env python3
"""Encrypt Sean/ into private.html, a page that asks for the password in the browser.

  python3 scripts/lock_private.py          encrypt Sean/ -> private.html
  python3 scripts/lock_private.py unlock   restore private.html -> Sean/

Sean/ is Git-ignored; only private.html is committed. Needs: pip install cryptography
"""
import base64
import getpass
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'Sean'
TARGET = ROOT / 'private.html'
TEMPLATE = ROOT / 'scripts' / 'private_template.html'
ITERATIONS = 600_000
DATA = re.compile(r'<script type="application/json" id="data">(.*?)</script>', re.S)


def b64(data):
    return base64.b64encode(data).decode('ascii')


def derive(password, salt, iterations):
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations, 32)


def ask(prompt):
    """Read a password in the terminal, or in a window when there is none (Execute Code)."""
    if sys.stdin is not None and sys.stdin.isatty():
        return getpass.getpass(prompt)
    import tkinter
    from tkinter import simpledialog
    window = tkinter.Tk()
    window.withdraw()
    window.attributes('-topmost', True)
    try:
        password = simpledialog.askstring('Sean', prompt, show='*', parent=window)
    finally:
        window.destroy()
    if password is None:
        sys.exit('Cancelled.')
    return password


def decrypt(password):
    """Return the files stored in private.html; raises InvalidTag on a wrong password."""
    box = json.loads(DATA.search(TARGET.read_text(encoding='utf-8')).group(1))
    salt, iv, data = (base64.b64decode(box[k]) for k in ('salt', 'iv', 'data'))
    plain = AESGCM(derive(password, salt, box['iterations'])).decrypt(iv, data, None)
    return json.loads(plain)


def lock():
    paths = sorted(p for p in SOURCE.rglob('*') if p.is_file() and not p.is_symlink())
    if not paths:
        sys.exit(f'Nothing to encrypt: put files in {SOURCE} first.')
    password = ask('Password: ')
    if len(password) < 10:
        sys.exit('Use at least 10 characters: the page is public, so anyone can try guesses.')
    # Confirm only in a terminal. A typo is harmless: Sean/ is still here, so just run again.
    if sys.stdin is not None and sys.stdin.isatty() and ask('Again: ') != password:
        sys.exit('The passwords do not match.')

    files = [{'p': p.relative_to(SOURCE).as_posix(), 'b': b64(p.read_bytes())} for p in paths]
    salt, iv = os.urandom(16), os.urandom(12)
    data = AESGCM(derive(password, salt, ITERATIONS)).encrypt(
        iv, json.dumps(files).encode('utf-8'), None)
    box = {'iterations': ITERATIONS, 'salt': b64(salt), 'iv': b64(iv), 'data': b64(data)}
    page = TEMPLATE.read_text(encoding='utf-8').replace('__DATA__', json.dumps(box))
    # The libraries are built into the page so that it loads no script from other sites.
    for marker, name in (('__MARKED__', 'marked.min.js'), ('__PURIFY__', 'purify.min.js')):
        page = page.replace(marker, (ROOT / 'scripts' / 'vendor' / name).read_text(encoding='utf-8'))
    TARGET.write_text(page, encoding='utf-8')
    print(f'Encrypted {len(files)} files -> {TARGET.name}. Now commit and push it.')


def unlock():
    try:
        files = decrypt(ask('Password: '))
    except InvalidTag:
        sys.exit('Wrong password.')
    root = SOURCE.resolve()
    for item in files:
        path = (SOURCE / item['p']).resolve()
        if not path.is_relative_to(root):
            sys.exit(f'Refusing to write outside {SOURCE.name}/: {item["p"]}')
        if path.exists():
            print(f'Kept existing file: {item["p"]}')
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(base64.b64decode(item['b']))
    print(f'Restored into {SOURCE}')


if __name__ == '__main__':
    unlock() if sys.argv[1:] == ['unlock'] else lock()
