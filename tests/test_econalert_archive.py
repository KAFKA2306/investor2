from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from scripts.econalert_archive import GROUPS, REGISTRY_DIR, ROOT, Group, verify_group


def _archive_rel(group: Group) -> Path:
    return Path("data/archives") / f"econalert-{group.name}" / "2026-12.jsonl"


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
    for name, excluded in (
        ("bls", "data/official/fred-liquidity/05cf97f175f0f1a3.json"),
        ("bls", "data/official/us-profit-distribution-current/0bfd2c12de99bebd.json"),
        ("bls", "data/official/world-bank-world-gdp-growth-2024.json"),
        ("bls", "data/official/bls-productivity-current/nested/x.json"),
        ("fred", "data/official/fred-liquidity/nested/x.json"),
        ("fred", "data/official/bls-cpi-2026-06.json"),
        ("us-profit-distribution", "data/official/bls-productivity-vintages.json"),
        ("world-bank", "data/official/bls-cpi-2026-06.json"),
    ):
        assert not GROUPS[name].scope_re.match(excluded), (name, excluded)


def _copy_archive(tmp_path: Path, group: Group) -> Path:
    for rel in (_registry_rel(group), _archive_rel(group)):
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, target)
    return tmp_path


def _rehash_registry(root: Path, group: Group) -> None:
    registry_path = root / _registry_rel(group)
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    jsonl = root / _archive_rel(group)
    registry["sources"][group.source_id]["archive_jsonl_sha256"] = hashlib.sha256(jsonl.read_bytes()).hexdigest()
    registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


@pytest.mark.parametrize("name", sorted(GROUPS))
def test_tampered_content_fails_closed(tmp_path: Path, name: str) -> None:
    group = GROUPS[name]
    root = _copy_archive(tmp_path, group)
    jsonl = root / _archive_rel(group)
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
    jsonl = root / _archive_rel(group)
    lines = jsonl.read_text(encoding="utf-8").splitlines()
    jsonl.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    _rehash_registry(root, group)
    with pytest.raises(AssertionError, match=f"expected {group.expected_file_count}"):
        verify_group(group, root)


@pytest.mark.parametrize("name", sorted(GROUPS))
def test_registry_hash_mismatch_fails_closed(tmp_path: Path, name: str) -> None:
    group = GROUPS[name]
    root = _copy_archive(tmp_path, group)
    jsonl = root / _archive_rel(group)
    jsonl.write_text(jsonl.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="does not match the registry"):
        verify_group(group, root)
