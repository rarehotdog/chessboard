from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from app.catalog import (
    COMPANY_META,
    CORE_TICKERS,
    LEADER_SIGNAL_SEEDS,
    MACRO_SERIES_CATALOG,
    MACRO_SERIES_IDS,
    QUALITY_INPUT_ROWS,
    REGION_LABELS,
    SECTOR_SEED_METRICS,
    SECTOR_UNIVERSE_ROWS,
)
from app.domain.scoring import (
    QualityInputs,
    RegimeInputs,
    SectorFlowInputs,
    StockInputs,
    build_signal_snapshot,
    entry_score,
    quality_score,
    regime_alignment_score,
    sector_flow_score,
    stock_score,
)
from app.services.ingestion import fetch_text, normalize_quality_input_rows, normalize_sector_universe_rows, parse_sheet_csv
from app.services.repository import SupabaseRepository, build_repository
from app.services.supabase_rest import SupabaseRequestError
from app.settings import settings


def _utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _safe_float(value: object) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _format_usd(value: float | None) -> str:
    if value is None:
        return "n/a"
    if value >= 1000:
        return f"${value:,.0f}"
    return f"${value:,.2f}"


def _format_macro_value(unit: str, value: float | None) -> str:
    if value is None:
        return "n/a"
    if unit == "percent":
        return f"{value:.2f}%"
    if unit == "index":
        return f"{value:.1f}"
    if unit == "usd_per_metric_ton":
        return f"${value:,.0f}"
    return _format_usd(value)


def _format_pct_change(current: float | None, previous: float | None) -> str:
    if current is None or previous in (None, 0):
        return "0.0%"
    delta = ((current - previous) / previous) * 100
    sign = "+" if delta >= 0 else ""
    return f"{sign}{delta:.1f}%"


def _format_value_change(current: float | None, previous: float | None, unit: str) -> str:
    if current is None or previous is None:
        return "n/a"
    delta = current - previous
    if unit == "percent":
        sign = "+" if delta >= 0 else ""
        return f"{sign}{delta:.0f}bp"
    if unit == "index":
        sign = "+" if delta >= 0 else ""
        return f"{sign}{delta:.1f}"
    return _format_pct_change(current, previous)


def _first_present(*values: object) -> object | None:
    for value in values:
        if value not in (None, ""):
            return value
    return None


def _clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, value))


@dataclass
class CanonicalStore:
    program_path: Path = field(default_factory=lambda: Path("research/program.md"))
    repository: SupabaseRepository | None = None
    _journal_entries: list[dict[str, object]] = field(default_factory=list)
    _order_intents: list[dict[str, object]] = field(default_factory=list)
    _positions: list[dict[str, object]] = field(default_factory=list)
    _forecasts: list[dict[str, object]] = field(default_factory=list)
    _forecast_outcomes: dict[str, dict[str, object]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.repository = self.repository or build_repository()
        self._as_of = "2026-03-30T07:00:00+09:00"
        self._regime_inputs = RegimeInputs(
            liquidity_score=0.61,
            rates_usd_score=0.58,
            vol_credit_score=0.63,
            energy_materials_score=0.69,
            thesis_event_score=0.66,
        )
        self._stock_inputs = {
            "VLO": StockInputs("VLO", 0.74, 0.68, 0.44, 0.81, 0.66, 0.58, 0.62),
            "SLB": StockInputs("SLB", 0.45, 0.47, 0.49, 0.58, 0.53, 0.51, 0.42, technical_break_strength=2),
            "PWR": StockInputs("PWR", 0.79, 0.74, 0.41, 0.82, 0.71, 0.55, 0.63),
            "GEV": StockInputs("GEV", 0.68, 0.65, 0.42, 0.78, 0.64, 0.53, 0.59),
            "CAT": StockInputs("CAT", 0.55, 0.56, 0.37, 0.51, 0.62, 0.49, 0.48),
            "VMC": StockInputs("VMC", 0.52, 0.54, 0.39, 0.48, 0.61, 0.51, 0.47),
            "FCX": StockInputs("FCX", 0.34, 0.38, 0.44, 0.42, 0.55, 0.48, 0.37),
        }
        self._fallback_company_prices = {
            "VLO": {"price": 164.28, "change_pct": "+1.9%", "mini_chart": [42, 44, 43, 47, 49, 51, 55]},
            "SLB": {"price": 51.16, "change_pct": "-0.4%", "mini_chart": [55, 53, 54, 52, 51, 50, 49]},
            "PWR": {"price": 287.14, "change_pct": "+2.3%", "mini_chart": [50, 52, 54, 58, 61, 65, 70]},
            "GEV": {"price": 175.80, "change_pct": "+1.1%", "mini_chart": [45, 47, 46, 50, 55, 59, 63]},
            "CAT": {"price": 338.42, "change_pct": "+0.3%", "mini_chart": [60, 61, 60, 62, 61, 63, 64]},
            "VMC": {"price": 274.06, "change_pct": "+0.8%", "mini_chart": [48, 49, 50, 51, 52, 53, 54]},
            "FCX": {"price": 39.11, "change_pct": "-1.7%", "mini_chart": [71, 69, 66, 63, 60, 57, 54]},
        }
        self._positions = [
            {"ticker": "PWR", "quantity": 35, "avg_price": 251.2, "current_price": 287.14, "target_weight": 0.18, "notes": "비중이 높아 신규 매수는 보류"},
            {"ticker": "GEV", "quantity": 28, "avg_price": 158.4, "current_price": 175.8, "target_weight": 0.14, "notes": "우호 시나리오 유지 시 추가 가능"},
            {"ticker": "VLO", "quantity": 22, "avg_price": 152.7, "current_price": 164.28, "target_weight": 0.12, "notes": "크랙스프레드 유지 시 추가 가능"},
        ]
        self._journal_entries = [
            {"id": "journal-1", "entry_type": "trade_note", "ticker": "GEV", "title": "Add on power backlog signal", "body": "전력 설비 backlog 와 시그널 정합성이 높아져 소량 추가를 고려.", "tags": ["power", "gev"], "created_at": "2026-03-30T07:10:00+09:00"},
            {"id": "journal-2", "entry_type": "macro_note", "ticker": None, "title": "Rates still the main swing factor", "body": "10Y 상단이 다시 열리면 산업재 확대는 느리게 간다.", "tags": ["rates", "macro"], "created_at": "2026-03-30T07:15:00+09:00"},
        ]
        self._order_intents = [
            {"id": "intent-1", "ticker": "GEV", "side": "buy", "quantity": 4, "notional": 703.2, "intent_reason": "전력 설비 모멘텀 강화 구간에서 shadow 대비 선행 진입", "status": "draft", "broker": "alpaca-paper", "created_at": "2026-03-30T07:20:00+09:00"},
            {"id": "intent-2", "ticker": "FCX", "side": "reduce", "quantity": 10, "notional": 391.1, "intent_reason": "달러 강세 구간에서 소재주 익스포저 축소", "status": "draft", "broker": "alpaca-paper", "created_at": "2026-03-30T07:25:00+09:00"},
        ]
        self._forecasts = [
            {"id": "forecast-1", "as_of": "2026-03-28T22:00:00+09:00", "target_type": "ticker", "target_id": "FCX", "horizon": "3d", "predicted_direction": "down", "confidence": 0.73, "miss_reason": "timing_early", "notes": "방향은 맞았지만 하락 시작은 하루 늦었다.", "rule_version": "v1-baseline"},
            {"id": "forecast-2", "as_of": "2026-03-27T22:00:00+09:00", "target_type": "ticker", "target_id": "PWR", "horizon": "1w", "predicted_direction": "up", "confidence": 0.68, "miss_reason": None, "notes": "전력 주도주 흐름이 유지되며 적중했다.", "rule_version": "v1-baseline"},
        ]
        self._lab_experiments = [
            {"id": "lab-1", "batch_id": "night-2026-03-29", "candidate_id": "cand-001", "candidate_rule_version": "v1-shadow-001", "parent_rule_version": "v1-baseline", "status": "keep", "score": 0.6675, "max_drawdown": 0.11, "turnover": 0.14, "notes": "정유 카탈리스트 가중치 상향이 효과적이었다."},
            {"id": "lab-2", "batch_id": "night-2026-03-29", "candidate_id": "cand-002", "candidate_rule_version": "v1-candidate-002", "parent_rule_version": "v1-baseline", "status": "discard", "score": 0.541, "max_drawdown": 0.16, "turnover": 0.21, "notes": "구리 규칙이 과적합 징후를 보였다."},
        ]
        self._lab_rules = [
            {"rule_version": "v1-baseline", "parent_rule_version": None, "stage": "active", "summary": "Initial canonical rule pack for CHESSBOARD v1.", "created_at": "2026-03-01T00:00:00+09:00"},
            {"rule_version": "v1-shadow-001", "parent_rule_version": "v1-baseline", "stage": "shadow", "summary": "Lighter SELL override for temporary crack spread dips.", "created_at": "2026-03-30T01:05:00+09:00"},
        ]
        self._alert_logs = [
            {"id": "alert-1", "channel": "telegram", "alert_type": "morning_brief", "status": "sent", "sent_at": "2026-03-30T07:01:00+09:00", "created_at": "2026-03-30T07:00:30+09:00"},
            {"id": "alert-2", "channel": "telegram", "alert_type": "night_lab_summary", "status": "prepared", "sent_at": None, "created_at": "2026-03-30T06:55:00+09:00"},
        ]

    @property
    def as_of(self) -> str:
        return self._as_of

    @property
    def storage_backend(self) -> str:
        return "supabase" if self.repository is not None else "memory"

    def _live(self, loader: Callable[[], Any]) -> Any | None:
        if self.repository is None:
            return None
        try:
            return loader()
        except SupabaseRequestError:
            return None

    def _load_sector_universe_rows(self) -> tuple[list[dict[str, object]], str]:
        if settings.sector_universe_csv_url:
            try:
                text = fetch_text(settings.sector_universe_csv_url, timeout_seconds=settings.supabase_timeout_seconds)
                return normalize_sector_universe_rows(parse_sheet_csv(text)), "google-sheet"
            except Exception:
                pass
        return [dict(row) for row in SECTOR_UNIVERSE_ROWS], "sample seed"

    def _load_quality_input_rows(self) -> tuple[list[dict[str, object]], str]:
        if settings.quality_inputs_csv_url:
            try:
                text = fetch_text(settings.quality_inputs_csv_url, timeout_seconds=settings.supabase_timeout_seconds)
                return normalize_quality_input_rows(parse_sheet_csv(text)), "google-sheet"
            except Exception:
                pass
        return [dict(row) for row in QUALITY_INPUT_ROWS], "sample seed"

    def _quality_profiles(self) -> list[dict[str, object]]:
        live_rows = self._live(lambda: self.repository.list_quality_profiles(limit=250))
        if live_rows:
            return deepcopy(live_rows)
        rows, source_label = self._load_quality_input_rows()
        profiles = []
        for row in rows:
            ticker = str(row["ticker"])
            profiles.append(
                {
                    "ticker": ticker,
                    "display_name": str(row.get("display_name") or ticker),
                    "sector_key": row.get("sector_key"),
                    "brand_score": round(_safe_float(row.get("brand_score")) or 0.0, 2),
                    "industry_leadership_score": round(_safe_float(row.get("industry_leadership_score")) or 0.0, 2),
                    "growth_runway_score": round(_safe_float(row.get("growth_runway_score")) or 0.0, 2),
                    "operating_years": round(_safe_float(row.get("operating_years")) or 0.0, 1),
                    "quality_score": quality_score(
                        QualityInputs(
                            ticker=ticker,
                            brand_score=_safe_float(row.get("brand_score")) or 0.0,
                            industry_leadership_score=_safe_float(row.get("industry_leadership_score")) or 0.0,
                            growth_runway_score=_safe_float(row.get("growth_runway_score")) or 0.0,
                            operating_years=_safe_float(row.get("operating_years")) or 0.0,
                            notes=str(row.get("notes") or ""),
                        )
                    ),
                    "notes": str(row.get("notes") or ""),
                    "updated_at": self._as_of,
                    "metadata": {"source": source_label},
                }
            )
        return profiles

    def _quality_profile_index(self) -> dict[str, dict[str, object]]:
        return {str(item["ticker"]): item for item in self._quality_profiles() if item.get("ticker")}

    def _region_bucket_payload(self, snapshots: list[dict[str, object]]) -> list[dict[str, object]]:
        buckets = []
        for region in ("KR", "US"):
            items = [deepcopy(snapshot) for snapshot in snapshots if snapshot.get("region") == region]
            if not items:
                continue
            items.sort(key=lambda item: float(item.get("entry_score") or 0), reverse=True)
            buckets.append({"region": region, "label": REGION_LABELS.get(region, region), "sectors": items})
        return buckets

    def _display_action_from_entry_score(self, score: int) -> str:
        if score >= 68:
            return "buy"
        if score <= 48:
            return "sell"
        return "hold"

    def _market_based_stock_score(self, ticker: str, rows: list[dict[str, Any]], sector_flow: int) -> int:
        closes = [_safe_float(_first_present(item.get("adjusted_close"), item.get("close"))) for item in rows]
        closes = [value for value in closes if value is not None]
        if len(closes) < 5:
            return round(_clamp(sector_flow / 100, 0.35, 0.75) * 100)
        latest = closes[-1]
        short_base = closes[-21] if len(closes) >= 21 else closes[0]
        medium_base = closes[-63] if len(closes) >= 63 else closes[0]
        high = max(closes)
        low = min(closes)
        short_return = ((latest / short_base) - 1) if short_base else 0.0
        medium_return = ((latest / medium_base) - 1) if medium_base else 0.0
        distance_from_high = ((latest / high) - 1) if high else 0.0
        distance_from_low = ((latest / low) - 1) if low else 0.0
        volumes = [_safe_float(item.get("volume")) for item in rows]
        volumes = [value for value in volumes if value is not None]
        recent_avg = sum(volumes[-5:]) / min(len(volumes), 5) if volumes else 0.0
        prior_avg = sum(volumes[-10:-5]) / 5 if len(volumes) >= 10 else recent_avg
        volume_change = ((recent_avg / prior_avg) - 1) if prior_avg else 0.0

        inputs = StockInputs(
            ticker=ticker,
            trend_score=_clamp((short_return + 0.08) / 0.20),
            relative_strength_score=_clamp((medium_return + 0.10) / 0.30),
            mean_reversion_score=_clamp(abs(min(distance_from_high, 0.0)) / 0.35),
            catalyst_score=_clamp((volume_change + 0.10) / 0.45),
            fundamentals_score=0.58,
            valuation_score=_clamp((0.30 - max(medium_return, 0.0)) / 0.30),
            risk_score=_clamp(1 - min(max(distance_from_low, 0.0), 1.0)),
        )
        return stock_score(inputs)

    def _series_metrics(self, rows: list[dict[str, Any]]) -> dict[str, float] | None:
        closes = [_safe_float(_first_present(item.get("adjusted_close"), item.get("close"))) for item in rows]
        closes = [value for value in closes if value is not None]
        if len(closes) < 5:
            return None
        latest = closes[-1]
        baseline = closes[0]
        high = max(closes)
        low = min(closes)
        volumes = [_safe_float(item.get("volume")) for item in rows]
        volumes = [value for value in volumes if value is not None]
        recent_avg = sum(volumes[-5:]) / min(len(volumes), 5) if volumes else 0.0
        prior_avg = sum(volumes[-10:-5]) / 5 if len(volumes) >= 10 else recent_avg
        return {
            "volume_change_pct": ((recent_avg / prior_avg) - 1) if prior_avg else 0.0,
            "ytd_return_pct": ((latest / baseline) - 1) if baseline else 0.0,
            "distance_from_high_pct": ((latest / high) - 1) if high else 0.0,
            "distance_from_low_pct": ((latest / low) - 1) if low else 0.0,
        }

    def _seed_sector_snapshots(self) -> list[dict[str, object]]:
        universe_rows, source_label = self._load_sector_universe_rows()
        groups: dict[str, list[dict[str, object]]] = {}
        for row in universe_rows:
            if not row.get("active", True):
                continue
            groups.setdefault(str(row["sector_key"]), []).append(row)
        for items in groups.values():
            items.sort(key=lambda item: int(item.get("leader_rank") or 0))

        quality_index = self._quality_profile_index()
        regime = build_signal_snapshot(self._stock_inputs["PWR"], self._regime_inputs).regime_score
        alignment = regime_alignment_score(regime)
        snapshots: list[dict[str, object]] = []
        for sector_key, metrics in SECTOR_SEED_METRICS.items():
            rows = groups.get(sector_key, [])
            flow_score = sector_flow_score(
                SectorFlowInputs(
                    volume_change_pct=float(metrics["volume_change_pct"]),
                    ytd_return_pct=float(metrics["ytd_return_pct"]),
                    distance_from_high_pct=float(metrics["distance_from_high_pct"]),
                    distance_from_low_pct=float(metrics["distance_from_low_pct"]),
                )
            )
            leaders: list[dict[str, object]] = []
            for row in rows:
                ticker = str(row["ticker"])
                leader_seed = LEADER_SIGNAL_SEEDS.get(ticker, {"stock_score": 55, "display_action": "hold"})
                leaders.append(
                    {
                        "ticker": ticker,
                        "display_name": row["display_name"],
                        "entry_score": entry_score(flow_score, int(leader_seed["stock_score"]), alignment),
                        "stock_score": int(leader_seed["stock_score"]),
                        "display_action": str(leader_seed["display_action"]),
                        "quality_score": quality_index.get(ticker, {}).get("quality_score"),
                    }
                )
            leaders.sort(key=lambda item: float(item["entry_score"]), reverse=True)
            sector_entry = round(sum(item["entry_score"] for item in leaders[:2]) / max(len(leaders[:2]), 1))
            snapshots.append(
                {
                    "region": metrics["region"],
                    "sector_key": sector_key,
                    "sector_label": metrics["sector_label"],
                    "proxy_symbol": metrics["proxy_symbol"],
                    "as_of": self._as_of,
                    "volume_change_pct": round(float(metrics["volume_change_pct"]), 3),
                    "ytd_return_pct": round(float(metrics["ytd_return_pct"]), 3),
                    "distance_from_high_pct": round(float(metrics["distance_from_high_pct"]), 3),
                    "distance_from_low_pct": round(float(metrics["distance_from_low_pct"]), 3),
                    "sector_flow_score": flow_score,
                    "entry_score": sector_entry,
                    "source_label": f"{source_label} / score seed" if source_label != "sample seed" else metrics["source_label"],
                    "summary": metrics["summary"],
                    "leaders": leaders,
                }
            )
        return snapshots

    def _live_sector_snapshots(self) -> list[dict[str, object]] | None:
        direct_rows = self._live(lambda: self.repository.latest_sector_snapshots())
        if direct_rows:
            return [deepcopy(row) for row in direct_rows]

        universe_rows, source_label = self._load_sector_universe_rows()
        active_rows = [row for row in universe_rows if row.get("active", True)]
        if not active_rows:
            return None

        tickers = sorted(
            {
                str(row["quote_symbol"])
                for row in active_rows
                if row.get("quote_symbol")
            }
            | {
                str(row["sector_proxy_symbol"])
                for row in active_rows
                if row.get("sector_proxy_symbol")
            }
        )
        price_history = self._live(lambda: self.repository.price_history(tickers, bars_per_ticker=280))
        if not price_history:
            return None

        signal_rows = self._live(lambda: self.repository.latest_signal_snapshots(list(CORE_TICKERS))) or []
        signal_index = {str(row["ticker"]): row for row in signal_rows if row.get("ticker")}
        quality_index = self._quality_profile_index()
        groups: dict[str, list[dict[str, object]]] = {}
        for row in active_rows:
            groups.setdefault(str(row["sector_key"]), []).append(row)
        for items in groups.values():
            items.sort(key=lambda item: int(item.get("leader_rank") or 0))

        regime = build_signal_snapshot(self._stock_inputs["PWR"], self._regime_inputs).regime_score
        alignment = regime_alignment_score(regime)
        snapshots: list[dict[str, object]] = []
        for sector_key, rows in groups.items():
            first = rows[0]
            proxy_symbol = str(first.get("sector_proxy_symbol") or "")
            metrics = self._series_metrics(price_history.get(proxy_symbol, [])) if proxy_symbol else None
            if metrics is None:
                metrics = self._series_metrics(price_history.get(str(first["quote_symbol"]), []))
            if metrics is None:
                continue
            flow_score = sector_flow_score(
                SectorFlowInputs(
                    volume_change_pct=metrics["volume_change_pct"],
                    ytd_return_pct=metrics["ytd_return_pct"],
                    distance_from_high_pct=metrics["distance_from_high_pct"],
                    distance_from_low_pct=metrics["distance_from_low_pct"],
                )
            )
            leaders: list[dict[str, object]] = []
            for row in rows:
                ticker = str(row["ticker"])
                quote_symbol = str(row["quote_symbol"])
                signal_row = signal_index.get(ticker)
                derived_stock_score = self._market_based_stock_score(ticker, price_history.get(quote_symbol, []), flow_score)
                current_stock_score = round(_safe_float(signal_row.get("stock_score")) or derived_stock_score) if signal_row else derived_stock_score
                current_entry_score = entry_score(flow_score, current_stock_score, alignment)
                leaders.append(
                    {
                        "ticker": ticker,
                        "display_name": row["display_name"],
                        "entry_score": current_entry_score,
                        "stock_score": current_stock_score,
                        "display_action": str(signal_row.get("display_action")) if signal_row else self._display_action_from_entry_score(current_entry_score),
                        "quality_score": quality_index.get(ticker, {}).get("quality_score"),
                    }
                )
            leaders.sort(key=lambda item: float(item["entry_score"]), reverse=True)
            sector_entry = round(sum(item["entry_score"] for item in leaders[:2]) / max(len(leaders[:2]), 1))
            latest_ts = price_history.get(proxy_symbol, [{}])[-1].get("ts") if proxy_symbol and price_history.get(proxy_symbol) else self._as_of
            snapshots.append(
                {
                    "region": first["region"],
                    "sector_key": sector_key,
                    "sector_label": first["sector_label"],
                    "proxy_symbol": proxy_symbol,
                    "as_of": latest_ts or self._as_of,
                    "volume_change_pct": round(metrics["volume_change_pct"], 3),
                    "ytd_return_pct": round(metrics["ytd_return_pct"], 3),
                    "distance_from_high_pct": round(metrics["distance_from_high_pct"], 3),
                    "distance_from_low_pct": round(metrics["distance_from_low_pct"], 3),
                    "sector_flow_score": flow_score,
                    "entry_score": sector_entry,
                    "source_label": f"{source_label} / yfinance",
                    "summary": f"{first['sector_label']} leaders are ranked from sector flow, stock score, and regime alignment.",
                    "leaders": leaders,
                }
            )
        return snapshots or None

    def sectors_summary(self) -> dict[str, object]:
        live_snapshots = self._live_sector_snapshots()
        snapshots = live_snapshots or self._seed_sector_snapshots()
        latest_as_of = max(str(item.get("as_of") or self._as_of) for item in snapshots) if snapshots else self._as_of
        return {
            "as_of": latest_as_of,
            "feed_status": "live" if live_snapshots else "fallback",
            "source_label": snapshots[0].get("source_label", "sample seed") if snapshots else "sample seed",
            "refresh_seconds": 60,
            "regions": self._region_bucket_payload(snapshots),
        }

    def sector_detail(self, sector_key: str) -> dict[str, object] | None:
        summary = self.sectors_summary()
        sector = next(
            (
                item
                for bucket in summary["regions"]
                for item in bucket["sectors"]
                if item.get("sector_key") == sector_key
            ),
            None,
        )
        if sector is None:
            return None
        tickers = [str(item["ticker"]) for item in sector.get("leaders", []) if item.get("ticker")]
        quality_profiles = [item for item in self._quality_profiles() if str(item.get("ticker")) in tickers]
        return {
            "as_of": summary["as_of"],
            "feed_status": summary["feed_status"],
            "source_label": summary["source_label"],
            "sector": deepcopy(sector),
            "quality_profiles": quality_profiles,
        }

    def entry_board(self) -> dict[str, object]:
        summary = self.sectors_summary()
        quality_index = self._quality_profile_index()
        items: list[dict[str, object]] = []
        for bucket in summary["regions"]:
            for sector in bucket["sectors"]:
                for leader in sector["leaders"]:
                    items.append(
                        {
                            "region": sector["region"],
                            "sector_key": sector["sector_key"],
                            "sector_label": sector["sector_label"],
                            "ticker": leader["ticker"],
                            "display_name": leader["display_name"],
                            "entry_score": leader["entry_score"],
                            "stock_score": leader["stock_score"],
                            "sector_flow_score": sector["sector_flow_score"],
                            "regime_alignment_score": regime_alignment_score(build_signal_snapshot(self._stock_inputs["PWR"], self._regime_inputs).regime_score),
                            "display_action": leader["display_action"],
                            "quality_score": quality_index.get(str(leader["ticker"]), {}).get("quality_score"),
                        }
                    )
        items.sort(key=lambda item: float(item["entry_score"]), reverse=True)
        return {
            "as_of": summary["as_of"],
            "feed_status": summary["feed_status"],
            "source_label": summary["source_label"],
            "items": items,
        }

    def _ticker_sector_context(self) -> dict[str, dict[str, object]]:
        context: dict[str, dict[str, object]] = {}
        for bucket in self.sectors_summary()["regions"]:
            for sector in bucket["sectors"]:
                for leader in sector["leaders"]:
                    context[str(leader["ticker"])] = {
                        "sector_key": sector["sector_key"],
                        "sector_label": sector["sector_label"],
                        "sector_flow_score": sector["sector_flow_score"],
                        "entry_score": leader["entry_score"],
                    }
        return context

    def _enrich_card_with_sector_context(
        self,
        card: dict[str, object],
        sector_context: dict[str, dict[str, object]] | None = None,
        quality_index: dict[str, dict[str, object]] | None = None,
    ) -> dict[str, object]:
        context = (sector_context or self._ticker_sector_context()).get(str(card["ticker"]), {})
        quality_profile = (quality_index or self._quality_profile_index()).get(str(card["ticker"]), {})
        return {
            **card,
            "sector_key": context.get("sector_key"),
            "sector_label": context.get("sector_label"),
            "sector_flow_score": context.get("sector_flow_score"),
            "entry_score": context.get("entry_score"),
            "quality_score": quality_profile.get("quality_score"),
        }

    def _fallback_snapshot(
        self,
        ticker: str,
        sector_context: dict[str, dict[str, object]] | None = None,
        quality_index: dict[str, dict[str, object]] | None = None,
    ) -> dict[str, object]:
        snapshot = build_signal_snapshot(self._stock_inputs[ticker], self._regime_inputs)
        meta = COMPANY_META[ticker]
        price_meta = self._fallback_company_prices[ticker]
        return self._enrich_card_with_sector_context(
            {
            "as_of": self._as_of,
            "ticker": ticker,
            "company_name": meta["company_name"],
            "price": _format_usd(price_meta["price"]),
            "change_pct": price_meta["change_pct"],
            "internal_action": snapshot.internal_action,
            "display_action": snapshot.display_action,
            "confidence": snapshot.confidence,
            "regime_score": snapshot.regime_score,
            "stock_score": snapshot.stock_score,
            "why_now": snapshot.why_now,
            "invalidation": snapshot.invalidation,
            "catalysts": meta["catalysts"],
            "mini_chart": price_meta["mini_chart"],
            },
            sector_context=sector_context,
            quality_index=quality_index,
        )

    def _build_live_card(
        self,
        row: dict[str, Any],
        price_series: list[dict[str, Any]],
        sector_context: dict[str, dict[str, object]] | None = None,
        quality_index: dict[str, dict[str, object]] | None = None,
    ) -> dict[str, object]:
        ticker = row["ticker"]
        meta = COMPANY_META.get(ticker, {"company_name": ticker, "catalysts": [], "scenario_titles": [ticker, ticker, ticker]})
        closes = [
            _safe_float(_first_present(item.get("adjusted_close"), item.get("close")))
            for item in price_series
        ]
        closes = [value for value in closes if value is not None]
        latest_price = closes[-1] if closes else _safe_float(self._fallback_company_prices.get(ticker, {}).get("price"))
        previous_price = closes[-2] if len(closes) >= 2 else None
        return self._enrich_card_with_sector_context(
            {
            "as_of": row.get("as_of", self._as_of),
            "ticker": ticker,
            "company_name": meta.get("company_name", ticker),
            "price": _format_usd(latest_price),
            "change_pct": _format_pct_change(latest_price, previous_price) if closes else self._fallback_company_prices.get(ticker, {}).get("change_pct", "0.0%"),
            "internal_action": row.get("internal_action", "WATCH"),
            "display_action": row.get("display_action", "hold"),
            "confidence": round(_safe_float(row.get("confidence")) or 0.0, 2),
            "regime_score": round(_safe_float(row.get("regime_score")) or 0),
            "stock_score": round(_safe_float(row.get("stock_score")) or 0),
            "why_now": row.get("why_now", "Live snapshot is missing explanation."),
            "invalidation": row.get("invalidation", "No invalidation rule stored."),
            "catalysts": meta.get("catalysts", []),
            "mini_chart": closes[-7:] if len(closes) >= 2 else self._fallback_company_prices.get(ticker, {}).get("mini_chart", [0, 1]),
            },
            sector_context=sector_context,
            quality_index=quality_index,
        )

    def stock_cards(self) -> list[dict[str, object]]:
        sector_context = self._ticker_sector_context()
        quality_index = self._quality_profile_index()
        live_rows = self._live(lambda: self.repository.latest_signal_snapshots(list(CORE_TICKERS)))
        if live_rows:
            price_history = self._live(lambda: self.repository.price_history(list(CORE_TICKERS), bars_per_ticker=7)) or {}
            return [
                self._build_live_card(row, price_history.get(row["ticker"], []), sector_context=sector_context, quality_index=quality_index)
                for row in live_rows
            ]
        return [self._fallback_snapshot(ticker, sector_context=sector_context, quality_index=quality_index) for ticker in CORE_TICKERS]

    def _event_matches_ticker(self, event: dict[str, Any], ticker: str) -> bool:
        tags = event.get("tags") or []
        if isinstance(tags, list) and ticker.lower() in {str(item).lower() for item in tags}:
            return True
        title = str(event.get("title") or "")
        notes = str(event.get("notes") or "")
        return ticker.lower() in f"{title} {notes}".lower()

    def get_stock(self, ticker: str) -> dict[str, object] | None:
        if ticker not in COMPANY_META:
            return None
        live_history = self._live(lambda: self.repository.signal_history(ticker=ticker, limit=10))
        if live_history:
            price_history = self._live(lambda: self.repository.price_history([ticker], bars_per_ticker=14)) or {}
            events = self._live(lambda: self.repository.recent_thesis_events(limit=30)) or []
            latest_card = self._build_live_card(live_history[0], price_history.get(ticker, []))
            meta = COMPANY_META[ticker]
            sector_payload = self.sector_detail(str(latest_card.get("sector_key"))) if latest_card.get("sector_key") else None
            return {
                "as_of": latest_card["as_of"],
                "ticker": ticker,
                "company_name": meta["company_name"],
                "latest_signal": latest_card,
                "history": [
                    {
                        "as_of": row.get("as_of"),
                        "internal_action": row.get("internal_action"),
                        "display_action": row.get("display_action"),
                        "regime_score": round(_safe_float(row.get("regime_score")) or 0),
                        "stock_score": round(_safe_float(row.get("stock_score")) or 0),
                    }
                    for row in reversed(live_history[:3])
                ],
                "catalyst_timeline": [
                    {
                        "at": event.get("event_date") or event.get("created_at"),
                        "title": event.get("title"),
                        "status": event.get("status", "observed"),
                    }
                    for event in events
                    if self._event_matches_ticker(event, ticker)
                ][:6]
                or [{"at": latest_card["as_of"], "title": f"{ticker} daily signal refresh", "status": "active"}],
                "scenario_cards": [
                    {"type": "base", "title": meta["scenario_titles"][0], "summary": "가장 현실적인 기본 시나리오", "watch_for": "order flow"},
                    {"type": "bull", "title": meta["scenario_titles"][1], "summary": "상방 확장 시나리오", "watch_for": "relative strength"},
                    {"type": "bear", "title": meta["scenario_titles"][2], "summary": "무효화 조건이 드러나는 시나리오", "watch_for": "risk control"},
                ],
                "invalidation_rules": [latest_card["invalidation"]],
                "sector": deepcopy(sector_payload["sector"]) if sector_payload else None,
                "quality_profile": deepcopy(self._quality_profile_index().get(ticker)),
            }
        latest = self._fallback_snapshot(ticker)
        meta = COMPANY_META[ticker]
        sector_payload = self.sector_detail(str(latest.get("sector_key"))) if latest.get("sector_key") else None
        return {
            "as_of": self._as_of,
            "ticker": ticker,
            "company_name": meta["company_name"],
            "latest_signal": latest,
            "history": [
                {
                    "as_of": "2026-03-27T22:00:00+09:00",
                    "internal_action": latest["internal_action"],
                    "display_action": latest["display_action"],
                    "regime_score": max(45, latest["regime_score"] - 3),
                    "stock_score": max(38, latest["stock_score"] - 4),
                },
                {
                    "as_of": "2026-03-28T22:00:00+09:00",
                    "internal_action": latest["internal_action"],
                    "display_action": latest["display_action"],
                    "regime_score": max(48, latest["regime_score"] - 1),
                    "stock_score": max(39, latest["stock_score"] - 2),
                },
                {
                    "as_of": self._as_of,
                    "internal_action": latest["internal_action"],
                    "display_action": latest["display_action"],
                    "regime_score": latest["regime_score"],
                    "stock_score": latest["stock_score"],
                },
            ],
            "catalyst_timeline": [
                {"at": "2026-03-28T08:00:00+09:00", "title": meta["scenario_titles"][0], "status": "active"},
                {"at": self._as_of, "title": f"{ticker} daily signal refresh", "status": "active"},
            ],
            "scenario_cards": [
                {"type": "base", "title": meta["scenario_titles"][0], "summary": "가장 현실적인 기본 시나리오", "watch_for": "order flow"},
                {"type": "bull", "title": meta["scenario_titles"][1], "summary": "상방 확장 시나리오", "watch_for": "relative strength"},
                {"type": "bear", "title": meta["scenario_titles"][2], "summary": "무효화 조건이 드러나는 시나리오", "watch_for": "risk control"},
            ],
            "invalidation_rules": [latest["invalidation"]],
            "sector": deepcopy(sector_payload["sector"]) if sector_payload else None,
            "quality_profile": deepcopy(self._quality_profile_index().get(ticker)),
        }

    def market_summary(self) -> dict[str, object]:
        macro_history = self._live(lambda: self.repository.macro_history(list(MACRO_SERIES_IDS), bars_per_series=2))
        if macro_history:
            metrics: list[dict[str, object]] = []
            latest_points: list[str] = []
            for spec in MACRO_SERIES_CATALOG:
                rows = macro_history.get(spec["series_id"], [])
                if not rows:
                    continue
                latest = rows[-1]
                previous = rows[-2] if len(rows) > 1 else None
                latest_value = _safe_float(latest.get("value"))
                previous_value = _safe_float(previous.get("value")) if previous else None
                observation_date = latest.get("observation_date")
                if isinstance(observation_date, str):
                    latest_points.append(observation_date)
                metrics.append(
                    {
                        "key": spec["key"],
                        "label": spec["label"],
                        "value": _format_macro_value(spec["unit"], latest_value),
                        "change": _format_value_change(latest_value, previous_value, spec["unit"]),
                        "explanation": spec["explanation"],
                    }
                )
            if metrics:
                latest_date = max(latest_points) if latest_points else self._as_of
                return {
                    "as_of": latest_date,
                    "explanation": "최신 매크로 시계열 기준으로 금리와 원자재가 동시에 움직이며 종목 선택이 중요한 구간이다.",
                    "feed_status": "live",
                    "source_label": "macro history",
                    "refresh_seconds": 60,
                    "metrics": metrics,
                }
        return {
            "as_of": self._as_of,
            "explanation": "오늘 시장은 금리와 에너지 가격이 같이 오르며 선택적 강세가 나타난다.",
            "feed_status": "fallback",
            "source_label": "memory seed",
            "refresh_seconds": 60,
            "metrics": [
                {"key": "us10y", "label": "U.S. 10Y", "value": "4.18%", "change": "+6bp", "explanation": "금리 상방 압력 지속"},
                {"key": "dxy_proxy", "label": "Dollar", "value": "121.4", "change": "+0.6%", "explanation": "원자재 역풍 가능성"},
                {"key": "vix", "label": "VIX", "value": "16.8", "change": "-0.9", "explanation": "패닉은 아님"},
                {"key": "wti", "label": "WTI", "value": "$81.20", "change": "+1.4%", "explanation": "정유/에너지 우호"},
                {"key": "natural_gas", "label": "Nat Gas", "value": "$2.41", "change": "-1.1%", "explanation": "가스 모멘텀 약화"},
                {"key": "copper", "label": "Copper", "value": "$9,082", "change": "-0.5%", "explanation": "FCX 상대 부담"},
                {"key": "crack_spread_321", "label": "3:2:1 Crack", "value": "$27.60", "change": "+3.2%", "explanation": "VLO 우호"},
            ],
        }

    def morning_briefing(self) -> dict[str, object]:
        items = self.stock_cards()
        live_events = self._live(lambda: self.repository.recent_thesis_events(limit=5)) or []
        portfolio = self.portfolio_summary()
        return {
            "as_of": items[0]["as_of"] if items else self._as_of,
            "market_regime_score": items[0]["regime_score"] if items else 0,
            "scenario_cards": [
                {"type": "base", "title": "에너지/전력 우위 유지", "summary": "금리 안정 + 에너지 변수 중립", "watch_for": "10Y 안정, utility capex"},
                {"type": "bull", "title": "전력 인프라가 주도", "summary": "PWR, GEV 중심 강세 지속", "watch_for": "grid backlog, data center demand"},
                {"type": "bear", "title": "달러 급등과 소재 약세", "summary": "FCX, SLB 비중 축소 압력", "watch_for": "dollar spike, copper softness"},
            ],
            "buy_top3": [item for item in items if item["display_action"] == "buy"][:3],
            "risk_top3": [item for item in items if item["display_action"] == "sell"][:3],
            "events": [str(event.get("title")) for event in live_events[:2] if event.get("title")] or ["Utility capex momentum remains firm", "Refining spread recovery"],
            "night_lab_summary": self.lab_summary()["summary"],
            "portfolio_mini": {"total_value": portfolio["total_value"], "focus": "PWR 과비중 관리, GEV 추가 intent 검토"},
        }

    def evening_briefing(self) -> dict[str, object]:
        payload = self.morning_briefing()
        payload["events"] = ["forecast vs actual review", "night program updated"]
        return payload

    def _normalize_position_row(self, item: dict[str, Any]) -> dict[str, object]:
        current_price = _safe_float(item.get("current_price"))
        quantity = _safe_float(item.get("quantity")) or 0.0
        return {
            "ticker": item.get("ticker"),
            "quantity": quantity,
            "avg_price": _safe_float(item.get("avg_price")),
            "current_price": current_price,
            "target_weight": _safe_float(item.get("target_weight")),
            "market_value": round(quantity * (current_price or 0), 2),
            "note": str(item.get("notes") or item.get("note") or ""),
        }

    def portfolio_summary(self) -> dict[str, object]:
        live_positions = self._live(lambda: self.repository.list_positions())
        if live_positions:
            live_journal = self._live(lambda: self.repository.list_journal_entries(limit=20)) or []
            live_intents = self._live(lambda: self.repository.list_order_intents(limit=20)) or []
            positions = [self._normalize_position_row(item) for item in live_positions]
            total_value = round(sum(item["market_value"] for item in positions), 2)
            pnl = round(
                sum(
                    (item["current_price"] - item["avg_price"]) * item["quantity"]
                    for item in positions
                    if item["current_price"] is not None and item["avg_price"] is not None
                ),
                2,
            )
            exposure = round(min(sum(item["target_weight"] or 0 for item in positions), 1), 2)
            suggestions = []
            for item in sorted(positions, key=lambda row: row["market_value"], reverse=True)[:3]:
                suggestions.append(f"{item['ticker']} 비중과 메모를 같이 보고 intent 조정 여부를 점검")
            return {
                "as_of": _first_present(*(entry.get("updated_at") for entry in live_positions), self._as_of),
                "total_value": total_value,
                "pnl": pnl,
                "exposure": exposure,
                "rebalance_suggestions": suggestions or ["아직 포지션이 없어 샘플 제안을 유지합니다."],
                "positions": positions,
                "journal_entries": deepcopy(live_journal),
                "order_intents": deepcopy(live_intents),
            }
        fallback_positions = [self._normalize_position_row(item) for item in self._positions]
        total_value = sum(item["market_value"] for item in fallback_positions)
        return {
            "as_of": self._as_of,
            "total_value": round(total_value, 2),
            "pnl": 18240,
            "exposure": 0.82,
            "rebalance_suggestions": [
                "PWR 신규 매수는 보류하고 비중 과열 여부를 점검",
                "GEV 는 shadow rule 확인 후 추가 intent 검토",
                "FCX 는 달러 압력 완화 전까지 reduce 유지",
            ],
            "positions": fallback_positions,
            "journal_entries": deepcopy(self._journal_entries),
            "order_intents": deepcopy(self._order_intents),
        }

    def create_position(self, payload: dict[str, object]) -> dict[str, object]:
        live_row = self._live(lambda: self.repository.insert_position(payload))
        if live_row:
            return {"as_of": live_row.get("updated_at", _utc_now()), "position": self._normalize_position_row(live_row)}
        entry = {**payload}
        self._positions.append(entry)
        return {"as_of": _utc_now(), "position": self._normalize_position_row(entry)}

    def create_journal_entry(self, payload: dict[str, object]) -> dict[str, object]:
        live_row = self._live(lambda: self.repository.insert_journal_entry(payload))
        if live_row:
            return {"as_of": live_row.get("created_at", _utc_now()), "entry": live_row}
        entry = {"id": f"journal-{len(self._journal_entries) + 1}", "created_at": _utc_now(), **payload}
        self._journal_entries.insert(0, entry)
        return {"as_of": entry["created_at"], "entry": entry}

    def create_order_intent(self, payload: dict[str, object]) -> dict[str, object]:
        live_row = self._live(lambda: self.repository.insert_order_intent(payload))
        if live_row:
            return {"as_of": live_row.get("created_at", _utc_now()), "intent": live_row}
        intent = {"id": f"intent-{len(self._order_intents) + 1}", "status": "draft", "created_at": _utc_now(), **payload}
        self._order_intents.insert(0, intent)
        return {"as_of": intent["created_at"], "intent": intent}

    def get_order_intents(self) -> dict[str, object]:
        live_rows = self._live(lambda: self.repository.list_order_intents(limit=50))
        if live_rows:
            latest = live_rows[0].get("created_at", self._as_of)
            return {"as_of": latest, "items": deepcopy(live_rows)}
        return {"as_of": self._as_of, "items": deepcopy(self._order_intents)}

    def signals_latest(self) -> dict[str, object]:
        cards = self.stock_cards()
        return {"as_of": cards[0]["as_of"] if cards else self._as_of, "items": cards}

    def signals_history(self, ticker: str | None = None, action: str | None = None) -> dict[str, object]:
        live_rows = self._live(lambda: self.repository.signal_history(ticker=ticker, limit=60))
        if live_rows:
            items = []
            price_history = self._live(lambda: self.repository.price_history([ticker] if ticker else list(CORE_TICKERS), bars_per_ticker=7)) or {}
            for row in live_rows:
                if action and row.get("display_action") != action and row.get("internal_action") != action:
                    continue
                items.append(self._build_live_card(row, price_history.get(row["ticker"], [])))
            if items:
                return {"as_of": items[0]["as_of"], "items": items}
        items = self.stock_cards()
        if ticker:
            items = [item for item in items if item["ticker"] == ticker]
        if action:
            items = [item for item in items if item["display_action"] == action or item["internal_action"] == action]
        return {"as_of": self._as_of, "items": items}

    def get_forecasts(self) -> dict[str, object]:
        live_rows = self._live(lambda: self.repository.list_forecasts(limit=50))
        if live_rows:
            return {"as_of": live_rows[0].get("as_of", self._as_of), "items": live_rows}
        return {"as_of": self._as_of, "items": deepcopy(self._forecasts)}

    def get_forecast(self, forecast_id: str) -> dict[str, object] | None:
        live_row = self._live(lambda: self.repository.get_forecast(forecast_id))
        if live_row:
            return {"as_of": live_row.get("as_of", self._as_of), **live_row}
        for item in self._forecasts:
            if item["id"] == forecast_id:
                payload = deepcopy(item)
                if forecast_id in self._forecast_outcomes:
                    payload["outcome"] = deepcopy(self._forecast_outcomes[forecast_id])
                return {"as_of": self._as_of, **payload}
        return None

    def create_forecast(self, payload: dict[str, object]) -> dict[str, object]:
        live_row = self._live(lambda: self.repository.insert_forecast({**payload, "as_of": _utc_now()}))
        if live_row:
            return {"as_of": live_row.get("as_of", _utc_now()), "forecast": live_row}
        item = {"id": f"forecast-{len(self._forecasts) + 1}", "as_of": _utc_now(), **payload}
        self._forecasts.insert(0, item)
        return {"as_of": item["as_of"], "forecast": item}

    def reconcile_forecast(self, payload: dict[str, object]) -> dict[str, object]:
        live_row = self._live(lambda: self.repository.upsert_forecast_outcome({**payload, "resolved_at": _utc_now()}))
        if live_row:
            return {"as_of": live_row.get("resolved_at", _utc_now()), "reconciled": live_row}
        self._forecast_outcomes[payload["forecast_id"]] = payload
        return {"as_of": _utc_now(), "reconciled": payload}

    def lab_summary(self) -> dict[str, object]:
        live_experiments = self._live(lambda: self.repository.list_experiment_runs(limit=50))
        live_rules = self._live(lambda: self.repository.list_rule_versions(limit=20))
        if live_experiments:
            kept = sum(1 for item in live_experiments if item.get("status") == "keep")
            shadow_promoted = sum(1 for item in live_rules or [] if item.get("stage") == "shadow")
            latest = live_experiments[0]
            return {
                "as_of": latest.get("created_at", self._as_of),
                "summary": {
                    "runs": len(live_experiments),
                    "kept": kept,
                    "shadow_promoted": shadow_promoted,
                    "recurring_miss": "timing_early",
                    "morning_report": str(latest.get("notes") or "Night Lab completed with no summary note."),
                },
            }
        kept = sum(1 for item in self._lab_experiments if item["status"] == "keep")
        shadow_promoted = sum(1 for item in self._lab_rules if item["stage"] == "shadow")
        return {
            "as_of": self._as_of,
            "summary": {
                "runs": len(self._lab_experiments),
                "kept": kept,
                "shadow_promoted": shadow_promoted,
                "recurring_miss": "timing_early",
                "morning_report": "정유/전력 가중치 조정안이 keep 되었고, VLO false SELL 완화 후보가 shadow 로 승격됐다.",
            },
        }

    def lab_experiments(self) -> dict[str, object]:
        live_rows = self._live(lambda: self.repository.list_experiment_runs(limit=50))
        if live_rows:
            return {"as_of": live_rows[0].get("created_at", self._as_of), "items": deepcopy(live_rows)}
        return {"as_of": self._as_of, "items": deepcopy(self._lab_experiments)}

    def lab_rules(self) -> dict[str, object]:
        live_rows = self._live(lambda: self.repository.list_rule_versions(limit=20))
        if live_rows:
            return {"as_of": live_rows[0].get("created_at", self._as_of), "items": deepcopy(live_rows)}
        return {"as_of": self._as_of, "items": deepcopy(self._lab_rules)}

    def update_program(self, markdown: str) -> dict[str, object]:
        self.program_path.write_text(markdown, encoding="utf-8")
        return {"as_of": _utc_now(), "path": str(self.program_path), "status": "updated"}

    def alert_logs(self) -> dict[str, object]:
        live_rows = self._live(lambda: self.repository.list_alert_logs(limit=50))
        if live_rows:
            return {"as_of": live_rows[0].get("created_at", self._as_of), "items": deepcopy(live_rows)}
        return {"as_of": self._as_of, "items": deepcopy(self._alert_logs)}

    def append_alert_log(self, channel: str, alert_type: str, status: str, payload: dict[str, object] | None = None) -> dict[str, object]:
        live_row = self._live(lambda: self.repository.insert_alert_log(channel, alert_type, status, payload))
        if live_row:
            return live_row
        item = {
            "id": f"alert-{len(self._alert_logs) + 1}",
            "channel": channel,
            "alert_type": alert_type,
            "status": status,
            "payload": payload or {},
            "sent_at": None,
            "created_at": _utc_now(),
        }
        self._alert_logs.insert(0, item)
        return item


store = CanonicalStore()
