from __future__ import annotations

import json

import pytest

from src import data_fetch
from src.airtable_client import AirtableAPIError


class ForbiddenSchemaClient:
    def __init__(self) -> None:
        self.requested_tables: list[str] = []

    def discover_tables(self) -> list[dict]:
        raise AirtableAPIError("Metadata denied.", status_code=403)

    def iter_records(self, table_name: str) -> list[dict]:
        self.requested_tables.append(table_name)
        if table_name == "Offers":
            raise AirtableAPIError("Records denied.", status_code=403)
        return [{"id": f"record-{table_name}", "fields": {}}]


def test_403_schema_falls_back_and_reports_each_table(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    client = ForbiddenSchemaClient()
    monkeypatch.setattr(data_fetch, "load_dotenv", lambda *_args: None)
    monkeypatch.setattr(data_fetch, "AirtableClient", lambda **_kwargs: client)
    monkeypatch.setattr(data_fetch, "RAW_DIR", tmp_path / "raw")
    monkeypatch.setattr(data_fetch, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setenv("AIRTABLE_BASE_ID", "app-test")
    monkeypatch.setenv("AIRTABLE_API_TOKEN", "test-token")

    data_fetch.discover_and_fetch()

    assert client.requested_tables == list(data_fetch.KNOWN_TABLE_NAMES)
    summary = json.loads((tmp_path / "reports" / "fetch_summary.json").read_text())
    results = {item["table_name"]: item for item in summary["results"]}
    assert summary["schema_discovered"] is False
    assert len(results) == 8
    assert results["Applications"]["status"] == "success"
    assert results["Applications"]["record_count"] == 1
    assert results["Offers"]["status"] == "failed"
    assert "record-Applications" in (
        tmp_path / "raw" / "Applications.json"
    ).read_text()
    assert not (tmp_path / "raw" / "Offers.json").exists()


def test_non_403_schema_error_does_not_use_table_name_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class ServerErrorClient:
        def discover_tables(self) -> list[dict]:
            raise AirtableAPIError("Service unavailable.", status_code=503)

    monkeypatch.setattr(data_fetch, "load_dotenv", lambda *_args: None)
    monkeypatch.setattr(data_fetch, "AirtableClient", lambda **_kwargs: ServerErrorClient())
    monkeypatch.setenv("AIRTABLE_BASE_ID", "app-test")
    monkeypatch.setenv("AIRTABLE_API_TOKEN", "test-token")

    with pytest.raises(AirtableAPIError, match="Service unavailable"):
        data_fetch.discover_and_fetch()
