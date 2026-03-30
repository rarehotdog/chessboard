-- CHESSBOARD canonical schema v1
-- Source of truth mirror for docs and local review.

create extension if not exists pgcrypto;

create table if not exists macro_series (
  id bigserial primary key,
  source text not null,
  series_id text not null,
  observation_date date not null,
  value numeric,
  unit text,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  unique(source, series_id, observation_date)
);

create index if not exists idx_macro_series_series_date
  on macro_series(series_id, observation_date desc);

create table if not exists market_prices (
  id bigserial primary key,
  source text not null,
  ticker text not null,
  interval text not null default '1d',
  ts timestamptz not null,
  open numeric,
  high numeric,
  low numeric,
  close numeric,
  volume numeric,
  adjusted_close numeric,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  unique(source, ticker, interval, ts)
);

create index if not exists idx_market_prices_ticker_ts
  on market_prices(ticker, ts desc);

create table if not exists thesis_events (
  id uuid primary key default gen_random_uuid(),
  event_key text not null,
  title text not null,
  status text not null,
  event_date timestamptz,
  impact_score numeric,
  tags text[] not null default '{}',
  notes text,
  source_ref text,
  created_at timestamptz not null default now()
);

create table if not exists signal_snapshots (
  id uuid primary key default gen_random_uuid(),
  as_of timestamptz not null,
  ticker text not null,
  regime_score numeric,
  stock_score numeric,
  internal_action text not null check (internal_action in ('BUY', 'SCALE_IN', 'REDUCE', 'WATCH')),
  display_action text not null check (display_action in ('buy', 'hold', 'sell')),
  confidence numeric,
  why_now text not null,
  invalidation text not null,
  explanations jsonb not null default '[]'::jsonb,
  inputs_summary jsonb not null default '{}'::jsonb,
  rule_version text not null,
  created_at timestamptz not null default now(),
  unique (ticker, as_of, rule_version)
);

create index if not exists idx_signal_snapshots_ticker_asof
  on signal_snapshots(ticker, as_of desc);

create table if not exists sector_universe_snapshots (
  id uuid primary key default gen_random_uuid(),
  as_of timestamptz not null,
  region text not null,
  sector_key text not null,
  sector_label text not null,
  proxy_symbol text not null,
  volume_change_pct numeric,
  ytd_return_pct numeric,
  distance_from_high_pct numeric,
  distance_from_low_pct numeric,
  sector_flow_score numeric,
  entry_score numeric,
  leaders jsonb not null default '[]'::jsonb,
  source_label text,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  unique (sector_key, as_of)
);

create index if not exists idx_sector_universe_snapshots_region_asof
  on sector_universe_snapshots(region, as_of desc);

create table if not exists quality_profiles (
  id uuid primary key default gen_random_uuid(),
  ticker text not null unique,
  display_name text not null,
  sector_key text,
  brand_score numeric,
  industry_leadership_score numeric,
  growth_runway_score numeric,
  operating_years numeric,
  quality_score numeric,
  notes text,
  metadata jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now(),
  created_at timestamptz not null default now()
);

create table if not exists positions (
  id uuid primary key default gen_random_uuid(),
  ticker text not null,
  quantity numeric not null default 0,
  avg_price numeric,
  current_price numeric,
  target_weight numeric,
  notes text,
  source text not null default 'manual',
  updated_at timestamptz not null default now(),
  created_at timestamptz not null default now()
);

create table if not exists order_intents (
  id uuid primary key default gen_random_uuid(),
  ticker text not null,
  side text not null check (side in ('buy', 'sell', 'reduce', 'exit')),
  quantity numeric,
  notional numeric,
  intent_reason text,
  source_signal_id uuid references signal_snapshots(id),
  status text not null default 'draft' check (status in ('draft', 'queued', 'archived')),
  broker text not null default 'none',
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create table if not exists journal_entries (
  id uuid primary key default gen_random_uuid(),
  entry_type text not null default 'note',
  ticker text,
  title text,
  body text not null,
  tags text[] not null default '{}',
  created_at timestamptz not null default now()
);

create table if not exists forecast_records (
  id uuid primary key default gen_random_uuid(),
  as_of timestamptz not null,
  target_type text not null,
  target_id text not null,
  horizon text not null,
  predicted_direction text,
  confidence numeric,
  expected_range_low numeric,
  expected_range_high numeric,
  top_drivers jsonb not null default '[]'::jsonb,
  rule_version text not null,
  batch_id text,
  created_at timestamptz not null default now()
);

create index if not exists idx_forecast_records_target_asof
  on forecast_records(target_type, target_id, as_of desc);

create table if not exists forecast_outcomes (
  id uuid primary key default gen_random_uuid(),
  forecast_id uuid not null unique references forecast_records(id) on delete cascade,
  resolved_at timestamptz not null,
  actual_direction text,
  actual_return numeric,
  actual_range_low numeric,
  actual_range_high numeric,
  hit_or_miss boolean,
  magnitude_error numeric,
  confidence_error numeric,
  timing_error numeric,
  miss_reason text,
  notes text,
  created_at timestamptz not null default now()
);

create table if not exists experiment_runs (
  id uuid primary key default gen_random_uuid(),
  batch_id text not null,
  candidate_id text not null,
  parent_rule_version text,
  candidate_rule_version text not null,
  status text not null check (status in ('baseline', 'keep', 'discard', 'crash', 'shadow')),
  score numeric,
  max_drawdown numeric,
  turnover numeric,
  notes text,
  metrics jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists idx_experiment_runs_batch
  on experiment_runs(batch_id, created_at desc);

create table if not exists rule_versions (
  id uuid primary key default gen_random_uuid(),
  rule_version text not null unique,
  parent_rule_version text,
  stage text not null check (stage in ('candidate', 'shadow', 'active', 'retired')),
  summary text,
  config_blob jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create table if not exists alert_logs (
  id uuid primary key default gen_random_uuid(),
  channel text not null,
  alert_type text not null,
  payload jsonb not null default '{}'::jsonb,
  status text not null default 'queued' check (status in ('queued', 'prepared', 'sent', 'failed')),
  sent_at timestamptz,
  created_at timestamptz not null default now()
);
