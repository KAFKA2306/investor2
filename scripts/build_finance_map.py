#!/usr/bin/env python3
"""Generate the finance map and dbt model map from the ontology schema.

The schema in ontology/project.yaml (finance_map) is the single source of truth.
This script validates that schema against the repository (dbt SQL files, seeds,
dbt sources, and the input source registry) and renders generated views.
Generated files must not be edited by hand; change the schema and regenerate.

Usage:
    python scripts/build_finance_map.py            # write generated/finance-map/
    python scripts/build_finance_map.py --check    # fail if generated files are stale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts.snapshot_store import SOURCE_KINDS, load_registry  # noqa: E402

ONTOLOGY = ROOT / "ontology" / "project.yaml"
DBT_ROOT = ROOT / "dbt" / "investor2"
DBT_MODELS = DBT_ROOT / "models"
DBT_SEEDS = DBT_ROOT / "seeds"
DBT_SOURCES = DBT_MODELS / "sources.yml"
REGISTRY_DIR = ROOT / "data" / "input_ledger" / "source_registry.d"
RETIRED_SEARCH_PATHS = [DBT_MODELS, DBT_SEEDS, DBT_SOURCES, ROOT / "Taskfile.yml"]
OUT_DIR = ROOT / "generated" / "finance-map"

REPO_ROLES = {"host", "producer", "consumer", "personal", "governance", "reference", "unclassified"}
LAYERS = ("staging", "intermediate", "marts")
REF_RE = re.compile(r"ref\(\s*'([^']+)'\s*\)")
SOURCE_RE = re.compile(r"source\(\s*'([^']+)'\s*,\s*'([^']+)'\s*\)")
STG_RE = re.compile(r"^stg_[a-z0-9_]+__[a-z0-9_]+$")
INT_RE = re.compile(r"^int_[a-z0-9_]+$")


class MapError(AssertionError):
    """Raised when the ontology schema disagrees with the repository."""


def load_map(path: Path = ONTOLOGY) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("finance_map"), dict):
        raise MapError("ontology/project.yaml must contain a finance_map object")
    return data["finance_map"]


def sql_dependencies(sql: str) -> set[str]:
    deps = {f"ref:{name}" for name in REF_RE.findall(sql)}
    deps.update(f"source:{src}.{table}" for src, table in SOURCE_RE.findall(sql))
    return deps


def discover_models(root: Path = DBT_MODELS) -> dict[str, tuple[str, Path]]:
    found: dict[str, tuple[str, Path]] = {}
    for path in sorted(root.rglob("*.sql")):
        name = path.stem
        if name in found:
            raise MapError(f"duplicate dbt model name: {name}")
        found[name] = (path.relative_to(root).parts[0], path)
    return found


def discover_seeds(root: Path = DBT_SEEDS) -> set[str]:
    return {path.stem for path in root.glob("*.csv")}


def discover_sources(path: Path = DBT_SOURCES) -> set[str]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    found: set[str] = set()
    for source in data.get("sources", []):
        for table in source.get("tables", []):
            found.add(f"source:{source['name']}.{table['name']}")
    return found


def _check_naming(name: str, layer: str, naming: str) -> None:
    if naming == "canonical":
        if layer == "staging" and not STG_RE.match(name):
            raise MapError(f"staging model must be stg_<source>__<object>: {name}")
        if layer == "intermediate" and not INT_RE.match(name):
            raise MapError(f"intermediate model must start with int_: {name}")
        if layer == "marts" and name.startswith("mart_"):
            raise MapError(f"canonical mart must not use the mart_ prefix: {name}")
    elif naming == "legacy_untouched":
        if layer != "marts" or not name.startswith("mart_"):
            raise MapError(f"legacy_untouched is only for untouched mart_ models: {name}")
    else:
        raise MapError(f"unknown naming status for {name}: {naming}")


def validate(
    fmap: dict[str, Any],
    *,
    models_root: Path = DBT_MODELS,
    seeds_root: Path = DBT_SEEDS,
    sources_path: Path = DBT_SOURCES,
    registry_dir: Path = REGISTRY_DIR,
    search_paths: list[Path] | None = None,
) -> None:
    # Repository roles
    repos = fmap.get("repositories", [])
    ids = [repo["id"] for repo in repos]
    if len(ids) != len(set(ids)):
        raise MapError("duplicate repository id in finance_map.repositories")
    for repo in repos:
        if repo.get("role") not in REPO_ROLES:
            raise MapError(f"unknown role for {repo['id']}: {repo.get('role')}")

    # Repository dispositions: a done step must name its date and where the result is used
    dispositions = fmap["repository_dispositions"]["items"]
    disposition_ids = [item["id"] for item in dispositions]
    if len(disposition_ids) != len(set(disposition_ids)):
        raise MapError("duplicate id in finance_map.repository_dispositions.items")
    for item in dispositions:
        if not item.get("parts"):
            raise MapError(f"disposition {item['id']} has no parts")
        for part in item["parts"]:
            status = part.get("status")
            if status == "done" and not (part.get("executed_on") and part.get("used_in")):
                raise MapError(f"done step of {item['id']} needs executed_on and used_in: {part.get('step')}")
            if status == "pending" and part.get("executed_on"):
                raise MapError(f"pending step of {item['id']} must not have executed_on: {part.get('step')}")
            if status not in {"done", "pending"}:
                raise MapError(f"unknown status for {item['id']}: {status}")

    # dbt models: the schema declares exactly the SQL files on disk
    dbt = fmap["dbt_models"]
    declared = dbt["models"]
    declared_names = [model["name"] for model in declared]
    if len(declared_names) != len(set(declared_names)):
        raise MapError("duplicate model name in dbt_models.models")
    on_disk = discover_models(models_root)
    if set(declared_names) != set(on_disk):
        missing = sorted(set(on_disk) - set(declared_names))
        extra = sorted(set(declared_names) - set(on_disk))
        raise MapError(f"dbt models not declared: {missing}; declared but absent: {extra}")

    seeds = dbt.get("seeds", [])
    seed_names = {seed["name"] for seed in seeds}
    if seed_names != discover_seeds(seeds_root):
        raise MapError("dbt seeds declared in the schema do not match seeds/*.csv")

    sources = discover_sources(sources_path)
    decl_by_name = {model["name"]: model for model in declared}
    for name, model in decl_by_name.items():
        layer, path = on_disk[name]
        if model["layer"] != layer:
            raise MapError(f"layer mismatch for {name}: schema {model['layer']}, directory {layer}")
        _check_naming(name, layer, model["naming"])
        sql = path.read_text(encoding="utf-8")
        derived = sql_dependencies(sql)
        declared_deps = set(model["depends_on"])
        if derived != declared_deps:
            raise MapError(f"depends_on mismatch for {name}: sql {sorted(derived)} vs schema {sorted(declared_deps)}")
        for dep in declared_deps:
            if dep.startswith("source:") and dep not in sources:
                raise MapError(f"undeclared dbt source in {name}: {dep}")
            if dep.startswith("ref:") and dep[4:] not in decl_by_name and dep[4:] not in seed_names:
                raise MapError(f"ref target not declared in {name}: {dep}")

    # Retired models must not exist and must not be referenced by live code
    retired = dbt.get("retired_models", [])
    paths = search_paths if search_paths is not None else RETIRED_SEARCH_PATHS
    for item in retired:
        name = item["name"]
        if name in on_disk or name in seed_names:
            raise MapError(f"retired model still present: {name}")
        pattern = re.compile(rf"\b{re.escape(name)}\b")
        for root_path in paths:
            files = [root_path] if root_path.is_file() else [p for p in root_path.rglob("*") if p.is_file()]
            for file_path in files:
                if (
                    file_path.suffix not in {".sql", ".yml", ".yaml", ".csv", ".md", ""}
                    and file_path.name != "Taskfile.yml"
                ):
                    continue
                if pattern.search(file_path.read_text(encoding="utf-8", errors="ignore")):
                    raise MapError(f"retired model {name} still referenced in {file_path.relative_to(ROOT).as_posix()}")

    # External import contracts must match the input source registry
    registry = load_registry(registry_dir.parent / "source_registry.json")["sources"]
    for contract_name, contract in fmap.get("external_import_contracts", {}).items():
        source_id = contract["registry_source"]
        if source_id not in registry:
            raise MapError(f"contract {contract_name} has no registry source {source_id}")
        cfg = registry[source_id]
        if cfg.get("snapshot_required_provenance") != contract["required_provenance"]:
            raise MapError(f"contract {contract_name} provenance differs from the registry")
        if cfg.get("failure_mode") != contract["failure_mode"]:
            raise MapError(f"contract {contract_name} failure_mode differs from the registry")
        if contract["source_kind"] not in SOURCE_KINDS:
            raise MapError(f"contract {contract_name} uses unsupported source_kind")


def build_view(fmap: dict[str, Any], models_root: Path = DBT_MODELS) -> dict[str, Any]:
    dbt = fmap["dbt_models"]
    consumers: dict[str, list[str]] = {}
    for model in dbt["models"]:
        for dep in model["depends_on"]:
            if dep.startswith("ref:"):
                consumers.setdefault(dep[4:], []).append(model["name"])
    models = []
    for model in dbt["models"]:
        models.append(
            {
                "name": model["name"],
                "layer": model["layer"],
                "naming": model["naming"],
                "grain": model["grain"],
                "depends_on": sorted(model["depends_on"]),
                "consumers": sorted(consumers.get(model["name"], [])),
                "role": model["role"],
                "renamed_from": model.get("renamed_from"),
                "absorbs": model.get("absorbs", []),
            }
        )
    return {
        "schema_version": fmap["schema_version"],
        "source": "ontology/project.yaml#finance_map",
        "roles": fmap["roles"],
        "repositories": fmap["repositories"],
        "archive_candidates": fmap.get("archive_candidates", []),
        "repository_dispositions": fmap["repository_dispositions"],
        "external_import_contracts": fmap.get("external_import_contracts", {}),
        "dbt": {
            "project": dbt["project"],
            "build_command": dbt["build_command"],
            "prerequisites": dbt.get("prerequisites", []),
            "seeds": dbt.get("seeds", []),
            "models": models,
            "retired_models": dbt.get("retired_models", []),
        },
    }


def _cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    return str(value).replace("|", "\\|")


def _render_dispositions(dispositions: dict[str, Any]) -> list[str]:
    lines = [
        "## Repository dispositions",
        "",
        f"Owner answer {dispositions['owner_answer']} ({dispositions['owner_answer_date']}). "
        "Each step is `done` (with its date and where the result is used) or `pending`.",
        "",
    ]
    for item in dispositions["items"]:
        lines += [
            f"### {item['id']}",
            "",
            f"- repository: {item['repository']}",
            f"- decision: {item['decision']}",
            f"- basis: {item['basis']}",
        ]
        for part in item["parts"]:
            if part["status"] == "done":
                lines.append(f"- [done {part['executed_on']}] {part['step']}")
            else:
                lines.append(f"- [pending] {part['step']}")
            for key, label in (("evidence", "evidence"), ("used_in", "使用先"), ("owner", "owner")):
                if part.get(key):
                    lines.append(f"  - {label}: {part[key]}")
        lines.append("")
    return lines


def render_markdown(view: dict[str, Any]) -> str:
    lines = [
        "# Finance map (generated)",
        "",
        "Generated by `scripts/build_finance_map.py` from `ontology/project.yaml#finance_map`.",
        "Do not edit this file by hand. Change the schema and run `task ontology:map`.",
        "",
        "## Repository roles",
        "",
        "| id | repository | role | status | provides | evidence |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for repo in view["repositories"]:
        status = "; ".join(str(repo[key]) for key in ("wiring", "owner_status", "ingest", "lifecycle") if repo.get(key))
        lines.append(
            f"| {_cell(repo['id'])} | {_cell(repo['repository'])} | {_cell(repo['role'])} | "
            f"{_cell(status)} | {_cell(repo.get('provides'))} | {_cell(repo.get('evidence'))} |"
        )
    lines += [
        "",
        f"Archive candidates: {_cell(view['archive_candidates']) or 'none'}.",
        "",
    ]
    lines += _render_dispositions(view["repository_dispositions"])
    lines += [
        "## External import contracts",
        "",
    ]
    for name, contract in view["external_import_contracts"].items():
        lines += [
            f"### {name}",
            "",
            f"- registry source: `{contract['registry_source']}` (`{contract['registry_fragment']}`)",
            f"- catalog: `{contract['catalog']}`",
            f"- required provenance: {_cell(contract['required_provenance'])}",
            f"- failure mode: {contract['failure_mode']}; status: {contract['status']}",
        ]
        for pending in contract.get("pending_wiring", []):
            lines.append(f"- pending: {pending['id']} (waits for {pending['waits_for']})")
        lines.append("")
    dbt = view["dbt"]
    lines += [
        "## dbt models",
        "",
        f"Project `{dbt['project']}`. Build: `{dbt['build_command']}`.",
        "",
    ]
    for item in dbt["prerequisites"]:
        lines.append(
            f"- prerequisite `{item['id']}`: `{item['path']}` from `{item['materialized_by']}` ({item['failure']})"
        )
    lines += [
        "",
        "| model | layer | naming | grain | depends_on | consumers | role |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for model in dbt["models"]:
        lines.append(
            f"| {_cell(model['name'])} | {_cell(model['layer'])} | {_cell(model['naming'])} | "
            f"{_cell(model['grain'])} | {_cell(model['depends_on'])} | {_cell(model['consumers'])} | "
            f"{_cell(model['role'])} |"
        )
    lines += ["", "Seeds:", ""]
    for seed in dbt["seeds"]:
        lines.append(f"- `{seed['name']}` (grain `{seed['grain']}`): {seed['role']}")
    lines += ["", "## Retired dbt models", "", "| model | reason |", "| --- | --- |"]
    for item in dbt["retired_models"]:
        lines.append(f"| {_cell(item['name'])} | {_cell(item['reason'])} |")
    return "\n".join(lines) + "\n"


def render_outputs(fmap: dict[str, Any]) -> dict[Path, str]:
    view = build_view(fmap)
    return {
        OUT_DIR / "README.md": render_markdown(view),
        OUT_DIR / "finance-map.json": json.dumps(view, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="fail when generated files differ from the schema")
    args = parser.parse_args(argv)

    fmap = load_map()
    validate(fmap)
    outputs = render_outputs(fmap)
    stale = []
    for path, text in outputs.items():
        rel = path.relative_to(ROOT).as_posix()
        if args.check:
            if not path.is_file() or path.read_bytes() != text.encode("utf-8"):
                stale.append(rel)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))
            print(f"wrote {rel}")
    if stale:
        print("stale generated files: " + ", ".join(stale), file=sys.stderr)
        print("run: task ontology:map", file=sys.stderr)
        return 1
    if args.check:
        print("finance map is up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
