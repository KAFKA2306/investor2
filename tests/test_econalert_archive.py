from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

import scripts.econalert_archive as archive_module
from scripts.econalert_archive import (
    FROZEN_GROUPS,
    GROUPS,
    REGISTRY_DIR,
    ROOT,
    Group,
    _archive_month,
    _as_of_date,
    _row_month,
    fetch,
    verify_frozen,
    verify_group,
)


def _registry_rel(group: Group) -> Path:
    return REGISTRY_DIR / f"{group.source_id}.json"


@pytest.mark.parametrize("name", sorted(GROUPS))
def test_committed_archive_verifies_against_pinned_registry(name: str) -> None:
    group = GROUPS[name]
    result = verify_group(group, ROOT)
    if group.kind == "csv_rows":
        # One record per CSV data row: the pinned files hold 42 + 1680 + 56 + 1680 + 18 rows.
        assert result["records"] == 3476
    else:
        assert result["records"] == group.expected_file_count
    assert result["records_sha256_verified"] == result["records"]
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
    legacy = GROUPS["legacy"].scope_re
    for path in (
        "data/btcholdings.csv",
        "data/mstr_financial_data.csv",
        "output/mstr_btc_metrics_daily.csv",
        "output/mstr_btc_metrics_monthly_avg.csv",
        "output/sp500_data.csv",
    ):
        assert legacy.match(path), path
    bitcoin = GROUPS["bitcoin-treasury"].scope_re
    assert bitcoin.match("api/v1/bitcoin-treasury/latest.json")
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
        ("legacy", "data/btcholdings.csv.bak"),
        ("legacy", "output/nested/sp500_data.csv"),
        ("legacy", "data/official/strategy-btc-2026-07-05.json"),
        ("bitcoin-treasury", "api/v1/bitcoin-treasury/nested/latest.json"),
        ("bitcoin-treasury", "api/v1/bitcoin-treasury/latest.csv"),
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


def test_row_month_accepts_only_real_iso_dates() -> None:
    assert _row_month("2020-02-03") == "2020-02"
    assert _row_month("2020-02-30") is None
    assert _row_month("2020/02/03") is None
    assert _row_month("") is None


def test_as_of_uses_latest_knowledge_stamp_and_never_effective_at() -> None:
    payload = {
        "known_at": "2026-07-06T00:00:00Z",
        "state": {"x": {"effective_at": "2026-08-01", "known_at": "2026-05-26T00:00:00Z"}},
    }
    assert _as_of_date(payload, "latest") == "2026-07-06"
    assert (
        _as_of_date({"list": [{"observed_at": "2020-02-10T10:00:00Z"}, {"filed_at": "2020-02-11"}]}, "x")
        == "2020-02-11"
    )
    with pytest.raises(AssertionError, match="no as-of field"):
        _as_of_date({"effective_at": "2020-01-01", "v": 1}, "no-stamp.json")
    with pytest.raises(AssertionError, match="not an ISO date"):
        _as_of_date({"as_of": "soon"}, "bad-stamp.json")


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


FILE_GROUPS = sorted(name for name, group in GROUPS.items() if group.kind == "file")


@pytest.mark.parametrize("name", FILE_GROUPS)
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
    message = (
        "archive record count does not match" if group.kind == "csv_rows" else f"expected {group.expected_file_count}"
    )
    with pytest.raises(AssertionError, match=message):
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


# Synthetic producer repository for the csv_rows and json_payload kinds: a real git repository with a
# known history, read through --source-clone. Nothing here depends on the mstr scratch clone.

SYNTH_CSV = Group(
    name="synthetic-csv",
    kind="csv_rows",
    scope_re=re.compile(r"^data/[ab]\.csv$"),
    scope_text="data/a.csv, data/b.csv",
    primary_source="synthetic repository",
    expected_file_count=2,
    repo="example/synthetic",
    prefix="synthetic",
    month_rule="date_column",
    date_column="Date",
    provenance={"data/a.csv": "provenance a", "data/b.csv": "provenance b"},
)
SYNTH_JSON = Group(
    name="synthetic-json",
    kind="json_payload",
    scope_re=re.compile(r"^api/x/[^/]+\.json$"),
    scope_text="api/x/*.json",
    primary_source="synthetic repository",
    expected_file_count=2,
    repo="example/synthetic",
    prefix="synthetic",
    month_rule="as_of",
    provenance={"api/x/one.json": "producer api/x at pinned SHA", "api/x/two.json": "producer api/x at pinned SHA"},
)


def _synthetic_repo(tmp_path: Path) -> tuple[Path, str]:
    repo = tmp_path / "producer"
    (repo / "data").mkdir(parents=True)
    (repo / "api" / "x").mkdir(parents=True)
    (repo / "data" / "a.csv").write_bytes(b"Date,X,Y\n2020-01-05,1,\n2020-02-03,,b c\nnot-a-date,3,4\n")
    (repo / "data" / "b.csv").write_bytes(b"Date,Z\n2020-01-31,7\n")
    (repo / "api" / "x" / "one.json").write_bytes(b'{"known_at": "2020-03-01T00:00:00Z", "v": 1.5}\n')
    (repo / "api" / "x" / "two.json").write_bytes(
        b'{"observed_at": "2020-02-10T10:00:00Z", "list": [{"filed_at": "2020-02-11"}]}\n'
    )
    git = ["git", "-C", str(repo), "-c", "user.name=synthetic", "-c", "user.email=synthetic-fixture"]
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run([*git, "-c", "commit.gpgsign=false", "commit", "-q", "-m", "synthetic"], check=True)
    sha = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    return repo, sha


@pytest.fixture
def synthetic(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, str, Path]:
    repo, sha = _synthetic_repo(tmp_path)
    root = tmp_path / "root"
    root.mkdir()
    monkeypatch.setattr(archive_module, "ROOT", root)
    return repo, sha, root


def _jsonl_records(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_csv_rows_split_by_date_keep_cells_as_strings_and_undated_rows_apart(synthetic: tuple[Path, str, Path]) -> None:
    repo, sha, root = synthetic
    fetch(SYNTH_CSV, sha, repo)
    archive = root / SYNTH_CSV.archive_dir_rel
    assert sorted(p.name for p in archive.glob("*.jsonl")) == ["2020-01.jsonl", "2020-02.jsonl", "undated.jsonl"]
    january = _jsonl_records(archive / "2020-01.jsonl")
    assert [(r["source_file"], r["source_row"]) for r in january] == [("data/a.csv", 1), ("data/b.csv", 1)]
    assert set(january[0]) == {"source_file", "source_row", "source_sha256", "provenance", "fields"}
    assert january[0]["fields"] == {"Date": "2020-01-05", "X": "1", "Y": ""}
    february = _jsonl_records(archive / "2020-02.jsonl")
    assert february[0]["fields"] == {"Date": "2020-02-03", "X": "", "Y": "b c"}
    undated = _jsonl_records(archive / "undated.jsonl")
    assert [(r["source_file"], r["source_row"]) for r in undated] == [("data/a.csv", 3)]
    result = verify_group(SYNTH_CSV, root, source_clone=repo)
    assert result["records"] == 4
    assert result["source_files_compared"] == 2


def test_csv_rows_field_tamper_fails_against_source_clone(synthetic: tuple[Path, str, Path]) -> None:
    repo, sha, root = synthetic
    fetch(SYNTH_CSV, sha, repo)
    jsonl = root / SYNTH_CSV.archive_dir_rel / "2020-01.jsonl"
    records = _jsonl_records(jsonl)
    records[0]["fields"]["X"] = "9"
    jsonl.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    _rehash_registry(root, SYNTH_CSV)
    with pytest.raises(AssertionError, match="archived row differs from the source"):
        verify_group(SYNTH_CSV, root, source_clone=repo)


def test_csv_rows_missing_row_fails_closed(synthetic: tuple[Path, str, Path]) -> None:
    repo, sha, root = synthetic
    fetch(SYNTH_CSV, sha, repo)
    jsonl = root / SYNTH_CSV.archive_dir_rel / "2020-02.jsonl"
    jsonl.write_text("", encoding="utf-8")
    _rehash_registry(root, SYNTH_CSV)
    with pytest.raises(AssertionError, match="archive record count does not match"):
        verify_group(SYNTH_CSV, root)


def test_json_payload_splits_by_as_of_and_keeps_payload_unchanged(synthetic: tuple[Path, str, Path]) -> None:
    repo, sha, root = synthetic
    fetch(SYNTH_JSON, sha, repo)
    archive = root / SYNTH_JSON.archive_dir_rel
    assert sorted(p.name for p in archive.glob("*.jsonl")) == ["2020-02.jsonl", "2020-03.jsonl"]
    (february,) = _jsonl_records(archive / "2020-02.jsonl")
    assert february["artifact_path"] == f"synthetic/{sha}/api/x/two.json"
    assert february["payload"] == {"observed_at": "2020-02-10T10:00:00Z", "list": [{"filed_at": "2020-02-11"}]}
    (march,) = _jsonl_records(archive / "2020-03.jsonl")
    assert march["payload"] == {"known_at": "2020-03-01T00:00:00Z", "v": 1.5}
    assert set(march) == {"artifact_path", "source_sha256", "provenance", "payload"}
    result = verify_group(SYNTH_JSON, root, source_clone=repo)
    assert result["records"] == 2
    assert result["source_files_compared"] == 2


def test_json_payload_tamper_fails_against_source_clone(synthetic: tuple[Path, str, Path]) -> None:
    repo, sha, root = synthetic
    fetch(SYNTH_JSON, sha, repo)
    jsonl = root / SYNTH_JSON.archive_dir_rel / "2020-03.jsonl"
    (record,) = _jsonl_records(jsonl)
    record["payload"]["v"] = 2.5
    jsonl.write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")
    _rehash_registry(root, SYNTH_JSON)
    with pytest.raises(AssertionError, match="payload differs from the source file"):
        verify_group(SYNTH_JSON, root, source_clone=repo)


FROZEN = FROZEN_GROUPS["nonfarmpayroll"]


def _frozen_root(tmp_path: Path) -> Path:
    root = tmp_path / "frozen-root"
    (root / REGISTRY_DIR).mkdir(parents=True)
    (root / FROZEN.archive_dir_rel).mkdir(parents=True)
    shutil.copy(ROOT / REGISTRY_DIR / f"{FROZEN.source_id}.json", root / REGISTRY_DIR)
    for source_path in FROZEN.scope:
        name = Path(source_path).name
        shutil.copy(ROOT / FROZEN.archive_dir_rel / name, root / FROZEN.archive_dir_rel / name)
    return root


def _mutate_fragment(root: Path, mutate: Any) -> None:
    path = root / REGISTRY_DIR / f"{FROZEN.source_id}.json"
    fragment = json.loads(path.read_text(encoding="utf-8"))
    mutate(fragment["sources"][FROZEN.source_id])
    path.write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def test_committed_frozen_files_verify_offline() -> None:
    result = verify_frozen(FROZEN, ROOT)
    assert result == {"group": "nonfarmpayroll", "files": 3, "csv_data_rows": 76, "source_checked": False}


def test_frozen_csv_byte_change_fails_closed(tmp_path: Path) -> None:
    root = _frozen_root(tmp_path)
    path = root / FROZEN.archive_dir_rel / "total-nonfarm.csv"
    path.write_bytes(path.read_bytes().replace(b"146762", b"146763", 1))
    with pytest.raises(AssertionError, match="byte size|sha256 differs"):
        verify_frozen(FROZEN, root)


def test_frozen_missing_file_fails_closed(tmp_path: Path) -> None:
    root = _frozen_root(tmp_path)
    (root / FROZEN.archive_dir_rel / "payroll-revisions.csv").unlink()
    with pytest.raises(AssertionError, match="missing"):
        verify_frozen(FROZEN, root)


def test_frozen_unregistered_file_fails_closed(tmp_path: Path) -> None:
    root = _frozen_root(tmp_path)
    (root / FROZEN.archive_dir_rel / "extra.csv").write_bytes(b"a,b\n1,2\n")
    with pytest.raises(AssertionError, match="unexpected files"):
        verify_frozen(FROZEN, root)


def test_frozen_row_count_mismatch_fails_closed(tmp_path: Path) -> None:
    root = _frozen_root(tmp_path)

    def drop_one(cfg: dict[str, Any]) -> None:
        cfg["frozen_files"][0]["data_row_count"] -= 1

    _mutate_fragment(root, drop_one)
    with pytest.raises(AssertionError, match="CSV data row count differs"):
        verify_frozen(FROZEN, root)


def test_frozen_registry_file_list_must_match_scope(tmp_path: Path) -> None:
    root = _frozen_root(tmp_path)

    def drop_last_file(cfg: dict[str, Any]) -> None:
        cfg["frozen_files"].pop()

    _mutate_fragment(root, drop_last_file)
    with pytest.raises(AssertionError, match="do not match the scope|file_count"):
        verify_frozen(FROZEN, root)


def _frozen_git_repo(tmp_path: Path, *, pinned_total: bytes | None = None) -> tuple[Path, str, str]:
    """A clone-like repo with the frozen files at docs/api/v1. Returns (repo, first SHA, second SHA)."""
    repo = tmp_path / "source"
    (repo / "docs" / "api" / "v1").mkdir(parents=True)
    for source_path in FROZEN.scope:
        (repo / source_path).write_bytes((ROOT / FROZEN.archive_dir_rel / Path(source_path).name).read_bytes())
    git = ["git", "-C", str(repo), "-c", "user.name=synthetic", "-c", "user.email=synthetic-fixture"]
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run([*git, "add", "."], check=True)
    subprocess.run([*git, "-c", "commit.gpgsign=false", "commit", "-q", "-m", "first"], check=True)
    first = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    if pinned_total is not None:
        (repo / FROZEN.scope[0]).write_bytes(pinned_total)
        subprocess.run([*git, "add", "."], check=True)
        subprocess.run([*git, "-c", "commit.gpgsign=false", "commit", "-q", "-m", "second"], check=True)
    second = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    return repo, first, second


def test_frozen_files_match_both_commits_in_a_clone(tmp_path: Path) -> None:
    repo, first, _ = _frozen_git_repo(tmp_path)
    root = _frozen_root(tmp_path)

    def pin_both(cfg: dict[str, Any]) -> None:
        cfg["source_commit_sha"] = first
        cfg["pre_rewrite_commit_sha"] = first

    _mutate_fragment(root, pin_both)
    result = verify_frozen(FROZEN, root, source_clone=repo)
    assert result["source_checked"] is True


def test_frozen_blob_drift_at_pinned_commit_fails_closed(tmp_path: Path) -> None:
    original = (ROOT / FROZEN.archive_dir_rel / "total-nonfarm.csv").read_bytes()
    repo, first, second = _frozen_git_repo(tmp_path, pinned_total=original.replace(b"146762", b"146999", 1))
    root = _frozen_root(tmp_path)

    def pin_commits(cfg: dict[str, Any]) -> None:
        cfg["source_commit_sha"] = second
        cfg["pre_rewrite_commit_sha"] = first

    _mutate_fragment(root, pin_commits)
    with pytest.raises(AssertionError, match="differs from the frozen file"):
        verify_frozen(FROZEN, root, source_clone=repo)
