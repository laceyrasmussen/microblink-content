#!/usr/bin/env python3
"""Build or refresh the saved list of published microblink.com pages.

Reads the public WordPress REST API (no login needed) and writes
content/inventory/site.json: one entry per published page with its title, URL,
type, excerpt and headings. Page bodies are not stored.

    python3 tools/site_inventory.py          # incremental: only pages changed since last run
    python3 tools/site_inventory.py --full   # rebuild from scratch (also drops deleted pages)

Standard library only.
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SITE = "https://microblink.com"
OUT = Path(__file__).resolve().parent.parent / "content" / "inventory" / "site.json"

# Public content types worth checking against (rest_base values).
# Utility types (menus, templates, blocks, media) are left out on purpose.
TYPES = [
    "posts", "pages", "glossary", "reports", "webinars", "customer-stories",
    "case-study", "newsroom", "industry", "use-cases", "commerce-blog",
    "peopleculture", "services", "campaigns", "lp",
]
FIELDS = "id,link,slug,type,title,excerpt,content,modified_gmt"
PER_PAGE = 100
UA = "content-inventory-script/1.0"


def get(url, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r), r.headers
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):  # past the last page, or type not public
                return None, e.headers
            if attempt == retries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == retries - 1:
                raise
        time.sleep(2 * (attempt + 1))


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def headings(content_html):
    hs = re.findall(r"<h[23][^>]*>(.*?)</h[23]>", content_html or "", flags=re.S | re.I)
    return [h for h in (clean(x) for x in hs) if h][:40]


def fetch_type(rest_base, modified_after=None):
    out, page = [], 1
    while True:
        q = {"per_page": PER_PAGE, "page": page, "_fields": FIELDS, "status": "publish"}
        if modified_after:
            q["modified_after"] = modified_after
        data, hdrs = get(f"{SITE}/wp-json/wp/v2/{rest_base}?{urllib.parse.urlencode(q)}")
        if not data:
            break
        for p in data:
            out.append({
                "id": p["id"],
                "type": rest_base,
                "url": p.get("link"),
                "slug": p.get("slug"),
                "title": clean((p.get("title") or {}).get("rendered")),
                "excerpt": clean((p.get("excerpt") or {}).get("rendered"))[:400],
                "headings": headings((p.get("content") or {}).get("rendered")),
                "modified_gmt": p.get("modified_gmt"),
            })
        total_pages = int((hdrs or {}).get("X-WP-TotalPages", page))
        if page >= total_pages:
            break
        page += 1
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--full", action="store_true", help="rebuild from scratch")
    args = ap.parse_args()

    existing = {}
    since = None
    if OUT.exists() and not args.full:
        saved = json.loads(OUT.read_text())
        existing = {f'{p["type"]}:{p["id"]}': p for p in saved.get("pages", [])}
        since = saved.get("fetched_at")

    started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    changed = 0
    for t in TYPES:
        items = fetch_type(t, modified_after=since)
        for p in items:
            existing[f'{p["type"]}:{p["id"]}'] = p
        changed += len(items)
        print(f"  {t:<18} {len(items):>4} {'changed' if since else 'pages'}", file=sys.stderr)

    pages = sorted(existing.values(), key=lambda p: (p["type"], p["id"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"site": SITE, "fetched_at": started, "count": len(pages), "pages": pages},
                              ensure_ascii=False, indent=1) + "\n")
    mode = f"incremental since {since}" if since else "full"
    print(f"{mode}: {changed} fetched, {len(pages)} pages saved to {OUT.relative_to(Path.cwd()) if OUT.is_relative_to(Path.cwd()) else OUT}")


if __name__ == "__main__":
    main()
