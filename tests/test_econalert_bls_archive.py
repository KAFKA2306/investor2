from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from scripts.econalert_bls_archive import EXPECTED_FILE_COUNT, ROOT, SCOPE_RE, verify

REGISTRY_REL = Path("data/input_ledger/source_registry.d/econalert_bls_archive.json")


def test_committed_archive_verifies_against_pinned_registry() -> None:
    result = verify(ROOT)
    assert result["records"] == EXPECTED_FILE_COUNT
    assert result["records_sha256_verified"] == EXPECTED_FILE_COUNT
    assert len(result["source_commit_sha"]) == 40


def test_scope_rule_selects_only_bls_files() -> None:
    assert SCOPE_RE.match("data/official/bls-cpi-2026-06.json")
    assert SCOPE_RE.match("data/official/bls-productivity-vintages.json")
    assert SCOPE_RE.match("data/official/bls-productivity-current/28d4cb0933e74428.json")
    for excluded in (
        "data/official/fred-liquidity/05cf97f175f0f1a3.json",
        "data/official/us-profit-distribution-current/0bfd2c12de99bebd.json",
        "data/official/world-bank-world-gdp-growth-2024.json",
        "data/official/bls-productivity-current/nested/x.json",
    ):
        assert not SCOPE_RE.match(excluded), excluded


def _copy_archive(tmp_path: Path) -> Path:
    for rel in (REGISTRY_REL, Path("data/archives/econalert-bls/2026-12.jsonl")):
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, target)
    return tmp_path


def _rehash_registry(root: Path) -> None:
    import hashlib

    registry_path = root / REGISTRY_REL
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    jsonl = root / "data/archives/econalert-bls/2026-12.jsonl"
    registry["sources"]["econalert_bls_archive"]["archive_jsonl_sha256"] = hashlib.sha256(
        jsonl.read_bytes()
    ).hexdigest()
    registry_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_tampered_content_fails_closed(tmp_path: Path) -> None:
    root = _copy_archive(tmp_path)
    jsonl = root / "data/archives/econalert-bls/2026-12.jsonl"
    lines = jsonl.read_text(encoding="utf-8").splitlines()
    record = json.loads(lines[0])
    record["content_utf8"] = record["content_utf8"].replace("{", "{ ", 1)
    lines[0] = json.dumps(record, ensure_ascii=False, sort_keys=True)
    jsonl.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _rehash_registry(root)
    with pytest.raises(AssertionError, match="sha256 mismatch recomputed"):
        verify(root)


def test_missing_record_fails_closed(tmp_path: Path) -> None:
    root = _copy_archive(tmp_path)
    jsonl = root / "data/archives/econalert-bls/2026-12.jsonl"
    lines = jsonl.read_text(encoding="utf-8").splitlines()
    jsonl.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    _rehash_registry(root)
    with pytest.raises(AssertionError, match="expected 24"):
        verify(root)


def test_registry_hash_mismatch_fails_closed(tmp_path: Path) -> None:
    root = _copy_archive(tmp_path)
    jsonl = root / "data/archives/econalert-bls/2026-12.jsonl"
    jsonl.write_text(jsonl.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="does not match the registry"):
        verify(root)
