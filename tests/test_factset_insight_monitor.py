from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

import scripts.factset_insight_monitor as monitor

RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <channel>
    <title>FactSet Insight</title>
    <item>
      <title>Newer article</title>
      <link>https://insight.factset.com/newer</link>
      <guid>factset-newer</guid>
      <dc:creator>Analyst B</dc:creator>
      <pubDate>Sat, 29 Aug 2026 02:00:00 GMT</pubDate>
    </item>
    <item>
      <title>Older article</title>
      <link>https://insight.factset.com/older</link>
      <guid>factset-older</guid>
      <dc:creator>Analyst A</dc:creator>
      <pubDate>Fri, 28 Aug 2026 17:12:57 GMT</pubDate>
    </item>
  </channel>
</rss>
"""
RSS_REVERSED = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <channel>
    <title>FactSet Insight</title>
    <item>
      <title>Older article</title>
      <link>https://insight.factset.com/older</link>
      <guid>factset-older</guid>
      <dc:creator>Analyst A</dc:creator>
      <pubDate>Fri, 28 Aug 2026 17:12:57 GMT</pubDate>
    </item>
    <item>
      <title>Newer article</title>
      <link>https://insight.factset.com/newer</link>
      <guid>factset-newer</guid>
      <dc:creator>Analyst B</dc:creator>
      <pubDate>Sat, 29 Aug 2026 02:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>
"""


class FactSetInsightMonitorTest(unittest.TestCase):
    def test_parse_rss_normalizes_and_sorts_articles(self) -> None:
        feed = monitor.parse_rss(RSS)
        self.assertEqual(feed["schema_version"], monitor.SCHEMA_VERSION)
        self.assertEqual(feed["article_count"], 2)
        self.assertEqual([a["article_id"] for a in feed["articles"]], ["factset-older", "factset-newer"])
        self.assertEqual(feed["articles"][0]["published_at"], "2026-08-28T17:12:57Z")
        self.assertEqual(feed["articles"][0]["author"], "Analyst A")

    def test_other_publisher_metadata_does_not_masquerade_as_factset(self) -> None:
        feed = monitor.parse_rss(
            RSS,
            source_feed_url="https://example.com/feed",
            source_name="Other publisher",
            schema_version="market-feed.v1",
        )
        self.assertEqual(feed["source"], "Other publisher")
        self.assertEqual(feed["source_feed_url"], "https://example.com/feed")
        self.assertEqual(feed["schema_version"], "market-feed.v1")
        self.assertNotIn("description", feed["articles"][0])

    def test_article_discovery_rejects_empty_and_unrelated_links(self) -> None:
        from scripts.market_commentary_rss import parse_article_index

        page = b'<a href="/podcast/a/?ref=x">Read</a><a href="/podcast/a/">Again</a><a href="https://other.example/podcast/b/">Other</a>'
        self.assertEqual(
            parse_article_index(page, "https://example.com/guest/", "/podcast/"),
            [{"article_url": "https://example.com/podcast/a/"}],
        )
        with self.assertRaises(ValueError):
            parse_article_index(b'<a href="/about/">About</a>', "https://example.com/guest/", "/podcast/")

    def test_collect_source_reports_blocked_http_403(self) -> None:
        from email.message import Message
        from urllib.error import HTTPError

        from scripts.market_commentary_rss import collect_source

        def raise_403(url: str) -> bytes:
            raise HTTPError(url, 403, "Forbidden", Message(), None)

        result = collect_source("scott_rubner", fetch=raise_403)
        self.assertEqual(result["status"], "blocked_http_403")
        self.assertEqual(result["http_status"], 403)
        self.assertEqual(result["source_id"], "scott_rubner")

    def test_collect_all_isolates_403_and_fails_when_all_fail(self) -> None:
        from scripts.market_commentary_rss import EXIT_ERROR, EXIT_OK, collect_all

        mixed = {
            "bob_elliott": {"source_id": "bob_elliott", "status": "ok", "action": "noop"},
            "scott_rubner": {"source_id": "scott_rubner", "status": "blocked_http_403", "http_status": 403},
        }
        report, code = collect_all(list(mixed), collector=lambda sid: mixed[sid])
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(report["ok_count"], 1)
        self.assertEqual(report["total_count"], 2)
        self.assertEqual([item["status"] for item in report["source_health"]], ["ok", "blocked_http_403"])

        all_failed = {
            "scott_rubner": {"source_id": "scott_rubner", "status": "blocked_http_403", "http_status": 403},
            "cem_karsan": {"source_id": "cem_karsan", "status": "error", "error": "ValueError: no article links"},
        }
        report_fail, code_fail = collect_all(list(all_failed), collector=lambda sid: all_failed[sid])
        self.assertEqual(code_fail, EXIT_ERROR)
        self.assertEqual(report_fail["ok_count"], 0)

    def test_item_order_does_not_change_monitor_output(self) -> None:
        state: dict[str, Any] = {
            "schema_version": monitor.DELIVERY_STATE_SCHEMA,
            "delivered_article_ids": [],
        }
        normal = monitor.render_monitor_output(monitor.pending_articles(monitor.parse_rss(RSS), state))
        reversed_output = monitor.render_monitor_output(
            monitor.pending_articles(monitor.parse_rss(RSS_REVERSED), state)
        )
        self.assertEqual(normal, reversed_output)

    def test_bootstrap_is_silent_and_marks_current_feed_delivered(self) -> None:
        feed = monitor.parse_rss(RSS)
        state = monitor.bootstrap_state(feed)
        self.assertEqual(state["delivered_article_ids"], ["factset-newer", "factset-older"])
        self.assertEqual(monitor.render_monitor_output(monitor.pending_articles(feed, state)), "[SILENT]\n")

    def test_one_undelivered_article_emits_exactly_one_new_article(self) -> None:
        feed = monitor.parse_rss(RSS)
        state: dict[str, Any] = {
            "schema_version": monitor.DELIVERY_STATE_SCHEMA,
            "delivered_article_ids": ["factset-older"],
        }
        pending = monitor.pending_articles(feed, state)
        self.assertEqual([a["article_id"] for a in pending], ["factset-newer"])
        rendered = monitor.render_monitor_output(pending)
        self.assertEqual(rendered.count("NEW_ARTICLE\t"), 1)
        self.assertIn('"article_id":"factset-newer"', rendered)

    def test_ack_is_separate_from_monitor_and_makes_next_monitor_silent(self) -> None:
        feed = monitor.parse_rss(RSS)
        before: dict[str, Any] = {
            "schema_version": monitor.DELIVERY_STATE_SCHEMA,
            "delivered_article_ids": ["factset-older"],
        }
        after = monitor.acknowledge_articles(before, ["factset-newer"])
        self.assertEqual(monitor.render_monitor_output(monitor.pending_articles(feed, after)), "[SILENT]\n")

    def test_missing_state_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.json"
            with self.assertRaisesRegex(AssertionError, "bootstrap first"):
                monitor.load_delivery_state(missing)

    def test_feed_json_is_a_valid_monitor_input(self) -> None:
        feed = monitor.parse_rss(RSS)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "feed.json"
            path.write_text(json.dumps(feed, ensure_ascii=False), encoding="utf-8")
            loaded = monitor.load_feed(feed_json=path)
            self.assertEqual(loaded, feed)

    def test_missing_required_item_field_fails_closed(self) -> None:
        broken = RSS.replace(b"<link>https://insight.factset.com/newer</link>", b"")
        with self.assertRaisesRegex(AssertionError, "missing required fields"):
            monitor.parse_rss(broken)

    def test_malformed_xml_fails_closed(self) -> None:
        with self.assertRaisesRegex(AssertionError, "malformed XML"):
            monitor.parse_rss(b"<rss><channel>")

    def test_materialized_snapshot_is_content_addressed(self) -> None:
        payload = monitor.parse_rss(RSS)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            latest = root / "latest.json"
            artifact = monitor.materialize_snapshot(payload, root / "snapshots", latest)
            serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
            digest = hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:12]
            self.assertEqual(artifact.name, f"factset_insight_feed_2026-08-29_{digest}.json")
            self.assertEqual(latest.read_text(encoding="utf-8"), serialized)


CONTACT_RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/">
  <channel>
    <title>FactSet Insight</title>
    <item>
      <title>Contact analyst@example.com for details</title>
      <link>https://insight.factset.com/contact</link>
      <guid>factset-contact</guid>
      <dc:creator>Analyst C &lt;analyst@example.com&gt;</dc:creator>
      <pubDate>Sat, 29 Aug 2026 02:00:00 GMT</pubDate>
    </item>
  </channel>
</rss>
"""


class ContactEmailStripTest(unittest.TestCase):
    def test_strip_removes_only_the_address_string(self) -> None:
        self.assertEqual(monitor.strip_contact_emails("Analyst C <analyst@example.com>"), "Analyst C <>")
        self.assertEqual(
            monitor.strip_contact_emails("Contact analyst@example.com for details"),
            "Contact  for details",
        )
        self.assertIsNone(monitor.strip_contact_emails(None))
        self.assertEqual(monitor.strip_contact_emails("No address here"), "No address here")
        self.assertEqual(monitor.strip_contact_emails(monitor.strip_contact_emails("a@example.com")), "")

    def test_parse_rss_strips_addresses_and_keeps_identity_fields(self) -> None:
        article = monitor.parse_rss(CONTACT_RSS)["articles"][0]
        self.assertEqual(article["author"], "Analyst C <>")
        self.assertEqual(article["title"], "Contact  for details")
        self.assertEqual(article["article_id"], "factset-contact")
        self.assertEqual(article["guid"], "factset-contact")
        self.assertEqual(article["article_url"], "https://insight.factset.com/contact")
        self.assertEqual(article["published_at"], "2026-08-29T02:00:00Z")

    def test_feed_json_path_also_strips_addresses(self) -> None:
        feed = {
            "schema_version": monitor.SCHEMA_VERSION,
            "source_feed_url": monitor.FEED_URL,
            "feed_title": "FactSet Insight",
            "articles": [
                {
                    "article_id": "factset-contact",
                    "article_url": "https://insight.factset.com/contact",
                    "title": "Title with analyst@example.com",
                    "author": "Analyst D <analyst@example.com>",
                    "published_at": "2026-08-29T02:00:00Z",
                }
            ],
        }
        article = monitor._validate_feed(feed)["articles"][0]
        self.assertEqual(article["title"], "Title with ")
        self.assertEqual(article["author"], "Analyst D <>")
        self.assertEqual(article["article_id"], "factset-contact")


if __name__ == "__main__":
    unittest.main()
