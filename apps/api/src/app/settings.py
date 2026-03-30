from __future__ import annotations

import json
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    timezone: str = os.getenv("CHESSBOARD_TIMEZONE", "Asia/Seoul")
    supabase_url: str = os.getenv("SUPABASE_URL", "")
    supabase_anon_key: str = os.getenv("SUPABASE_ANON_KEY", "")
    supabase_service_role_key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    supabase_schema: str = os.getenv("SUPABASE_SCHEMA", "public")
    supabase_timeout_seconds: float = float(os.getenv("SUPABASE_TIMEOUT_SECONDS", "10"))
    api_title: str = "CHESSBOARD API"
    api_version: str = "0.1.0"
    fred_api_key: str = os.getenv("FRED_API_KEY", "")
    eia_api_key: str = os.getenv("EIA_API_KEY", "")
    sec_user_agent: str = os.getenv("SEC_USER_AGENT", "CHESSBOARD/0.1 contact@example.com")
    sec_ticker_cik_map_json: str = os.getenv("SEC_TICKER_CIK_MAP_JSON", "")
    sector_universe_csv_url: str = os.getenv("SECTOR_UNIVERSE_CSV_URL", "")
    quality_inputs_csv_url: str = os.getenv("QUALITY_INPUTS_CSV_URL", "")

    @property
    def supabase_api_key(self) -> str:
        return self.supabase_service_role_key or self.supabase_anon_key

    @property
    def supabase_enabled(self) -> bool:
        return bool(self.supabase_url and self.supabase_api_key)

    @property
    def sec_ticker_cik_map(self) -> dict[str, str]:
        if not self.sec_ticker_cik_map_json:
            return {}
        try:
            raw = json.loads(self.sec_ticker_cik_map_json)
        except json.JSONDecodeError:
            return {}
        if not isinstance(raw, dict):
            return {}
        return {str(key).upper(): str(value) for key, value in raw.items()}


settings = Settings()
