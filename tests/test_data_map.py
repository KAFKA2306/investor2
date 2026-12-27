from __future__ import annotations

import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
