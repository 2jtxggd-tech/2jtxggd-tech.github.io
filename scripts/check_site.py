# -*- coding: utf-8 -*-
"""Checks this repository before a commit. Standard library only; run from the repository root:

    python3 scripts/check_site.py [--apps-root DIR]

1. Protected pages (URLs registered in App Store Connect) are byte-for-byte what they were.
2. Mirrored pages are byte-for-byte their canonical copies in each app repository, when that repository is found
   under --apps-root (default: the folder that holds this repository). A missing repository is reported, not failed.
3. Every local link and image in every page resolves to a file here, every same-page #anchor exists, and every
   hreflang / canonical link to this site points to a page that exists.
Exits 1 if any check fails."""
import argparse
import hashlib
import os
import sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

BASE_URL = "https://2jtxggd-tech.github.io/"

# Registered in App Store Connect (Arrow Scroller, NineClip) or required by GitHub Pages. Never change these here;
# a change goes through the app repository and a new hash is recorded in the same commit.
PROTECTED = {
    "privacy-policy.html": "79d4d05fb3478d5ef7f34189430f50e1a7f4b15d7c7570dcaa45ca0ff65be203",
    "support.html": "bdda45e8d2ed2b05d4d110c09db9a21f8f0447098c7f844a25b9c99fcbf5962b",
    ".nojekyll": "01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b",
    "nineclip/privacy-policy.html": "091b6a623c37474da1ec9910d26f038098944179ce1183c73206269aa4d4e9d5",
    "nineclip/support.html": "78790659aff4c73ca47d87fc1034e38c7976e7d95de1ff111324f65f0584c28a",
    "nineclip/en/privacy-policy.html": "899f240c01d25100efe7c5c5e5b403f0ea271e01306e129aa429d9f9a959b640",
    "nineclip/en/support.html": "3e5526d32f1d82f29627299928931dca6f5993c5dd07bde4a03fef2480b3396d",
}

# public path -> (app repository folder name, canonical path in it)
MIRRORS = {
    "privacy-policy.html": ("ArrowScrollerSafari", "docs/privacy-policy.html"),
    "support.html": ("ArrowScrollerSafari", "docs/support.html"),
    "nineclip/privacy-policy.html": ("NineClip", "docs/privacy-policy.html"),
    "nineclip/support.html": ("NineClip", "docs/support.html"),
    "nineclip/en/privacy-policy.html": ("NineClip", "docs/en/privacy-policy.html"),
    "nineclip/en/support.html": ("NineClip", "docs/en/support.html"),
}
for _lang in ("", "en/", "zh-Hant/", "ko/"):
    for _page in ("privacy-policy.html", "support.html"):
        MIRRORS[f"nekoreversi/{_lang}{_page}"] = ("NekoReversi", f"docs/{_lang}{_page}")

SKIP_DIRS = {".git", "scripts", "node_modules"}


class Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.alternates, self.has_lang = [], set(), [], False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html" and a.get("lang"):
            self.has_lang = True
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "link" and a.get("rel") in ("alternate", "canonical") and a.get("href"):
            self.alternates.append(a["href"])
            return
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def local_target(root, page, url):
    parts = urlsplit(url)
    if parts.scheme or url.startswith("//"):
        return None
    p = unquote(parts.path)
    if not p:
        return None   # a same-page anchor; checked separately
    base = root if p.startswith("/") else os.path.dirname(os.path.join(root, page))
    target = os.path.normpath(os.path.join(base, p.lstrip("/")))
    if p.endswith("/") or os.path.isdir(target):
        target = os.path.join(target, "index.html")
    return target


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apps-root", default=os.path.abspath(os.path.join(os.getcwd(), "..")))
    args = ap.parse_args()
    root = os.getcwd()
    failures, notes = [], []

    for path, digest in PROTECTED.items():
        if not os.path.exists(path):
            failures.append(f"protected page missing: {path}")
        elif sha(path) != digest:
            failures.append(f"protected page changed: {path}")
    checked = 0
    for path, (repo, src) in MIRRORS.items():
        canonical = os.path.join(args.apps_root, repo, src)
        if not os.path.exists(path):
            failures.append(f"mirror missing: {path}")
        elif not os.path.exists(canonical):
            notes.append(f"canonical not found, not compared: {repo}/{src}")
        else:
            with open(path, "rb") as a, open(canonical, "rb") as b:
                if a.read() != b.read():
                    failures.append(f"mirror differs from {repo}/{src}: {path}")
            checked += 1

    pages = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if not name.endswith(".html"):
                continue
            page = os.path.relpath(os.path.join(dirpath, name), root)
            refs = Refs()
            with open(page, encoding="utf-8") as f:
                refs.feed(f.read())
            pages += 1
            if not refs.has_lang:
                failures.append(f"{page}: <html> has no lang")
            for url in refs.links:
                if url.startswith(("mailto:", "data:", "tel:")):
                    continue
                if url.startswith("#"):
                    if url[1:] and url[1:] not in refs.ids:
                        failures.append(f"{page}: anchor {url} not found")
                    continue
                target = local_target(root, page, url)
                if target and not os.path.exists(target):
                    failures.append(f"{page}: broken link {url}")
            for url in refs.alternates:
                if url.startswith(BASE_URL):
                    target = local_target(root, page, "/" + url[len(BASE_URL):])
                    if target and not os.path.exists(target):
                        failures.append(f"{page}: hreflang/canonical points to a missing page {url}")

    print(f"protected: {len(PROTECTED)} checked; mirrors: {checked} of {len(MIRRORS)} compared; pages: {pages} scanned")
    for n in notes:
        print("note:", n)
    for f in failures:
        print("FAIL:", f)
    print("RESULT:", "FAIL" if failures else "PASS")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
