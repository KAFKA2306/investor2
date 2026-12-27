#!/usr/bin/env python3
"""Pinned monthly JSONL archive of EIA electricity files from KAFKA2306/Electricity (item 601).

The producer repository is read only. Files are read through the GitHub API at one
commit SHA (never cloned). Each file's git blob id is checked against that commit's
tree, and each file is stored as one JSONL record in the same shape as the econalert
BLS archive (artifact_path, artifact_sha256, record_count, content_utf8) plus source
provenance. Records are grouped into ``data/archives/electricity-eia/<YYYY-MM>.jsonl``
by the UTC year-month of the file's own ``retrieved_at``. A file whose ``retrieved_at``
is missing, unparseable, or not UTC stops the run (fail closed); the month is never guessed.

Commands:
  fetch --sha <40-hex>   read the pinned files and (re)write the monthly JSONL files and
                         the pinned registry fragment
  verify                 offline check of the committed archive against the registry
                         fragment (fail closed)
  verify-source          online check: re-read the pinned files at the pinned SHA and compare
                         every record's artifact sha256, record count, and content bytes
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = "KAFKA2306/Electricity"
GROUP = "electricity-eia"
SOURCE_ID = "electricity_eia_archive"
SCHEMA_VERSION = "investor2.input-source-registry.v1"
EXPECTED_FILE_COUNT = 131
FRAGMENT_REL = Path("data/input_ledger/source_registry.d/electricity_eia_archive.json")
ARCHIVE_REL = Path("data/archives") / GROUP
SCOPE_RE = re.compile(r"^data/electricity/official/eia-electricity-[0-9a-f]{16}\.json$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")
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
SNAPSHOT_REQUIRED_PROVENANCE = ["source_repository", "source_commit_sha", "source_path", "captured_at"]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def _infer_record_count_from_text(text: str) -> int:
    # Same rule as scripts/econalert_bls_archive.py and scripts/snapshot_archive.py.
    value = json.loads(text)
    if isinstance(value, list):
        return len(value)
    if isinstance(value, dict) and isinstance(value.get("records"), list):
        return len(value["records"])
    return 1


def _month_of_timestamp(value: str) -> str:
    """Return the YYYY-MM of an ISO timestamp that carries a UTC offset. Fail closed otherwise."""
    try:
        moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise AssertionError(f"retrieved_at is not an ISO timestamp: {value!r}") from exc
    if moment.utcoffset() != timedelta(0):
        raise AssertionError(f"retrieved_at is not UTC; refusing to guess the month: {value!r}")
    return moment.astimezone(UTC).strftime("%Y-%m")


def _retrieved_at_and_month(text: str) -> tuple[str, str]:
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"not valid JSON: {exc}") from exc
    if not isinstance(value, dict) or not isinstance(value.get("retrieved_at"), str):
        raise AssertionError("file has no retrieved_at string; the archive month is not clear")
    raw = value["retrieved_at"]
    return raw, _month_of_timestamp(raw)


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


def _check_sha(sha: str) -> None:
    if not SHA_RE.match(sha):
        raise AssertionError("commit SHA must be a full 40-character lowercase hex string")


def scope_paths(tree_entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return the pinned blob entries under data/electricity/official/ (131 files)."""
    selected = [e for e in tree_entries if e.get("type") == "blob" and SCOPE_RE.match(e.get("path", ""))]
    selected.sort(key=lambda e: e["path"])
    if len({e["path"] for e in selected}) != len(selected):
        raise AssertionError("duplicate paths in the pinned scope")
    if len(selected) != EXPECTED_FILE_COUNT:
        raise AssertionError(f"file count {len(selected)} != {EXPECTED_FILE_COUNT}")
    return selected


def _tree_scope(sha: str) -> list[dict[str, Any]]:
    commit = _gh_json(f"repos/{REPO}/commits/{sha}")
    if commit.get("sha") != sha:
        raise AssertionError(f"commit {sha} not found in {REPO}")
    tree = _gh_json(f"repos/{REPO}/git/trees/{sha}?recursive=1")
    if tree.get("truncated"):
        raise AssertionError("git tree listing is truncated; refusing a partial scope")
    return scope_paths(tree.get("tree", []))


def _read_source(sha: str, entry: dict[str, Any]) -> bytes:
    raw = _gh(f"repos/{REPO}/contents/{entry['path']}?ref={sha}", raw=True)
    if _git_blob_sha(raw) != entry["sha"]:
        raise AssertionError(f"git blob id mismatch at {sha}:{entry['path']}")
    return raw


def _record_for(sha: str, source_path: str, raw: bytes) -> tuple[dict[str, Any], str]:
    try:
        text = raw.decode("utf-8")
        record_count = _infer_record_count_from_text(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssertionError(f"not valid UTF-8 JSON: {source_path}: {exc}") from exc
    captured_at, month = _retrieved_at_and_month(text)
    record = {
        "artifact_path": f"electricity/{sha}/{source_path}",
        "artifact_sha256": _sha256_bytes(raw),
        "captured_at": captured_at,
        "content_utf8": text,
        "record_count": record_count,
        "source_path": source_path,
        "source_repo": REPO,
        "source_sha": sha,
    }
    return record, month


def _fragment_for(sha: str, archive_files: list[dict[str, Any]], artifacts: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "sources": {
            SOURCE_ID: {
                "enabled": True,
                "adapter": "pinned_repository_artifact_archive",
                "primary_source": "EIA electricity files in KAFKA2306/Electricity data/electricity/official, read through the GitHub API at one pinned commit",
                "source_repository": REPO,
                "source_commit_sha": sha,
                "source_scope": "data/electricity/official/eia-electricity-<16 hex>.json",
                "file_count": EXPECTED_FILE_COUNT,
                "archive_directory": ARCHIVE_REL.as_posix(),
                "archive_jsonl_files": archive_files,
                "archive_record_count": len(artifacts),
                "artifacts": artifacts,
                "month_rule": "archive month is the UTC year-month of each file's own retrieved_at",
                "snapshot_required_provenance": SNAPSHOT_REQUIRED_PROVENANCE,
                "revision_pinning_rule": "Pinned to one commit SHA. A new producer commit is a new pinned entry; accepted records are never overwritten.",
                "retry_policy": "Fail closed on API errors, git blob id mismatch, invalid UTF-8 JSON, a non-UTC or missing retrieved_at, or a file count other than 131.",
                "rate_limit_policy": "Fetch the pinned raw contents once per run; do not refetch unchanged commits.",
                "schema_expectations": "Each record is a verbatim EIA JSON file identified by source_path and artifact_sha256; schema_version differs between files and is kept as-is.",
                "failure_mode": "fail-closed",
            }
        },
    }


def fetch(sha: str, *, root: Path = ROOT) -> dict[str, Any]:
    _check_sha(sha)
    fragment_path = root / FRAGMENT_REL
    if fragment_path.is_file():
        pinned = json.loads(fragment_path.read_text(encoding="utf-8"))["sources"][SOURCE_ID]["source_commit_sha"]
        if pinned != sha:
            raise AssertionError(
                f"archive is pinned to {pinned}; refusing to replace it with {sha}. "
                "A new producer commit needs its own pinned entry."
            )
    entries = _tree_scope(sha)
    by_month: dict[str, list[dict[str, Any]]] = {}
    for entry in entries:
        record, month = _record_for(sha, entry["path"], _read_source(sha, entry))
        by_month.setdefault(month, []).append(record)

    archive_dir = root / ARCHIVE_REL
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_files: list[dict[str, Any]] = []
    artifacts: list[dict[str, Any]] = []
    produced: set[Path] = set()
    for month in sorted(by_month):
        records = sorted(by_month[month], key=lambda r: r["artifact_path"])
        body = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in records).encode("utf-8")
        out_path = archive_dir / f"{month}.jsonl"
        out_path.write_bytes(body)
        produced.add(out_path)
        archive_files.append(
            {
                "path": out_path.relative_to(root).as_posix(),
                "month": month,
                "record_count": len(records),
                "sha256": _sha256_bytes(body),
            }
        )
        artifacts.extend(
            {
                "source_path": r["source_path"],
                "artifact_sha256": r["artifact_sha256"],
                "record_count": r["record_count"],
                "archive_month": month,
            }
            for r in records
        )
    for stale in archive_dir.glob("*.jsonl"):
        if stale not in produced:
            stale.unlink()

    fragment = _fragment_for(sha, archive_files, artifacts)
    (root / FRAGMENT_REL).write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "source_commit_sha": sha,
        "files": len(artifacts),
        "months": {f["month"]: f["record_count"] for f in archive_files},
        "archive_directory": ARCHIVE_REL.as_posix(),
    }


def _load_fragment(root: Path) -> dict[str, Any]:
    fragment = json.loads((root / FRAGMENT_REL).read_text(encoding="utf-8"))
    if fragment.get("schema_version") != SCHEMA_VERSION:
        raise AssertionError("registry fragment schema mismatch")
    cfg = fragment["sources"][SOURCE_ID]
    if cfg.get("file_count") != EXPECTED_FILE_COUNT:
        raise AssertionError(f"registry file_count {cfg.get('file_count')} != {EXPECTED_FILE_COUNT}")
    if not SHA_RE.match(str(cfg.get("source_commit_sha", ""))):
        raise AssertionError("registry source_commit_sha is not a pinned full SHA")
    if cfg.get("snapshot_required_provenance") != SNAPSHOT_REQUIRED_PROVENANCE:
        raise AssertionError("registry provenance list differs from the import contract")
    return cfg


def _load_archive(root: Path, cfg: dict[str, Any]) -> list[tuple[str, dict[str, Any]]]:
    """Offline checks. Return (archive month, record) for every archived file."""
    sha = cfg["source_commit_sha"]
    listed = {f["path"]: f for f in cfg["archive_jsonl_files"]}
    present = {p.relative_to(root).as_posix() for p in (root / cfg["archive_directory"]).glob("*.jsonl")}
    if present != set(listed):
        raise AssertionError(
            f"archive files differ from the registry: unlisted {sorted(present - set(listed))}, "
            f"missing {sorted(set(listed) - present)}"
        )
    seen: set[str] = set()
    out: list[tuple[str, dict[str, Any]]] = []
    for rel, info in sorted(listed.items()):
        if not MONTH_RE.match(info["month"]):
            raise AssertionError(f"registry month is not YYYY-MM: {info['month']}")
        raw = (root / rel).read_bytes()
        if _sha256_bytes(raw) != info["sha256"]:
            raise AssertionError(f"archive JSONL sha256 does not match the registry entry: {rel}")
        records = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
        if len(records) != info["record_count"]:
            raise AssertionError(f"{rel} has {len(records)} records, registry says {info['record_count']}")
        for rec in records:
            missing = REQUIRED_RECORD_KEYS - rec.keys()
            if missing:
                raise AssertionError(f"record missing keys {sorted(missing)}: {rec.get('artifact_path')}")
            path = rec["artifact_path"]
            if path in seen:
                raise AssertionError(f"duplicate artifact_path: {path}")
            seen.add(path)
            if rec["source_repo"] != REPO or rec["source_sha"] != sha:
                raise AssertionError(f"provenance mismatch: {path}")
            if not path.startswith(f"electricity/{sha}/") or not path.endswith(rec["source_path"]):
                raise AssertionError(f"artifact_path does not carry the pinned SHA and source_path: {path}")
            if not SCOPE_RE.match(rec["source_path"]):
                raise AssertionError(f"source_path outside the pinned scope: {rec['source_path']}")
            content = rec["content_utf8"].encode("utf-8")
            if _sha256_bytes(content) != rec["artifact_sha256"]:
                raise AssertionError(f"sha256 mismatch recomputed from content_utf8: {path}")
            if _infer_record_count_from_text(rec["content_utf8"]) != rec["record_count"]:
                raise AssertionError(f"record_count mismatch: {path}")
            _, month = _retrieved_at_and_month(rec["content_utf8"])
            if _month_of_timestamp(rec["captured_at"]) != info["month"] or month != info["month"]:
                raise AssertionError(f"archive month mismatch for {path}: file {info['month']}")
            out.append((info["month"], rec))
    if len(out) != EXPECTED_FILE_COUNT or len(out) != cfg.get("archive_record_count"):
        raise AssertionError(
            f"archive has {len(out)} records, expected {EXPECTED_FILE_COUNT} "
            f"(registry archive_record_count {cfg.get('archive_record_count')})"
        )
    expected_artifacts = sorted(
        (a["source_path"], a["artifact_sha256"], a["record_count"], a["archive_month"]) for a in cfg["artifacts"]
    )
    actual_artifacts = sorted((r["source_path"], r["artifact_sha256"], r["record_count"], m) for m, r in out)
    if expected_artifacts != actual_artifacts:
        raise AssertionError("registry artifact entries differ from the archive records")
    return out


def verify(root: Path = ROOT) -> dict[str, Any]:
    cfg = _load_fragment(root)
    records = _load_archive(root, cfg)
    months = {}
    for month, _ in records:
        months[month] = months.get(month, 0) + 1
    return {
        "source_commit_sha": cfg["source_commit_sha"],
        "archive_directory": cfg["archive_directory"],
        "archive_files": len(cfg["archive_jsonl_files"]),
        "records": len(records),
        "months": dict(sorted(months.items())),
        "expected_file_count": EXPECTED_FILE_COUNT,
        "records_sha256_verified": len(records),
    }


def verify_source(root: Path = ROOT) -> dict[str, Any]:
    """Re-read every pinned source file and compare it with the archive record (network)."""
    offline = verify(root)
    cfg = _load_fragment(root)
    sha = cfg["source_commit_sha"]
    records = _load_archive(root, cfg)
    entries = {e["path"]: e for e in _tree_scope(sha)}
    if set(entries) != {r["source_path"] for _, r in records}:
        raise AssertionError("archive does not cover exactly the pinned source scope")
    for month, rec in records:
        raw = _read_source(sha, entries[rec["source_path"]])
        if _sha256_bytes(raw) != rec["artifact_sha256"]:
            raise AssertionError(f"artifact sha256 differs from the source at {sha}: {rec['source_path']}")
        if rec["content_utf8"].encode("utf-8") != raw:
            raise AssertionError(f"content_utf8 does not round-trip to the source bytes: {rec['source_path']}")
        if _infer_record_count_from_text(raw.decode("utf-8")) != rec["record_count"]:
            raise AssertionError(f"record_count differs from the source: {rec['source_path']}")
        retrieved_at, source_month = _retrieved_at_and_month(raw.decode("utf-8"))
        if retrieved_at != rec["captured_at"] or source_month != month:
            raise AssertionError(f"captured_at or archive month differs from the source: {rec['source_path']}")
    return {**offline, "source_files_compared": len(records), "source_commit_sha": sha}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    fetch_parser = sub.add_parser("fetch", help="read pinned files through the GitHub API and write the archive")
    fetch_parser.add_argument(
        "--sha", required=True, help="pinned KAFKA2306/Electricity commit SHA (40 hex characters)"
    )
    sub.add_parser("verify", help="verify the committed archive against the pinned registry fragment")
    sub.add_parser("verify-source", help="re-read the pinned source at the pinned SHA and compare every record")
    args = parser.parse_args(argv)
    try:
        if args.command == "fetch":
            result = fetch(args.sha)
        elif args.command == "verify":
            result = verify()
        else:
            result = verify_source()
    except AssertionError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
