from __future__ import annotations

import unittest

from app.services.repository import SupabaseRepository


class _ClientStub:
    def __init__(self) -> None:
        self.inserts: list[tuple[str, object, bool, str | None]] = []

    def select(self, table: str, params=None):
        if table == "signal_snapshots":
            return [
                {"ticker": "PWR", "as_of": "2026-03-30T00:00:00+00:00", "display_action": "buy", "internal_action": "BUY"},
                {"ticker": "PWR", "as_of": "2026-03-29T00:00:00+00:00", "display_action": "hold", "internal_action": "WATCH"},
                {"ticker": "GEV", "as_of": "2026-03-30T00:00:00+00:00", "display_action": "buy", "internal_action": "SCALE_IN"},
            ]
        if table == "market_prices":
            return [
                {"ticker": "PWR", "ts": "2026-03-30T00:00:00+00:00", "close": 100},
                {"ticker": "PWR", "ts": "2026-03-29T00:00:00+00:00", "close": 99},
                {"ticker": "GEV", "ts": "2026-03-30T00:00:00+00:00", "close": 88},
                {"ticker": "GEV", "ts": "2026-03-29T00:00:00+00:00", "close": 87},
            ]
        return []

    def insert(self, table: str, payload, *, upsert: bool = False, on_conflict: str | None = None):
        self.inserts.append((table, payload, upsert, on_conflict))
        if isinstance(payload, list):
            return payload
        return [payload]


class RepositoryTests(unittest.TestCase):
    def test_latest_signal_snapshots_deduplicates_by_ticker(self) -> None:
        repository = SupabaseRepository(client=_ClientStub())
        rows = repository.latest_signal_snapshots(["PWR", "GEV"])
        self.assertEqual(["PWR", "GEV"], [row["ticker"] for row in rows])

    def test_price_history_groups_rows_oldest_to_newest(self) -> None:
        repository = SupabaseRepository(client=_ClientStub())
        grouped = repository.price_history(["PWR"], bars_per_ticker=2)
        self.assertEqual(2, len(grouped["PWR"]))
        self.assertEqual("2026-03-29T00:00:00+00:00", grouped["PWR"][0]["ts"])

    def test_upsert_forecast_outcome_uses_forecast_id_conflict_target(self) -> None:
        client = _ClientStub()
        repository = SupabaseRepository(client=client)
        repository.upsert_forecast_outcome({"forecast_id": "forecast-1", "actual_direction": "up"})
        self.assertEqual(("forecast_outcomes", {"forecast_id": "forecast-1", "resolved_at": None, "actual_direction": "up", "actual_return": None, "miss_reason": None, "notes": None}, True, "forecast_id"), client.inserts[0])


if __name__ == "__main__":
    unittest.main()
