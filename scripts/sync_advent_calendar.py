#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ATOM = "{http://www.w3.org/2005/Atom}"
SCHEMA_VERSION = "investor2.qiita-advent-calendar.v1"
MAX_FEED_BYTES = 4 * 1024 * 1024


def atom_text(parent: ElementTree.Element, name: str, *, required: bool = True) -> str:
    node = parent.find(f"{ATOM}{name}")
    value = "" if node is None else "".join(node.itertext()).strip()
    if required and not value:
        raise ValueError(f"Atom feed is missing {name}")
    return value


def check_timestamp(value: str, field: str) -> str:
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a timezone")
    return value


def parse_entries(feed: ElementTree.Element) -> list[dict[str, str]]:
    entries = []
    seen_ids: set[str] = set()
    for entry in feed.findall(f"{ATOM}entry"):
        source_id = atom_text(entry, "id")
        if source_id in seen_ids:
            raise ValueError(f"duplicate Atom entry id: {source_id}")
        seen_ids.add(source_id)

        link = entry.find(f"{ATOM}link[@rel='alternate']")
        article_url = "" if link is None else link.attrib.get("href", "")
        if urlparse(article_url).scheme != "https":
            raise ValueError(f"article URL must use https: {article_url}")

        author_node = entry.find(f"{ATOM}author")
        author = atom_text(author_node, "name", required=False) if author_node is not None else ""
        item = {
            "id": source_id,
            "url": article_url,
            "title": atom_text(entry, "title"),
            "author": author,
            "published_at": check_timestamp(atom_text(entry, "published"), "published"),
            "updated_at": check_timestamp(atom_text(entry, "updated"), "updated"),
            "feed_content": atom_text(entry, "content", required=False),
        }
        item["entry_sha256"] = hashlib.sha256(
            json.dumps(item, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()
        entries.append(item)

    if not entries:
        raise ValueError("Atom feed contains no published articles; snapshot was not updated")
    return sorted(entries, key=lambda item: (item["published_at"], item["id"]))


def sync(year: int, slug: str) -> tuple[Path, int, str]:
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        raise ValueError("calendar slug must contain lowercase ASCII letters, digits, and hyphens")

    calendar_id = f"{year}/{slug}"
    feed_url = f"https://qiita.com/advent-calendar/{calendar_id}/feed"
    request = Request(feed_url, headers={"User-Agent": "investor2-advent-calendar-sync/1.0"})
    with urlopen(request, timeout=30) as response:
        raw_feed = response.read(MAX_FEED_BYTES + 1)
    if len(raw_feed) > MAX_FEED_BYTES:
        raise ValueError(f"Atom feed exceeds {MAX_FEED_BYTES} bytes")

    root = ElementTree.fromstring(raw_feed)
    expected_id = f"tag:qiita.com,2012:/advent-calendar/{calendar_id}/feed"
    feed_id = atom_text(root, "id")
    if feed_id != expected_id:
        raise ValueError(f"unexpected feed identity: {feed_id}")

    entries = parse_entries(root)
    fetched_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    feed_hash = hashlib.sha256(raw_feed).hexdigest()
    snapshot = {
        "schema_version": SCHEMA_VERSION,
        "source": "Qiita Atom feed",
        "calendar_id": calendar_id,
        "calendar_title": atom_text(root, "title"),
        "feed_url": feed_url,
        "calendar_url": f"https://qiita.com/advent-calendar/{calendar_id}",
        "scope": "public articles registered in the calendar feed; feed excerpts only",
        "retrieved_at": fetched_at,
        "feed_updated_at": check_timestamp(atom_text(root, "updated"), "feed updated"),
        "record_count": len(entries),
        "feed_sha256": feed_hash,
        "items": entries,
    }

    destination = ROOT / "data" / "research" / "advent_calendar" / f"{year}-{slug}.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as output:
            temporary_path = Path(output.name)
            json.dump(snapshot, output, ensure_ascii=False, indent=2, sort_keys=True)
            output.write("\n")
        temporary_path.replace(destination)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    return destination, len(entries), feed_hash


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch a public Qiita Advent Calendar Atom feed.")
    parser.add_argument("--year", type=int, default=2026)
    parser.add_argument("--slug", default="market-api")
    args = parser.parse_args()
    try:
        path, count, feed_hash = sync(args.year, args.slug)
    except Exception as error:
        print(f"advent calendar sync stopped: {error}", file=sys.stderr)
        return 1
    print(f"synced {count} articles to {path.relative_to(ROOT)} (feed sha256 {feed_hash})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
