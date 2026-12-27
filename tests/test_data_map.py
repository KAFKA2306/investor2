from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_data_map as bdm  # noqa: E402


class CronTextTest(unittest.TestCase):
    def test_weekday_afternoon_utc_stays_same_day_in_jst(self) -> None:
        self.assertEqual(
            bdm.cron_to_text("40 14 * * 1-5"),
            ("14:40 UTC（月〜金）", "23:40 JST（月〜金）"),
        )

    def test_weekday_evening_utc_moves_to_next_jst_day(self) -> None:
        self.assertEqual(
            bdm.cron_to_text("37 21 * * 1-5"),
            ("21:37 UTC（月〜金）", "06:37 JST（火〜土）"),
        )

    def test_daily_utc_wraps_past_midnight(self) -> None:
        self.assertEqual(
            bdm.cron_to_text("17 22 * * *"),
            ("22:17 UTC（毎日）", "07:17 JST（毎日）"),
        )


class LocationCellTest(unittest.TestCase):
    def test_local_logical_location_is_rendered(self) -> None:
        cell = bdm._location_cell({"location": {"kind": "local", "logical": "<finance-root>/logs", "note": "非 git"}})
        self.assertEqual(cell, "ローカルのみ: `<finance-root>/logs`（非 git）")

    def test_private_location_shows_only_logical_name(self) -> None:
        cell = bdm._location_cell({"location": {"kind": "private", "logical": "<private-store>"}})
        self.assertEqual(cell, "非公開・オーナー保管: `<private-store>`")


class DataMapSchemaTest(unittest.TestCase):
    def test_repository_schema_validates(self) -> None:
        _, areas = bdm.load_areas()
        bdm.validate(areas)

    def test_missing_updater_workflow_is_rejected(self) -> None:
        areas = [
            {
                "id": "x",
                "title": "x",
                "location": {"kind": "repo", "path": "scripts"},
                "updater": ["no-such-workflow.yml"],
                "schedule": None,
                "rebuild": bdm.UNKNOWN,
            }
        ]
        with self.assertRaises(bdm.DataMapError):
            bdm.validate(areas, tasks=set())

    def test_schedule_must_appear_in_an_updater(self) -> None:
        areas = [
            {
                "id": "x",
                "title": "x",
                "location": {"kind": "repo", "path": "scripts"},
                "updater": ["factset-insight.yml"],
                "schedule": "1 2 * * *",
                "rebuild": bdm.UNKNOWN,
            }
        ]
        with self.assertRaises(bdm.DataMapError):
            bdm.validate(areas, tasks=set())


class PrivateMapTest(unittest.TestCase):
    SOURCE = (
        "data_map_private:\n"
        "  as_of: '2026-12-27'\n"
        "  areas:\n"
        "    - id: sample\n"
        "      title: sample private area\n"
        "      location: {kind: private, logical: '<private-store>/sample'}\n"
        "      personal: true\n"
        "      updater: ['不明']\n"
        "      schedule: null\n"
        "      rebuild: 'not rebuildable'\n"
    )

    def test_private_root_is_required(self) -> None:
        with self.assertRaises(bdm.DataMapError):
            bdm.private_root_from_env({})

    def test_private_root_inside_repository_is_refused(self) -> None:
        with self.assertRaises(bdm.DataMapError):
            bdm.private_root_from_env({bdm.PRIVATE_ENV: str(ROOT / "docs")})

    def test_private_map_is_written_outside_repository_and_checked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / bdm.PRIVATE_SOURCE).write_text(self.SOURCE, encoding="utf-8")
            with mock.patch.dict(os.environ, {bdm.PRIVATE_ENV: tmp}):
                self.assertEqual(bdm.main(["--private"]), 0)
                self.assertEqual(bdm.main(["--private", "--check"]), 0)
            text = (root / bdm.PRIVATE_OUT).read_text(encoding="utf-8")
            self.assertIn("sample private area", text)
            self.assertIn("<private-store>/sample", text)

    def test_private_source_missing_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {bdm.PRIVATE_ENV: tmp}):
                with self.assertRaises(bdm.DataMapError):
                    bdm.main(["--private"])


class PublicPlaceholderTest(unittest.TestCase):
    def test_public_map_keeps_placeholder_and_no_private_source(self) -> None:
        _, areas = bdm.load_areas()
        ids = [area["id"] for area in areas]
        self.assertIn("personal_private_map", ids)
        public_text = bdm.OUT.read_text(encoding="utf-8")
        self.assertIn("個人データ（非公開の地図で管理）", public_text)


if __name__ == "__main__":
    unittest.main()
