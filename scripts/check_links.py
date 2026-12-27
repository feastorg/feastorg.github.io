#!/usr/bin/env python3
"""
Check that every internal link and image in the built site resolves.

A broken link on a page this repository writes fails the check. One on a page
imported from another repository (a mount in _data/sources.json, or a board's
docs under hardware/<repo>/) is reported as a warning: that repository owns
the fix, and one typo there should not stop this site from deploying.

Usage:
    check_links.py [site_dir]     (default: _site)
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

ATTR = re.compile(r'<(?:a|img|link|script|source)\b[^>]*?\b(?:href|src)="([^"]+)"', re.I)
SKIP = ("#", "mailto:", "tel:", "data:", "javascript:")


def resolves(site: Path, page: Path, path: str) -> bool:
    target = site / path.lstrip("/") if path.startswith("/") else page.parent / path
    if target.is_dir():
        target = target / "index.html"
    return target.exists() or target.with_suffix(".html").exists()


def main() -> int:
    site = Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve()
    mounts = [s["mount"].strip("/") + "/" for s in json.loads(Path("_data/sources.json").read_text())["sources"]]
    pages = sorted(site.rglob("*.html"))
    if not pages:
        print(f"::error title=No site::{site} has no HTML pages; build the site first.")
        return 1
    broken: dict[str, list[str]] = defaultdict(list)
    total = 0
    for page in pages:
        for url in ATTR.findall(page.read_text(encoding="utf-8", errors="replace")):
            parts = urlsplit(url)
            if parts.scheme or parts.netloc or url.startswith(SKIP):
                continue
            total += 1
            if not resolves(site, page, unquote(parts.path)):
                broken[page.relative_to(site).as_posix()].append(url)

    kit = Path("_data/protokit.json")
    items = json.loads(kit.read_text())["items"] if kit.is_file() else []
    ours = {f"{i['url'].strip('/')}/index.html" for i in items}

    errors = warnings = 0
    for page, urls in broken.items():
        # Board docs under hardware/<repo>/ are imported too; the board page
        # itself, hardware/<repo>/index.html, is this site's, as is a protokit item's.
        board_doc = page.startswith("hardware/") and page.count("/") >= 3
        imported = page not in ours and (board_doc or any(page.startswith(m) for m in mounts))
        level = "warning" if imported else "error"
        for url in sorted(set(urls)):
            print(f"::{level} title=Broken link::{page}: {url}")
        if imported:
            warnings += len(set(urls))
        else:
            errors += len(set(urls))
    print(f"Checked {total} internal links: {errors} broken on this site's pages, "
          f"{warnings} on imported pages.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
