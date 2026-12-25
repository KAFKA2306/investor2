#!/usr/bin/env python3
"""Lossless monthly JSONL archiver for high-volume snapshot JSON directories.

Preserves exact UTF-8 bytes, artifact_path, artifact_sha256, and record_count
so every archived snapshot can be verified and restored byte-for-byte.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_ROOT = ROOT / "data" / "archives"

# Target snapshot directories: (archive_group, relative_dir_prefix)
TARGET_GROUPS = [
    ("ark-big-ideas", "data/ark-big-ideas/snapshots"),
    ("factset_insight", "data/snapshots/factset_insight"),
    ("us_treasury", "data/snapshots/us_treasury"),
]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _infer_record_count_from_text(text: str) -> int:
    value = json.loads(text)
    if isinstance(value, list):
        return len(value)
    if isinstance(value, dict) and isinstance(value.get("records"), list):
        return len(value["records"])
    return 1


def _month_bucket(rel_path: str, catalog_dates: dict[str, str]) -> str:
    observed = catalog_dates.get(rel_path, "")
    if len(observed) >= 7 and observed[4] == "-":
        return observed[:7]
    return "undated"


def load_archive_index(root: Path = ROOT) -> dict[str, dict[str, Any]]:
    """Load index of archived snapshots keyed by artifact_path."""
    index: dict[str, dict[str, Any]] = {}
    archive_dir = root / "data" / "archives"
    if not archive_dir.is_dir():
        return index
    for jsonl_path in sorted(archive_dir.rglob("*.jsonl")):
        with jsonl_path.open(encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                rec = json.loads(line)
                art_path = rec.get("artifact_path")
                if isinstance(art_path, str):
                    index[art_path] = rec
    return index


def verify_and_compact(
    root: Path = ROOT,
    *,
    delete_originals: bool = False,
    include_untracked: bool = False,
) -> dict[str, Any]:
    catalog_path = root / "data" / "input_ledger" / "snapshot_catalog.ndjson"
    catalog_dates: dict[str, str] = {}
    if catalog_path.is_file():
        with catalog_path.open(encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                entry = json.loads(line)
                catalog_dates[entry["artifact_path"]] = str(entry.get("observed_at", ""))

    # Load existing archive entries so re-runs are idempotent
    existing_index = load_archive_index(root)
    new_buckets: dict[tuple[str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    total_files = 0
    original_hashes: dict[str, str] = {}
    files_to_remove: list[str] = []

    for group, rel_prefix in TARGET_GROUPS:
        tracked = set(
            subprocess.check_output(["git", "ls-files", rel_prefix], text=True, cwd=str(root)).splitlines()
        )
        candidates = set(tracked)
        if include_untracked:
            prefix_dir = root / rel_prefix
            if prefix_dir.is_dir():
                for p in prefix_dir.rglob("*.json"):
                    candidates.add(p.relative_to(root).as_posix())
        for rel_path in sorted(candidates):
            if not rel_path.endswith(".json"):
                continue
            full_path = root / rel_path
            if not full_path.is_file():
                continue
            raw_bytes = full_path.read_bytes()
            sha = _sha256_bytes(raw_bytes)
            text = raw_bytes.decode("utf-8")
            rec_count = _infer_record_count_from_text(text)
            month = _month_bucket(rel_path, catalog_dates)

            original_hashes[rel_path] = sha
            total_files += 1
            files_to_remove.append(rel_path)

            if rel_path in existing_index:
                if existing_index[rel_path]["artifact_sha256"] != sha:
                    raise AssertionError(f"Archive hash conflict for {rel_path}")
                continue

            new_buckets[(group, month)][rel_path] = {
                "artifact_path": rel_path,
                "artifact_sha256": sha,
                "record_count": rec_count,
                "content_utf8": text,
            }

    # Write new/updated monthly JSONL files
    archive_files_written: list[str] = []
    for (group, month), records in sorted(new_buckets.items()):
        out_path = root / "data" / "archives" / group / f"{month}.jsonl"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        merged: dict[str, dict[str, Any]] = {}
        if out_path.is_file():
            with out_path.open(encoding="utf-8") as handle:
                for line in handle:
                    if not line.strip():
                        continue
                    rec = json.loads(line)
                    merged[rec["artifact_path"]] = rec
        merged.update(records)
        with out_path.open("w", encoding="utf-8", newline="\n") as handle:
            for path_key in sorted(merged):
                handle.write(json.dumps(merged[path_key], ensure_ascii=False, sort_keys=True) + "\n")
        archive_files_written.append(out_path.relative_to(root).as_posix())

    # Full byte-for-byte SHA-256 verification against the written archives
    reloaded = load_archive_index(root)
    verified = 0
    mismatches = 0
    for rel_path, expected_sha in original_hashes.items():
        rec = reloaded.get(rel_path)
        if rec is None:
            mismatches += 1
            continue
        restored_bytes = rec["content_utf8"].encode("utf-8")
        if _sha256_bytes(restored_bytes) != expected_sha:
            mismatches += 1
        else:
            verified += 1

    if mismatches != 0:
        raise AssertionError(f"SHA-256 verification failed: {mismatches} mismatches out of {total_files}")

    if delete_originals and files_to_remove:
        tracked_now = set(subprocess.check_output(["git", "ls-files"], text=True, cwd=str(root)).splitlines())
        tracked_rm = [p for p in files_to_remove if p in tracked_now]
        untracked_rm = [p for p in files_to_remove if p not in tracked_now]
        for i in range(0, len(tracked_rm), 200):
            subprocess.check_call(["git", "rm", "-q"] + tracked_rm[i : i + 200], cwd=str(root))
        for p in untracked_rm:
            (root / p).unlink(missing_ok=True)

    return {
        "total_files": total_files,
        "verified": verified,
        "mismatches": mismatches,
        "archive_files_written": len(archive_files_written),
        "deleted": len(files_to_remove) if delete_originals else 0,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--delete-originals", action="store_true")
    parser.add_argument("--include-untracked", action="store_true")
    args = parser.parse_args()
    result = verify_and_compact(
        ROOT,
        delete_originals=args.delete_originals,
        include_untracked=args.include_untracked,
    )
    print(json.dumps(result, indent=2))
