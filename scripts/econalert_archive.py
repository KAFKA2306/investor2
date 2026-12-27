#!/usr/bin/env python3
"""Pinned monthly JSONL archives of files from read-only producer repositories.

Producers: KAFKA2306/econalert (groups bls, fred, us-profit-distribution, world-bank), KAFKA2306/uranium
(group pris) and KAFKA2306/mstr (groups legacy, bitcoin-treasury). Each group is read at one commit SHA,
either through the GitHub API or from a local clone that contains that SHA (read with git, no API).
Nothing is written to a producer repository. One group is one archive under
``data/archives/<prefix>-<name>/`` with one pinned registry fragment.

Kinds:
  file          one record per file: artifact_path, artifact_sha256, captured_at, content_utf8,
                record_count, source_path, source_repo, source_sha (econalert and uranium groups).
  csv_rows      one record per CSV data row: source_file, source_row (1-based, data rows only),
                source_sha256, provenance, fields (every cell as a string, keyed by the header).
  json_payload  one record per JSON file: artifact_path, source_sha256, provenance, payload (the
                parsed object, unchanged).

Month rules:
  captured      one JSONL file named for the UTC year-month of the run's captured_at (econalert).
  folder        one JSONL file per YYYY-MM of the <YYYY-MM-DD> folder in each source path (uranium).
  date_column   one JSONL file per YYYY-MM of the date column of each row. Rows whose date does not
                parse go to undated.jsonl (mstr legacy CSVs).
  as_of         one JSONL file per YYYY-MM of the latest as-of stamp in each file (AS_OF_KEYS).

Commands:
  fetch --group <name> --sha <40-hex> [--source-clone DIR]
                                        read the group's pinned files and (re)write its monthly
                                        JSONL and registry fragment. With --source-clone the files
                                        are read from a local clone containing that SHA, not the API.
  verify [--group <name>] [--source | --source-clone DIR]
                                        offline check of the committed JSONL against the registry
                                        fragment (fail closed). --source also re-reads every file at
                                        the pinned SHA through the GitHub API; --source-clone reads
                                        them from a local clone containing that SHA. Both compare the
                                        blob id, sha256, record counts and content.
  verify-frozen --group <name> [--source-clone DIR]
                                        frozen files (byte copies, each keeping its name, e.g. the
                                        nonfarmpayroll CSV and JSON files): check bytes, byte size,
                                        sha256, git blob id and CSV data row counts against the
                                        registry fragment; the archive directory must hold exactly the
                                        registered files. --source-clone also checks the blob ids and
                                        bytes at the pinned and pre-rewrite commits.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ECONALERT_REPO = "KAFKA2306/econalert"
MSTR_REPO = "KAFKA2306/mstr"
SCHEMA_VERSION = "investor2.input-source-registry.v1"
REGISTRY_DIR = Path("data/input_ledger/source_registry.d")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
UNDATED = "undated"
# Knowledge-time keys. effective_at is an economic date and is deliberately not an as-of key.
AS_OF_KEYS = ("as_of", "generated_at", "known_at", "observed_at", "filed_at", "retrieved_at")
REQUIRED_RECORD_KEYS = {
    "artifact_path",
    "artifact_sha256",
    "captured_at",
    "content_utf8",
    "record_count",
    "source_path",
    "source_repo",
    "source_sha",
}
CSV_RECORD_KEYS = {"source_file", "source_row", "source_sha256", "provenance", "fields"}
JSON_RECORD_KEYS = {"artifact_path", "source_sha256", "provenance", "payload"}

MSTR_CSV_PROVENANCE = {
    "data/btcholdings.csv": "origin unknown; no writer in repo",
    "output/mstr_btc_metrics_daily.csv": "yfinance-derived; writer src/yf.py",
    "output/mstr_btc_metrics_monthly_avg.csv": "yfinance-derived; writer src/yf.py",
    "output/sp500_data.csv": "yfinance-derived; writer src/yf.py",
    "data/mstr_financial_data.csv": "writer not found in repo",
}
MSTR_JSON_PROVENANCE = {
    f"api/v1/bitcoin-treasury/{name}.json": "producer api/v1 at pinned SHA"
    for name in ("events", "index", "instruments", "latest", "snapshots")
}


@dataclass(frozen=True)
class Group:
    name: str
    scope_re: re.Pattern[str]
    scope_text: str
    primary_source: str
    expected_file_count: int
    expected_split: tuple[int, int] | None = None  # (top-level, nested) for BLS; None otherwise
    repo: str = ECONALERT_REPO
    prefix: str = "econalert"  # source_id, archive directory and artifact_path prefix
    month_rule: str = "captured"  # see the module docstring
    kind: str = "file"  # "file", "csv_rows" or "json_payload" (see the module docstring)
    date_column: str | None = None  # csv_rows only
    provenance: dict[str, str] = field(default_factory=dict)  # csv_rows and json_payload, per source path

    @property
    def source_id(self) -> str:
        return self.prefix + "_" + self.name.replace("-", "_") + "_archive"

    @property
    def archive_dir_rel(self) -> Path:
        return Path("data") / "archives" / f"{self.prefix}-{self.name}"

    @property
    def archive_dir(self) -> Path:
        return ROOT / self.archive_dir_rel

    @property
    def fragment_path(self) -> Path:
        return ROOT / REGISTRY_DIR / f"{self.source_id}.json"


GROUPS: dict[str, Group] = {
    "bls": Group(
        name="bls",
        scope_re=re.compile(r"^data/official/(?:bls-[^/]+\.json|bls-productivity-current/[^/]+\.json)$"),
        scope_text="data/official/bls-*.json and data/official/bls-productivity-current/*.json",
        primary_source="BLS files in KAFKA2306/econalert data/official, read through the GitHub API at one pinned commit",
        expected_file_count=24,
        expected_split=(10, 14),
    ),
    "fred": Group(
        name="fred",
        scope_re=re.compile(r"^data/official/fred-liquidity/[^/]+\.json$"),
        scope_text="data/official/fred-liquidity/*.json",
        primary_source="FRED liquidity files in KAFKA2306/econalert data/official/fred-liquidity, read through the GitHub API at one pinned commit",
        expected_file_count=26,
    ),
    "us-profit-distribution": Group(
        name="us-profit-distribution",
        scope_re=re.compile(r"^data/official/us-profit-distribution-current/[^/]+\.json$"),
        scope_text="data/official/us-profit-distribution-current/*.json",
        primary_source="US profit distribution files in KAFKA2306/econalert data/official/us-profit-distribution-current (compiled from FRED/BEA and BLS series), read through the GitHub API at one pinned commit",
        expected_file_count=18,
    ),
    "world-bank": Group(
        name="world-bank",
        scope_re=re.compile(r"^data/official/world-bank-[^/]+\.json$"),
        scope_text="data/official/world-bank-*.json",
        primary_source="World Bank WDI files in KAFKA2306/econalert data/official, read through the GitHub API at one pinned commit",
        expected_file_count=2,
    ),
    "pris": Group(
        name="pris",
        scope_re=re.compile(r"^data/official/pris-reactors/(?P<month>\d{4}-\d{2})-\d{2}/[0-9a-f]{16}\.json$"),
        scope_text="data/official/pris-reactors/<YYYY-MM-DD>/<16 hex>.json",
        primary_source="IAEA PRIS reactor files in KAFKA2306/uranium data/official/pris-reactors, read through the GitHub API at one pinned commit",
        expected_file_count=22,
        repo="KAFKA2306/uranium",
        prefix="uranium",
        month_rule="folder",
    ),
    "legacy": Group(
        name="legacy",
        scope_re=re.compile(
            r"^(?:data/btcholdings|data/mstr_financial_data|output/mstr_btc_metrics_daily"
            r"|output/mstr_btc_metrics_monthly_avg|output/sp500_data)\.csv$"
        ),
        scope_text=", ".join(MSTR_CSV_PROVENANCE),
        primary_source="Legacy CSVs in KAFKA2306/mstr at one pinned commit: holdings and financial CSVs, and the Yahoo-derived price CSVs written by src/yf.py. Terms of use not checked (owner decision).",
        expected_file_count=len(MSTR_CSV_PROVENANCE),
        repo=MSTR_REPO,
        prefix="mstr",
        month_rule="date_column",
        kind="csv_rows",
        date_column="Date",
        provenance=MSTR_CSV_PROVENANCE,
    ),
    "bitcoin-treasury": Group(
        name="bitcoin-treasury",
        scope_re=re.compile(r"^api/v1/bitcoin-treasury/[^/]+\.json$"),
        scope_text="api/v1/bitcoin-treasury/*.json",
        primary_source="Live Strategy bitcoin treasury JSON in KAFKA2306/mstr api/v1/bitcoin-treasury, read through the pinned commit",
        expected_file_count=len(MSTR_JSON_PROVENANCE),
        repo=MSTR_REPO,
        prefix="mstr",
        month_rule="as_of",
        kind="json_payload",
        provenance=MSTR_JSON_PROVENANCE,
    ),
}


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def _infer_record_count_from_text(text: str) -> int:
    # Same rule as scripts/snapshot_archive.py::_infer_record_count_from_text.
    value = json.loads(text)
    if isinstance(value, list):
        return len(value)
    if isinstance(value, dict) and isinstance(value.get("records"), list):
        return len(value["records"])
    return 1


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _archive_month(group: Group, source_path: str, captured_at: str) -> str:
    if group.month_rule == "captured":
        return captured_at[:7]
    match = group.scope_re.match(source_path)
    if match is None or "month" not in match.groupdict():
        raise AssertionError(f"{group.name}: source_path has no archive month: {source_path}")
    return match.group("month")


def _row_month(value: str) -> str | None:
    """YYYY-MM of a CSV date cell, or None when the cell is not a real ISO date."""
    if not DATE_RE.match(value):
        return None
    try:
        date.fromisoformat(value)
    except ValueError:
        return None
    return value[:7]


def _as_of_date(payload: Any, label: str) -> str:
    """The latest as-of date (YYYY-MM-DD) among the AS_OF_KEYS stamps anywhere in a parsed JSON object."""
    stamps: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if key in AS_OF_KEYS and isinstance(value, str):
                    stamps.append(value)
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(payload)
    if not stamps:
        raise AssertionError(f"{label}: no as-of field ({', '.join(AS_OF_KEYS)}) to choose an archive month")
    dates: list[str] = []
    for stamp in stamps:
        try:
            dates.append(date.fromisoformat(stamp[:10]).isoformat())
        except ValueError as exc:
            raise AssertionError(f"{label}: as-of field is not an ISO date: {stamp!r}") from exc
    return max(dates)


def _gh(endpoint: str, *, raw: bool) -> bytes:
    args = ["gh", "api"]
    if raw:
        args += ["-H", "Accept: application/vnd.github.raw"]
    args.append(endpoint)
    completed = subprocess.run(args, capture_output=True, check=False)
    if completed.returncode != 0:
        raise AssertionError(f"gh api failed for {endpoint}: {completed.stderr.decode('utf-8', 'replace').strip()}")
    return completed.stdout


def _gh_json(endpoint: str) -> Any:
    return json.loads(_gh(endpoint, raw=False).decode("utf-8"))


def _tree_blobs(repo: str, sha: str) -> list[dict[str, Any]]:
    tree = _gh_json(f"repos/{repo}/git/trees/{sha}?recursive=1")
    if tree.get("truncated"):
        raise AssertionError("git tree listing is truncated; refusing a partial scope")
    return tree.get("tree", [])


def scope_paths(group: Group, tree_entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    selected = [e for e in tree_entries if e.get("type") == "blob" and group.scope_re.match(e.get("path", ""))]
    selected.sort(key=lambda e: e["path"])
    if len(selected) != group.expected_file_count:
        raise AssertionError(f"{group.name}: file count {len(selected)} != {group.expected_file_count}")
    if group.expected_split is not None:
        top_level = [e for e in selected if e["path"].count("/") == 2]
        nested = [e for e in selected if e["path"].count("/") != 2]
        if (len(top_level), len(nested)) != group.expected_split:
            raise AssertionError(
                f"{group.name}: scope split {len(top_level)}/{len(nested)} != "
                f"{group.expected_split[0]}/{group.expected_split[1]}"
            )
    return selected


def _read_source(repo: str, sha: str, source_path: str) -> bytes:
    return _gh(f"repos/{repo}/contents/{source_path}?ref={sha}", raw=True)


def _clone_git(clone: Path, *args: str) -> bytes:
    completed = subprocess.run(["git", "-C", str(clone), *args], capture_output=True, check=False)
    if completed.returncode != 0:
        raise AssertionError(
            f"git {' '.join(args)} failed in {clone}: {completed.stderr.decode('utf-8', 'replace').strip()}"
        )
    return completed.stdout


def _clone_tree_blobs(clone: Path, sha: str) -> list[dict[str, Any]]:
    listing = _clone_git(clone, "ls-tree", "-r", "-z", "--full-tree", sha)
    entries: list[dict[str, Any]] = []
    for item in listing.split(b"\0"):
        if not item:
            continue
        meta, _, path = item.partition(b"\t")
        _mode, kind, blob = meta.decode("ascii").split()
        if kind == "blob":
            entries.append({"path": path.decode("utf-8"), "sha": blob, "type": "blob"})
    return entries


def _clone_read_source(clone: Path, sha: str, source_path: str) -> bytes:
    return _clone_git(clone, "cat-file", "blob", f"{sha}:{source_path}")


class SourceReader:
    """One producer repository at one commit, read through the GitHub API or from a local clone."""

    def __init__(self, repo: str, sha: str, clone: Path | None = None) -> None:
        self.repo = repo
        self.sha = sha
        self.clone = clone

    def check_commit(self) -> None:
        if self.clone is None:
            commit = _gh_json(f"repos/{self.repo}/commits/{self.sha}")
            if commit.get("sha") != self.sha:
                raise AssertionError(f"commit {self.sha} not found in {self.repo}")
        elif _clone_git(self.clone, "cat-file", "-t", self.sha).strip() != b"commit":
            raise AssertionError(f"{self.sha} is not a commit in {self.clone}")

    def tree(self) -> list[dict[str, Any]]:
        if self.clone is None:
            return _tree_blobs(self.repo, self.sha)
        return _clone_tree_blobs(self.clone, self.sha)

    def read(self, path: str) -> bytes:
        if self.clone is None:
            return _read_source(self.repo, self.sha, path)
        return _clone_read_source(self.clone, self.sha, path)


def _record_for(group: Group, reader: SourceReader, entry: dict[str, Any], captured_at: str) -> dict[str, Any]:
    source_path = entry["path"]
    raw = reader.read(source_path)
    if _git_blob_sha(raw) != entry["sha"]:
        raise AssertionError(f"git blob id mismatch at {reader.sha}:{source_path}")
    try:
        text = raw.decode("utf-8")
        record_count = _infer_record_count_from_text(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssertionError(f"not valid UTF-8 JSON: {source_path}: {exc}") from exc
    return {
        "artifact_path": f"{group.prefix}/{reader.sha}/{source_path}",
        "artifact_sha256": _sha256_bytes(raw),
        "captured_at": captured_at,
        "content_utf8": text,
        "record_count": record_count,
        "source_path": source_path,
        "source_repo": group.repo,
        "source_sha": reader.sha,
    }


def _csv_table(group: Group, path: str, raw: bytes) -> tuple[list[str], list[list[str]]]:
    """Header and data rows of a CSV file, every cell kept as the string it is in the file."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AssertionError(f"not valid UTF-8: {path}: {exc}") from exc
    rows = list(csv.reader(io.StringIO(text, newline="")))
    if not rows:
        raise AssertionError(f"empty CSV: {path}")
    header = rows[0]
    if any(not name for name in header) or len(set(header)) != len(header):
        raise AssertionError(f"{path}: header is empty or repeats a column")
    if group.date_column not in header:
        raise AssertionError(f"{path}: date column {group.date_column!r} is not in the header")
    for number, row in enumerate(rows[1:], start=1):
        if len(row) != len(header):
            raise AssertionError(f"{path}: data row {number} has {len(row)} fields, header has {len(header)}")
    return header, rows[1:]


def _file_records(
    group: Group, reader: SourceReader, entries: list[dict[str, Any]], captured_at: str
) -> dict[str, list[dict[str, Any]]]:
    by_month: dict[str, list[dict[str, Any]]] = {}
    for entry in entries:
        record = _record_for(group, reader, entry, captured_at)
        by_month.setdefault(_archive_month(group, record["source_path"], captured_at), []).append(record)
    return by_month


def _required_date_column(group: Group) -> str:
    if group.date_column is None:
        raise AssertionError(f"{group.name}: csv_rows group has no date column")
    return group.date_column


def _csv_records(
    group: Group, reader: SourceReader, entries: list[dict[str, Any]]
) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    by_month: dict[str, list[dict[str, Any]]] = {}
    meta: list[dict[str, Any]] = []
    for entry in entries:
        path = entry["path"]
        if path not in group.provenance:
            raise AssertionError(f"{group.name}: no provenance declared for {path}")
        raw = reader.read(path)
        if _git_blob_sha(raw) != entry["sha"]:
            raise AssertionError(f"git blob id mismatch at {reader.sha}:{path}")
        header, rows = _csv_table(group, path, raw)
        sha = _sha256_bytes(raw)
        date_index = header.index(_required_date_column(group))
        meta.append(
            {
                "path": path,
                "sha256": sha,
                "row_count": len(rows),
                "columns": header,
                "provenance": group.provenance[path],
            }
        )
        for number, row in enumerate(rows, start=1):
            record = {
                "source_file": path,
                "source_row": number,
                "source_sha256": sha,
                "provenance": group.provenance[path],
                "fields": dict(zip(header, row, strict=True)),
            }
            by_month.setdefault(_row_month(row[date_index]) or UNDATED, []).append(record)
    return by_month, sorted(meta, key=lambda m: m["path"])


def _json_records(
    group: Group, reader: SourceReader, entries: list[dict[str, Any]]
) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    by_month: dict[str, list[dict[str, Any]]] = {}
    artifacts: list[dict[str, Any]] = []
    for entry in entries:
        path = entry["path"]
        if path not in group.provenance:
            raise AssertionError(f"{group.name}: no provenance declared for {path}")
        raw = reader.read(path)
        if _git_blob_sha(raw) != entry["sha"]:
            raise AssertionError(f"git blob id mismatch at {reader.sha}:{path}")
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AssertionError(f"not valid UTF-8 JSON: {path}: {exc}") from exc
        as_of = _as_of_date(payload, path)
        artifact_path = f"{group.prefix}/{reader.sha}/{path}"
        artifacts.append(
            {
                "source_path": path,
                "artifact_path": artifact_path,
                "source_sha256": _sha256_bytes(raw),
                "as_of": as_of,
                "archive_month": as_of[:7],
            }
        )
        by_month.setdefault(as_of[:7], []).append(
            {
                "artifact_path": artifact_path,
                "source_sha256": _sha256_bytes(raw),
                "provenance": group.provenance[path],
                "payload": payload,
            }
        )
    return by_month, sorted(artifacts, key=lambda a: a["source_path"])


def _record_key(group: Group, rec: dict[str, Any]) -> str:
    if group.kind == "csv_rows":
        return f"{rec['source_file']}#{rec['source_row']:09d}"
    return rec["artifact_path"]


def _same_record(group: Group, existing: dict[str, Any], new: dict[str, Any]) -> bool:
    if group.kind == "file":
        return existing["artifact_sha256"] == new["artifact_sha256"]
    return json.dumps(existing, sort_keys=True) == json.dumps(new, sort_keys=True)


def _merge_existing(group: Group, out_path: Path, records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    if out_path.is_file():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                merged[_record_key(group, rec)] = rec
    for rec in records:
        key = _record_key(group, rec)
        existing = merged.get(key)
        if existing is None:
            merged[key] = rec
        elif not _same_record(group, existing, rec):
            raise AssertionError(f"archive hash conflict for {key}")
    return merged


def _jsonl_line(group: Group, rec: dict[str, Any]) -> str:
    return json.dumps(rec, ensure_ascii=False, sort_keys=group.kind == "file") + "\n"


def _listed_archive_files(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """The monthly JSONL files a fragment lists: one entry (captured) or the archive_jsonl_files list."""
    if "archive_jsonl_files" in cfg:
        return list(cfg["archive_jsonl_files"])
    return [
        {
            "path": cfg["archive_jsonl"],
            "sha256": cfg["archive_jsonl_sha256"],
            "record_count": cfg["archive_record_count"],
        }
    ]


_MONTH_RULE_TEXT = {
    "folder": "archive month is the YYYY-MM of the <YYYY-MM-DD> folder in each source_path",
    "date_column": "archive month is the YYYY-MM of the date column in each row; rows whose date does not parse go to undated.jsonl",
    "as_of": "archive month is the YYYY-MM of the latest as-of stamp in each file (keys: "
    + ", ".join(AS_OF_KEYS)
    + "; effective_at is not used)",
}
_SCHEMA_EXPECTATIONS = {
    "file": "Each record is a verbatim JSON file identified by source_path and artifact_sha256.",
    "csv_rows": "Each record is one CSV data row identified by source_file and source_row; fields holds every cell as a string keyed by the header.",
    "json_payload": "Each record is one parsed JSON file under payload, identified by artifact_path and source_sha256.",
}


def _fragment_for(
    group: Group,
    sha: str,
    archive_files: list[dict[str, Any]],
    total: int,
    extra: dict[str, Any],
    captured_at: str,
) -> dict[str, Any]:
    cfg: dict[str, Any] = {
        "enabled": True,
        "adapter": "pinned_repository_artifact_archive",
        "primary_source": group.primary_source,
        "source_repository": group.repo,
        "source_commit_sha": sha,
        "source_scope": group.scope_text,
        "file_count": group.expected_file_count,
    }
    if group.kind == "file" and group.month_rule == "captured":
        cfg["archive_jsonl"] = archive_files[0]["path"]
        cfg["archive_jsonl_sha256"] = archive_files[0]["sha256"]
        cfg["archive_record_count"] = total
    else:
        cfg["archive_directory"] = group.archive_dir_rel.as_posix()
        cfg["archive_jsonl_files"] = archive_files
        cfg["archive_record_count"] = total
        cfg.update(extra)
    if group.kind != "file":
        cfg["captured_at"] = captured_at
    cfg.update(
        {
            "snapshot_required_provenance": [
                "source_repository",
                "source_commit_sha",
                "source_path",
                "captured_at",
            ],
            "revision_pinning_rule": "Pinned to one commit SHA. A new producer commit is a new archive month or a new pinned entry; accepted records are never overwritten.",
            "retry_policy": f"Fail closed on read errors, git blob id mismatch, invalid UTF-8 or JSON, an unexpected header, a file count other than {group.expected_file_count}, or a record outside its pinned scope.",
            "rate_limit_policy": "Fetch the pinned raw contents once per run; do not refetch unchanged commits.",
            "schema_expectations": _SCHEMA_EXPECTATIONS[group.kind],
            "failure_mode": "fail-closed",
        }
    )
    return {"schema_version": SCHEMA_VERSION, "sources": {group.source_id: cfg}}


def fetch(group: Group, sha: str, clone: Path | None = None) -> dict[str, Any]:
    if not SHA_RE.match(sha):
        raise AssertionError("--sha must be a full 40-character lowercase commit SHA")
    reader = SourceReader(group.repo, sha, clone)
    reader.check_commit()
    entries = scope_paths(group, reader.tree())

    captured_at = _utc_now()
    meta: list[dict[str, Any]] = []
    if group.kind == "file":
        by_month = _file_records(group, reader, entries, captured_at)
    elif group.kind == "csv_rows":
        by_month, meta = _csv_records(group, reader, entries)
    else:
        by_month, meta = _json_records(group, reader, entries)

    archive_files: list[dict[str, Any]] = []
    written: dict[str, dict[str, dict[str, Any]]] = {}
    for stem in sorted(by_month):
        out_path = group.archive_dir / f"{stem}.jsonl"
        merged = _merge_existing(group, out_path, by_month[stem])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        body = "".join(_jsonl_line(group, merged[key]) for key in sorted(merged))
        out_path.write_bytes(body.encode("utf-8"))
        written[stem] = merged
        archive_files.append(
            {
                "path": out_path.relative_to(ROOT).as_posix(),
                "month": stem,
                "record_count": len(merged),
                "sha256": _sha256_bytes(out_path.read_bytes()),
            }
        )

    extra: dict[str, Any] = {}
    if group.kind == "file" and group.month_rule == "folder":
        extra["artifacts"] = sorted(
            (
                {
                    "source_path": r["source_path"],
                    "artifact_sha256": r["artifact_sha256"],
                    "record_count": r["record_count"],
                    "archive_month": stem,
                }
                for stem, merged in written.items()
                for r in merged.values()
            ),
            key=lambda a: a["source_path"],
        )
        extra["month_rule"] = _MONTH_RULE_TEXT["folder"]
    elif group.kind == "csv_rows":
        extra["source_files"] = meta
        extra["undated_record_count"] = len(written.get(UNDATED, {}))
        extra["date_column"] = group.date_column
        extra["month_rule"] = _MONTH_RULE_TEXT["date_column"]
    elif group.kind == "json_payload":
        extra["artifacts"] = meta
        extra["month_rule"] = _MONTH_RULE_TEXT["as_of"]

    total = sum(f["record_count"] for f in archive_files)
    fragment = _fragment_for(group, sha, archive_files, total, extra, captured_at)
    group.fragment_path.parent.mkdir(parents=True, exist_ok=True)
    group.fragment_path.write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "group": group.name,
        "sha": sha,
        "files": len(entries),
        "archive_jsonl_files": [f["path"] for f in archive_files],
        "records_in_archive": total,
    }


def _verify_file_records(
    group: Group, cfg: dict[str, Any], parsed: list[tuple[dict[str, Any], list[Any]]]
) -> list[dict[str, Any]]:
    if len(list(_flatten(parsed))) != group.expected_file_count:
        raise AssertionError(f"archive has {len(list(_flatten(parsed)))} records, expected {group.expected_file_count}")
    seen: set[str] = set()
    top_level = 0
    nested = 0
    for info, recs in parsed:
        for rec in recs:
            missing = REQUIRED_RECORD_KEYS - rec.keys()
            if missing:
                raise AssertionError(f"record missing keys {sorted(missing)}: {rec.get('artifact_path')}")
            path = rec["artifact_path"]
            if path in seen:
                raise AssertionError(f"duplicate artifact_path: {path}")
            seen.add(path)
            if rec["source_repo"] != group.repo or rec["source_sha"] != cfg["source_commit_sha"]:
                raise AssertionError(f"provenance mismatch: {path}")
            if not path.startswith(f"{group.prefix}/{cfg['source_commit_sha']}/"):
                raise AssertionError(f"artifact_path does not carry the pinned SHA: {path}")
            if not group.scope_re.match(rec["source_path"]):
                raise AssertionError(f"source_path outside the pinned scope: {rec['source_path']}")
            if rec["source_path"].count("/") == 2:
                top_level += 1
            else:
                nested += 1
            content = rec["content_utf8"].encode("utf-8")
            if _sha256_bytes(content) != rec["artifact_sha256"]:
                raise AssertionError(f"sha256 mismatch recomputed from content_utf8: {path}")
            if _infer_record_count_from_text(rec["content_utf8"]) != rec["record_count"]:
                raise AssertionError(f"record_count mismatch: {path}")
            datetime.fromisoformat(rec["captured_at"].replace("Z", "+00:00"))
            if (
                group.month_rule == "folder"
                and _archive_month(group, rec["source_path"], rec["captured_at"]) != info["month"]
            ):
                raise AssertionError(f"archive month differs from the source folder: {path}")

    if group.expected_split is not None and (top_level, nested) != group.expected_split:
        raise AssertionError(f"scope split {top_level}/{nested} != {group.expected_split[0]}/{group.expected_split[1]}")

    records = list(_flatten(parsed))
    if group.month_rule == "folder":
        expected_artifacts = sorted(
            (a["source_path"], a["artifact_sha256"], a["record_count"], a["archive_month"]) for a in cfg["artifacts"]
        )
        actual_artifacts = sorted(
            (rec["source_path"], rec["artifact_sha256"], rec["record_count"], info["month"])
            for info, recs in parsed
            for rec in recs
        )
        if expected_artifacts != actual_artifacts:
            raise AssertionError("registry artifact entries differ from the archive records")
    return records


def _flatten(parsed: list[tuple[dict[str, Any], list[Any]]]) -> list[Any]:
    return [rec for _, recs in parsed for rec in recs]


def _verify_csv_records(
    group: Group, cfg: dict[str, Any], parsed: list[tuple[dict[str, Any], list[Any]]]
) -> list[dict[str, Any]]:
    sources = {s["path"]: s for s in cfg["source_files"]}
    if set(sources) != set(group.provenance):
        raise AssertionError("registry source files differ from the group scope")
    seen: set[tuple[str, int]] = set()
    per_source: dict[str, int] = {path: 0 for path in sources}
    undated = 0
    records: list[dict[str, Any]] = []
    for info, recs in parsed:
        for rec in recs:
            missing = CSV_RECORD_KEYS - rec.keys()
            if missing:
                raise AssertionError(f"record missing keys {sorted(missing)} in {info['path']}")
            path = rec["source_file"]
            row = rec["source_row"]
            src = sources.get(path)
            if src is None:
                raise AssertionError(f"record from outside the scope: {path}")
            if not isinstance(row, int) or not 1 <= row <= src["row_count"]:
                raise AssertionError(f"source_row out of range: {path}#{row}")
            if (path, row) in seen:
                raise AssertionError(f"duplicate source row: {path}#{row}")
            seen.add((path, row))
            if rec["source_sha256"] != src["sha256"]:
                raise AssertionError(f"source_sha256 differs from the registry: {path}")
            if rec["provenance"] != group.provenance[path]:
                raise AssertionError(f"provenance differs from the group scope: {path}")
            fields = rec["fields"]
            if (
                not isinstance(fields, dict)
                or list(fields) != src["columns"]
                or not all(isinstance(value, str) for value in fields.values())
            ):
                raise AssertionError(f"fields differ from the CSV header or hold non-string values: {path}#{row}")
            month = _row_month(fields[group.date_column])
            if info["month"] != (UNDATED if month is None else month):
                raise AssertionError(f"row {path}#{row} is in {info['path']}, not in its date's month")
            if month is None:
                undated += 1
            per_source[path] += 1
            records.append(rec)
    for path, src in sources.items():
        if per_source[path] != src["row_count"]:
            raise AssertionError(
                f"{path}: archive holds {per_source[path]} records, the CSV has {src['row_count']} data rows"
            )
    if undated != cfg.get("undated_record_count", 0):
        raise AssertionError("undated record count does not match the registry entry")
    return records


def _verify_json_records(
    group: Group, cfg: dict[str, Any], parsed: list[tuple[dict[str, Any], list[Any]]]
) -> list[dict[str, Any]]:
    artifacts = {a["source_path"]: a for a in cfg["artifacts"]}
    if set(artifacts) != set(group.provenance):
        raise AssertionError("registry artifacts differ from the group scope")
    prefix = f"{group.prefix}/{cfg['source_commit_sha']}/"
    seen: set[str] = set()
    records: list[dict[str, Any]] = []
    for info, recs in parsed:
        for rec in recs:
            missing = JSON_RECORD_KEYS - rec.keys()
            if missing:
                raise AssertionError(f"record missing keys {sorted(missing)}: {rec.get('artifact_path')}")
            path = rec["artifact_path"]
            if not path.startswith(prefix):
                raise AssertionError(f"artifact_path does not carry the pinned SHA: {path}")
            source_path = path[len(prefix) :]
            art = artifacts.get(source_path)
            if art is None:
                raise AssertionError(f"record from outside the scope: {source_path}")
            if source_path in seen:
                raise AssertionError(f"duplicate artifact: {source_path}")
            seen.add(source_path)
            if rec["source_sha256"] != art["source_sha256"] or art["artifact_path"] != path:
                raise AssertionError(f"source_sha256 or artifact_path differs from the registry: {path}")
            if rec["provenance"] != group.provenance[source_path]:
                raise AssertionError(f"provenance differs from the group scope: {path}")
            as_of = _as_of_date(rec["payload"], path)
            if as_of != art["as_of"] or info["month"] != art["archive_month"] or as_of[:7] != info["month"]:
                raise AssertionError(f"archive month differs from the as-of stamp: {path}")
            records.append(rec)
    if seen != set(artifacts):
        raise AssertionError(f"archive does not hold every pinned file: missing {sorted(set(artifacts) - seen)}")
    if len(records) != group.expected_file_count:
        raise AssertionError(f"archive has {len(records)} records, expected {group.expected_file_count}")
    return records


def verify_group(
    group: Group, root: Path = ROOT, *, source: bool = False, source_clone: Path | None = None
) -> dict[str, Any]:
    fragment_path = root / REGISTRY_DIR / f"{group.source_id}.json"
    fragment = json.loads(fragment_path.read_text(encoding="utf-8"))
    if fragment.get("schema_version") != SCHEMA_VERSION:
        raise AssertionError("registry fragment schema mismatch")
    cfg = fragment["sources"][group.source_id]
    if cfg.get("file_count") != group.expected_file_count:
        raise AssertionError(f"registry file_count {cfg.get('file_count')} != {group.expected_file_count}")
    if not SHA_RE.match(str(cfg.get("source_commit_sha", ""))):
        raise AssertionError("registry source_commit_sha is not a pinned full SHA")
    if cfg.get("source_repository") != group.repo:
        raise AssertionError("registry source_repository differs from the group's producer repository")

    listed = _listed_archive_files(cfg)
    present = {p.relative_to(root).as_posix() for p in (root / group.archive_dir_rel).glob("*.jsonl")}
    if present != {f["path"] for f in listed}:
        raise AssertionError(
            f"archive files differ from the registry: unlisted {sorted(present - {f['path'] for f in listed})}, "
            f"missing {sorted({f['path'] for f in listed} - present)}"
        )

    parsed: list[tuple[dict[str, Any], list[Any]]] = []
    for info in listed:
        raw = (root / info["path"]).read_bytes()
        if _sha256_bytes(raw) != info["sha256"]:
            raise AssertionError("archive JSONL sha256 does not match the registry entry")
        parsed.append((info, [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]))

    total = sum(len(recs) for _, recs in parsed)
    if group.kind != "csv_rows" and total != group.expected_file_count:
        raise AssertionError(f"archive has {total} records, expected {group.expected_file_count}")
    if total != cfg.get("archive_record_count"):
        raise AssertionError("archive record count does not match the registry entry")
    for info, recs in parsed:
        if len(recs) != info["record_count"]:
            raise AssertionError(f"{info['path']} has {len(recs)} records, registry says {info['record_count']}")

    if group.kind == "file":
        records = _verify_file_records(group, cfg, parsed)
    elif group.kind == "csv_rows":
        records = _verify_csv_records(group, cfg, parsed)
    else:
        records = _verify_json_records(group, cfg, parsed)

    source_checked = 0
    if source or source_clone is not None:
        reader = SourceReader(group.repo, cfg["source_commit_sha"], source_clone)
        if group.kind == "file":
            source_checked = _check_against_source(group, records, reader)
        elif group.kind == "csv_rows":
            source_checked = _check_csv_source(group, cfg, records, reader)
        else:
            source_checked = _check_json_source(group, records, reader)

    return {
        "group": group.name,
        "source_commit_sha": cfg["source_commit_sha"],
        "archive_jsonl_files": [info["path"] for info, _ in parsed],
        "records": len(records),
        "expected_file_count": group.expected_file_count,
        "records_sha256_verified": len(records),
        "source_files_compared": source_checked,
    }


def _check_against_source(group: Group, records: list[dict[str, Any]], reader: SourceReader) -> int:
    blobs = {e["path"]: e["sha"] for e in scope_paths(group, reader.tree())}
    archived = {rec["source_path"] for rec in records}
    if set(blobs) != archived:
        missing = sorted(set(blobs) - archived)
        extra = sorted(archived - set(blobs))
        raise AssertionError(
            f"{group.name}: archive does not cover the source scope at {reader.sha}: missing={len(missing)} extra={len(extra)}"
        )
    for rec in records:
        source_path = rec["source_path"]
        raw = reader.read(source_path)
        if _git_blob_sha(raw) != blobs[source_path]:
            raise AssertionError(f"source blob id differs from the archive pin: {source_path}")
        if _sha256_bytes(raw) != rec["artifact_sha256"]:
            raise AssertionError(f"source sha256 differs from the archive: {source_path}")
        if rec["content_utf8"].encode("utf-8") != raw:
            raise AssertionError(f"content_utf8 does not round-trip to the source bytes: {source_path}")
        if _infer_record_count_from_text(raw.decode("utf-8")) != rec["record_count"]:
            raise AssertionError(f"source record_count differs from the archive: {source_path}")
    return len(records)


def _check_csv_source(group: Group, cfg: dict[str, Any], records: list[dict[str, Any]], reader: SourceReader) -> int:
    blobs = {e["path"]: e["sha"] for e in scope_paths(group, reader.tree())}
    sources = {s["path"]: s for s in cfg["source_files"]}
    if set(blobs) != set(sources):
        raise AssertionError(f"{group.name}: source scope at {reader.sha} differs from the registry")
    by_key = {(rec["source_file"], rec["source_row"]): rec for rec in records}
    for path, src in sources.items():
        raw = reader.read(path)
        if _git_blob_sha(raw) != blobs[path]:
            raise AssertionError(f"source blob id differs from the archive pin: {path}")
        if _sha256_bytes(raw) != src["sha256"]:
            raise AssertionError(f"source sha256 differs from the archive: {path}")
        header, rows = _csv_table(group, path, raw)
        if header != src["columns"] or len(rows) != src["row_count"]:
            raise AssertionError(f"source header or row count differs from the archive: {path}")
        for number, row in enumerate(rows, start=1):
            rec = by_key.get((path, number))
            if rec is None or rec["fields"] != dict(zip(header, row, strict=True)):
                raise AssertionError(f"archived row differs from the source: {path}#{number}")
    return len(sources)


def _check_json_source(group: Group, records: list[dict[str, Any]], reader: SourceReader) -> int:
    blobs = {e["path"]: e["sha"] for e in scope_paths(group, reader.tree())}
    prefix = f"{group.prefix}/{reader.sha}/"
    for rec in records:
        source_path = rec["artifact_path"][len(prefix) :]
        if source_path not in blobs:
            raise AssertionError(f"archived file is outside the source scope: {source_path}")
        raw = reader.read(source_path)
        if _git_blob_sha(raw) != blobs[source_path]:
            raise AssertionError(f"source blob id differs from the archive pin: {source_path}")
        if _sha256_bytes(raw) != rec["source_sha256"]:
            raise AssertionError(f"source sha256 differs from the archive: {source_path}")
        if json.loads(raw.decode("utf-8")) != rec["payload"]:
            raise AssertionError(f"payload differs from the source file: {source_path}")
    return len(records)


# Frozen files: byte-for-byte copies of in-scope files of one producer repository at one pinned commit.
# Unlike the monthly archives above, each file keeps its own name and bytes. The registry fragment lists every
# file with its source path, blob id, sha256, byte size and, for CSV, its data row count. Nothing is re-encoded.
@dataclass(frozen=True)
class FrozenGroup:
    name: str
    source_id: str
    repo: str
    archive_dir_rel: Path
    scope: tuple[str, ...]  # source paths at the pinned commit; every one is frozen, nothing else is


FROZEN_GROUPS: dict[str, FrozenGroup] = {
    "nonfarmpayroll": FrozenGroup(
        name="nonfarmpayroll",
        source_id="nonfarmpayroll_archive",
        repo="KAFKA2306/nonfarmpayroll",
        archive_dir_rel=Path("data") / "archives" / "nonfarmpayroll",
        scope=(
            "docs/api/v1/total-nonfarm.csv",
            "docs/api/v1/payroll-revisions.csv",
            "docs/api/v1/payroll-vintages.json",
        ),
    ),
}


def _frozen_csv_data_rows(path: str, raw: bytes) -> int:
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AssertionError(f"not valid UTF-8: {path}: {exc}") from exc
    rows = list(csv.reader(io.StringIO(text, newline="")))
    if not rows or not rows[0] or any(not name for name in rows[0]) or len(set(rows[0])) != len(rows[0]):
        raise AssertionError(f"{path}: header is missing, empty or repeats a column")
    for number, row in enumerate(rows[1:], start=1):
        if len(row) != len(rows[0]):
            raise AssertionError(f"{path}: data row {number} has {len(row)} fields, header has {len(rows[0])}")
    return len(rows) - 1


def _check_frozen_file_bytes(group: FrozenGroup, root: Path, entry: dict[str, Any]) -> int:
    """Checks one frozen file on disk against its registry entry; returns its CSV data row count (0 for JSON)."""
    source_path = str(entry.get("source_path", ""))
    if source_path not in group.scope:
        raise AssertionError(f"frozen file is outside the scope: {source_path}")
    expected_rel = group.archive_dir_rel / Path(source_path).name
    if Path(str(entry.get("file", ""))).as_posix() != expected_rel.as_posix():
        raise AssertionError(f"frozen file path differs from the archive directory: {entry.get('file')}")
    path = root / expected_rel
    if not path.is_file():
        raise AssertionError(f"frozen file is missing: {expected_rel.as_posix()}")
    raw = path.read_bytes()
    if len(raw) != entry.get("byte_size"):
        raise AssertionError(f"byte size differs from the registry: {expected_rel.as_posix()}")
    if _sha256_bytes(raw) != entry.get("sha256"):
        raise AssertionError(f"sha256 differs from the registry: {expected_rel.as_posix()}")
    if _git_blob_sha(raw) != entry.get("blob_id"):
        raise AssertionError(f"git blob id differs from the registry: {expected_rel.as_posix()}")
    if not isinstance(entry.get("provenance_note"), str) or not entry["provenance_note"].strip():
        raise AssertionError(f"provenance note is missing: {source_path}")
    if Path(source_path).suffix == ".csv":
        rows = _frozen_csv_data_rows(source_path, raw)
        if rows <= 0 or entry.get("data_row_count") != rows:
            raise AssertionError(f"CSV data row count differs from the registry: {source_path}")
        return rows
    try:
        json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssertionError(f"frozen JSON is not valid: {source_path}: {exc}") from exc
    if "data_row_count" in entry:
        raise AssertionError(f"data_row_count is for CSV only: {source_path}")
    return 0


def verify_frozen(group: FrozenGroup, root: Path = ROOT, *, source_clone: Path | None = None) -> dict[str, Any]:
    fragment_path = root / REGISTRY_DIR / f"{group.source_id}.json"
    fragment = json.loads(fragment_path.read_text(encoding="utf-8"))
    if fragment.get("schema_version") != SCHEMA_VERSION:
        raise AssertionError("registry fragment schema mismatch")
    cfg = fragment["sources"][group.source_id]
    if cfg.get("enabled") is not True or cfg.get("failure_mode") != "fail-closed":
        raise AssertionError("frozen source must be enabled and fail closed")
    if cfg.get("source_repository") != group.repo:
        raise AssertionError("registry source_repository differs from the frozen group")
    for key in ("source_commit_sha", "pre_rewrite_commit_sha"):
        if not SHA_RE.match(str(cfg.get(key, ""))):
            raise AssertionError(f"registry {key} is not a pinned full SHA")
    if cfg.get("file_count") != len(group.scope):
        raise AssertionError(f"registry file_count {cfg.get('file_count')} != {len(group.scope)}")
    if type(cfg.get("licence_file_count")) is not int or type(cfg.get("terms_checked")) is not bool:
        raise AssertionError("registry must state the licence file count and whether terms were checked")

    entries = cfg.get("frozen_files")
    if not isinstance(entries, list):
        raise AssertionError("registry frozen_files must be a list")
    sources = [str(entry.get("source_path", "")) for entry in entries]
    if len(sources) != len(set(sources)) or set(sources) != set(group.scope):
        raise AssertionError(f"frozen files do not match the scope: {sorted(set(sources) ^ set(group.scope))}")

    csv_rows = 0
    for entry in entries:
        csv_rows += _check_frozen_file_bytes(group, root, entry)
    if cfg.get("csv_data_row_count") != csv_rows:
        raise AssertionError("registry csv_data_row_count differs from the frozen CSV files")

    archive_dir = root / group.archive_dir_rel
    on_disk = sorted(p.name for p in archive_dir.iterdir()) if archive_dir.is_dir() else []
    expected = sorted(Path(src).name for src in group.scope)
    if on_disk != expected:
        raise AssertionError(f"archive directory holds unexpected files: {sorted(set(on_disk) ^ set(expected))}")

    checked_at_source = False
    if source_clone is not None:
        for key in ("source_commit_sha", "pre_rewrite_commit_sha"):
            sha = cfg[key]
            if _clone_git(source_clone, "cat-file", "-t", sha).strip() != b"commit":
                raise AssertionError(f"{sha} is not a commit in {source_clone}")
        for entry in entries:
            source_path = entry["source_path"]
            raw = (root / group.archive_dir_rel / Path(source_path).name).read_bytes()
            for key in ("source_commit_sha", "pre_rewrite_commit_sha"):
                blob = _clone_git(source_clone, "rev-parse", "--verify", f"{cfg[key]}:{source_path}").strip()
                if blob.decode("ascii") != entry["blob_id"]:
                    raise AssertionError(f"blob id at {key} differs from the frozen file: {source_path}")
            if _clone_read_source(source_clone, cfg["source_commit_sha"], source_path) != raw:
                raise AssertionError(f"source bytes at the pinned commit differ from the frozen file: {source_path}")
        checked_at_source = True

    return {
        "group": group.name,
        "files": len(entries),
        "csv_data_rows": csv_rows,
        "source_checked": checked_at_source,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    fetch_parser = sub.add_parser(
        "fetch", help="read a group's pinned files and write its archive (GitHub API, or a local clone)"
    )
    fetch_parser.add_argument("--group", required=True, choices=sorted(GROUPS))
    fetch_parser.add_argument("--sha", required=True, help="pinned producer commit SHA (40 hex characters)")
    fetch_parser.add_argument(
        "--source-clone",
        type=Path,
        help="read the pinned files from a local clone of the producer repository containing the SHA (no API)",
    )
    verify_parser = sub.add_parser("verify", help="verify committed archives against their pinned registry fragments")
    verify_parser.add_argument("--group", choices=sorted(GROUPS), help="one group (default: all groups)")
    verify_parser.add_argument(
        "--source",
        action="store_true",
        help="also re-read every file at the pinned SHA through the GitHub API (needs gh)",
    )
    verify_parser.add_argument(
        "--source-clone",
        type=Path,
        help="also compare against a local clone of the producer repository containing the pinned SHA (read with git, no API)",
    )
    frozen_parser = sub.add_parser(
        "verify-frozen", help="verify frozen files (byte copies at a pinned commit) against their registry fragment"
    )
    frozen_parser.add_argument("--group", required=True, choices=sorted(FROZEN_GROUPS))
    frozen_parser.add_argument(
        "--source-clone",
        type=Path,
        help="also check the blob ids and bytes at the pinned and pre-rewrite commits in a local clone (read with git, no API)",
    )
    args = parser.parse_args(argv)
    try:
        if args.command == "fetch":
            result: Any = fetch(GROUPS[args.group], args.sha, args.source_clone)
        elif args.command == "verify-frozen":
            result = verify_frozen(FROZEN_GROUPS[args.group], source_clone=args.source_clone)
        else:
            names = [args.group] if args.group else sorted(GROUPS)
            result = [verify_group(GROUPS[name], source=args.source, source_clone=args.source_clone) for name in names]
    except AssertionError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
