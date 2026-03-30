from __future__ import annotations

import unittest

from app.services.store import store


class BriefingStoreTests(unittest.TestCase):
    def test_morning_briefing_has_required_sections(self) -> None:
        payload = store.morning_briefing()
        self.assertIn("buy_top3", payload)
        self.assertIn("risk_top3", payload)
        self.assertIn("scenario_cards", payload)
        self.assertIn("night_lab_summary", payload)

    def test_portfolio_summary_includes_order_intents(self) -> None:
        payload = store.portfolio_summary()
        self.assertGreaterEqual(len(payload["order_intents"]), 1)

    def test_stock_detail_contains_history_and_invalidation(self) -> None:
        payload = store.get_stock("PWR")
        self.assertIsNotNone(payload)
        self.assertGreaterEqual(len(payload["history"]), 1)
        self.assertGreaterEqual(len(payload["invalidation_rules"]), 1)


if __name__ == "__main__":
    unittest.main()
