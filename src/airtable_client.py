"""Read-only Airtable REST API client with pagination, throttling, and retries."""

from __future__ import annotations

import re
import threading
import time
from collections.abc import Iterator
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any
from urllib.parse import quote

import requests

API_ROOT = "https://api.airtable.com/v0"


class AirtableAPIError(RuntimeError):
    """Sanitized Airtable API error that never includes request headers."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class RequestRateLimiter:
    """Space request starts to enforce a maximum sustained request rate."""

    def __init__(self, requests_per_second: float = 5.0) -> None:
        if requests_per_second <= 0:
            raise ValueError("requests_per_second must be greater than zero")
        self._interval = 1.0 / requests_per_second
        self._lock = threading.Lock()
        self._next_request_at = 0.0

    def wait(self) -> None:
        with self._lock:
            now = time.monotonic()
            delay = self._next_request_at - now
            if delay > 0:
                time.sleep(delay)
                now = time.monotonic()
            self._next_request_at = max(now, self._next_request_at) + self._interval


class AirtableClient:
    """GET-only client for Airtable bases and their schema metadata."""

    def __init__(
        self,
        base_id: str,
        api_token: str,
        *,
        requests_per_second: float = 5.0,
        max_retries: int = 3,
        timeout_seconds: float = 30.0,
        session: requests.Session | None = None,
    ) -> None:
        if not base_id:
            raise ValueError("base_id is required")
        if not api_token:
            raise ValueError("api_token is required")
        if max_retries < 0:
            raise ValueError("max_retries cannot be negative")

        self.base_id = base_id
        self._api_token = api_token
        self.max_retries = max_retries
        self.timeout_seconds = timeout_seconds
        self._limiter = RequestRateLimiter(requests_per_second)
        self._session = session or requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {api_token}",
                "Accept": "application/json",
            }
        )

    def _get_json(self, url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        for attempt in range(self.max_retries + 1):
            self._limiter.wait()
            try:
                response = self._session.get(
                    url,
                    params=params,
                    timeout=self.timeout_seconds,
                )
            except requests.RequestException:
                if attempt < self.max_retries:
                    time.sleep(min(2**attempt, 30))
                    continue
                raise AirtableAPIError("Airtable request failed due to a connection error.") from None

            if response.status_code == 429 or 500 <= response.status_code < 600:
                if attempt < self.max_retries:
                    retry_after = self._retry_after_seconds(response.headers.get("Retry-After"))
                    time.sleep(retry_after if retry_after is not None else min(2**attempt, 30))
                    continue

            if not response.ok:
                body = self._safe_response_body(response.text)
                raise AirtableAPIError(
                    f"Airtable request failed with HTTP status {response.status_code}. "
                    f"Response body: {body}",
                    status_code=response.status_code,
                )

            try:
                payload = response.json()
            except ValueError:
                raise AirtableAPIError("Airtable returned an invalid JSON response.") from None
            if not isinstance(payload, dict):
                raise AirtableAPIError("Airtable returned an unexpected response shape.")
            return payload

        raise AirtableAPIError("Airtable request failed after retry attempts.")

    def _safe_response_body(self, body: str) -> str:
        """Bound and redact an API error body before including it in an exception."""
        if not body:
            return "(empty response body)"
        sanitized = body.replace(self._api_token, "[REDACTED]")
        sanitized = re.sub(
            r"(?i)(Bearer\s+)[^\s\"']+",
            r"\1[REDACTED]",
            sanitized,
        )
        if len(sanitized) > 1000:
            sanitized = sanitized[:1000] + "... (truncated)"
        return sanitized

    @staticmethod
    def _retry_after_seconds(value: str | None) -> float | None:
        if not value:
            return None
        try:
            return max(0.0, float(value))
        except ValueError:
            try:
                retry_at = parsedate_to_datetime(value)
                if retry_at.tzinfo is None:
                    retry_at = retry_at.replace(tzinfo=timezone.utc)
                return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                return None

    def discover_tables(self) -> list[dict[str, Any]]:
        """Return the base schema from Airtable's metadata API."""
        url = f"{API_ROOT}/meta/bases/{quote(self.base_id, safe='')}/tables"
        payload = self._get_json(url)
        tables = payload.get("tables")
        if not isinstance(tables, list) or not all(isinstance(item, dict) for item in tables):
            raise AirtableAPIError("Airtable metadata response did not contain a valid tables list.")
        return tables

    def iter_records(self, table_id: str) -> Iterator[dict[str, Any]]:
        """Yield every record in a table by following Airtable pagination offsets."""
        if not table_id:
            raise ValueError("table_id is required")
        url = f"{API_ROOT}/{quote(self.base_id, safe='')}/{quote(table_id, safe='')}"
        params: dict[str, Any] = {"pageSize": 100}

        while True:
            payload = self._get_json(url, params=dict(params))
            records = payload.get("records")
            if not isinstance(records, list) or not all(
                isinstance(record, dict) for record in records
            ):
                raise AirtableAPIError("Airtable records response did not contain a valid records list.")
            yield from records

            offset = payload.get("offset")
            if not offset:
                break
            params["offset"] = offset
