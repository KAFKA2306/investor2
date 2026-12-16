"""公開RSSのメタデータを既存入力台帳へ差分登録する。"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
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
    "bob_elliott": ("Bob Elliott / Nonconsensus", "https://bobeunlimited.substack.com/feed"),
    "michael_howell": ("Michael Howell / Capital Wars", "https://capitalwars.substack.com/feed"),
}


def main() -> None:
    cli = argparse.ArgumentParser()
    cli.add_argument("source_id", choices=SOURCES)
    args = cli.parse_args()
    source_id = args.source_id
    name, url = SOURCES[source_id]
    with urlopen(
        Request(url, headers={"User-Agent": "KAFKA2306/investor2"}), timeout=30
    ) as response:
        raw = response.read(4_000_001)
    if len(raw) > 4_000_000:
        raise ValueError(f"RSS too large: {source_id}")
    retrieved = datetime.now(UTC).isoformat()
    feed = parse_rss(
        raw, source_feed_url=url, source_name=name, schema_version=SCHEMA
    )
    records = feed.pop("articles")
    for record in records:
        if not record["article_url"].startswith("https://"):
            raise ValueError("article URL must use HTTPS")
        if parse_observed_at(record["published_at"]) > parse_observed_at(retrieved):
            raise ValueError("future publication timestamp")
    payload = {**feed, "source_id": source_id, "records": records}
    encoded = (json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    digest = hashlib.sha256(encoded).hexdigest()
    key = f"market-commentary/{source_id}/rss"
    registry = load_registry()
    latest = find_latest_snapshot(key, DEFAULT_CATALOG)
    if latest:
        audit_entry(latest, root=ROOT, registry=registry)
        if latest["artifact_sha256"] == digest:
            print(f"noop: {source_id}")
            return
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
        dataset_id="market_commentary_rss",
        reuse_key=key,
        artifact_path=artifact.relative_to(ROOT).as_posix(),
        source="public_web_research",
        source_kind="official_web",
        observed_at=retrieved,
        schema_version=SCHEMA,
        provenance={
            "tool": "urllib",
            "operation": "collect publisher RSS metadata",
            "query_or_scope": source_id,
            "retrieved_at": retrieved,
            "source_urls": [url],
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
        },
    )
    audit_entry(entry, root=ROOT, registry=registry)
    append_entry(entry)
    print(f"registered: {source_id} {entry['snapshot_id']} ({len(records)} articles)")


if __name__ == "__main__":
    main()
