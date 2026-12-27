#!/usr/bin/env python3
"""Generate docs/ledger/repo-disposition.md from the repo_disposition section of ontology/project.yaml.

The schema is the single source of truth. This script validates each row (required fields,
allowed dispositions, evidence ids, usage wording, table row counts) and refuses to render any
text that looks like a personal value. Do not edit docs/ledger/repo-disposition.md by hand:
change ontology/project.yaml and regenerate.

Usage:
    python scripts/build_repo_disposition.py            # write docs/ledger/repo-disposition.md
    python scripts/build_repo_disposition.py --check    # fail if the generated file is stale
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY = ROOT / "ontology" / "project.yaml"
OUT = ROOT / "docs" / "ledger" / "repo-disposition.md"

REQUIRED_FIELDS = (
    "id",
    "table",
    "name",
    "prior_role",
    "disposition",
    "done",
    "evidence",
    "usage",
    "state",
    "remaining",
)
HISTORY_ONLY = "履歴の書き換えのみ"
NO_USAGE_HISTORY_ONLY = "該当なし（履歴の書き換えのみ）"
USAGE_PREFIXES = ("使用先: ", "不明", "未使用")
EVIDENCE_RE = re.compile(r"^(e\d+|Item \d+)$")

# Fail-closed guard: the public ledger must not carry personal values.
# Patterns cover e-mail addresses, drive-letter and home/user paths, and long hex strings (hashes).
PERSONAL_PATTERNS = {
    "email address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "drive-letter path": re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]"),
    "home or user path": re.compile(r"(?<![A-Za-z0-9])/(home|Users)/"),
    "hex hash": re.compile(r"(?<![0-9a-fA-F])[0-9a-f]{32,}(?![0-9a-fA-F])"),
}


class DispositionError(AssertionError):
    """Raised when the repo_disposition schema is incomplete, inconsistent, or unsafe to publish."""


def load_section(path: Path = ONTOLOGY) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    section = data.get("repo_disposition") if isinstance(data, dict) else None
    if not isinstance(section, dict) or not isinstance(section.get("rows"), list):
        raise DispositionError("ontology/project.yaml must contain repo_disposition.rows")
    return section


def check_privacy(text: str, where: str) -> None:
    for label, pattern in PERSONAL_PATTERNS.items():
        count = len(pattern.findall(text))
        if count:
            # report the kind and the count only; never echo the matched value
            raise DispositionError(f"{where}: {count} possible {label}(s); remove the personal value")


def validate(section: dict[str, Any]) -> None:
    dispositions = set(section.get("dispositions") or [])
    if not dispositions:
        raise DispositionError("repo_disposition.dispositions must list the allowed values")
    tables = {str(t["id"]): int(t["rows"]) for t in section.get("tables") or []}
    if not tables:
        raise DispositionError("repo_disposition.tables must define A, B and C")
    rows = section["rows"]
    ids = [str(row.get("id", "")) for row in rows]
    if len(ids) != len(set(ids)):
        raise DispositionError("duplicate repo_disposition row id")
    counts = {table: 0 for table in tables}
    for row in rows:
        rid = str(row.get("id", "?"))
        for field in REQUIRED_FIELDS:
            value = row.get(field)
            if value in (None, "", []):
                raise DispositionError(f"{rid}: missing field {field}")
        table = str(row["table"])
        if table not in tables:
            raise DispositionError(f"{rid}: unknown table {table!r}")
        counts[table] += 1
        if row["disposition"] not in dispositions:
            raise DispositionError(f"{rid}: disposition {row['disposition']!r} is not allowed")
        evidence = row["evidence"]
        if not isinstance(evidence, list) or not evidence:
            raise DispositionError(f"{rid}: evidence must be a non-empty list")
        for item in evidence:
            if not EVIDENCE_RE.match(str(item)):
                raise DispositionError(f"{rid}: evidence id {item!r} is not an e-number or Item number")
        usage = str(row["usage"])
        if not (usage.startswith(USAGE_PREFIXES) or usage == NO_USAGE_HISTORY_ONLY):
            raise DispositionError(
                f"{rid}: usage must start with 使用先: 不明 or 未使用, or be {NO_USAGE_HISTORY_ONLY}"
            )
        if row["disposition"] == HISTORY_ONLY and usage != NO_USAGE_HISTORY_ONLY:
            raise DispositionError(f"{rid}: a history-rewrite-only row must use {NO_USAGE_HISTORY_ONLY}")
    for table, expected in tables.items():
        if counts[table] != expected:
            raise DispositionError(f"table {table}: {counts[table]} rows, schema says {expected}")


def _cell(value: Any) -> str:
    text = " ".join(str(value).split())
    return text.replace("|", "\\|")


def render(section: dict[str, Any]) -> str:
    lines = [
        "<!-- 生成物。手で編集しない。ontology/project.yaml の repo_disposition を直し、`task ontology:map` で再生成する。 -->",
        "",
        "# リポの処分の台帳",
        "",
        "investor2 の旧リポ・旧フォルダ・派生データについて、処分（残す・統合・アーカイブ・非公開化・履歴の書き換えのみ・削除・判断待ち）、根拠（e 番号）、実施分、使用先、現在の状態、残りの対応を示す。",
        "各項目の正本は `ontology/project.yaml` の `repo_disposition`。「不明」は未確認、「未使用」は使われていないと確認できたものだけ。",
        "",
        f"スキーマの確認時点: {section['as_of']}。根拠: {section['basis']}。",
        "",
        "個人の値は含めない（名前、アドレス、ハッシュ、ユーザー名を含むパス、非公開の置き場の内容、口座や取引の値、鍵の値）。",
        "",
        "## 決定（Item 458）",
        "",
    ]
    for decision in section.get("decisions") or []:
        lines.append(f"{decision['id']}. {decision['text']}")
    lines += ["", "## 補足", ""]
    for note in section.get("notes") or []:
        lines.append(f"- {note}")
    columns = ["名前", "以前の役割", "処分", "根拠", "実施分", "使用先", "現在の状態", "残りの対応"]
    for table in section["tables"]:
        table_id = str(table["id"])
        lines += [
            "",
            f"## 表 {table_id}: {table['title']}",
            "",
            "| " + " | ".join(columns) + " |",
            "| " + " | ".join(["---"] * len(columns)) + " |",
        ]
        for row in section["rows"]:
            if str(row["table"]) != table_id:
                continue
            lines.append(
                "| "
                + " | ".join(
                    _cell(value)
                    for value in (
                        row["name"],
                        row["prior_role"],
                        row["disposition"],
                        "、".join(str(e) for e in row["evidence"]),
                        row["done"],
                        row["usage"],
                        row["state"],
                        row["remaining"],
                    )
                )
                + " |"
            )
    lines.append("")
    return "\n".join(lines)


def build(path: Path = ONTOLOGY) -> str:
    section = load_section(path)
    validate(section)
    text = render(section)
    check_privacy(text, "docs/ledger/repo-disposition.md")
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    text = build()
    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print("docs/ledger/repo-disposition.md is stale; run task ontology:map", file=sys.stderr)
            return 1
        print("docs/ledger/repo-disposition.md is up to date")
        return 0
    OUT.write_bytes(text.encode("utf-8"))  # bytes, not text: keeps LF on every platform
    print("wrote docs/ledger/repo-disposition.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
