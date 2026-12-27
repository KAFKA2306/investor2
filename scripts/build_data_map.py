#!/usr/bin/env python3
"""Generate docs/ledger/data-map.md from the data_map section of ontology/project.yaml.

The schema is the single source of truth. This script validates each area against the
repository (paths, workflow files, Taskfile tasks, cron literals) and renders a generated view.
Do not edit docs/ledger/data-map.md by hand: change ontology/project.yaml and regenerate.

Usage:
    python scripts/build_data_map.py            # write docs/ledger/data-map.md
    python scripts/build_data_map.py --check    # fail if the generated file is stale

Private map (personal rows; never committed, never run in CI):
    INVESTOR2_PRIVATE_ROOT=<private-root> python scripts/build_data_map.py --private
    reads <private-root>/data-map-private.yaml and writes <private-root>/data-map-private.md.
    The private root must lie outside this repository; the script refuses otherwise.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY = ROOT / "ontology" / "project.yaml"
WORKFLOWS = ROOT / ".github" / "workflows"
TASKFILE = ROOT / "Taskfile.yml"
OUT = ROOT / "docs" / "ledger" / "data-map.md"
PRIVATE_ENV = "INVESTOR2_PRIVATE_ROOT"
PRIVATE_SOURCE = "data-map-private.yaml"
PRIVATE_OUT = "data-map-private.md"

KINDS = {"repo", "local", "external", "private"}
UNKNOWN = "不明"
DAYS = ["日", "月", "火", "水", "木", "金", "土"]
CRON_RE = re.compile(r"^\S+ \S+ \* \* (\*|\d(-\d)?)$")
GH_RUN_RE = re.compile(r"^gh workflow run (\S+)$")
TASK_RE = re.compile(r"^task (\S+)")


class DataMapError(AssertionError):
    """Raised when the data_map schema disagrees with the repository."""


def load_areas(path: Path = ONTOLOGY) -> tuple[str, list[dict[str, Any]]]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    section = data.get("data_map") if isinstance(data, dict) else None
    if not isinstance(section, dict) or not isinstance(section.get("areas"), list):
        raise DataMapError("ontology/project.yaml must contain data_map.areas")
    return str(section["as_of"]), section["areas"]


def private_root_from_env(environ: dict[str, str] | None = None) -> Path:
    """Return the private root named by INVESTOR2_PRIVATE_ROOT, refusing any path inside this repository."""
    value = (os.environ if environ is None else environ).get(PRIVATE_ENV, "").strip()
    if not value:
        raise DataMapError(f"--private needs the {PRIVATE_ENV} environment variable")
    root = Path(value).resolve()
    if root == ROOT or ROOT in root.parents:
        raise DataMapError(f"{PRIVATE_ENV} must point outside this repository")
    if not root.is_dir():
        raise DataMapError(f"{PRIVATE_ENV} is not a directory")
    return root


def load_private_areas(root: Path) -> tuple[str, list[dict[str, Any]]]:
    source = root / PRIVATE_SOURCE
    if not source.is_file():
        raise DataMapError(f"private source is missing: {PRIVATE_SOURCE}")
    data = yaml.safe_load(source.read_text(encoding="utf-8"))
    section = data.get("data_map_private") if isinstance(data, dict) else None
    if not isinstance(section, dict) or not isinstance(section.get("areas"), list):
        raise DataMapError(f"{PRIVATE_SOURCE} must contain data_map_private.areas")
    return str(section["as_of"]), section["areas"]


def load_tasks(path: Path = TASKFILE) -> set[str]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return set((data.get("tasks") or {}).keys())


def cron_to_text(cron: str) -> tuple[str, str]:
    """Return (UTC text, JST text) for a 5-field cron whose day field is *, n, or a-b."""
    minute, hour, _, _, dow = cron.split()
    m, h = int(minute), int(hour)
    jst_h = (h + 9) % 24
    shift = 1 if h + 9 >= 24 else 0
    if dow == "*":
        days_utc = days_jst = "毎日"
    else:
        if "-" in dow:
            lo, hi = (int(x) for x in dow.split("-"))
        else:
            lo = hi = int(dow)
        days_utc = _day_range(lo, hi)
        days_jst = _day_range((lo + shift) % 7, (hi + shift) % 7)
    utc = f"{h:02d}:{m:02d} UTC（{days_utc}）"
    jst = f"{jst_h:02d}:{m:02d} JST（{days_jst}）"
    return utc, jst


def _day_range(lo: int, hi: int) -> str:
    if lo == hi:
        return DAYS[lo] + "曜"
    return f"{DAYS[lo]}〜{DAYS[hi]}"


def validate(
    areas: list[dict[str, Any]],
    *,
    root: Path = ROOT,
    workflows: Path = WORKFLOWS,
    tasks: set[str] | None = None,
) -> None:
    tasks = load_tasks() if tasks is None else tasks
    ids = [area["id"] for area in areas]
    if len(ids) != len(set(ids)):
        raise DataMapError("duplicate data_map area id")
    for area in areas:
        aid = area["id"]
        loc = area.get("location") or {}
        kind = loc.get("kind")
        if kind not in KINDS:
            raise DataMapError(f"{aid}: unknown location kind {kind!r}")
        if kind == "repo" and not area.get("generated"):
            path = loc.get("path", "")
            if not (root / path).exists():
                raise DataMapError(f"{aid}: repo path does not exist: {path}")
        for updater in area.get("updater") or []:
            if updater in {"manual", UNKNOWN}:
                continue
            if updater.endswith(".yml"):
                if not (workflows / updater).is_file():
                    raise DataMapError(f"{aid}: updater workflow not found: {updater}")
            elif "/" in updater:
                if not (root / updater).is_file():
                    raise DataMapError(f"{aid}: updater script not found: {updater}")
            elif updater.startswith("task "):
                name = TASK_RE.match(updater)
                if not name or name.group(1) not in tasks:
                    raise DataMapError(f"{aid}: updater task not in Taskfile: {updater}")
            else:
                raise DataMapError(f"{aid}: unrecognised updater: {updater}")
        cron = area.get("schedule")
        if cron is not None:
            if not CRON_RE.match(cron):
                raise DataMapError(f"{aid}: unsupported cron form: {cron}")
            files = [
                (workflows / u).read_text(encoding="utf-8")
                for u in (area.get("updater") or [])
                if u.endswith(".yml") and (workflows / u).is_file()
            ]
            if not any(cron in text for text in files):
                raise DataMapError(f"{aid}: schedule {cron} is not in any listed updater workflow")
        rebuild = area.get("rebuild") or UNKNOWN
        task = TASK_RE.match(rebuild)
        if task and task.group(1) not in tasks:
            raise DataMapError(f"{aid}: rebuild task not in Taskfile: {rebuild}")
        gh = GH_RUN_RE.match(rebuild)
        if gh and not (workflows / gh.group(1)).is_file():
            raise DataMapError(f"{aid}: rebuild workflow not found: {rebuild}")


def _schedule_cells(cron: str | None) -> str:
    if cron is None:
        return "定時なし"
    utc, jst = cron_to_text(cron)
    return f"{utc} / {jst}"


def _updater_cell(area: dict[str, Any]) -> str:
    items = area.get("updater") or [UNKNOWN]
    return "、".join(f"`{u}`" if u not in {"manual", UNKNOWN} else u for u in items)


def _location_cell(area: dict[str, Any]) -> str:
    loc = area["location"]
    kind = loc["kind"]
    if kind == "repo":
        return f"repo: `{loc['path']}`"
    if kind == "external":
        return loc.get("note", "外部")
    # local and private: show the logical name (or repo-relative path) only, never an absolute path
    if kind == "local":
        text = "ローカルのみ"
    else:
        text = "非公開・オーナー保管"
    target = loc.get("logical") or loc.get("path")
    if target:
        text += f": `{target}`"
    if loc.get("note"):
        text += f"（{loc['note']}）"
    return text


def render(as_of: str, areas: list[dict[str, Any]], *, private: bool = False) -> str:
    if private:
        header = [
            "<!-- 生成物。非公開。リポジトリの外に書き、コミットしない。手で編集しない。data-map-private.yaml を直し、task ontology:map:private で再生成する。 -->",
            "",
            "# 非公開のデータの地図",
            "",
            "個人データの領域ごとの、場所、保管、再構築手順を示す。内容と中身の一覧は含めない。",
            "正本は非公開の data-map-private.yaml。「不明」は未確認の項目。",
        ]
    else:
        header = [
            "<!-- 生成物。手で編集しない。ontology/project.yaml の data_map を直し、`task ontology:map` で再生成する。 -->",
            "",
            "# データの地図",
            "",
            "投資 repo（investor2）で扱うデータ領域ごとの、場所、更新者、更新経路、定時、出典、再構築手順を示す。",
            "各項目の正本は `ontology/project.yaml` の `data_map`。「不明」は未確認の項目で、確認するまで正本として扱わない。",
        ]
    lines = header + [
        f"スキーマの確認時点: {as_of}。時刻は cron の定時（UTC と JST）で、実際の最終実行時刻は含めない。",
        "",
        "| 領域 | 場所 | 更新者 | 更新経路 | 定時（UTC / JST） | 上流 source | 再構築 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for area in areas:
        if area.get("personal"):
            lines.append(
                f"| {area['title']} | {_location_cell(area)} | 非公開 | 非公開 | 非公開 | 非公開 | {area.get('rebuild') or UNKNOWN} |"
            )
            continue
        lines.append(
            "| {title} | {loc} | {upd} | {path} | {sched} | {src} | {rebuild} |".format(
                title=area["title"],
                loc=_location_cell(area),
                upd=_updater_cell(area),
                path=area.get("update_path") or UNKNOWN,
                sched=_schedule_cells(area.get("schedule")),
                src=area.get("source") or UNKNOWN,
                rebuild=f"`{area['rebuild']}`" if area.get("rebuild") not in (None, UNKNOWN) else UNKNOWN,
            )
        )
    notes = [a for a in areas if a.get("notes") and not a.get("personal")]
    if notes:
        lines += ["", "## 補足", ""]
        for area in notes:
            lines.append(f"- {area['title']}: {area['notes']}")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--private", action="store_true", help=f"write the private map to ${PRIVATE_ENV}")
    args = parser.parse_args(argv)
    if args.private:
        root = private_root_from_env()
        as_of, areas = load_private_areas(root)
        validate(areas)
        text = render(as_of, areas, private=True)
        out, label = root / PRIVATE_OUT, PRIVATE_OUT
        stale_hint = "private data map is stale; run task ontology:map:private"
    else:
        as_of, areas = load_areas()
        validate(areas)
        text = render(as_of, areas)
        out, label = OUT, OUT.relative_to(ROOT).as_posix()
        stale_hint = "docs/ledger/data-map.md is stale; run task ontology:map"
    if args.check:
        current = out.read_text(encoding="utf-8") if out.exists() else ""
        if current != text:
            print(stale_hint, file=sys.stderr)
            return 1
        print(f"{label} is up to date")
        return 0
    out.write_bytes(text.encode("utf-8"))  # bytes, not text: keeps LF on every platform
    print(f"wrote {label}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
