from __future__ import annotations

import unittest
from unittest.mock import patch

from app.services.ingestion import (
    IngestService,
    normalize_quality_input_rows,
    normalize_sector_universe_rows,
    normalize_eia_series,
    normalize_fred_series,
    normalize_sec_submissions,
    normalize_yfinance_chart,
    parse_sheet_csv,
)


class _RepositoryStub:
    def __init__(self) -> None:
        self.price_rows: list[dict[str, object]] = []
        self.quality_rows: list[dict[str, object]] = []

    def upsert_market_prices(self, rows: list[dict[str, object]]) -> list[dict[str, object]]:
        self.price_rows.extend(rows)
        return rows

    def upsert_quality_profiles(self, rows: list[dict[str, object]]) -> list[dict[str, object]]:
        self.quality_rows.extend(rows)
        return rows


class IngestionTests(unittest.TestCase):
    def test_normalize_fred_series_returns_macro_rows(self) -> None:
        rows = normalize_fred_series(
            "DGS10",
            {
                "observations": [
                    {"date": "2026-03-28", "value": "4.12", "realtime_start": "2026-03-28", "realtime_end": "2026-03-28"},
                    {"date": "2026-03-29", "value": ".", "realtime_start": "2026-03-29", "realtime_end": "2026-03-29"},
                ]
            },
        )
        self.assertEqual(2, len(rows))
        self.assertEqual("fred", rows[0]["source"])
        self.assertIsNone(rows[1]["value"])

    def test_normalize_eia_series_handles_response_shape(self) -> None:
        rows = normalize_eia_series(
            "NG.RNGWHHD.D",
            {"response": {"data": [{"period": "2026-03-28", "value": "2.41"}]}},
        )
        self.assertEqual("eia", rows[0]["source"])
        self.assertEqual("2026-03-28", rows[0]["observation_date"])

    def test_normalize_yfinance_chart_returns_price_rows(self) -> None:
        rows = normalize_yfinance_chart(
            "VLO",
            {
                "chart": {
                    "result": [
                        {
                            "timestamp": [1711756800, 1711843200],
                            "meta": {"dataGranularity": "1d", "currency": "USD"},
                            "indicators": {
                                "quote": [
                                    {
                                        "open": [160.0, 161.0],
                                        "high": [162.0, 164.0],
                                        "low": [159.0, 160.5],
                                        "close": [161.5, 163.2],
                                        "volume": [1000, 1200],
                                    }
                                ],
                                "adjclose": [{"adjclose": [161.4, 163.1]}],
                            },
                        }
                    ]
                }
            },
        )
        self.assertEqual(2, len(rows))
        self.assertEqual("VLO", rows[0]["ticker"])
        self.assertEqual("1d", rows[0]["interval"])

    def test_normalize_sec_submissions_extracts_filing_events(self) -> None:
        rows = normalize_sec_submissions(
            "VLO",
            {
                "cik": "1035002",
                "name": "Valero Energy",
                "filings": {
                    "recent": {
                        "form": ["10-K"],
                        "filingDate": ["2026-02-10"],
                        "accessionNumber": ["0001035002-26-000001"],
                        "primaryDocument": ["vlo-20251231x10k.htm"],
                    }
                },
            },
        )
        self.assertEqual(1, len(rows))
        self.assertIn("10-K", rows[0]["title"])
        self.assertIn("sec", rows[0]["tags"])

    def test_ingest_prices_persists_rows_when_write_enabled(self) -> None:
        repository = _RepositoryStub()
        sample_payload = {
            "chart": {
                "result": [
                    {
                        "timestamp": [1711756800],
                        "meta": {"dataGranularity": "1d", "currency": "USD"},
                        "indicators": {
                            "quote": [{"open": [160.0], "high": [162.0], "low": [159.0], "close": [161.5], "volume": [1000]}],
                            "adjclose": [{"adjclose": [161.4]}],
                        },
                    }
                ]
            }
        }
        with patch("app.services.ingestion.fetch_json", return_value=sample_payload):
            result = IngestService(repository=repository).ingest_prices(tickers=["VLO"], dry_run=False)
        self.assertEqual(1, result["stored_rows"])
        self.assertEqual(1, len(repository.price_rows))

    def test_parse_sheet_csv_and_normalize_sector_rows(self) -> None:
        rows = parse_sheet_csv(
            "region,sector_key,sector_label,sector_proxy_symbol,sector_proxy_source,leader_rank,ticker,display_name,quote_symbol,active\n"
            "US,us-power-grid,Power & Grid,XLU,yfinance,1,PWR,Quanta Services,PWR,true\n"
        )
        normalized = normalize_sector_universe_rows(rows)
        self.assertEqual("us-power-grid", normalized[0]["sector_key"])
        self.assertEqual("PWR", normalized[0]["quote_symbol"])

    def test_normalize_quality_input_rows_and_sheet_sync(self) -> None:
        repository = _RepositoryStub()
        sector_csv = (
            "region,sector_key,sector_label,sector_proxy_symbol,sector_proxy_source,leader_rank,ticker,display_name,quote_symbol,active\n"
            "US,us-power-grid,Power & Grid,XLU,yfinance,1,PWR,Quanta Services,PWR,true\n"
        )
        quality_csv = (
            "ticker,display_name,sector_key,brand_score,industry_leadership_score,growth_runway_score,operating_years,notes\n"
            "PWR,Quanta Services,us-power-grid,84,88,84,28,grid leader\n"
        )
        with patch.object(
            IngestService,
            "_load_sector_universe",
            return_value=(normalize_sector_universe_rows(parse_sheet_csv(sector_csv)), "google-sheet"),
        ), patch.object(
            IngestService,
            "_load_quality_inputs",
            return_value=(normalize_quality_input_rows(parse_sheet_csv(quality_csv)), "google-sheet"),
        ):
            result = IngestService(repository=repository).ingest_sheet_sync(dry_run=False)
        self.assertEqual(1, result["stored_quality_profiles"])
        self.assertEqual(1, len(repository.quality_rows))


if __name__ == "__main__":
    unittest.main()
