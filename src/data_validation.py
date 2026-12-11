"""Structural data checks for Airtable records; no business conclusions are produced."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import pandas as pd


def audit_record_shape(
    records: Iterable[dict[str, Any]],
    known_field_names: set[str] | None = None,
) -> pd.DataFrame:
    """Report malformed records and unexpected field names as a DataFrame."""
    issues: list[dict[str, Any]] = []
    for row_number, record in enumerate(records, start=1):
        record_id = record.get("id")
        fields = record.get("fields")
        if not isinstance(record_id, str) or not record_id:
            issues.append(
                {"row_number": row_number, "record_id": None, "issue": "missing_record_id"}
            )
        if not isinstance(fields, dict):
            issues.append(
                {"row_number": row_number, "record_id": record_id, "issue": "invalid_fields_object"}
            )
            continue
        if known_field_names is not None:
            for field_name in sorted(set(fields) - known_field_names):
                issues.append(
                    {
                        "row_number": row_number,
                        "record_id": record_id,
                        "issue": "field_not_in_discovered_schema",
                        "field_name": field_name,
                    }
                )
    return pd.DataFrame(
        issues,
        columns=["row_number", "record_id", "issue", "field_name"],
    )
