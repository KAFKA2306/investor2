#!/usr/bin/env python3
"""Pinned monthly JSONL archives of official files from read-only producer repositories.

Producers: KAFKA2306/econalert (groups bls, fred, us-profit-distribution, world-bank) and
KAFKA2306/uranium (group pris, IAEA PRIS reactor files). Each group's files are read through the
GitHub API at one commit SHA (never cloned), their exact bytes are checked against the git blob ids
of that commit, and each file is stored as one JSONL record (artifact_path, artifact_sha256,
record_count, content_utf8) plus source provenance, in the shape of ``scripts/snapshot_archive.py``.
One group is one archive under ``data/archives/<prefix>-<name>/`` with one pinned registry fragment.

Month rules:
  captured  one JSONL file named for the UTC year-month of the run's captured_at (econalert groups).
  folder    one JSONL file per YYYY-MM of the <YYYY-MM-DD> folder in each source path (pris).

Commands:
  fetch --group <name> --sha <40-hex>   read the group's pinned files and (re)write its monthly
                                        JSONL and registry fragment
  verify [--group <name>] [--source | --source-clone DIR]
                                        offline check of the committed JSONL against the registry
                                        fragment (fail closed). --source also re-reads every file
                                        at the pinned SHA through the GitHub API; --source-clone
                                        reads them from a local clone containing that SHA. Both
                                        compare the blob id, sha256, record_count and content bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ECONALERT_REPO = "KAFKA2306/econalert"
SCHEMA_VERSION = "investor2.input-source-registry.v1"
REGISTRY_DIR = Path("data/input_ledger/source_registry.d")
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
    month_rule: str = "captured"  # "captured" or "folder" (see the module docstring)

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
    if _clone_git(clone, "cat-file", "-t", sha).strip() != b"commit":
        raise AssertionError(f"{sha} is not a commit in {clone}")
    listing = _clone_git(clone, "ls-tree", "-r", "-z", "--full-tree", sha, "data/official")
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


def _record_for(group: Group, sha: str, entry: dict[str, Any], captured_at: str) -> dict[str, Any]:
    source_path = entry["path"]
    raw = _read_source(group.repo, sha, source_path)
    if _git_blob_sha(raw) != entry["sha"]:
        raise AssertionError(f"git blob id mismatch at {sha}:{source_path}")
    try:
        text = raw.decode("utf-8")
        record_count = _infer_record_count_from_text(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssertionError(f"not valid UTF-8 JSON: {source_path}: {exc}") from exc
    return {
        "artifact_path": f"{group.prefix}/{sha}/{source_path}",
        "artifact_sha256": _sha256_bytes(raw),
        "captured_at": captured_at,
        "content_utf8": text,
        "record_count": record_count,
        "source_path": source_path,
        "source_repo": group.repo,
        "source_sha": sha,
    }


def _merge_existing(out_path: Path, records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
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
    return merged


def _listed_archive_files(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """The monthly JSONL files a fragment lists: one entry (captured) or the archive_jsonl_files list (folder)."""
    if "archive_jsonl_files" in cfg:
        return list(cfg["archive_jsonl_files"])
    return [
        {
            "path": cfg["archive_jsonl"],
            "sha256": cfg["archive_jsonl_sha256"],
            "record_count": cfg["archive_record_count"],
        }
    ]


def _fragment_for(
    group: Group,
    sha: str,
    archive_files: list[dict[str, Any]],
    artifacts: list[dict[str, Any]],
    total: int,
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
    if group.month_rule == "captured":
        cfg["archive_jsonl"] = archive_files[0]["path"]
        cfg["archive_jsonl_sha256"] = archive_files[0]["sha256"]
        cfg["archive_record_count"] = total
    else:
        cfg["archive_directory"] = group.archive_dir_rel.as_posix()
        cfg["archive_jsonl_files"] = archive_files
        cfg["archive_record_count"] = total
        cfg["artifacts"] = sorted(artifacts, key=lambda a: a["source_path"])
        cfg["month_rule"] = "archive month is the YYYY-MM of the <YYYY-MM-DD> folder in each source_path"
    cfg.update(
        {
            "snapshot_required_provenance": [
                "source_repository",
                "source_commit_sha",
                "source_path",
                "captured_at",
            ],
            "revision_pinning_rule": "Pinned to one commit SHA. A new producer commit is a new archive month or a new pinned entry; accepted records are never overwritten.",
            "retry_policy": f"Fail closed on API errors, git blob id mismatch, invalid UTF-8 JSON, or a file count other than {group.expected_file_count}.",
            "rate_limit_policy": "Fetch the pinned raw contents once per run; do not refetch unchanged commits.",
            "schema_expectations": "Each record is a verbatim JSON file identified by source_path and artifact_sha256.",
            "failure_mode": "fail-closed",
        }
    )
    return {"schema_version": SCHEMA_VERSION, "sources": {group.source_id: cfg}}


def fetch(group: Group, sha: str) -> dict[str, Any]:
    if not SHA_RE.match(sha):
        raise AssertionError("--sha must be a full 40-character lowercase commit SHA")
    commit = _gh_json(f"repos/{group.repo}/commits/{sha}")
    if commit.get("sha") != sha:
        raise AssertionError(f"commit {sha} not found in {group.repo}")
    entries = scope_paths(group, _tree_blobs(group.repo, sha))

    captured_at = _utc_now()
    by_month: dict[str, list[dict[str, Any]]] = {}
    for entry in entries:
        record = _record_for(group, sha, entry, captured_at)
        by_month.setdefault(_archive_month(group, record["source_path"], captured_at), []).append(record)

    archive_files: list[dict[str, Any]] = []
    artifacts: list[dict[str, Any]] = []
    for month in sorted(by_month):
        out_path = group.archive_dir / f"{month}.jsonl"
        merged = _merge_existing(out_path, by_month[month])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        body = "".join(json.dumps(merged[key], ensure_ascii=False, sort_keys=True) + "\n" for key in sorted(merged))
        out_path.write_bytes(body.encode("utf-8"))
        archive_files.append(
            {
                "path": out_path.relative_to(ROOT).as_posix(),
                "month": month,
                "record_count": len(merged),
                "sha256": _sha256_bytes(out_path.read_bytes()),
            }
        )
        artifacts.extend(
            {
                "source_path": r["source_path"],
                "artifact_sha256": r["artifact_sha256"],
                "record_count": r["record_count"],
                "archive_month": month,
            }
            for r in merged.values()
        )

    total = sum(f["record_count"] for f in archive_files)
    fragment = _fragment_for(group, sha, archive_files, artifacts, total)
    group.fragment_path.write_text(json.dumps(fragment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "group": group.name,
        "sha": sha,
        "files": len(entries),
        "archive_jsonl_files": [f["path"] for f in archive_files],
        "records_in_archive": total,
    }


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

    parsed: list[tuple[dict[str, Any], list[dict[str, Any]]]] = []
    for info in listed:
        raw = (root / info["path"]).read_bytes()
        if _sha256_bytes(raw) != info["sha256"]:
            raise AssertionError("archive JSONL sha256 does not match the registry entry")
        parsed.append((info, [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]))

    total = sum(len(recs) for _, recs in parsed)
    if total != group.expected_file_count:
        raise AssertionError(f"archive has {total} records, expected {group.expected_file_count}")
    if total != cfg.get("archive_record_count"):
        raise AssertionError("archive record count does not match the registry entry")
    for info, recs in parsed:
        if len(recs) != info["record_count"]:
            raise AssertionError(f"{info['path']} has {len(recs)} records, registry says {info['record_count']}")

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

    records = [rec for _, recs in parsed for rec in recs]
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

    source_checked = 0
    if source or source_clone is not None:
        source_checked = _check_against_source(group, cfg, records, source_clone)

    return {
        "group": group.name,
        "source_commit_sha": cfg["source_commit_sha"],
        "archive_jsonl_files": [info["path"] for info, _ in parsed],
        "records": len(records),
        "expected_file_count": group.expected_file_count,
        "records_sha256_verified": len(records),
        "source_files_compared": source_checked,
    }


def _check_against_source(
    group: Group, cfg: dict[str, Any], records: list[dict[str, Any]], clone: Path | None = None
) -> int:
    sha = cfg["source_commit_sha"]
    if clone is None:
        tree = _tree_blobs(group.repo, sha)

        def read(path: str) -> bytes:
            return _read_source(group.repo, sha, path)
    else:
        tree = _clone_tree_blobs(clone, sha)

        def read(path: str) -> bytes:
            return _clone_read_source(clone, sha, path)

    blobs = {e["path"]: e["sha"] for e in scope_paths(group, tree)}
    archived = {rec["source_path"] for rec in records}
    if set(blobs) != archived:
        missing = sorted(set(blobs) - archived)
        extra = sorted(archived - set(blobs))
        raise AssertionError(
            f"{group.name}: archive does not cover the source scope at {sha}: missing={len(missing)} extra={len(extra)}"
        )
    for rec in records:
        source_path = rec["source_path"]
        raw = read(source_path)
        if _git_blob_sha(raw) != blobs[source_path]:
            raise AssertionError(f"source blob id differs from the archive pin: {source_path}")
        if _sha256_bytes(raw) != rec["artifact_sha256"]:
            raise AssertionError(f"source sha256 differs from the archive: {source_path}")
        if rec["content_utf8"].encode("utf-8") != raw:
            raise AssertionError(f"content_utf8 does not round-trip to the source bytes: {source_path}")
        if _infer_record_count_from_text(raw.decode("utf-8")) != rec["record_count"]:
            raise AssertionError(f"source record_count differs from the archive: {source_path}")
    return len(records)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    fetch_parser = sub.add_parser(
        "fetch", help="read a group's pinned files through the GitHub API and write its archive"
    )
    fetch_parser.add_argument("--group", required=True, choices=sorted(GROUPS))
    fetch_parser.add_argument("--sha", required=True, help="pinned producer commit SHA (40 hex characters)")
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
    args = parser.parse_args(argv)
    try:
        if args.command == "fetch":
            result: Any = fetch(GROUPS[args.group], args.sha)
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
