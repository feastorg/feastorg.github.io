#!/usr/bin/env python3
"""
Import each board's docs/ under its page on this site, /hardware/<repo>/.

Reads the boards from _data/hardware.json (run generate_hardware_index.py
first). For each board with a docs site, it sparse-clones docs/, copies it to
hardware/<repo>/ without the files the board page replaces or that only build
the board's own site, points links that leave docs/ at GitHub, and gives each
page the board_doc layout, which links back to the board.

Usage (from the repository root):
    python3 scripts/import_board_docs.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ensure_front_matter import dump_front_matter, first_h1, split_front_matter, titleize  # noqa: E402

HARDWARE = Path("_data/hardware.json")
WORK = Path("_ext/boards")
OUT = Path("hardware")
SUBDIR = "docs"
# The board page replaces index.md; README.md describes the docs folder for
# GitHub; the rest builds or feeds the board's own site.
SKIP_TOP = {"index.md", "readme.md", "_config.yml", "todo.md", ".nojekyll", "gemfile", "gemfile.lock"}
SKIP_DIRS = {"kibot", "_includes", "_sass", "_layouts"}
# Datasheets, archives and office files stay on GitHub, where links to them
# are pointed: they are large, and the datasheets are their makers'.
SKIP_SUFFIXES = {".pdf", ".zip", ".7z", ".gz", ".ods", ".odt", ".xlsx", ".xls", ".docx", ".doc", ".step", ".stp", ".stl"}


def run(*cmd: str) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def clone(repo: str, ref: str, dest: Path) -> bool:
    if dest.exists():
        shutil.rmtree(dest)
    url = f"https://github.com/feastorg/{repo}.git"
    try:
        run("git", "clone", "--quiet", "--filter=blob:none", "--no-checkout", "--depth", "1", "--branch", ref, url, str(dest))
        run("git", "-C", str(dest), "sparse-checkout", "set", "--cone", SUBDIR)
        run("git", "-C", str(dest), "checkout", "--quiet")
    except subprocess.CalledProcessError as e:
        print(f"  WARN {repo}: clone failed ({e})", flush=True)
        return False
    return (dest / SUBDIR).is_dir()


def copy_docs(src: Path, dest: Path) -> int:
    if dest.exists():
        shutil.rmtree(dest)
    count = 0
    for f in sorted(src.rglob("*")):
        rel = f.relative_to(src)
        if not f.is_file() or rel.parts[0] in SKIP_DIRS or rel.parts[0].startswith("."):
            continue
        if len(rel.parts) == 1 and f.name.lower() in SKIP_TOP:
            continue
        if rel.parts[:2] == ("assets", "boards") or f.suffix.lower() in SKIP_SUFFIXES:
            continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, target)
        count += f.suffix.lower() == ".md"
    return count


def front_matter(dest: Path, board: dict) -> None:
    for md in dest.rglob("*.md"):
        fm, body = split_front_matter(md.read_text(encoding="utf-8", errors="ignore"))
        fm["layout"] = "board_doc"
        title = fm.get("doc_title") or fm.get("title") or first_h1(body) or titleize(md.name)
        # Search and the browser tab show the board too: 27 boards have a
        # "Testing Instructions" page. The board's docs list uses doc_title.
        fm["doc_title"] = title
        fm["title"] = f"{board['name']} · {title}"
        fm["board"] = board["repo"]
        fm["nav_exclude"] = True
        fm.pop("parent", None)
        fm.pop("grand_parent", None)
        # A permalink is for the board's own site (firmware/index.md pins
        # /firmware/); here the page lives under its board.
        fm.pop("permalink", None)
        # A folder's README (bench/README.md, say) is that folder's page.
        if md.name.lower() == "readme.md" and not (md.parent / "index.md").exists():
            fm["permalink"] = "/" + md.parent.as_posix() + "/"
        md.write_text(dump_front_matter(fm, body), encoding="utf-8")


def main() -> None:
    boards = json.loads(HARDWARE.read_text())["boards"]
    WORK.mkdir(parents=True, exist_ok=True)
    imported = 0
    for b in boards:
        if not b.get("site"):
            continue
        clone_dir = WORK / b["repo"]
        if not clone(b["repo"], b.get("ref") or "main", clone_dir):
            continue
        dest = OUT / b["repo"]
        pages = copy_docs(clone_dir / SUBDIR, dest)
        subprocess.run([sys.executable, str(Path(__file__).parent / "rewrite_repo_links.py"),
                        str(dest), str(clone_dir), f"feastorg/{b['repo']}", b.get("ref") or "main", SUBDIR],
                       check=True, stdout=subprocess.DEVNULL)
        front_matter(dest, b)
        imported += pages
        print(f"  {b['repo']}: {pages} pages", flush=True)
    print(f"Imported {imported} board docs pages.", flush=True)


if __name__ == "__main__":
    main()
