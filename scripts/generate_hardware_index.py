#!/usr/bin/env python3
"""
Generate _data/hardware.json and a thumbnail per board from the manifests of
every public feastorg repo: slice.yaml, loaf.yaml (Loaf_* and Ctrl_*) and
grain.yaml.

Usage:
    python3 scripts/generate_hardware_index.py

Environment:
    GITHUB_TOKEN  optional; raises the API rate limit. Available in Actions.

Output:
    _data/hardware.json
    assets/thumbs/<repo>.webp   from the repo's docs/assets/boards/board_top.png
"""

from __future__ import annotations

import io
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import requests
    import yaml
    from PIL import Image
except ImportError as e:
    sys.exit(f"Error: {e.name} not installed. Run: pip install requests pyyaml pillow")

ORG = "feastorg"
API = "https://api.github.com"
OUTPUT = Path("_data/hardware.json")
THUMBS = Path("assets/thumbs")
THUMB_PX = 480
RENDER = "docs/assets/boards/board_top.png"

KIND_ORDER = ["slice", "loaf", "grain"]
STATUS_ORDER = ["released", "built", "development", "prototype", "concept", "retired", "deprecated"]
CATEGORY_ORDER = [
    "actuation", "sensing", "integrated", "power", "interface", "template", "prototype",
    "backplane", "hybrid", "controller",
    "shield", "card", "adapter", "module",
]


def session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        s.headers["Authorization"] = f"Bearer {token}"
    else:
        print("GITHUB_TOKEN not set: using the unauthenticated rate limit.", flush=True)
    return s


def list_repos(s: requests.Session) -> list[dict]:
    repos, page = [], 1
    while True:
        r = s.get(f"{API}/orgs/{ORG}/repos", params={"type": "public", "per_page": 100, "page": page})
        r.raise_for_status()
        batch = r.json()
        if not batch:
            return sorted(repos, key=lambda x: x["name"].lower())
        repos.extend(batch)
        page += 1


def candidate_manifests(name: str) -> list[tuple[str, str]]:
    """Which manifest files to try for a repo, as (kind, filename)."""
    if name.startswith("Slice_"):
        return [("slice", "slice.yaml")]
    if name.startswith(("Loaf_", "Ctrl_")):
        return [("loaf", "loaf.yaml")]
    return [("grain", "grain.yaml")]


def raw(s: requests.Session, repo: str, ref: str, path: str) -> requests.Response:
    return s.get(f"https://raw.githubusercontent.com/{ORG}/{repo}/{ref}/{path}", timeout=30)


def docs_url(repo: str) -> str:
    """The repo's docs site if it serves, otherwise the repo on GitHub."""
    site = f"https://feastorg.github.io/{repo}/"
    try:
        if requests.head(site, allow_redirects=True, timeout=20).status_code == 200:
            return site
    except requests.RequestException:
        pass
    return f"https://github.com/{ORG}/{repo}"


def thumbnail(s: requests.Session, repo: str, ref: str) -> str | None:
    r = raw(s, repo, ref, RENDER)
    if r.status_code != 200:
        return None
    try:
        im = Image.open(io.BytesIO(r.content)).convert("RGBA")
    except OSError as e:
        print(f"  WARN {repo}: unreadable render ({e})", flush=True)
        return None
    im.thumbnail((THUMB_PX, THUMB_PX))
    out = THUMBS / f"{repo}.webp"
    im.save(out, "WEBP", quality=82)
    return f"/{out.as_posix()}"


def entry(kind: str, repo: dict, m: dict, thumb: str | None) -> dict:
    hw = m.get("hardware") or {}
    pcb = hw.get("pcb") or {}
    return {
        "repo": repo["name"],
        "kind": kind,
        "id": m.get("id"),
        "name": m.get("name") or repo["name"],
        "summary": m.get("summary"),
        "status": m.get("status"),
        "category": m.get("category") or m.get("role"),
        "gen": hw.get("hw_gen_current"),
        "interface": hw.get("interface"),
        "format": (hw.get("mounting") or {}).get("pattern"),
        "mcu": (hw.get("mcu") or {}).get("form_factor"),
        "pcb_layers": pcb.get("layers"),
        "pcb_size": pcb.get("dimensions"),
        "tags": (m.get("metadata") or {}).get("tags") or [],
        "schema_version": m.get("schema_version"),
        "archived": repo.get("archived", False),
        "pushed": (repo.get("pushed_at") or "")[:10] or None,
        "thumb": thumb,
        "url": docs_url(repo["name"]),
        "github": repo["html_url"],
    }


def rank(order: list[str], value: str | None) -> int:
    return order.index(value) if value in order else len(order)


def main() -> None:
    s = session()
    THUMBS.mkdir(parents=True, exist_ok=True)
    repos = list_repos(s)
    print(f"Checking {len(repos)} public repos in {ORG}...", flush=True)

    boards = []
    for repo in repos:
        ref = repo["default_branch"]
        for kind, filename in candidate_manifests(repo["name"]):
            r = raw(s, repo["name"], ref, filename)
            if r.status_code == 404:
                continue
            r.raise_for_status()
            try:
                manifest = yaml.safe_load(r.text) or {}
            except yaml.YAMLError as e:
                print(f"  WARN {repo['name']}: {filename} does not parse ({e})", flush=True)
                continue
            boards.append(entry(kind, repo, manifest, thumbnail(s, repo["name"], ref)))
            print(f"  {kind:5} {repo['name']}", flush=True)

    boards.sort(key=lambda b: (rank(KIND_ORDER, b["kind"]), rank(CATEGORY_ORDER, b["category"]),
                               rank(STATUS_ORDER, b["status"]), b["repo"].lower()))
    counts: dict[str, dict[str, int]] = {}
    for b in boards:
        by_kind = counts.setdefault(b["kind"], {})
        by_kind[b["status"] or "unknown"] = by_kind.get(b["status"] or "unknown", 0) + 1

    out = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total": len(boards),
        "counts": counts,
        "boards": boards,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nWrote {len(boards)} boards to {OUTPUT}; "
          f"{sum(1 for b in boards if b['thumb'])} with a render.", flush=True)
    if not boards:
        sys.exit("Error: no boards found.")


if __name__ == "__main__":
    main()
