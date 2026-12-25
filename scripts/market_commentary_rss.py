"""公開発信のRSS・記事索引を既存入力台帳へ差分登録する。"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Callable
from datetime import UTC, datetime
from html.parser import HTMLParser
from typing import Any, override
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from scripts.factset_insight_monitor import parse_rss
from scripts.snapshot_store import (
    DEFAULT_CATALOG,
    ROOT,
    append_entry,
    audit_entry,
    build_entry,
    find_latest_snapshot,
    load_registry,
    parse_observed_at,
)

SCHEMA = "investor2.market-commentary-rss.v1"
# https://support.substack.com/hc/en-us/articles/360038239391
SOURCES = {
    "bob_elliott": ("Bob Elliott / Nonconsensus", "https://bobeunlimited.substack.com/feed", None),
    "scott_rubner": (
        "Citadel Securities / Global Market Intelligence",
        "https://www.citadelsecurities.com/news-and-insights/global-market-intelligence/december-technicals-are-healing/",
        "/news-and-insights/global-market-intelligence/",
    ),
    "cem_karsan": (
        "Top Traders Unplugged / Cem Karsan",
        "https://www.toptradersunplugged.com/guests/cem-karsan/",
        "/podcast/",
    ),
}
INDEX_SCHEMA = "investor2.market-commentary-link-index.v1"


class ArticleLinks(HTMLParser):
    def __init__(self, url: str, prefix: str) -> None:
        super().__init__()
        self.url = url
        self.prefix = prefix
        self.links: set[str] = set()

    @override
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        href = dict(attrs).get("href")
        if not href:
            return
        p = urlsplit(urljoin(self.url, href))
        if (
            p.scheme == "https"
            and p.netloc == urlsplit(self.url).netloc
            and p.path.startswith(self.prefix)
            and p.path.rstrip("/") != self.prefix.rstrip("/")
        ):
            self.links.add(urlunsplit((p.scheme, p.netloc, p.path.rstrip("/") + "/", "", "")))


def parse_article_index(raw: bytes, url: str, prefix: str) -> list[dict[str, str]]:
    parser = ArticleLinks(url, prefix)
    parser.feed(raw.decode("utf-8"))
    if not parser.links:
        raise ValueError(f"no article links in publisher index: {url}")
    # Discovery only: author, publication time and claims require the article itself.
    return [{"article_url": link} for link in sorted(parser.links)]


EXIT_OK = 0
EXIT_ERROR = 1
EXIT_BLOCKED_HTTP_403 = 2


def collect_source(source_id: str, *, fetch: Callable[[str], bytes] | None = None) -> dict[str, Any]:
    name, url, prefix = SOURCES[source_id]
    try:
        if fetch is not None:
            raw = fetch(url)
        else:
            with urlopen(Request(url, headers={"User-Agent": "KAFKA2306/investor2"}), timeout=30) as response:
                raw = response.read(4_000_001)
    except HTTPError as exc:
        if exc.code == 403:
            return {
                "source_id": source_id,
                "source_url": url,
                "status": "blocked_http_403",
                "http_status": 403,
                "error": f"HTTP Error 403: {exc.reason}",
            }
        return {
            "source_id": source_id,
            "source_url": url,
            "status": "error",
            "http_status": exc.code,
            "error": f"HTTP Error {exc.code}: {exc.reason}",
        }
    except Exception as exc:
        return {
            "source_id": source_id,
            "source_url": url,
            "status": "error",
            "error": f"{type(exc).__name__}: {exc}",
        }
    if len(raw) > 4_000_000:
        return {
            "source_id": source_id,
            "source_url": url,
            "status": "error",
            "error": f"RSS too large: {source_id}",
        }
    retrieved = datetime.now(UTC).isoformat()
    payload: dict[str, Any]
    try:
        if prefix is None:
            feed = parse_rss(raw, source_feed_url=url, source_name=name, schema_version=SCHEMA)
            records = feed.pop("articles")
            for record in records:
                if not record["article_url"].startswith("https://"):
                    raise ValueError("article URL must use HTTPS")
                if parse_observed_at(record["published_at"]) > parse_observed_at(retrieved):
                    raise ValueError("future publication timestamp")
            payload = {**feed, "source_id": source_id, "records": records}
            kind = "rss"
        else:
            records = parse_article_index(raw, url, prefix)
            payload = {
                "schema_version": INDEX_SCHEMA,
                "source_id": source_id,
                "source": name,
                "source_url": url,
                "records": records,
            }
            kind = "link-index"
    except Exception as exc:
        return {
            "source_id": source_id,
            "source_url": url,
            "status": "error",
            "error": f"{type(exc).__name__}: {exc}",
        }
    schema = payload["schema_version"]
    encoded = (json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    digest = hashlib.sha256(encoded).hexdigest()
    key = f"market-commentary/{source_id}/{kind}"
    registry = load_registry()
    latest = find_latest_snapshot(key, DEFAULT_CATALOG)
    if latest:
        audit_entry(latest, root=ROOT, registry=registry)
        if latest["artifact_sha256"] == digest:
            print(f"noop: {source_id}")
            return {
                "source_id": source_id,
                "source_url": url,
                "status": "ok",
                "action": "noop",
                "article_count": len(records),
            }
    artifact = ROOT / "data" / "snapshots" / "market_commentary" / source_id / f"{digest}.json"
    artifact.parent.mkdir(parents=True, exist_ok=True)
    if artifact.exists():
        if artifact.read_bytes() != encoded:
            raise ValueError("snapshot hash mismatch")
    else:
        artifact.write_bytes(encoded)
    entry = build_entry(
        root=ROOT,
        registry=registry,
        dataset_id=f"market_commentary_{kind.replace('-', '_')}",
        reuse_key=key,
        artifact_path=artifact.relative_to(ROOT).as_posix(),
        source="public_web_research",
        source_kind="official_web",
        observed_at=retrieved,
        schema_version=schema,
        provenance={
            "tool": "urllib",
            "operation": f"collect publisher {kind} metadata",
            "query_or_scope": source_id,
            "retrieved_at": retrieved,
            "source_urls": [url],
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
        },
    )
    audit_entry(entry, root=ROOT, registry=registry)
    append_entry(entry)
    print(f"registered: {source_id} {entry['snapshot_id']} ({len(records)} articles)")
    return {
        "source_id": source_id,
        "source_url": url,
        "status": "ok",
        "action": "registered",
        "snapshot_id": entry["snapshot_id"],
        "article_count": len(records),
    }


def collect_all(
    source_ids: list[str] | None = None,
    *,
    collector: Callable[[str], dict[str, Any]] = collect_source,
) -> tuple[dict[str, Any], int]:
    targets = list(source_ids) if source_ids is not None else list(SOURCES)
    health = [collector(source_id) for source_id in targets]
    ok_count = sum(1 for item in health if item.get("status") == "ok")
    exit_code = EXIT_OK if ok_count > 0 else EXIT_ERROR
    return {"source_health": health, "ok_count": ok_count, "total_count": len(health)}, exit_code


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("source_id", nargs="?", choices=SOURCES)
    cli.add_argument("--list", action="store_true")
    cli.add_argument("--all", action="store_true")
    args = cli.parse_args()
    if args.list:
        print("\n".join(SOURCES))
        return
    if args.all:
        report, exit_code = collect_all()
        print(json.dumps(report, ensure_ascii=False))
        raise SystemExit(exit_code)
    if not args.source_id:
        cli.error("source_id required")
    result = collect_source(args.source_id)
    if result["status"] == "ok":
        return
    print(json.dumps({"source_health": [result]}, ensure_ascii=False))
    if result["status"] == "blocked_http_403":
        raise SystemExit(EXIT_BLOCKED_HTTP_403)
    raise SystemExit(EXIT_ERROR)


if __name__ == "__main__":
    main()
