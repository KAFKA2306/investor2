from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from scripts.electricity_eia_archive import (
    EXPECTED_FILE_COUNT,
    FRAGMENT_REL,
    ROOT,
    SCOPE_RE,
    _month_of_timestamp,
    verify,
)


def _copy_archive(tmp_path: Path) -> Path:
    (tmp_path / FRAGMENT_REL).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / FRAGMENT_REL, tmp_path / FRAGMENT_REL)
    shutil.copytree(ROOT / "data/archives/electricity-eia", tmp_path / "data/archives/electricity-eia")
    return tmp_path


def _rehash_fragment(root: Path) -> None:
    registry_path = root / FRAGMENT_REL
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    cfg = registry["sources"]["electricity_eia_archive"]
    for info in cfg["archive_jsonl_files"]:
        info["sha256"] = hashlib.sha256((root / info["path"]).read_bytes()).hexdigest()
    registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _first_month_file(root: Path) -> Path:
    return sorted((root / "data/archives/electricity-eia").glob("*.jsonl"))[0]


def test_committed_archive_verifies_against_pinned_registry() -> None:
    result = verify(ROOT)
    assert result["records"] == EXPECTED_FILE_COUNT
    assert result["records_sha256_verified"] == EXPECTED_FILE_COUNT
    assert len(result["source_commit_sha"]) == 40
    assert sum(result["months"].values()) == EXPECTED_FILE_COUNT


def test_scope_rule_selects_only_hashed_official_eia_files() -> None:
    assert SCOPE_RE.match("data/electricity/official/eia-electricity-004b8704a678a665.json")
    for excluded in (
        "data/oil.csv",
        "output/summary.json",
        "data/electricity/official/nested/eia-electricity-004b8704a678a665.json",
        "data/electricity/official/eia-electricity-004B8704A678A665.json",
        "data/electricity/official/eia-electricity-004b8704a678a66.json",
    ):
        assert not SCOPE_RE.match(excluded), excluded


def test_month_is_utc_year_month_of_retrieved_at() -> None:
    assert _month_of_timestamp("2026-08-18T09:47:56.303284+00:00") == "2026-08"
    assert _month_of_timestamp("2026-12-31T23:59:59Z") == "2026-12"


@pytest.mark.parametrize("value", ["2026-09-01T00:30:00", "2026-09-01T00:30:00+09:00", "not-a-time"])
def test_non_utc_or_unclear_timestamp_fails_closed(value: str) -> None:
    with pytest.raises(AssertionError):
        _month_of_timestamp(value)


def test_tampered_content_fails_closed(tmp_path: Path) -> None:
    root = _copy_archive(tmp_path)
    jsonl = _first_month_file(root)
    lines = jsonl.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["content_utf8"] = record["content_utf8"].replace("{", "{ ", 1)
    lines[0] = json.dumps(record, ensure_ascii=False, sort_keys=True)
    jsonl.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _rehash_fragment(root)
    with pytest.raises(AssertionError, match="sha256 mismatch recomputed"):
        verify(root)


def test_missing_record_fails_closed(tmp_path: Path) -> None:
    root = _copy_archive(tmp_path)
    jsonl = _first_month_file(root)
    lines = jsonl.read_text(encoding="utf-8").splitlines()
    jsonl.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    _rehash_fragment(root)
    with pytest.raises(AssertionError, match="records, registry says"):
        verify(root)


def test_registry_hash_mismatch_fails_closed(tmp_path: Path) -> None:
    root = _copy_archive(tmp_path)
    jsonl = _first_month_file(root)
    jsonl.write_text(jsonl.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="does not match the registry"):
        verify(root)


def test_unlisted_archive_file_fails_closed(tmp_path: Path) -> None:
    root = _copy_archive(tmp_path)
    shutil.copyfile(_first_month_file(root), root / "data/archives/electricity-eia/2027-01.jsonl")
    with pytest.raises(AssertionError, match="unlisted"):
        verify(root)
