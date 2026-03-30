from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Any
from urllib import parse, request

from app.adapters import EIAMacroProvider, FREDMacroProvider, SECSubmissionsProvider, YFinancePriceProvider
from app.catalog import CORE_TICKERS, MACRO_BY_SERIES_ID, MACRO_SERIES_CATALOG, QUALITY_INPUT_ROWS, SEC_TICKER_CIK_MAP, SECTOR_UNIVERSE_ROWS
from app.domain.scoring import QualityInputs, quality_score
from app.services.repository import SupabaseRepository, build_repository
from app.settings import settings


def _default_start(days_back: int = 30) -> str:
    return (datetime.now(timezone.utc).date() - timedelta(days=days_back)).isoformat()


def _default_end() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _safe_float(value: object) -> float | None:
    if value in (None, "", "."):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _iso_from_epoch(epoch_seconds: int | float) -> str:
    return datetime.fromtimestamp(epoch_seconds, tz=timezone.utc).replace(microsecond=0).isoformat()


def _iso_from_date(value: str | None) -> str | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).replace(microsecond=0).isoformat()
    except ValueError:
        try:
            return datetime.combine(date.fromisoformat(value), datetime.min.time(), tzinfo=timezone.utc).isoformat()
        except ValueError:
            return None


def fetch_json(
    descriptor,
    *,
    extra_params: dict[str, Any] | None = None,
    extra_headers: dict[str, str] | None = None,
    timeout_seconds: float = 10.0,
) -> dict[str, Any]:
    params = dict(descriptor.params)
    headers: dict[str, str] = {"Accept": "application/json"}
    if "User-Agent" in params:
        headers["User-Agent"] = str(params.pop("User-Agent"))
    if extra_params:
        params.update({key: value for key, value in extra_params.items() if value not in (None, "")})
    if extra_headers:
        headers.update(extra_headers)
    query = parse.urlencode(params, doseq=True)
    url = f"{descriptor.url}?{query}" if query else descriptor.url
    req = request.Request(url, headers=headers)
    with request.urlopen(req, timeout=timeout_seconds) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_text(url: str, *, timeout_seconds: float = 10.0) -> str:
    req = request.Request(url, headers={"Accept": "text/csv,text/plain;q=0.9,*/*;q=0.8"})
    with request.urlopen(req, timeout=timeout_seconds) as response:
        return response.read().decode("utf-8")


def parse_sheet_csv(text: str) -> list[dict[str, str]]:
    reader = csv.DictReader(io.StringIO(text))
    return [{str(key): (value or "").strip() for key, value in row.items() if key} for row in reader]


def _parse_bool(value: object, default: bool = True) -> bool:
    if value in (None, ""):
        return default
    return str(value).strip().lower() not in {"0", "false", "no", "n"}


def normalize_sector_universe_rows(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    normalized: list[dict[str, object]] = []
    for row in rows:
        ticker = str(row.get("ticker") or "").strip()
        if not ticker:
            continue
        normalized.append(
            {
                "region": str(row.get("region") or "").strip().upper() or "US",
                "sector_key": str(row.get("sector_key") or "").strip(),
                "sector_label": str(row.get("sector_label") or "").strip(),
                "sector_proxy_symbol": str(row.get("sector_proxy_symbol") or "").strip() or ticker,
                "sector_proxy_source": str(row.get("sector_proxy_source") or "yfinance").strip(),
                "leader_rank": int(float(row.get("leader_rank") or "0") or 0),
                "ticker": ticker,
                "display_name": str(row.get("display_name") or ticker).strip(),
                "quote_symbol": str(row.get("quote_symbol") or ticker).strip(),
                "active": _parse_bool(row.get("active"), default=True),
            }
        )
    return normalized


def normalize_quality_input_rows(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    normalized: list[dict[str, object]] = []
    for row in rows:
        ticker = str(row.get("ticker") or "").strip()
        if not ticker:
            continue
        normalized.append(
            {
                "ticker": ticker,
                "display_name": str(row.get("display_name") or ticker).strip(),
                "sector_key": str(row.get("sector_key") or "").strip() or None,
                "brand_score": _safe_float(row.get("brand_score")) or 0.0,
                "industry_leadership_score": _safe_float(row.get("industry_leadership_score")) or 0.0,
                "growth_runway_score": _safe_float(row.get("growth_runway_score")) or 0.0,
                "operating_years": _safe_float(row.get("operating_years")) or 0.0,
                "notes": str(row.get("notes") or "").strip(),
            }
        )
    return normalized


def normalize_fred_series(series_id: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    spec = MACRO_BY_SERIES_ID.get(series_id, {})
    rows: list[dict[str, Any]] = []
    for item in payload.get("observations", []):
        observation_date = item.get("date")
        if not observation_date:
            continue
        rows.append(
            {
                "source": "fred",
                "series_id": series_id,
                "observation_date": observation_date,
                "value": _safe_float(item.get("value")),
                "unit": spec.get("unit"),
                "metadata": {"realtime_start": item.get("realtime_start"), "realtime_end": item.get("realtime_end")},
            }
        )
    return rows


def normalize_eia_series(series_id: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    spec = MACRO_BY_SERIES_ID.get(series_id, {})
    raw_points = payload.get("response", {}).get("data") or payload.get("series", [{}])[0].get("data") or []
    rows: list[dict[str, Any]] = []
    for point in raw_points:
        if isinstance(point, dict):
            observation_date = point.get("period") or point.get("date")
            value = point.get("value")
        elif isinstance(point, list) and len(point) >= 2:
            observation_date = point[0]
            value = point[1]
        else:
            continue
        if not observation_date:
            continue
        rows.append(
            {
                "source": "eia",
                "series_id": series_id,
                "observation_date": str(observation_date)[:10],
                "value": _safe_float(value),
                "unit": spec.get("unit"),
                "metadata": {"raw_period": observation_date},
            }
        )
    return rows


def normalize_yfinance_chart(ticker: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    result = payload.get("chart", {}).get("result", [])
    if not result:
        return []
    first = result[0]
    timestamps = first.get("timestamp") or []
    quote = (first.get("indicators", {}).get("quote") or [{}])[0]
    adj = (first.get("indicators", {}).get("adjclose") or [{}])[0]
    interval = first.get("meta", {}).get("dataGranularity", "1d")
    rows: list[dict[str, Any]] = []
    for index, ts in enumerate(timestamps):
        rows.append(
            {
                "source": "yfinance",
                "ticker": ticker,
                "interval": interval,
                "ts": _iso_from_epoch(ts),
                "open": _safe_float((quote.get("open") or [None])[index]),
                "high": _safe_float((quote.get("high") or [None])[index]),
                "low": _safe_float((quote.get("low") or [None])[index]),
                "close": _safe_float((quote.get("close") or [None])[index]),
                "volume": _safe_float((quote.get("volume") or [None])[index]),
                "adjusted_close": _safe_float((adj.get("adjclose") or [None])[index]),
                "metadata": {"currency": first.get("meta", {}).get("currency")},
            }
        )
    return rows


def normalize_sec_submissions(ticker: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    recent = payload.get("filings", {}).get("recent", {})
    forms = recent.get("form") or []
    filing_dates = recent.get("filingDate") or []
    accession_numbers = recent.get("accessionNumber") or []
    primary_documents = recent.get("primaryDocument") or []
    cik = str(payload.get("cik", "")).zfill(10)
    rows: list[dict[str, Any]] = []
    for index, form in enumerate(forms[:10]):
        filed_at = _iso_from_date(filing_dates[index] if index < len(filing_dates) else None)
        accession_number = accession_numbers[index] if index < len(accession_numbers) else f"{ticker}-{index}"
        primary_document = primary_documents[index] if index < len(primary_documents) else ""
        rows.append(
            {
                "event_key": f"{ticker}-{accession_number}",
                "title": f"{ticker} {form} filing",
                "status": "filed",
                "event_date": filed_at,
                "impact_score": None,
                "tags": [ticker.lower(), "sec", str(form).lower()],
                "notes": f"{payload.get('name', ticker)} submitted {form}.",
                "source_ref": f"https://www.sec.gov/Archives/edgar/data/{cik}/{str(accession_number).replace('-', '')}/{primary_document}" if primary_document else None,
            }
        )
    return rows


def build_ingest_preview(source: str) -> dict[str, object]:
    if source == "sheet-sync":
        return {
            "source": "sheet-sync",
            "sector_universe_csv_url": settings.sector_universe_csv_url or "fallback:sample-sector-universe",
            "quality_inputs_csv_url": settings.quality_inputs_csv_url or "fallback:sample-quality-inputs",
            "freshness_hours": 6,
        }
    if source == "quotes-sync":
        tickers = sorted(
            {
                str(row.get("quote_symbol"))
                for row in SECTOR_UNIVERSE_ROWS
                if row.get("quote_symbol")
            }
            | {
                str(row.get("sector_proxy_symbol"))
                for row in SECTOR_UNIVERSE_ROWS
                if row.get("sector_proxy_symbol")
            }
        )
        return {
            "source": "quotes-sync",
            "tickers": tickers,
            "count": len(tickers),
            "freshness_hours": 1,
        }
    if source == "fred":
        descriptor = FREDMacroProvider().get_series("DGS10", _default_start(), _default_end())
    elif source == "eia":
        descriptor = EIAMacroProvider().get_series("NG.RNGWHHD.D", _default_start(), _default_end())
    elif source == "sec":
        descriptor = SECSubmissionsProvider().get_submissions("1035002", settings.sec_user_agent)
    else:
        descriptor = YFinancePriceProvider().get_history(
            "VLO",
            str(int(datetime.now(timezone.utc).timestamp()) - 86400 * 30),
            str(int(datetime.now(timezone.utc).timestamp())),
            "1d",
        )

    return {
        "source": descriptor.source,
        "url": descriptor.url,
        "params": descriptor.params,
        "freshness_hours": descriptor.freshness_hours,
    }


@dataclass
class IngestService:
    repository: SupabaseRepository | None = None

    def __post_init__(self) -> None:
        self.repository = self.repository or build_repository()

    def _persist_macro_rows(self, rows: list[dict[str, Any]], dry_run: bool) -> int:
        if dry_run or self.repository is None:
            return len(rows)
        return len(self.repository.upsert_macro_series(rows))

    def _persist_price_rows(self, rows: list[dict[str, Any]], dry_run: bool) -> int:
        if dry_run or self.repository is None:
            return len(rows)
        return len(self.repository.upsert_market_prices(rows))

    def _persist_events(self, rows: list[dict[str, Any]], dry_run: bool) -> int:
        if dry_run or self.repository is None:
            return len(rows)
        return len(self.repository.insert_thesis_events(rows))

    def _persist_quality_profiles(self, rows: list[dict[str, Any]], dry_run: bool) -> int:
        if dry_run or self.repository is None:
            return len(rows)
        return len(self.repository.upsert_quality_profiles(rows))

    def _load_sector_universe(self) -> tuple[list[dict[str, object]], str]:
        if settings.sector_universe_csv_url:
            text = fetch_text(settings.sector_universe_csv_url, timeout_seconds=settings.supabase_timeout_seconds)
            return normalize_sector_universe_rows(parse_sheet_csv(text)), "google-sheet"
        return [dict(row) for row in SECTOR_UNIVERSE_ROWS], "sample seed"

    def _load_quality_inputs(self) -> tuple[list[dict[str, object]], str]:
        if settings.quality_inputs_csv_url:
            text = fetch_text(settings.quality_inputs_csv_url, timeout_seconds=settings.supabase_timeout_seconds)
            return normalize_quality_input_rows(parse_sheet_csv(text)), "google-sheet"
        return [dict(row) for row in QUALITY_INPUT_ROWS], "sample seed"

    def ingest_macro_source(self, source: str, *, start: str | None = None, end: str | None = None, dry_run: bool = False) -> dict[str, Any]:
        start = start or _default_start()
        end = end or _default_end()
        provider = FREDMacroProvider() if source == "fred" else EIAMacroProvider()
        rows: list[dict[str, Any]] = []
        previews: list[dict[str, Any]] = []
        for spec in MACRO_SERIES_CATALOG:
            if spec["source"] != source:
                continue
            descriptor = provider.get_series(spec["series_id"], start, end)
            payload = fetch_json(
                descriptor,
                extra_params={"api_key": settings.fred_api_key if source == "fred" else settings.eia_api_key},
                timeout_seconds=settings.supabase_timeout_seconds,
            )
            normalized = normalize_fred_series(spec["series_id"], payload) if source == "fred" else normalize_eia_series(spec["series_id"], payload)
            rows.extend(normalized)
            previews.append({"series_id": spec["series_id"], "rows": len(normalized), "url": descriptor.url})
        stored_rows = self._persist_macro_rows(rows, dry_run)
        return {"source": source, "dry_run": dry_run, "stored_rows": stored_rows, "series_processed": len(previews), "preview": previews}

    def ingest_prices(
        self,
        *,
        tickers: list[str] | None = None,
        start_epoch: int | None = None,
        end_epoch: int | None = None,
        interval: str = "1d",
        dry_run: bool = False,
    ) -> dict[str, Any]:
        active_tickers = tickers or list(CORE_TICKERS)
        start_epoch = start_epoch or int((datetime.now(timezone.utc) - timedelta(days=30)).timestamp())
        end_epoch = end_epoch or int(datetime.now(timezone.utc).timestamp())
        provider = YFinancePriceProvider()
        rows: list[dict[str, Any]] = []
        previews: list[dict[str, Any]] = []
        for ticker in active_tickers:
            descriptor = provider.get_history(ticker, str(start_epoch), str(end_epoch), interval)
            payload = fetch_json(descriptor, timeout_seconds=settings.supabase_timeout_seconds)
            normalized = normalize_yfinance_chart(ticker, payload)
            rows.extend(normalized)
            previews.append({"ticker": ticker, "rows": len(normalized), "url": descriptor.url})
        stored_rows = self._persist_price_rows(rows, dry_run)
        return {"source": "yfinance", "dry_run": dry_run, "stored_rows": stored_rows, "tickers_processed": len(previews), "preview": previews}

    def ingest_sec_events(self, *, ticker_cik_map: dict[str, str] | None = None, dry_run: bool = False) -> dict[str, Any]:
        mapping = ticker_cik_map or settings.sec_ticker_cik_map or SEC_TICKER_CIK_MAP
        provider = SECSubmissionsProvider()
        rows: list[dict[str, Any]] = []
        previews: list[dict[str, Any]] = []
        for ticker, cik in mapping.items():
            descriptor = provider.get_submissions(cik, settings.sec_user_agent)
            payload = fetch_json(descriptor, extra_headers={"User-Agent": settings.sec_user_agent}, timeout_seconds=settings.supabase_timeout_seconds)
            normalized = normalize_sec_submissions(ticker, payload)
            rows.extend(normalized)
            previews.append({"ticker": ticker, "rows": len(normalized), "url": descriptor.url})
        stored_rows = self._persist_events(rows, dry_run)
        return {"source": "sec", "dry_run": dry_run, "stored_rows": stored_rows, "tickers_processed": len(previews), "preview": previews}

    def ingest_sheet_sync(self, *, dry_run: bool = False) -> dict[str, Any]:
        sector_rows, sector_source = self._load_sector_universe()
        quality_rows, quality_source = self._load_quality_inputs()
        quality_profiles = [
            {
                **row,
                "quality_score": quality_score(
                    QualityInputs(
                        ticker=str(row["ticker"]),
                        brand_score=float(row["brand_score"]),
                        industry_leadership_score=float(row["industry_leadership_score"]),
                        growth_runway_score=float(row["growth_runway_score"]),
                        operating_years=float(row["operating_years"]),
                        notes=str(row.get("notes") or ""),
                    )
                ),
                "updated_at": _iso_from_date(_default_end()) or datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                "metadata": {"source": quality_source},
            }
            for row in quality_rows
        ]
        stored_profiles = self._persist_quality_profiles(quality_profiles, dry_run)
        sectors = sorted({str(row["sector_key"]) for row in sector_rows if row.get("sector_key")})
        return {
            "source": "sheet-sync",
            "dry_run": dry_run,
            "sector_source": sector_source,
            "quality_source": quality_source,
            "sector_rows": len(sector_rows),
            "quality_rows": len(quality_rows),
            "stored_quality_profiles": stored_profiles,
            "sectors": sectors,
        }

    def ingest_quotes_sync(self, *, dry_run: bool = False) -> dict[str, Any]:
        sector_rows, sector_source = self._load_sector_universe()
        tickers = sorted(
            {
                str(row["quote_symbol"])
                for row in sector_rows
                if row.get("active", True) and row.get("quote_symbol")
            }
            | {
                str(row["sector_proxy_symbol"])
                for row in sector_rows
                if row.get("active", True) and row.get("sector_proxy_symbol")
            }
        )
        result = self.ingest_prices(tickers=tickers, dry_run=dry_run)
        result["source"] = "quotes-sync"
        result["universe_source"] = sector_source
        return result

    def run(self, source: str, *, dry_run: bool = False) -> dict[str, Any]:
        if source == "sheet-sync":
            return self.ingest_sheet_sync(dry_run=dry_run)
        if source == "quotes-sync":
            return self.ingest_quotes_sync(dry_run=dry_run)
        if source == "fred":
            return self.ingest_macro_source("fred", dry_run=dry_run)
        if source == "eia":
            return self.ingest_macro_source("eia", dry_run=dry_run)
        if source == "yfinance":
            return self.ingest_prices(dry_run=dry_run)
        if source == "sec":
            return self.ingest_sec_events(dry_run=dry_run)
        if source == "all":
            return {
                "source": "all",
                "dry_run": dry_run,
                "results": [
                    self.ingest_sheet_sync(dry_run=dry_run),
                    self.ingest_macro_source("fred", dry_run=dry_run),
                    self.ingest_macro_source("eia", dry_run=dry_run),
                    self.ingest_quotes_sync(dry_run=dry_run),
                    self.ingest_sec_events(dry_run=dry_run),
                ],
            }
        raise ValueError(f"Unsupported ingest source: {source}")
