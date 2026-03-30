from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.providers.interfaces import MacroProvider, PriceProvider


@dataclass(frozen=True)
class RequestDescriptor:
    source: str
    url: str
    params: dict[str, Any]
    freshness_hours: int


class FREDMacroProvider(MacroProvider):
    base_url = "https://api.stlouisfed.org/fred/series/observations"

    def get_series(self, series_id: str, start: str, end: str) -> RequestDescriptor:
        return RequestDescriptor(
            source="fred",
            url=self.base_url,
            params={"series_id": series_id, "observation_start": start, "observation_end": end, "file_type": "json"},
            freshness_hours=24,
        )


class EIAMacroProvider(MacroProvider):
    base_url = "https://api.eia.gov/v2/seriesid/"

    def get_series(self, series_id: str, start: str, end: str) -> RequestDescriptor:
        return RequestDescriptor(
            source="eia",
            url=f"{self.base_url}{series_id}",
            params={"start": start, "end": end},
            freshness_hours=24,
        )


class YFinancePriceProvider(PriceProvider):
    base_url = "https://query1.finance.yahoo.com/v8/finance/chart/"

    def get_history(self, symbol: str, start: str, end: str, interval: str) -> RequestDescriptor:
        return RequestDescriptor(
            source="yfinance",
            url=f"{self.base_url}{symbol}",
            params={"period1": start, "period2": end, "interval": interval},
            freshness_hours=1,
        )

    def get_quote(self, symbol: str) -> RequestDescriptor:
        return RequestDescriptor(
            source="yfinance",
            url=f"{self.base_url}{symbol}",
            params={"interval": "1d", "range": "1d"},
            freshness_hours=1,
        )


class SECCompanyFactsProvider:
    base_url = "https://data.sec.gov/api/xbrl/companyfacts/"

    def get_companyfacts(self, cik: str, user_agent: str) -> RequestDescriptor:
        return RequestDescriptor(
            source="sec",
            url=f"{self.base_url}CIK{cik}.json",
            params={"User-Agent": user_agent},
            freshness_hours=48,
        )


class SECSubmissionsProvider:
    base_url = "https://data.sec.gov/submissions/"

    def get_submissions(self, cik: str, user_agent: str) -> RequestDescriptor:
        normalized_cik = cik.zfill(10)
        return RequestDescriptor(
            source="sec",
            url=f"{self.base_url}CIK{normalized_cik}.json",
            params={"User-Agent": user_agent},
            freshness_hours=48,
        )
