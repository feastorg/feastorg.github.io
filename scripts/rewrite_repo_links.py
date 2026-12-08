#!/usr/bin/env python3
"""
Point links in imported docs that leave the imported folder at GitHub.

Docs are written to read on GitHub, so they link to files anywhere in their
repository (examples, sources, schemas, files the import excludes). Only the
imported folder is published here, so those links would 404. A relative link
whose target is not published, but exists in the source repository, becomes
https://github.com/<repo>/blob|tree/<ref>/<path>. A link whose target exists
nowhere is left alone for the link check to report.

Usage:
    rewrite_repo_links.py <mount> <clone> <repo> <ref> <subdir>

<mount> is the imported copy, <clone> the sparse clone it came from.
"""

from __future__ import annotations

import posixpath
import re
import subprocess
import sys
from pathlib import Path

# Inline links and images, and reference definitions: ](target) and [x]: target
INLINE = re.compile(r"(\]\()(<[^>]+>|[^)\s]+)([^)]*\))")
REFDEF = re.compile(r"^(\s*\[[^\]]+\]:\s*)(<[^>]+>|\S+)", re.M)
FENCE = re.compile(r"^(```|~~~)")


def repo_tree(clone: Path) -> tuple[set[str], set[str]]:
    out = subprocess.run(["git", "-C", str(clone), "ls-tree", "-r", "--name-only", "HEAD"],
                         check=True, capture_output=True, text=True).stdout.split("\n")
    files = {f for f in out if f}
    dirs = {posixpath.dirname(f) for f in files}
    for d in list(dirs):
        while d:
            d = posixpath.dirname(d)
            dirs.add(d)
    return files, dirs


def published(mount: Path, rel: str) -> bool:
    """Whether a path inside the mount ends up on the site."""
    p = mount / rel
    if p.is_file():
        return True
    if p.is_dir():
        return (p / "index.md").exists() or (p / "README.md").exists()
    return False


def main() -> None:
    mount, clone, repo, ref, subdir = Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:6]
    files, dirs = repo_tree(clone)
    changed = 0

    def target_url(md: Path, raw: str) -> str | None:
        link = raw[1:-1] if raw.startswith("<") else raw
        if re.match(r"^[a-z][a-z0-9+.-]*:|^#|^/|^\{", link, re.I):
            return None
        path, sep, frag = link.partition("#")
        if not path:
            return None
        here = posixpath.join(subdir, md.relative_to(mount).parent.as_posix())
        target = posixpath.normpath(posixpath.join(here, path))
        inside = target == subdir or target.startswith(subdir.rstrip("/") + "/")
        if inside and published(mount, posixpath.relpath(target, subdir)):
            return None
        kind = "blob" if target in files else "tree" if target in dirs else None
        if kind is None:
            return None
        return f"https://github.com/{repo}/{kind}/{ref}/{target}" + (sep + frag if frag else "")

    for md in mount.rglob("*.md"):
        lines, out, fenced = md.read_text(encoding="utf-8").split("\n"), [], False
        for line in lines:
            if FENCE.match(line.lstrip()):
                fenced = not fenced
            if not fenced:
                line = INLINE.sub(lambda m: m[1] + (target_url(md, m[2]) or m[2]) + m[3], line)
                line = REFDEF.sub(lambda m: m[1] + (target_url(md, m[2]) or m[2]), line)
            out.append(line)
        text = "\n".join(out)
        if text != "\n".join(lines):
            md.write_text(text, encoding="utf-8")
            changed += 1
    print(f"Pointed links outside the import at GitHub in {changed} files.")


if __name__ == "__main__":
    main()
