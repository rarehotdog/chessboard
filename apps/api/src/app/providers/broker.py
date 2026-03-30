from __future__ import annotations

from dataclasses import dataclass

from app.providers.interfaces import BrokerAdapter


@dataclass(frozen=True)
class AlpacaPaperBrokerAdapter(BrokerAdapter):
    broker_name: str = "alpaca-paper"

    def create_order_intent(self, payload: dict[str, object]) -> dict[str, object]:
        return {"broker": self.broker_name, "status": "draft", "payload": payload}

    def submit_paper_order(self, payload: dict[str, object]) -> dict[str, object]:
        return {"broker": self.broker_name, "status": "paper_submitted", "payload": payload}

    def cancel_paper_order(self, order_id: str) -> dict[str, object]:
        return {"broker": self.broker_name, "status": "cancelled", "order_id": order_id}
