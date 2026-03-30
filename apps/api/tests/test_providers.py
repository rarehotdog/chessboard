from __future__ import annotations

import unittest

from app.providers.alerts import BrowserAlertProvider, TelegramAlertProvider
from app.providers.broker import AlpacaPaperBrokerAdapter
from app.services.ingestion import build_ingest_preview


class ProviderTests(unittest.TestCase):
    def test_telegram_provider_builds_alert_payload(self) -> None:
        provider = TelegramAlertProvider(bot_token="token", chat_id="chat")
        payload = provider.send_morning_brief({"foo": "bar"})
        self.assertIn("/bottoken/sendMessage", payload["url"])
        self.assertEqual("telegram", payload["channel"])

    def test_browser_provider_keeps_local_payload(self) -> None:
        payload = BrowserAlertProvider().send_signal_alert({"ticker": "VLO"})
        self.assertEqual("browser", payload["channel"])
        self.assertEqual("signal_alert", payload["alert_type"])

    def test_broker_adapter_stays_paper_only(self) -> None:
        payload = AlpacaPaperBrokerAdapter().create_order_intent({"ticker": "GEV"})
        self.assertEqual("draft", payload["status"])

    def test_ingest_preview_returns_source_metadata(self) -> None:
        preview = build_ingest_preview("fred")
        self.assertEqual("fred", preview["source"])
        self.assertIn("series_id", preview["params"])


if __name__ == "__main__":
    unittest.main()
