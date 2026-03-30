from __future__ import annotations

import unittest
from pathlib import Path


class SchemaContractTests(unittest.TestCase):
    def test_required_tables_exist_in_initial_migration(self) -> None:
        sql = Path("supabase/migrations/0001_init.sql").read_text(encoding="utf-8")
        for table_name in [
            "macro_series",
            "market_prices",
            "thesis_events",
            "signal_snapshots",
            "positions",
            "journal_entries",
            "forecast_records",
            "forecast_outcomes",
            "experiment_runs",
            "rule_versions",
            "alert_logs",
            "order_intents",
        ]:
            self.assertIn(f"create table if not exists {table_name}", sql)

    def test_required_constraints_exist_in_initial_migration(self) -> None:
        sql = Path("supabase/migrations/0001_init.sql").read_text(encoding="utf-8")
        self.assertIn("internal_action text not null check", sql)
        self.assertIn("display_action text not null check", sql)
        self.assertIn("stage text not null check", sql)
        self.assertIn("status text not null check (status in ('baseline', 'keep', 'discard', 'crash', 'shadow'))", sql)
        self.assertIn("forecast_id uuid not null unique", sql)
        self.assertIn("miss_reason text", sql)
        self.assertIn("alpaca-paper", Path("supabase/seed.sql").read_text(encoding="utf-8"))

    def test_schema_reference_file_tracks_canonical_constraints(self) -> None:
        sql = Path("supabase/schema_v1.sql").read_text(encoding="utf-8")
        for fragment in [
            "create extension if not exists pgcrypto;",
            "internal_action text not null check",
            "display_action text not null check",
            "unique (ticker, as_of, rule_version)",
            "create index if not exists idx_signal_snapshots_ticker_asof",
            "create index if not exists idx_forecast_records_target_asof",
            "create index if not exists idx_experiment_runs_batch",
        ]:
            self.assertIn(fragment, sql)


if __name__ == "__main__":
    unittest.main()
