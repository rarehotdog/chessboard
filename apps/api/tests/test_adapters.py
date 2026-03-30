from __future__ import annotations

import unittest

from app.adapters import EIAMacroProvider, FREDMacroProvider, SECCompanyFactsProvider, SECSubmissionsProvider, YFinancePriceProvider


class AdapterTests(unittest.TestCase):
    def test_fred_provider_builds_macro_request(self) -> None:
        descriptor = FREDMacroProvider().get_series("DGS10", "2026-03-01", "2026-03-30")
        self.assertEqual("fred", descriptor.source)
        self.assertEqual("DGS10", descriptor.params["series_id"])

    def test_eia_provider_uses_series_specific_url(self) -> None:
        descriptor = EIAMacroProvider().get_series("NG.RNGWHHD.D", "2026-03-01", "2026-03-30")
        self.assertIn("NG.RNGWHHD.D", descriptor.url)

    def test_sec_provider_embeds_cik(self) -> None:
        descriptor = SECCompanyFactsProvider().get_companyfacts("0000789019", "agent")
        self.assertIn("CIK0000789019.json", descriptor.url)
        self.assertEqual("agent", descriptor.params["User-Agent"])

    def test_sec_submissions_provider_zero_pads_cik(self) -> None:
        descriptor = SECSubmissionsProvider().get_submissions("789019", "agent")
        self.assertIn("CIK0000789019.json", descriptor.url)
        self.assertEqual("agent", descriptor.params["User-Agent"])

    def test_yfinance_price_provider_supports_history_and_quote(self) -> None:
        provider = YFinancePriceProvider()
        history = provider.get_history("VLO", "1709251200", "1711756800", "1d")
        quote = provider.get_quote("VLO")
        self.assertEqual("yfinance", history.source)
        self.assertEqual("1d", quote.params["interval"])


if __name__ == "__main__":
    unittest.main()
