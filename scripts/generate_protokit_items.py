#!/usr/bin/env python3
"""
Generate _data/protokit.json, and WebP renders, from the outputs.json and
catalog.json that protokit's own Pages site publishes with each release. The
pages at /projects/protokit/<item>/ are made from it (_plugins/kit_pages.rb).

Usage:
    python3 scripts/generate_protokit_items.py [site]

`site` is the address to read, or a local copy of the site in a folder. If the
site has neither file (404), this warns and writes nothing, and the build goes on
without item pages. Any other failure stops the build, so that the site already
deployed stays up: an outage must not take the item pages down.
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import requests
from PIL import Image

from generate_hardware_index import BOARD_PX, BOARDS, SITES, THUMB_PX, THUMBS, save_webp

SITE = "https://feastorg.github.io/protokit/"
GITHUB = "https://github.com/feastorg/protokit"
OUTPUT = Path("_data/protokit.json")
LABELS = {"PCB.pdf": ("PCB layout", "PDF"), "Schematic.pdf": ("Schematic", "PDF")}


def read(site: str, path: str) -> bytes | None:
    """A file of the site, or None if it has none."""
    if not site.startswith("https://"):
        f = Path(site) / path
        return f.read_bytes() if f.is_file() else None
    try:
        r = SITES.get(site + path, timeout=30)
        if r.status_code == 404:
            return None
        r.raise_for_status()
    except requests.RequestException as e:
        sys.exit(f"Error: {site}{path}: {e}")
    return r.content


def read_json(site: str, path: str) -> dict | None:
    data = read(site, path)
    if data is None:
        return None
    try:
        return json.loads(data)
    except ValueError as e:
        sys.exit(f"Error: {site}{path} is not JSON: {e}")


def files(project: dict, release: str) -> list[dict]:
    """A board's files as links: its zip in the release, then what its docs build made."""
    out = [{"label": "Gerbers and drill", "type": "ZIP",
            "url": f"{GITHUB}/releases/download/{release}/{project['board']}.zip"}]
    for path in project["outputs"]:
        name = path.rsplit("/", 1)[-1]
        label, kind = LABELS.get(name) or (("Interactive BoM", "HTML") if name.endswith("-ibom.html") else (name, ""))
        out.append({"label": label, "type": kind, "url": SITE + path})
    return out


def renders(site: str, project: dict, thumb: bool) -> dict:
    out = {}
    for path in project["renders"]:
        side = Path(path).stem.removeprefix("board_")
        data = read(site, path)
        if data is None:
            sys.exit(f"Error: {site}{path} is listed in outputs.json, and not there")
        try:
            im = Image.open(io.BytesIO(data)).convert("RGBA")
        except OSError as e:
            sys.exit(f"Error: {site}{path} is not a readable image: {e}")
        out[f"render_{side}"] = save_webp(im, BOARD_PX, BOARDS / f"protokit-{project['board']}-{side}.webp")
        if thumb and side == "top":
            out["thumb"] = save_webp(im, THUMB_PX, THUMBS / f"protokit-{project['board']}.webp")
    return out


def item(site: str, entry: dict, projects: dict[str, dict], release: str) -> dict:
    boards = []
    for path in entry["boards"]:
        project = projects[path]
        folder = path.removeprefix(entry["path"]).strip("/")
        boards.append({"name": project["board"], "folder": folder, "files": files(project, release),
                       **renders(site, project, thumb=not boards)})
    return {
        **entry,
        "boards": boards,
        "thumb": boards[0].pop("thumb", None),
        "url": f"/projects/protokit/{entry['name']}/",
        "github": f"{GITHUB}/tree/{release}/{entry['path']}",
    }


def main() -> None:
    site = sys.argv[1] if len(sys.argv) > 1 else SITE
    catalog, outputs = read_json(site, "catalog.json"), read_json(site, "outputs.json")
    if catalog is None and outputs is None:
        print(f"::warning title=No protokit items::{site} has no catalog.json and no outputs.json; "
              "building without protokit's item pages.")
        OUTPUT.unlink(missing_ok=True)
        return
    if catalog is None or outputs is None:
        sys.exit(f"Error: {site} has only one of catalog.json and outputs.json")
    THUMBS.mkdir(parents=True, exist_ok=True)
    BOARDS.mkdir(parents=True, exist_ok=True)
    projects = {p["path"]: p for p in outputs["projects"]}
    release = catalog["release"]
    wrong = [f"{e['path']}: no boards" for e in catalog["items"] if not e["boards"]]
    wrong += [f"{b}: not in outputs.json" for e in catalog["items"] for b in e["boards"] if b not in projects]
    if wrong:
        sys.exit(f"Error: {site}catalog.json does not match outputs.json:\n" + "\n".join(wrong))
    items = [item(site, e, projects, release) for e in catalog["items"]]
    OUTPUT.write_text(json.dumps({"release": release, "items": items}, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print(f"Wrote {len(items)} protokit items, {sum(len(i['boards']) for i in items)} boards, "
          f"of release {release} to {OUTPUT}.")


if __name__ == "__main__":
    main()
