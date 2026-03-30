from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib import error, parse, request


class SupabaseRequestError(RuntimeError):
    pass


@dataclass(frozen=True)
class SupabaseRestClient:
    base_url: str
    api_key: str
    schema: str = "public"
    timeout_seconds: float = 10.0

    def _headers(self, *, include_json: bool = True, prefer: str | None = None) -> dict[str, str]:
        headers = {
            "apikey": self.api_key,
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
            "Accept-Profile": self.schema,
            "Content-Profile": self.schema,
        }
        if include_json:
            headers["Content-Type"] = "application/json"
        if prefer:
            headers["Prefer"] = prefer
        return headers

    def _url(self, table: str, params: dict[str, Any] | None = None) -> str:
        base = self.base_url.rstrip("/")
        query = parse.urlencode(params or {}, doseq=True)
        suffix = f"?{query}" if query else ""
        return f"{base}/rest/v1/{table}{suffix}"

    def _request(
        self,
        method: str,
        table: str,
        *,
        params: dict[str, Any] | None = None,
        payload: Any = None,
        prefer: str | None = None,
    ) -> Any:
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        req = request.Request(
            self._url(table, params),
            headers=self._headers(include_json=body is not None, prefer=prefer),
            method=method,
            data=body,
        )
        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except (error.HTTPError, error.URLError, TimeoutError) as exc:
            raise SupabaseRequestError(str(exc)) from exc
        if not raw:
            return None
        return json.loads(raw)

    def select(self, table: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        payload = self._request("GET", table, params=params)
        return payload if isinstance(payload, list) else []

    def insert(
        self,
        table: str,
        payload: dict[str, Any] | list[dict[str, Any]],
        *,
        upsert: bool = False,
        on_conflict: str | None = None,
    ) -> list[dict[str, Any]]:
        prefer_parts = ["return=representation"]
        params: dict[str, Any] = {}
        if upsert:
            prefer_parts.insert(0, "resolution=merge-duplicates")
        if on_conflict:
            params["on_conflict"] = on_conflict
        result = self._request(
            "POST",
            table,
            params=params or None,
            payload=payload,
            prefer=",".join(prefer_parts),
        )
        if result is None:
            return []
        return result if isinstance(result, list) else [result]
