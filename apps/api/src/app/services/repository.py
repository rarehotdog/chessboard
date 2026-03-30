from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.catalog import CORE_TICKERS, MACRO_SERIES_IDS
from app.services.supabase_rest import SupabaseRequestError, SupabaseRestClient
from app.settings import settings


def _group_rows(rows: list[dict[str, Any]], key_name: str, max_items: int) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        key = row.get(key_name)
        if not isinstance(key, str):
            continue
        bucket = grouped.setdefault(key, [])
        if len(bucket) < max_items:
            bucket.append(row)
    for bucket in grouped.values():
        bucket.reverse()
    return grouped


@dataclass
class SupabaseRepository:
    client: SupabaseRestClient

    def _select(self, table: str, **params: Any) -> list[dict[str, Any]]:
        return self.client.select(table, params={key: value for key, value in params.items() if value is not None})

    def latest_signal_snapshots(self, tickers: list[str] | None = None) -> list[dict[str, Any]]:
        filters: dict[str, Any] = {"select": "*", "order": "as_of.desc", "limit": 200}
        if tickers:
            filters["ticker"] = f"in.({','.join(tickers)})"
        rows = self._select("signal_snapshots", **filters)
        latest: dict[str, dict[str, Any]] = {}
        for row in rows:
            ticker = row.get("ticker")
            if isinstance(ticker, str) and ticker not in latest:
                latest[ticker] = row
        ordered = tickers or list(latest.keys())
        return [latest[ticker] for ticker in ordered if ticker in latest]

    def signal_history(self, ticker: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        filters: dict[str, Any] = {"select": "*", "order": "as_of.desc", "limit": limit}
        if ticker:
            filters["ticker"] = f"eq.{ticker}"
        return self._select("signal_snapshots", **filters)

    def latest_sector_snapshots(self, sector_keys: list[str] | None = None) -> list[dict[str, Any]]:
        filters: dict[str, Any] = {"select": "*", "order": "as_of.desc", "limit": 200}
        if sector_keys:
            filters["sector_key"] = f"in.({','.join(sector_keys)})"
        rows = self._select("sector_universe_snapshots", **filters)
        latest: dict[str, dict[str, Any]] = {}
        for row in rows:
            sector_key = row.get("sector_key")
            if isinstance(sector_key, str) and sector_key not in latest:
                latest[sector_key] = row
        ordered = sector_keys or list(latest.keys())
        return [latest[sector_key] for sector_key in ordered if sector_key in latest]

    def list_quality_profiles(self, tickers: list[str] | None = None, limit: int = 200) -> list[dict[str, Any]]:
        filters: dict[str, Any] = {"select": "*", "order": "updated_at.desc", "limit": limit}
        if tickers:
            filters["ticker"] = f"in.({','.join(tickers)})"
        return self._select("quality_profiles", **filters)

    def price_history(self, tickers: list[str], bars_per_ticker: int = 7) -> dict[str, list[dict[str, Any]]]:
        if not tickers:
            return {}
        rows = self._select(
            "market_prices",
            select="*",
            ticker=f"in.({','.join(tickers)})",
            order="ts.desc",
            limit=max(100, len(tickers) * bars_per_ticker * 4),
        )
        return _group_rows(rows, "ticker", bars_per_ticker)

    def macro_history(self, series_ids: list[str] | None = None, bars_per_series: int = 2) -> dict[str, list[dict[str, Any]]]:
        active_ids = series_ids or list(MACRO_SERIES_IDS)
        rows = self._select(
            "macro_series",
            select="*",
            series_id=f"in.({','.join(active_ids)})",
            order="observation_date.desc",
            limit=max(100, len(active_ids) * bars_per_series * 4),
        )
        return _group_rows(rows, "series_id", bars_per_series)

    def recent_thesis_events(self, limit: int = 20) -> list[dict[str, Any]]:
        return self._select("thesis_events", select="*", order="created_at.desc", limit=limit)

    def list_positions(self) -> list[dict[str, Any]]:
        return self._select("positions", select="*", order="updated_at.desc", limit=100)

    def insert_position(self, payload: dict[str, Any]) -> dict[str, Any]:
        row = {
            "ticker": payload["ticker"],
            "quantity": payload["quantity"],
            "avg_price": payload.get("avg_price"),
            "current_price": payload.get("current_price"),
            "target_weight": payload.get("target_weight"),
            "notes": payload.get("notes") or "",
            "source": payload.get("source", "manual"),
        }
        return self.client.insert("positions", row)[0]

    def list_journal_entries(self, limit: int = 20) -> list[dict[str, Any]]:
        return self._select("journal_entries", select="*", order="created_at.desc", limit=limit)

    def insert_journal_entry(self, payload: dict[str, Any]) -> dict[str, Any]:
        row = {
            "entry_type": payload.get("entry_type", "note"),
            "ticker": payload.get("ticker"),
            "title": payload.get("title"),
            "body": payload["body"],
            "tags": payload.get("tags", []),
        }
        return self.client.insert("journal_entries", row)[0]

    def list_order_intents(self, limit: int = 20) -> list[dict[str, Any]]:
        return self._select("order_intents", select="*", order="created_at.desc", limit=limit)

    def insert_order_intent(self, payload: dict[str, Any]) -> dict[str, Any]:
        row = {
            "ticker": payload["ticker"],
            "side": payload["side"],
            "quantity": payload.get("quantity"),
            "notional": payload.get("notional"),
            "intent_reason": payload.get("intent_reason"),
            "broker": payload.get("broker", "alpaca-paper"),
            "status": "draft",
        }
        return self.client.insert("order_intents", row)[0]

    def list_forecasts(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._select("forecast_records", select="*", order="as_of.desc", limit=limit)

    def get_forecast(self, forecast_id: str) -> dict[str, Any] | None:
        rows = self._select("forecast_records", select="*", id=f"eq.{forecast_id}", limit=1)
        if not rows:
            return None
        outcome_rows = self._select("forecast_outcomes", select="*", forecast_id=f"eq.{forecast_id}", limit=1)
        payload = rows[0]
        if outcome_rows:
            payload["outcome"] = outcome_rows[0]
        return payload

    def insert_forecast(self, payload: dict[str, Any]) -> dict[str, Any]:
        row = {
            "as_of": payload.get("as_of"),
            "target_type": payload["target_type"],
            "target_id": payload["target_id"],
            "horizon": payload["horizon"],
            "predicted_direction": payload.get("predicted_direction"),
            "confidence": payload.get("confidence"),
            "expected_range_low": payload.get("expected_range_low"),
            "expected_range_high": payload.get("expected_range_high"),
            "top_drivers": payload.get("top_drivers", []),
            "rule_version": payload["rule_version"],
        }
        return self.client.insert("forecast_records", row)[0]

    def upsert_forecast_outcome(self, payload: dict[str, Any]) -> dict[str, Any]:
        row = {
            "forecast_id": payload["forecast_id"],
            "resolved_at": payload.get("resolved_at"),
            "actual_direction": payload.get("actual_direction"),
            "actual_return": payload.get("actual_return"),
            "miss_reason": payload.get("miss_reason"),
            "notes": payload.get("notes"),
        }
        return self.client.insert("forecast_outcomes", row, upsert=True, on_conflict="forecast_id")[0]

    def list_experiment_runs(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._select("experiment_runs", select="*", order="created_at.desc", limit=limit)

    def list_rule_versions(self, limit: int = 20) -> list[dict[str, Any]]:
        return self._select("rule_versions", select="*", order="created_at.desc", limit=limit)

    def list_alert_logs(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._select("alert_logs", select="*", order="created_at.desc", limit=limit)

    def insert_alert_log(self, channel: str, alert_type: str, status: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        row = {
            "channel": channel,
            "alert_type": alert_type,
            "status": status,
            "payload": payload or {},
        }
        return self.client.insert("alert_logs", row)[0]

    def upsert_macro_series(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not rows:
            return []
        return self.client.insert("macro_series", rows, upsert=True, on_conflict="source,series_id,observation_date")

    def upsert_market_prices(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not rows:
            return []
        return self.client.insert("market_prices", rows, upsert=True, on_conflict="source,ticker,interval,ts")

    def insert_thesis_events(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not rows:
            return []
        return self.client.insert("thesis_events", rows)

    def upsert_signal_snapshots(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not rows:
            return []
        return self.client.insert("signal_snapshots", rows, upsert=True, on_conflict="ticker,as_of,rule_version")

    def upsert_sector_snapshots(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not rows:
            return []
        return self.client.insert("sector_universe_snapshots", rows, upsert=True, on_conflict="sector_key,as_of")

    def upsert_quality_profiles(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not rows:
            return []
        return self.client.insert("quality_profiles", rows, upsert=True, on_conflict="ticker")

    def upsert_rule_versions(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not rows:
            return []
        return self.client.insert("rule_versions", rows, upsert=True, on_conflict="rule_version")


def build_repository() -> SupabaseRepository | None:
    if not settings.supabase_enabled:
        return None
    client = SupabaseRestClient(
        base_url=settings.supabase_url,
        api_key=settings.supabase_api_key,
        schema=settings.supabase_schema,
        timeout_seconds=settings.supabase_timeout_seconds,
    )
    return SupabaseRepository(client)


def repository_available() -> bool:
    return settings.supabase_enabled


__all__ = ["SupabaseRepository", "SupabaseRequestError", "build_repository", "repository_available", "CORE_TICKERS"]
