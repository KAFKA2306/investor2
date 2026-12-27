from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_repo_disposition as brd  # noqa: E402


def _section() -> dict[str, Any]:
    return copy.deepcopy(brd.load_section())


def _row(**overrides: Any) -> dict[str, Any]:
    row = {
        "id": "sample",
        "table": "A",
        "name": "sample",
        "prior_role": "sample role",
        "disposition": "残す",
        "done": "none",
        "evidence": ["e1"],
        "usage": "不明",
        "state": "public",
        "remaining": "none",
    }
    row.update(overrides)
    return row


class RealSchemaTest(unittest.TestCase):
    def test_committed_schema_validates_and_renders_without_personal_values(self) -> None:
        section = _section()
        brd.validate(section)
        text = brd.render(section)
        brd.check_privacy(text, "generated")
        self.assertIn("# リポの処分の台帳", text)
        self.assertIn("## 表 A:", text)
        self.assertIn("## 表 C:", text)


class ValidationTest(unittest.TestCase):
    def _mini(self, *rows: dict[str, Any], expected: int | None = None) -> dict[str, Any]:
        n = len(rows) if expected is None else expected
        return {
            "dispositions": ["残す", "履歴の書き換えのみ"],
            "tables": [{"id": "A", "title": "t", "rows": n}],
            "rows": list(rows),
        }

    def test_accepts_minimal_valid_section(self) -> None:
        brd.validate(self._mini(_row()))

    def test_rejects_unknown_disposition(self) -> None:
        with self.assertRaises(brd.DispositionError):
            brd.validate(self._mini(_row(disposition="消す")))

    def test_rejects_bad_evidence_id(self) -> None:
        with self.assertRaises(brd.DispositionError):
            brd.validate(self._mini(_row(evidence=["someone"])))

    def test_rejects_history_only_row_with_usage_other_than_not_applicable(self) -> None:
        with self.assertRaises(brd.DispositionError):
            brd.validate(self._mini(_row(disposition="履歴の書き換えのみ", usage="不明")))

    def test_rejects_row_count_mismatch(self) -> None:
        with self.assertRaises(brd.DispositionError):
            brd.validate(self._mini(_row(), expected=2))


class PrivacyGuardTest(unittest.TestCase):
    def test_rejects_email_address(self) -> None:
        with self.assertRaises(brd.DispositionError) as ctx:
            brd.check_privacy("contact: someone@example.org", "x")
        self.assertNotIn("someone@example.org", str(ctx.exception))

    def test_rejects_drive_letter_and_home_paths(self) -> None:
        with self.assertRaises(brd.DispositionError):
            brd.check_privacy("path C:\\work\\file", "x")
        with self.assertRaises(brd.DispositionError):
            brd.check_privacy("path /home/user/file", "x")

    def test_rejects_long_hex_hash(self) -> None:
        with self.assertRaises(brd.DispositionError):
            brd.check_privacy("hash " + "a1" * 20, "x")

    def test_allows_urls_and_short_commit_ids(self) -> None:
        brd.check_privacy("see https://example.org/x and commit 232484a", "x")


if __name__ == "__main__":
    unittest.main()
