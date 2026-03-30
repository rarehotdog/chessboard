from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


INTERNAL_ACTIONS = {"BUY", "SCALE_IN", "REDUCE", "WATCH"}
DISPLAY_MAP = {"BUY": "buy", "SCALE_IN": "buy", "REDUCE": "sell", "WATCH": "hold"}


@dataclass(frozen=True)
class RegimeInputs:
    liquidity_score: float
    rates_usd_score: float
    vol_credit_score: float
    energy_materials_score: float
    thesis_event_score: float


@dataclass(frozen=True)
class StockInputs:
    ticker: str
    trend_score: float
    relative_strength_score: float
    mean_reversion_score: float
    catalyst_score: float
    fundamentals_score: float
    valuation_score: float
    risk_score: float
    thesis_break: bool = False
    risk_limit_breach: bool = False
    spread_collapse_pct: float = 0.0
    technical_break_strength: int = 0


@dataclass(frozen=True)
class SectorFlowInputs:
    volume_change_pct: float
    ytd_return_pct: float
    distance_from_high_pct: float
    distance_from_low_pct: float


@dataclass(frozen=True)
class QualityInputs:
    ticker: str
    brand_score: float
    industry_leadership_score: float
    growth_runway_score: float
    operating_years: float
    notes: str = ""


@dataclass(frozen=True)
class SignalSnapshot:
    ticker: str
    internal_action: str
    display_action: str
    regime_score: int
    stock_score: int
    confidence: float
    why_now: str
    invalidation: str
    explanations: tuple[str, str]
    inputs_summary: dict[str, object]


def _clamp(value: float, lower: float = 0.0, upper: float = 100.0) -> float:
    return max(lower, min(upper, value))


def regime_score(inputs: RegimeInputs) -> int:
    weighted = (
        inputs.liquidity_score * 0.20
        + inputs.rates_usd_score * 0.25
        + inputs.vol_credit_score * 0.20
        + inputs.energy_materials_score * 0.20
        + inputs.thesis_event_score * 0.15
    ) * 100
    return round(_clamp(weighted))


def stock_score(inputs: StockInputs) -> int:
    weighted = (
        inputs.trend_score * 0.20
        + inputs.relative_strength_score * 0.15
        + inputs.mean_reversion_score * 0.10
        + inputs.catalyst_score * 0.20
        + inputs.fundamentals_score * 0.15
        + inputs.valuation_score * 0.10
        + inputs.risk_score * 0.10
    ) * 100
    return round(_clamp(weighted))


def sector_flow_score(inputs: SectorFlowInputs) -> int:
    volume_score = 0.0
    if inputs.volume_change_pct > 0:
        volume_score = 100.0 if inputs.volume_change_pct >= 0.5 else (inputs.volume_change_pct / 0.5) * 100

    if inputs.ytd_return_pct <= 0:
        ytd_score = 100.0
    elif inputs.ytd_return_pct >= 0.3:
        ytd_score = 0.0
    else:
        ytd_score = 100 - (inputs.ytd_return_pct * 100 / 0.3)

    if inputs.distance_from_high_pct >= 0:
        high_distance_score = 0.0
    else:
        discount = abs(inputs.distance_from_high_pct)
        high_distance_score = 100.0 if discount >= 0.5 else (discount / 0.5) * 100

    if inputs.distance_from_low_pct <= 0:
        low_distance_score = 100.0
    elif inputs.distance_from_low_pct >= 1:
        low_distance_score = 0.0
    else:
        low_distance_score = 100 - (inputs.distance_from_low_pct * 100)

    total = (
        volume_score * 0.20
        + ytd_score * 0.30
        + high_distance_score * 0.30
        + low_distance_score * 0.20
    )
    return round(_clamp(total))


def regime_alignment_score(regime: int) -> int:
    return round(_clamp((regime * 0.85) + 10))


def entry_score(sector_flow: int, stock: int, regime_alignment: int) -> int:
    total = (sector_flow * 0.45) + (stock * 0.35) + (regime_alignment * 0.20)
    return round(_clamp(total))


def quality_score(inputs: QualityInputs) -> int:
    weighted = (
        inputs.brand_score * 0.32
        + inputs.industry_leadership_score * 0.38
        + inputs.growth_runway_score * 0.30
    )
    tenure_bonus = min(max(inputs.operating_years, 0.0), 25.0) / 25.0 * 8.0
    return round(_clamp(weighted + tenure_bonus))


def sell_override(inputs: StockInputs) -> bool:
    return (
        inputs.thesis_break
        or inputs.risk_limit_breach
        or inputs.spread_collapse_pct >= 0.15
        or inputs.technical_break_strength >= 2
    )


def action_decision(regime: int, stock: int, override: bool) -> str:
    if override:
        return "REDUCE"
    if regime >= 60 and stock >= 70:
        return "BUY"
    if regime >= 45 and stock >= 55:
        return "SCALE_IN"
    if regime < 40 or stock < 45:
        return "REDUCE"
    return "WATCH"


def display_action_for(internal_action: str) -> str:
    return DISPLAY_MAP[internal_action]


def confidence_score(regime: int, stock: int, internal_action: str) -> float:
    anchor = (regime + stock) / 2
    if internal_action == "BUY":
        anchor += 8
    elif internal_action == "REDUCE":
        anchor += 4
    return round(_clamp(anchor, 0, 95) / 100, 2)


def summarize_drivers(values: Iterable[tuple[str, float]]) -> list[str]:
    ordered = sorted(values, key=lambda item: item[1], reverse=True)
    return [name for name, _score in ordered[:2]]


def build_signal_snapshot(inputs: StockInputs, regime_inputs: RegimeInputs) -> SignalSnapshot:
    regime = regime_score(regime_inputs)
    stock = stock_score(inputs)
    override = sell_override(inputs)
    internal_action = action_decision(regime, stock, override)
    display_action = display_action_for(internal_action)
    confidence = confidence_score(regime, stock, internal_action)
    drivers = summarize_drivers(
        [
            ("trend", inputs.trend_score),
            ("relative strength", inputs.relative_strength_score),
            ("catalyst", inputs.catalyst_score),
            ("fundamentals", inputs.fundamentals_score),
        ]
    )
    why_now = f"{inputs.ticker} is led by {drivers[0]} and {drivers[1]} right now."
    if override:
        invalidation = "Reduce immediately if the thesis break or technical damage persists."
    elif internal_action == "BUY":
        invalidation = "Downgrade if regime weakens or the current catalyst fades."
    elif internal_action == "SCALE_IN":
        invalidation = "Hold off if confirmation fails on the next daily refresh."
    else:
        invalidation = "Move to reduce only if regime slips or the catalyst clearly breaks."

    line_one = f"{internal_action} — regime {regime} / stock {stock}"
    line_two = f"{drivers[0]} + {drivers[1]} are the clearest contributors."
    return SignalSnapshot(
        ticker=inputs.ticker,
        internal_action=internal_action,
        display_action=display_action,
        regime_score=regime,
        stock_score=stock,
        confidence=confidence,
        why_now=why_now,
        invalidation=invalidation,
        explanations=(line_one, line_two),
        inputs_summary={
            "trend_score": inputs.trend_score,
            "relative_strength_score": inputs.relative_strength_score,
            "mean_reversion_score": inputs.mean_reversion_score,
            "catalyst_score": inputs.catalyst_score,
            "fundamentals_score": inputs.fundamentals_score,
            "valuation_score": inputs.valuation_score,
            "risk_score": inputs.risk_score,
            "override": override,
        },
    )
