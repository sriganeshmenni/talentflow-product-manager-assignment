from __future__ import annotations

from unittest.mock import Mock, call, patch

import pytest
import requests

from src.airtable_client import AirtableAPIError, AirtableClient, RequestRateLimiter


def _response(payload: dict, status_code: int = 200) -> Mock:
    response = Mock()
    response.status_code = status_code
    response.ok = 200 <= status_code < 300
    response.headers = {}
    response.json.return_value = payload
    return response


def test_iter_records_follows_pagination_offsets() -> None:
    session = Mock(spec=requests.Session, headers={})
    session.get.side_effect = [
        _response({"records": [{"id": "rec1", "fields": {}}], "offset": "page-2"}),
        _response({"records": [{"id": "rec2", "fields": {}}]}),
    ]
    client = AirtableClient("app123", "test-token", session=session)

    records = list(client.iter_records("tbl123"))

    assert [record["id"] for record in records] == ["rec1", "rec2"]
    assert session.get.call_args_list == [
        call(
            "https://api.airtable.com/v0/app123/tbl123",
            params={"pageSize": 100},
            timeout=30.0,
        ),
        call(
            "https://api.airtable.com/v0/app123/tbl123",
            params={"pageSize": 100, "offset": "page-2"},
            timeout=30.0,
        ),
    ]


def test_iter_records_encodes_table_names_for_record_endpoint() -> None:
    session = Mock(spec=requests.Session, headers={})
    session.get.return_value = _response({"records": []})
    client = AirtableClient("app123", "test-token", session=session)

    assert list(client.iter_records("Job Openings")) == []

    session.get.assert_called_once_with(
        "https://api.airtable.com/v0/app123/Job%20Openings",
        params={"pageSize": 100},
        timeout=30.0,
    )


def test_discover_tables_calls_metadata_endpoint_with_bearer_auth() -> None:
    session = Mock(spec=requests.Session, headers={})
    session.get.return_value = _response({"tables": []})
    client = AirtableClient("app123", "test-token", session=session)

    assert client.discover_tables() == []

    session.get.assert_called_once_with(
        "https://api.airtable.com/v0/meta/bases/app123/tables",
        params=None,
        timeout=30.0,
    )
    assert session.headers == {
        "Authorization": "Bearer test-token",
        "Accept": "application/json",
    }


def test_http_error_includes_response_body_without_exposing_token() -> None:
    session = Mock(spec=requests.Session, headers={})
    response = _response({}, status_code=403)
    response.text = (
        '{"error":{"type":"NOT_AUTHORIZED","message":"Denied; '
        'Bearer test-token"}}'
    )
    session.get.return_value = response
    client = AirtableClient("app123", "test-token", session=session, max_retries=0)

    with pytest.raises(AirtableAPIError) as error:
        client.discover_tables()

    assert "HTTP status 403" in str(error.value)
    assert '"type":"NOT_AUTHORIZED"' in str(error.value)
    assert "test-token" not in str(error.value)
    assert "Bearer [REDACTED]" in str(error.value)


def test_rate_limiter_waits_between_requests() -> None:
    limiter = RequestRateLimiter(requests_per_second=5)

    with patch("src.airtable_client.time.monotonic", side_effect=[10.0, 10.0, 10.2]):
        with patch("src.airtable_client.time.sleep") as sleep:
            limiter.wait()
            limiter.wait()

    sleep.assert_called_once()
    assert abs(sleep.call_args.args[0] - 0.2) < 1e-9
