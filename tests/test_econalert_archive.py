from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from scripts.econalert_archive import GROUPS, REGISTRY_DIR, ROOT, Group, _archive_month, verify_group


def _registry_rel(group: Group) -> Path:
    return REGISTRY_DIR / f"{group.source_id}.json"


@pytest.mark.parametrize("name", sorted(GROUPS))
def test_committed_archive_verifies_against_pinned_registry(name: str) -> None:
    group = GROUPS[name]
    result = verify_group(group, ROOT)
    assert result["records"] == group.expected_file_count
    assert result["records_sha256_verified"] == group.expected_file_count
    assert len(result["source_commit_sha"]) == 40


def test_scope_rules_select_only_their_group_files() -> None:
    bls = GROUPS["bls"].scope_re
    assert bls.match("data/official/bls-cpi-2026-06.json")
    assert bls.match("data/official/bls-productivity-vintages.json")
    assert bls.match("data/official/bls-productivity-current/28d4cb0933e74428.json")
    fred = GROUPS["fred"].scope_re
    assert fred.match("data/official/fred-liquidity/05cf97f175f0f1a3.json")
    usp = GROUPS["us-profit-distribution"].scope_re
    assert usp.match("data/official/us-profit-distribution-current/0bfd2c12de99bebd.json")
    wb = GROUPS["world-bank"].scope_re
    assert wb.match("data/official/world-bank-world-gdp-growth-2024.json")
    pris = GROUPS["pris"].scope_re
    assert pris.match("data/official/pris-reactors/2026-08-17/194538e4a8cd973a.json")
    for name, excluded in (
        ("bls", "data/official/fred-liquidity/05cf97f175f0f1a3.json"),
        ("bls", "data/official/us-profit-distribution-current/0bfd2c12de99bebd.json"),
        ("bls", "data/official/world-bank-world-gdp-growth-2024.json"),
        ("bls", "data/official/pris-reactors/2026-08-17/194538e4a8cd973a.json"),
        ("bls", "data/official/bls-productivity-current/nested/x.json"),
        ("fred", "data/official/fred-liquidity/nested/x.json"),
        ("fred", "data/official/bls-cpi-2026-06.json"),
        ("us-profit-distribution", "data/official/bls-productivity-vintages.json"),
        ("world-bank", "data/official/bls-cpi-2026-06.json"),
        ("pris", "data/official/bls-cpi-2026-06.json"),
        ("pris", "data/official/pris-reactors/2026-08-17/nested/194538e4a8cd973a.json"),
        ("pris", "data/official/pris-reactors/2026-8-17/194538e4a8cd973a.json"),
    ):
        assert not GROUPS[name].scope_re.match(excluded), (name, excluded)


def test_folder_month_follows_source_folder_and_captured_month_follows_run() -> None:
    pris = GROUPS["pris"]
    assert (
        _archive_month(pris, "data/official/pris-reactors/2026-09-07/01cef704bd949c05.json", "2026-12-27T10:00:00Z")
        == "2026-09"
    )
    with pytest.raises(AssertionError, match="no archive month"):
        _archive_month(pris, "data/official/pris-reactors/01cef704bd949c05.json", "2026-12-27T10:00:00Z")
    assert _archive_month(GROUPS["bls"], "data/official/bls-cpi-2026-06.json", "2026-12-27T10:00:00Z") == "2026-12"


def _copy_archive(tmp_path: Path, group: Group) -> Path:
    registry = tmp_path / _registry_rel(group)
    registry.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / _registry_rel(group), registry)
    shutil.copytree(ROOT / group.archive_dir_rel, tmp_path / group.archive_dir_rel)
    return tmp_path


def _first_jsonl(root: Path, group: Group) -> Path:
    return sorted((root / group.archive_dir_rel).glob("*.jsonl"))[0]


def _rehash_registry(root: Path, group: Group) -> None:
    registry_path = root / _registry_rel(group)
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    cfg = registry["sources"][group.source_id]
    if "archive_jsonl_files" in cfg:
        for entry in cfg["archive_jsonl_files"]:
            raw = (root / entry["path"]).read_bytes()
            entry["sha256"] = hashlib.sha256(raw).hexdigest()
            entry["record_count"] = len(raw.decode("utf-8").splitlines())
    else:
        cfg["archive_jsonl_sha256"] = hashlib.sha256((root / cfg["archive_jsonl"]).read_bytes()).hexdigest()
    registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


@pytest.mark.parametrize("name", sorted(GROUPS))
def test_tampered_content_fails_closed(tmp_path: Path, name: str) -> None:
    group = GROUPS[name]
    root = _copy_archive(tmp_path, group)
    jsonl = _first_jsonl(root, group)
    lines = jsonl.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["content_utf8"] = record["content_utf8"].replace("{", "{ ", 1)
    lines[0] = json.dumps(record, ensure_ascii=False, sort_keys=True)
    jsonl.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _rehash_registry(root, group)
    with pytest.raises(AssertionError, match="sha256 mismatch recomputed"):
        verify_group(group, root)


@pytest.mark.parametrize("name", sorted(GROUPS))
def test_missing_record_fails_closed(tmp_path: Path, name: str) -> None:
    group = GROUPS[name]
    root = _copy_archive(tmp_path, group)
    jsonl = _first_jsonl(root, group)
    lines = jsonl.read_text(encoding="utf-8").splitlines()
    jsonl.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    _rehash_registry(root, group)
    with pytest.raises(AssertionError, match=f"expected {group.expected_file_count}"):
        verify_group(group, root)


@pytest.mark.parametrize("name", sorted(GROUPS))
def test_registry_hash_mismatch_fails_closed(tmp_path: Path, name: str) -> None:
    group = GROUPS[name]
    root = _copy_archive(tmp_path, group)
    jsonl = _first_jsonl(root, group)
    jsonl.write_text(jsonl.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="does not match the registry"):
        verify_group(group, root)


def test_folder_group_registry_artifacts_fail_closed(tmp_path: Path) -> None:
    group = GROUPS["pris"]
    root = _copy_archive(tmp_path, group)
    registry_path = root / _registry_rel(group)
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    registry["sources"][group.source_id]["artifacts"][0]["archive_month"] = "2000-01"
    registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="registry artifact entries differ"):
        verify_group(group, root)
