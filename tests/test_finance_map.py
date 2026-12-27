"""Contract tests for the finance map generated from ontology/project.yaml."""

from __future__ import annotations

import copy
import unittest
from pathlib import Path
from typing import override

from scripts import build_finance_map as bfm

ROOT = Path(__file__).resolve().parents[1]


class FinanceMapContractTest(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.fmap = bfm.load_map()

    def test_schema_matches_repository(self) -> None:
        bfm.validate(self.fmap)

    def test_generated_outputs_are_current(self) -> None:
        for path, text in bfm.render_outputs(self.fmap).items():
            self.assertTrue(path.is_file(), f"missing generated file: {path}")
            self.assertEqual(path.read_bytes(), text.encode("utf-8"), f"stale generated file: {path}")

    def test_every_model_on_disk_is_declared(self) -> None:
        declared = {model["name"] for model in self.fmap["dbt_models"]["models"]}
        self.assertEqual(declared, set(bfm.discover_models()))

    def test_undeclared_model_is_rejected(self) -> None:
        fmap = copy.deepcopy(self.fmap)
        fmap["dbt_models"]["models"] = [m for m in fmap["dbt_models"]["models"] if m["name"] != "snapshot_coverage"]
        with self.assertRaisesRegex(bfm.MapError, "not declared"):
            bfm.validate(fmap)

    def test_dependency_drift_is_rejected(self) -> None:
        fmap = copy.deepcopy(self.fmap)
        target = next(m for m in fmap["dbt_models"]["models"] if m["name"] == "int_llm_triage_queue")
        target["depends_on"] = []
        with self.assertRaisesRegex(bfm.MapError, "depends_on mismatch"):
            bfm.validate(fmap)

    def test_retired_models_are_not_referenced_by_live_code(self) -> None:
        # Negative check: a retired name must not survive in dbt SQL, YAML, seeds, or Taskfile.
        fmap = self.fmap
        retired = [item["name"] for item in fmap["dbt_models"]["retired_models"]]
        self.assertTrue(retired)
        bfm.validate(fmap)
        for name in retired:
            self.assertNotIn(name, {m["name"] for m in fmap["dbt_models"]["models"]})

    def test_external_contract_matches_registry_fragment(self) -> None:
        contract = self.fmap["external_import_contracts"]["external_repository_artifact"]
        self.assertTrue((ROOT / contract["registry_fragment"]).is_file())
        fmap = copy.deepcopy(self.fmap)
        fmap["external_import_contracts"]["external_repository_artifact"]["required_provenance"] = ["source_repository"]
        with self.assertRaisesRegex(bfm.MapError, "provenance differs"):
            bfm.validate(fmap)

    def test_done_disposition_without_use_is_rejected(self) -> None:
        fmap = copy.deepcopy(self.fmap)
        part = fmap["repository_dispositions"]["items"][0]["parts"][0]
        self.assertEqual(part["status"], "done")
        del part["used_in"]
        with self.assertRaisesRegex(bfm.MapError, "needs executed_on and used_in"):
            bfm.validate(fmap)

    def test_snapshot_coverage_absorbs_freshness_columns(self) -> None:
        coverage = next(m for m in self.fmap["dbt_models"]["models"] if m["name"] == "snapshot_coverage")
        self.assertIn("mart_snapshot_freshness", coverage["absorbs"])
        sql = (ROOT / "dbt/investor2/models/marts/snapshot_coverage.sql").read_text(encoding="utf-8")
        self.assertIn("freshness_bucket", sql)


if __name__ == "__main__":
    unittest.main()
