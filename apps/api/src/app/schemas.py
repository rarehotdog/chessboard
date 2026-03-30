from __future__ import annotations

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class PositionCreate(BaseModel):
    ticker: str = Field(min_length=1)
    quantity: float = Field(ge=0)
    avg_price: Optional[float] = None
    current_price: Optional[float] = None
    target_weight: Optional[float] = Field(default=None, ge=0, le=1)
    notes: str = ""
    source: str = "manual"


class JournalEntryCreate(BaseModel):
    entry_type: str = "note"
    ticker: Optional[str] = None
    title: Optional[str] = None
    body: str = Field(min_length=1)
    tags: List[str] = Field(default_factory=list)


class ForecastCreate(BaseModel):
    target_type: str
    target_id: str
    horizon: str
    predicted_direction: str
    confidence: float = Field(ge=0, le=1)
    expected_range_low: Optional[float] = None
    expected_range_high: Optional[float] = None
    top_drivers: List[str] = Field(default_factory=list)
    rule_version: str


class ForecastOutcomeReconcile(BaseModel):
    forecast_id: str
    actual_direction: str
    actual_return: float
    miss_reason: Optional[str] = None
    notes: Optional[str] = None


class OrderIntentCreate(BaseModel):
    ticker: str
    side: Literal["buy", "sell", "reduce", "exit"]
    quantity: Optional[float] = None
    notional: Optional[float] = None
    intent_reason: str
    broker: str = "alpaca-paper"


class LabProgramUpdate(BaseModel):
    markdown: str = Field(min_length=1)


class AlertTestRequest(BaseModel):
    channel: Literal["telegram", "browser", "email"] = "telegram"
    alert_type: Literal["morning_brief", "evening_wrap", "signal_alert", "lab_summary"]
    payload: Dict[str, object]
