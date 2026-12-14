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
    assets/boards/<repo>-top.webp and -bottom.webp, larger, for the board page

A board whose repo cannot publish its own outputs keeps them in
assets/archived-boards/<repo>/, listed in an outputs.json shaped like a board
site's. They fill in only what the board's site and repo leave empty.
"""

from __future__ import annotations

import io
import json
import re
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import requests
    import yaml
    from PIL import Image
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
except ImportError as e:
    sys.exit(f"Error: {e.name} not installed. Run: pip install requests pyyaml pillow")

ORG = "feastorg"
API = "https://api.github.com"
OUTPUT = Path("_data/hardware.json")
THUMBS = Path("assets/thumbs")
THUMB_PX = 480
BOARDS = Path("assets/boards")
BOARD_PX = 900
RENDER = "docs/assets/boards/board_{side}.png"
HOSTED = Path("assets/archived-boards")
KIBOT_INDEX = "docs/kibot/index.md"
OUTPUT_LINK = re.compile(r"^- \[([^\]]+)\]\(\./([^)\s]+)\)", re.M)

KIND_ORDER = ["slice", "loaf", "grain"]
STATUS_ORDER = ["released", "built", "development", "prototype", "concept", "retired", "deprecated"]
CATEGORY_ORDER = [
    "actuation", "sensing", "integrated", "power", "interface", "template", "prototype",
    "backplane", "hybrid", "controller",
    "shield", "card", "adapter", "module",
]


def retrying(s: requests.Session) -> requests.Session:
    """Retry a dropped connection, 429 or 5xx up to 4 times, backing off 1-8 s.

    One reset from raw.githubusercontent.com otherwise fails the whole build, and
    in docs_site would silently drop a board's site from the hub.
    """
    retry = Retry(
        total=4,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET", "HEAD"}),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s


SITES = retrying(requests.Session())  # board Pages sites; no GitHub API headers


def session() -> requests.Session:
    s = retrying(requests.Session())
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


def docs_site(repo: str) -> str | None:
    """The repo's own Pages site, if it serves."""
    site = f"https://feastorg.github.io/{repo}/"
    try:
        if SITES.head(site, allow_redirects=True, timeout=20).status_code == 200:
            return site
    except requests.RequestException:
        pass
    return None


def save_webp(im: Image.Image, px: int, out: Path) -> str:
    im = im.copy()
    im.thumbnail((px, px))
    im.save(out, "WEBP", quality=82)
    return f"/{out.as_posix()}"


def site_manifest(site: str | None) -> dict | None:
    """outputs.json, which a board's Pages site publishes from bread-infra v1.12.0 on."""
    if not site:
        return None
    try:
        r = SITES.get(f"{site}outputs.json", timeout=20)
        return r.json() if r.status_code == 200 else None
    except (requests.RequestException, ValueError):
        return None


def renders(s: requests.Session, repo: str, ref: str, site: str | None, manifest: dict | None) -> dict:
    """Thumbnail and board-page renders from the board's CI images: on its site, or committed to its repo."""
    out = {"thumb": None, "render_top": None, "render_bottom": None}
    published = set((manifest or {}).get("renders") or [])
    for side in ("top", "bottom"):
        name = f"renders/board_{side}.png"
        if site and name in published:
            r = SITES.get(f"{site}{name}", timeout=30)
        else:
            r = raw(s, repo, ref, RENDER.format(side=side))
        if r.status_code == 200:
            keep_render(repo, side, io.BytesIO(r.content), out)
    return out


def keep_render(repo: str, side: str, src, out: dict) -> None:
    try:
        im = Image.open(src).convert("RGBA")
    except OSError as e:
        print(f"  WARN {repo}: unreadable {side} render ({e})", flush=True)
        return
    out[f"render_{side}"] = save_webp(im, BOARD_PX, BOARDS / f"{repo}-{side}.webp")
    if side == "top":
        out["thumb"] = save_webp(im, THUMB_PX, THUMBS / f"{repo}.webp")


def hosted(repo: str) -> dict | None:
    """The outputs.json this site keeps for a board whose repo cannot publish one."""
    f = HOSTED / repo / "outputs.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None


def hosted_renders(repo: str, kept: dict) -> dict:
    out = {"thumb": None, "render_top": None, "render_bottom": None}
    for side in ("top", "bottom"):
        name = f"board_{side}.png"
        if name in (kept.get("renders") or []):
            keep_render(repo, side, HOSTED / repo / name, out)
    return out


def outputs(s: requests.Session, repo: str, ref: str, site: str | None, manifest: dict | None) -> list[dict]:
    """The KiBot outputs a board publishes: from its outputs.json, or the index its CI used to commit."""
    if not site:
        return []
    if manifest is not None:
        return [{"file": p.rsplit("/", 1)[-1], "url": f"{site}{p}"} for p in manifest.get("outputs") or []]
    r = raw(s, repo, ref, KIBOT_INDEX)
    if r.status_code != 200:
        return []
    return [{"file": f, "url": f"{site}kibot/{f}"} for _, f in OUTPUT_LINK.findall(r.text)]


def case_parts(site: str | None, manifest: dict | None) -> list[dict]:
    """The printed case's parts, when the board's site publishes one."""
    if not site:
        return []
    if manifest is not None:
        return [{"part": p, "url": f"{site}case/{p}.stl"} for p in manifest.get("case") or []]
    try:
        r = SITES.get(f"{site}case/case.json", timeout=20)
        if r.status_code != 200:
            return []
        return [{"part": p, "url": f"{site}case/{p}.stl"} for p in (r.json().get("case") or [])]
    except (requests.RequestException, ValueError):
        return []


def entry(s: requests.Session, kind: str, repo: dict, m: dict) -> dict:
    hw = m.get("hardware") or {}
    pcb = hw.get("pcb") or {}
    ref = repo["default_branch"]
    site = docs_site(repo["name"])
    manifest = site_manifest(site)
    pics = renders(s, repo["name"], ref, site, manifest)
    files = outputs(s, repo["name"], ref, site, manifest)
    kept = hosted(repo["name"]) if manifest is None else None
    extra = {}
    if kept:
        folder = f"/{HOSTED.as_posix()}/{repo['name']}/"
        if not (pics["render_top"] or pics["render_bottom"]):
            pics = hosted_renders(repo["name"], kept)
        if not files:
            files = [{"file": p.rsplit("/", 1)[-1], "url": f"{folder}{p}"} for p in kept.get("outputs") or []]
            extra["hosted"] = folder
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
        "address": ((m.get("interfaces") or {}).get("host") or {}).get("address_default"),
        "schema_version": m.get("schema_version"),
        "archived": repo.get("archived", False),
        "pushed": (repo.get("pushed_at") or "")[:10] or None,
        **pics,
        "outputs": files,
        **extra,
        "case": case_parts(site, manifest),
        "site": site,
        "url": f"/hardware/{repo['name']}/",
        "github": repo["html_url"],
        "ref": ref,
    }


def rank(order: list[str], value: str | None) -> int:
    return order.index(value) if value in order else len(order)


def main() -> None:
    s = session()
    THUMBS.mkdir(parents=True, exist_ok=True)
    BOARDS.mkdir(parents=True, exist_ok=True)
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
            boards.append(entry(s, kind, repo, manifest))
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
