"""Discover Airtable schema and download configured tables to a local JSON cache."""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from src.airtable_client import AirtableAPIError, AirtableClient

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
REPORTS_DIR = ROOT / "reports"
KNOWN_TABLE_NAMES = (
    "Departments",
    "People",
    "Job Openings",
    "Candidates",
    "Applications",
    "Interviews",
    "Offers",
    "Findings",
)


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    temporary_path.replace(path)


def _safe_filename(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._") or "table"


def _render_schema_markdown(tables: list[dict[str, Any]]) -> str:
    lines = [
        "# Airtable schema discovery",
        "",
        "Generated from Airtable's metadata API. This file reflects the schema returned",
        "at discovery time; linked-record relationships are listed with their target table IDs.",
        "",
    ]
    for table in tables:
        table_name = str(table.get("name", "(unnamed table)"))
        table_id = str(table.get("id", "(unknown table ID)"))
        lines.extend([f"## {table_name}", "", f"- Table ID: `{table_id}`", ""])
        fields = table.get("fields", [])
        if not isinstance(fields, list) or not fields:
            lines.extend(["No field definitions were returned.", ""])
            continue
        lines.extend(["| Field | Field ID | Type | Relationship / options |", "|---|---|---|---|"])
        for field in fields:
            if not isinstance(field, dict):
                continue
            options = field.get("options", {})
            relation = ""
            if isinstance(options, dict):
                linked_table_id = options.get("linkedTableId")
                if linked_table_id:
                    relation = f"Links to table `{linked_table_id}`"
                elif options:
                    relation = json.dumps(options, ensure_ascii=False, sort_keys=True)
            field_name = str(field.get("name", "")).replace("|", "\\|")
            field_id = str(field.get("id", "")).replace("|", "\\|")
            field_type = str(field.get("type", "")).replace("|", "\\|")
            relation = relation.replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {field_name} | `{field_id}` | `{field_type}` | {relation} |")
        lines.append("")
    return "\n".join(lines)


def _resolve_table_targets(
    client: AirtableClient,
) -> tuple[list[dict[str, str]], bool, list[dict[str, Any]] | None]:
    """Resolve configured table names to IDs, falling back only on metadata 403."""
    try:
        discovered_tables = client.discover_tables()
    except AirtableAPIError as exc:
        if exc.status_code != 403:
            raise
        print(
            "Schema discovery returned HTTP 403; using configured Airtable table "
            f"names instead. {exc}"
        )
        return (
            [{"id": name, "name": name} for name in KNOWN_TABLE_NAMES],
            False,
            None,
        )

    tables_by_name = {
        str(table["name"]): str(table["id"])
        for table in discovered_tables
        if table.get("name") and table.get("id")
    }
    return (
        [
            {"id": tables_by_name[name], "name": name}
            for name in KNOWN_TABLE_NAMES
            if name in tables_by_name
        ],
        True,
        discovered_tables,
    )


def discover_and_fetch(*, schema_only: bool = False) -> None:
    """Discover schema and optionally fetch the eight configured recruiting tables."""
    load_dotenv(ROOT / ".env")
    base_id = os.getenv("AIRTABLE_BASE_ID", "").strip()
    api_token = os.getenv("AIRTABLE_API_TOKEN", "").strip()
    if not base_id or not api_token:
        raise RuntimeError(
            "Set AIRTABLE_BASE_ID and AIRTABLE_API_TOKEN in the local .env file."
        )

    client = AirtableClient(base_id=base_id, api_token=api_token)
    targets, schema_discovered, discovered_tables = _resolve_table_targets(client)
    if schema_discovered:
        assert discovered_tables is not None
        _write_json(REPORTS_DIR / "airtable_schema.json", {"tables": discovered_tables})
        (REPORTS_DIR / "airtable_schema.md").write_text(
            _render_schema_markdown(discovered_tables),
            encoding="utf-8",
        )

    if schema_only:
        if not schema_discovered:
            print("No records fetched. Run without --schema-only to use table-name fallback.")
        return

    fetched_at = datetime.now(timezone.utc).isoformat()
    results: list[dict[str, Any]] = []
    targets_by_name = {target["name"]: target for target in targets}
    for table_name in KNOWN_TABLE_NAMES:
        target = targets_by_name.get(table_name)
        if target is None:
            results.append(
                {
                    "table_name": table_name,
                    "status": "failed",
                    "error": "Table name was not present in the discovered base schema.",
                }
            )
            continue
        table_id = target["id"]
        try:
            records = list(client.iter_records(table_id))
        except AirtableAPIError as exc:
            results.append(
                {
                    "table_name": table_name,
                    "table_id_or_name": table_id,
                    "status": "failed",
                    "error": str(exc),
                }
            )
            continue

        _write_json(
            RAW_DIR / f"{_safe_filename(table_id)}.json",
            {
                "table_id": table_id,
                "table_name": table_name,
                "fetched_at": fetched_at,
                "records": records,
            },
        )
        results.append(
            {
                "table_name": table_name,
                "table_id_or_name": table_id,
                "status": "success",
                "record_count": len(records),
            }
        )

    summary = {
        "fetched_at": fetched_at,
        "schema_discovered": schema_discovered,
        "results": results,
    }
    _write_json(REPORTS_DIR / "fetch_summary.json", summary)
    for result in results:
        if result["status"] == "success":
            print(
                f"SUCCESS {result['table_name']}: "
                f"{result['record_count']} records"
            )
        else:
            print(f"FAILED {result['table_name']}: {result['error']}")
    print(f"Fetch summary saved to {REPORTS_DIR / 'fetch_summary.json'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--schema-only",
        action="store_true",
        help="Discover and document schema without downloading records.",
    )
    args = parser.parse_args()
    discover_and_fetch(schema_only=args.schema_only)


if __name__ == "__main__":
    main()
