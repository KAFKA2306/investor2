#!/usr/bin/env python3
"""Pinned archive of BLS files from KAFKA2306/econalert (pilot).

The producer repository is read only. Files are read through the GitHub API at one
commit SHA (never cloned), their exact bytes are checked against the git blob ids
of that commit, and each file is stored as one JSONL record in the same shape as
``scripts/snapshot_archive.py`` (artifact_path, artifact_sha256, record_count,
content_utf8) plus source provenance.

Commands:
  fetch --sha <40-hex>   read the pinned files and (re)write the monthly JSONL and
                         the pinned registry fragment
  verify                 offline check of the committed JSONL against the registry
                         fragment (fail closed)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = "KAFKA2306/econalert"
GROUP = "econalert-bls"
SOURCE_ID = "econalert_bls_archive"
SCHEMA_VERSION = "investor2.input-source-registry.v1"
EXPECTED_FILE_COUNT = 24
EXPECTED_TOP_LEVEL = 10
EXPECTED_PRODUCTIVITY_CURRENT = 14
ARCHIVE_DIR = ROOT / "data" / "archives" / GROUP
FRAGMENT_PATH = ROOT / "data" / "input_ledger" / "source_registry.d" / "econalert_bls_archive.json"
SCOPE_RE = re.compile(r"^data/official/(?:bls-[^/]+\.json|bls-productivity-current/[^/]+\.json)$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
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


def scope_paths(tree_entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return the 24 pinned blob entries: 10 top-level bls-*.json and 14 under bls-productivity-current/."""
    selected = [e for e in tree_entries if e.get("type") == "blob" and SCOPE_RE.match(e.get("path", ""))]
    selected.sort(key=lambda e: e["path"])
    top_level = [e for e in selected if e["path"].count("/") == 2]
    nested = [e for e in selected if e["path"].startswith("data/official/bls-productivity-current/")]
    if len(top_level) != EXPECTED_TOP_LEVEL or len(nested) != EXPECTED_PRODUCTIVITY_CURRENT:
        raise AssertionError(
            f"scope mismatch: top-level={len(top_level)} (expected {EXPECTED_TOP_LEVEL}), "
            f"bls-productivity-current={len(nested)} (expected {EXPECTED_PRODUCTIVITY_CURRENT})"
        )
    if len(selected) != EXPECTED_FILE_COUNT:
        raise AssertionError(f"file count {len(selected)} != {EXPECTED_FILE_COUNT}")
    return selected


def _record_for(sha: str, entry: dict[str, Any], captured_at: str) -> dict[str, Any]:
    source_path = entry["path"]
    endpoint = f"repos/{REPO}/contents/{source_path}?ref={sha}"
    raw = _gh(endpoint, raw=True)
    if _git_blob_sha(raw) != entry["sha"]:
        raise AssertionError(f"git blob id mismatch at {sha}:{source_path}")
    try:
        text = raw.decode("utf-8")
        record_count = _infer_record_count_from_text(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssertionError(f"not valid UTF-8 JSON: {source_path}: {exc}") from exc
    return {
        "artifact_path": f"econalert/{sha}/{source_path}",
        "artifact_sha256": _sha256_bytes(raw),
        "captured_at": captured_at,
        "content_utf8": text,
        "record_count": record_count,
        "source_path": source_path,
        "source_repo": REPO,
        "source_sha": sha,
    }


def fetch(sha: str, *, root: Path = ROOT) -> dict[str, Any]:
    if not SHA_RE.match(sha):
        raise AssertionError("--sha must be a full 40-character lowercase commit SHA")
    commit = _gh_json(f"repos/{REPO}/commits/{sha}")
    if commit.get("sha") != sha:
        raise AssertionError(f"commit {sha} not found in {REPO}")
    tree = _gh_json(f"repos/{REPO}/git/trees/{sha}?recursive=1")
    if tree.get("truncated"):
        raise AssertionError("git tree listing is truncated; refusing a partial scope")
    entries = scope_paths(tree.get("tree", []))

    captured_at = _utc_now()
    records = [_record_for(sha, entry, captured_at) for entry in entries]
    month = captured_at[:7]
    out_path = root / "data" / "archives" / GROUP / f"{month}.jsonl"

    merged: dict[str, dict[str, Any]] = {}
    if out_path.is_file():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                merged[rec["artifact_path"]] = rec
    for rec in records:
        existing = merged.get(rec["artifact_path"])
        if existing is None:
            merged[rec["artifact_path"]] = rec
        elif existing["artifact_sha256"] != rec["artifact_sha256"]:
            raise AssertionError(f"archive hash conflict for {rec['artifact_path']}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    body = "".join(json.dumps(merged[key], ensure_ascii=False, sort_keys=True) + "\n" for key in sorted(merged))
    out_path.write_bytes(body.encode("utf-8"))

    jsonl_rel = out_path.relative_to(root).as_posix()
    fragment = {
        "schema_version": SCHEMA_VERSION,
        "sources": {
            SOURCE_ID: {
                "enabled": True,
                "adapter": "pinned_repository_artifact_archive",
                "primary_source": "BLS files in KAFKA2306/econalert data/official, read through the GitHub API at one pinned commit",
                "source_repository": REPO,
                "source_commit_sha": sha,
                "source_scope": "data/official/bls-*.json and data/official/bls-productivity-current/*.json",
                "file_count": EXPECTED_FILE_COUNT,
                "archive_jsonl": jsonl_rel,
                "archive_jsonl_sha256": _sha256_bytes(out_path.read_bytes()),
                "archive_record_count": len(merged),
                "snapshot_required_provenance": [
                    "source_repository",
                    "source_commit_sha",
                    "source_path",
                    "captured_at",
                ],
                "revision_pinning_rule": "Pinned to one commit SHA. A new producer commit is a new archive month or a new pinned entry; accepted records are never overwritten.",
                "retry_policy": "Fail closed on API errors, git blob id mismatch, invalid UTF-8 JSON, or a file count other than 24.",
                "rate_limit_policy": "Fetch the pinned raw contents once per run; do not refetch unchanged commits.",
                "schema_expectations": "Each record is a verbatim BLS JSON file identified by source_path and artifact_sha256.",
                "failure_mode": "fail-closed",
            }
        },
    }
    FRAGMENT_PATH.write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"sha": sha, "files": len(records), "archive_jsonl": jsonl_rel, "records_in_archive": len(merged)}


def verify(root: Path = ROOT) -> dict[str, Any]:
    fragment_path = root / "data" / "input_ledger" / "source_registry.d" / "econalert_bls_archive.json"
    fragment = json.loads(fragment_path.read_text(encoding="utf-8"))
    if fragment.get("schema_version") != SCHEMA_VERSION:
        raise AssertionError("registry fragment schema mismatch")
    cfg = fragment["sources"][SOURCE_ID]
    if cfg.get("file_count") != EXPECTED_FILE_COUNT:
        raise AssertionError(f"registry file_count {cfg.get('file_count')} != {EXPECTED_FILE_COUNT}")
    if not SHA_RE.match(str(cfg.get("source_commit_sha", ""))):
        raise AssertionError("registry source_commit_sha is not a pinned full SHA")

    jsonl_path = root / cfg["archive_jsonl"]
    raw = jsonl_path.read_bytes()
    if _sha256_bytes(raw) != cfg["archive_jsonl_sha256"]:
        raise AssertionError("archive JSONL sha256 does not match the registry entry")

    records = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    if len(records) != EXPECTED_FILE_COUNT:
        raise AssertionError(f"archive has {len(records)} records, expected {EXPECTED_FILE_COUNT}")
    if len(records) != cfg.get("archive_record_count"):
        raise AssertionError("archive record count does not match the registry entry")

    seen: set[str] = set()
    top_level = 0
    nested = 0
    for rec in records:
        missing = REQUIRED_RECORD_KEYS - rec.keys()
        if missing:
            raise AssertionError(f"record missing keys {sorted(missing)}: {rec.get('artifact_path')}")
        path = rec["artifact_path"]
        if path in seen:
            raise AssertionError(f"duplicate artifact_path: {path}")
        seen.add(path)
        if rec["source_repo"] != REPO or rec["source_sha"] != cfg["source_commit_sha"]:
            raise AssertionError(f"provenance mismatch: {path}")
        if not path.startswith(f"econalert/{cfg['source_commit_sha']}/"):
            raise AssertionError(f"artifact_path does not carry the pinned SHA: {path}")
        if not SCOPE_RE.match(rec["source_path"]):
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

    if top_level != EXPECTED_TOP_LEVEL or nested != EXPECTED_PRODUCTIVITY_CURRENT:
        raise AssertionError(
            f"scope split {top_level}/{nested} != {EXPECTED_TOP_LEVEL}/{EXPECTED_PRODUCTIVITY_CURRENT}"
        )
    return {
        "source_commit_sha": cfg["source_commit_sha"],
        "archive_jsonl": cfg["archive_jsonl"],
        "archive_jsonl_sha256": cfg["archive_jsonl_sha256"],
        "records": len(records),
        "expected_file_count": EXPECTED_FILE_COUNT,
        "records_sha256_verified": len(records),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    fetch_parser = sub.add_parser("fetch", help="read pinned files through the GitHub API and write the archive")
    fetch_parser.add_argument("--sha", required=True, help="pinned econalert commit SHA (40 hex characters)")
    sub.add_parser("verify", help="verify the committed archive against the pinned registry fragment")
    args = parser.parse_args(argv)
    try:
        result = fetch(args.sha) if args.command == "fetch" else verify()
    except AssertionError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
