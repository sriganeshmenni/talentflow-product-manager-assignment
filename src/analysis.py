"""Data preparation helpers; business analysis is intentionally out of scope for Phase 1."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import pandas as pd


def records_to_dataframe(records: Iterable[dict[str, Any]]) -> pd.DataFrame:
    """Flatten Airtable record fields into rows while preserving record IDs."""
    rows = []
    for record in records:
        fields = record.get("fields", {})
        if not isinstance(fields, dict):
            fields = {}
        rows.append({"record_id": record.get("id"), **fields})
    return pd.DataFrame(rows)
