from __future__ import annotations

import os
from dataclasses import dataclass

from app.providers.interfaces import AlertProvider


@dataclass(frozen=True)
class TelegramAlertProvider(AlertProvider):
    bot_token: str
    chat_id: str
    channel: str = "telegram"

    def _build(self, alert_type: str, payload: dict[str, object]) -> dict[str, object]:
        return {
            "channel": self.channel,
            "alert_type": alert_type,
            "url": f"https://api.telegram.org/bot{self.bot_token}/sendMessage",
            "chat_id": self.chat_id,
            "payload": payload,
        }

    def send_morning_brief(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("morning_brief", payload)

    def send_evening_wrap(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("evening_wrap", payload)

    def send_signal_alert(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("signal_alert", payload)

    def send_lab_summary(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("lab_summary", payload)


@dataclass(frozen=True)
class BrowserAlertProvider(AlertProvider):
    channel: str = "browser"

    def _build(self, alert_type: str, payload: dict[str, object]) -> dict[str, object]:
        return {"channel": self.channel, "alert_type": alert_type, "payload": payload}

    def send_morning_brief(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("morning_brief", payload)

    def send_evening_wrap(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("evening_wrap", payload)

    def send_signal_alert(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("signal_alert", payload)

    def send_lab_summary(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("lab_summary", payload)


@dataclass(frozen=True)
class EmailAlertProvider(AlertProvider):
    channel: str = "email"

    def _build(self, alert_type: str, payload: dict[str, object]) -> dict[str, object]:
        return {"channel": self.channel, "alert_type": alert_type, "payload": payload}

    def send_morning_brief(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("morning_brief", payload)

    def send_evening_wrap(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("evening_wrap", payload)

    def send_signal_alert(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("signal_alert", payload)

    def send_lab_summary(self, payload: dict[str, object]) -> dict[str, object]:
        return self._build("lab_summary", payload)


def get_alert_provider(channel: str) -> AlertProvider:
    if channel == "telegram":
        return TelegramAlertProvider(
            bot_token=os.getenv("TELEGRAM_BOT_TOKEN", "replace-me"),
            chat_id=os.getenv("TELEGRAM_CHAT_ID", "replace-me"),
        )
    if channel == "email":
        return EmailAlertProvider()
    return BrowserAlertProvider()
