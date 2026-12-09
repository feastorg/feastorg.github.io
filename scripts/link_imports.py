#!/usr/bin/env python3
"""
Point GitHub links in imported docs at this site when the site has the page.

rewrite_repo_links.py sends a link that leaves its import to GitHub, and
docs also link to GitHub directly. When the target is in another import
(bread-infra's rfcs/ linking its spec/, say) the reader can stay here. This
runs once, after every source is imported, and rewrites
https://github.com/<repo>/blob|tree/<ref>/<path> to the page's URL on this
site when <path> lies in an import of <repo> at <ref> and is published.

Usage (from the repository root):
    python3 scripts/link_imports.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

SOURCES = Path("_data/sources.json")
GITHUB = re.compile(r"https://github\.com/([A-Za-z0-9._-]+/[A-Za-z0-9._-]+)/(?:blob|tree)/([^/\s)>\"#]+)/([^\s)>\"#]*)(#[^\s)>\"]*)?")
PERMALINK = re.compile(r"^permalink:\s*['\"]?([^'\"\n]+)", re.M)


def page_url(md: Path) -> str:
    """The URL Jekyll gives an imported Markdown page (pretty permalinks)."""
    text = md.read_text(encoding="utf-8", errors="ignore")
    if text.startswith("---\n"):
        m = PERMALINK.search(text.split("\n---", 1)[0])
        if m:
            return m.group(1).strip()
    stem = md.as_posix()[: -len(md.suffix)]
    if md.name == "index.md":
        return "/" + stem[: -len("index")]
    return "/" + stem + "/"


def published(sources: list[dict]) -> dict[tuple[str, str, str], str]:
    """(repo, ref, path in repo) -> URL on this site, for every imported file."""
    out: dict[tuple[str, str, str], str] = {}
    for s in sources:
        mount = Path(s["mount"])
        if not mount.is_dir():
            continue
        sub = s["subdir"].strip("/")
        for f in sorted(mount.rglob("*")):
            if not f.is_file():
                continue
            rel = f.relative_to(mount).as_posix()
            key = (s["repo"], s["ref"], f"{sub}/{rel}")
            if f.suffix.lower() == ".md":
                url = page_url(f)
                out[key] = url
                # A folder's page answers for the folder too.
                is_page = f.name == "index.md" or (
                    f.name.lower() == "readme.md" and not (f.parent / "index.md").exists()
                )
                if is_page and url.endswith("/"):
                    folder = f"{sub}/{f.parent.relative_to(mount).as_posix()}".rstrip("/.")
                    out.setdefault((s["repo"], s["ref"], folder), url)
            else:
                out[key] = "/" + f.as_posix()
    return out


def main() -> None:
    sources = json.loads(SOURCES.read_text())["sources"]
    urls = published(sources)
    changed = 0
    for s in sources:
        mount = Path(s["mount"])
        if not mount.is_dir():
            continue
        for md in mount.rglob("*.md"):
            text = md.read_text(encoding="utf-8")

            def swap(m: re.Match) -> str:
                url = urls.get((m.group(1), m.group(2), m.group(3).rstrip("/")))
                return url + (m.group(4) or "") if url else m.group(0)

            new = GITHUB.sub(swap, text)
            if new != text:
                md.write_text(new, encoding="utf-8")
                changed += 1
    print(f"Pointed GitHub links at pages on this site in {changed} files.")


if __name__ == "__main__":
    main()
