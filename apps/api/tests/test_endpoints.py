from __future__ import annotations

import unittest

from app.main import (
    alert_logs,
    create_order_intent,
    entry_board,
    forecast_detail,
    healthcheck,
    lab_summary,
    market_summary,
    morning_briefing,
    order_intents,
    sector_detail,
    sectors_summary,
    signals_history,
    stocks_core,
)
from app.schemas import OrderIntentCreate


class EndpointContractTests(unittest.TestCase):
    def test_healthcheck_returns_status_and_timezone(self) -> None:
        payload = healthcheck()
        self.assertEqual("ok", payload["status"])
        self.assertEqual("Asia/Seoul", payload["timezone"])
        self.assertIn(payload["storage_backend"], {"memory", "supabase"})

    def test_morning_briefing_shape_matches_contract(self) -> None:
        payload = morning_briefing()
        self.assertIn("as_of", payload)
        self.assertIn("market_regime_score", payload)
        self.assertIn("buy_top3", payload)

    def test_market_summary_exposes_feed_metadata(self) -> None:
        payload = market_summary()
        self.assertIn(payload["feed_status"], {"live", "fallback", "stale"})
        self.assertIn("source_label", payload)
        self.assertIn("refresh_seconds", payload)

    def test_sector_summary_exposes_kr_and_us_rankings(self) -> None:
        payload = sectors_summary()
        self.assertIn(payload["feed_status"], {"live", "fallback", "stale"})
        self.assertEqual({"KR", "US"}, {item["region"] for item in payload["regions"]})

    def test_sector_detail_and_entry_board_exist(self) -> None:
        summary = sectors_summary()
        sector_key = summary["regions"][0]["sectors"][0]["sector_key"]
        detail = sector_detail(sector_key)
        board = entry_board()
        self.assertEqual(sector_key, detail["sector"]["sector_key"])
        self.assertGreater(len(detail["quality_profiles"]), 0)
        self.assertGreater(len(board["items"]), 0)

    def test_stocks_core_returns_seven_items(self) -> None:
        payload = stocks_core()
        self.assertEqual(7, len(payload["items"]))
        self.assertTrue(all("sector_label" in item for item in payload["items"]))

    def test_signals_history_can_filter_by_action(self) -> None:
        payload = signals_history(action="sell")
        self.assertTrue(all(item["display_action"] == "sell" for item in payload["items"]))

    def test_order_intent_write_and_read_paths_exist(self) -> None:
        create_order_intent(
            OrderIntentCreate(
                ticker="GEV",
                side="buy",
                quantity=1,
                notional=175.8,
                intent_reason="테스트용 intent",
                broker="alpaca-paper",
            )
        )
        payload = order_intents()
        self.assertGreaterEqual(len(payload["items"]), 1)

    def test_forecast_detail_and_lab_summary_exist(self) -> None:
        forecast = forecast_detail("forecast-1")
        summary = lab_summary()
        logs = alert_logs()
        self.assertEqual("forecast-1", forecast["id"])
        self.assertIn("morning_report", summary)
        self.assertIn("items", logs)


if __name__ == "__main__":
    unittest.main()
