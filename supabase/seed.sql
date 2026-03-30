insert into macro_series (source, series_id, observation_date, value, unit, metadata)
values
  ('fred', 'DGS10', date '2026-03-30', 4.18, 'percent', '{"label":"U.S. 10Y"}'::jsonb),
  ('fred', 'DTWEXBGS', date '2026-03-30', 121.4, 'index', '{"label":"Dollar Index"}'::jsonb),
  ('fred', 'VIXCLS', date '2026-03-30', 16.8, 'index', '{"label":"VIX"}'::jsonb),
  ('fred', 'DCOILWTICO', date '2026-03-30', 81.2, 'usd_per_barrel', '{"label":"WTI"}'::jsonb),
  ('eia', 'NG.RNGWHHD.D', date '2026-03-30', 2.41, 'usd_per_mmbtu', '{"label":"Henry Hub"}'::jsonb),
  ('fred', 'PCOPP_USD', date '2026-03-30', 9082, 'usd_per_metric_ton', '{"label":"Copper"}'::jsonb)
on conflict (source, series_id, observation_date) do nothing;

insert into market_prices (source, ticker, interval, ts, open, high, low, close, volume, adjusted_close, metadata)
values
  ('yfinance', 'VLO', '1d', timestamptz '2026-03-30 20:00:00+00', 160.2, 165.1, 159.7, 164.28, 1200000, 164.28, '{"company_name":"Valero Energy"}'::jsonb),
  ('yfinance', 'SLB', '1d', timestamptz '2026-03-30 20:00:00+00', 51.9, 52.2, 50.8, 51.16, 940000, 51.16, '{"company_name":"Schlumberger"}'::jsonb),
  ('yfinance', 'PWR', '1d', timestamptz '2026-03-30 20:00:00+00', 281.5, 288.2, 280.1, 287.14, 640000, 287.14, '{"company_name":"Quanta Services"}'::jsonb),
  ('yfinance', 'GEV', '1d', timestamptz '2026-03-30 20:00:00+00', 172.1, 176.3, 171.4, 175.80, 520000, 175.80, '{"company_name":"GE Vernova"}'::jsonb),
  ('yfinance', 'CAT', '1d', timestamptz '2026-03-30 20:00:00+00', 336.8, 339.1, 334.9, 338.42, 430000, 338.42, '{"company_name":"Caterpillar"}'::jsonb),
  ('yfinance', 'VMC', '1d', timestamptz '2026-03-30 20:00:00+00', 271.3, 274.8, 270.9, 274.06, 350000, 274.06, '{"company_name":"Vulcan Materials"}'::jsonb),
  ('yfinance', 'FCX', '1d', timestamptz '2026-03-30 20:00:00+00', 40.3, 40.5, 38.8, 39.11, 1100000, 39.11, '{"company_name":"Freeport-McMoRan"}'::jsonb)
on conflict (source, ticker, interval, ts) do nothing;

insert into thesis_events (event_key, title, status, event_date, impact_score, tags, notes, source_ref)
values
  ('power-capex', 'Utility capex momentum remains firm', 'active', timestamptz '2026-03-30 07:00:00+09', 0.79, '{"pwr","gev","grid"}', 'Supports power equipment and infrastructure demand.', 'fred:DGS10'),
  ('crack-spread', 'Refining spread recovery', 'active', timestamptz '2026-03-30 07:00:00+09', 0.74, '{"vlo","energy"}', 'Favors VLO after margin compression eased.', 'eia:PET.R321US2.D')
on conflict do nothing;

insert into rule_versions (rule_version, parent_rule_version, stage, summary, config_blob)
values
  ('v1-baseline', null, 'active', 'Initial canonical rule pack for CHESSBOARD v1.', '{"regime":{"liquidity_weight":0.20,"rates_usd_weight":0.25,"vol_credit_weight":0.20,"energy_materials_weight":0.20,"thesis_event_weight":0.15},"thresholds":{"buy_regime_min":60,"buy_stock_min":70,"scale_in_regime_min":45,"scale_in_stock_min":55,"reduce_regime_max":40,"reduce_stock_max":45}}'::jsonb),
  ('v1-shadow-001', 'v1-baseline', 'shadow', 'Candidate shadow rule pack from Night Lab.', '{"delta":"lighter SELL override for temporary crack spread dips"}'::jsonb)
on conflict (rule_version) do nothing;

insert into signal_snapshots (
  as_of,
  ticker,
  regime_score,
  stock_score,
  internal_action,
  display_action,
  confidence,
  why_now,
  invalidation,
  explanations,
  inputs_summary,
  rule_version
)
values
  (timestamptz '2026-03-30 07:00:00+09', 'VLO', 64, 72, 'BUY', 'buy', 0.78, 'Regime is supportive and crack spread has recovered.', 'Reduce if crack spread collapses again or refining margin turns negative.', '["Regime 우호 + 정유마진 회복", "단기 변동성보다 이익 민감도 우세"]'::jsonb, '{"catalysts":["crack spread","cash flow"],"drivers":["energy","rates"]}'::jsonb, 'v1-baseline'),
  (timestamptz '2026-03-30 07:00:00+09', 'PWR', 64, 75, 'BUY', 'buy', 0.81, 'Grid capex and backlog trends remain strong.', 'Reduce if utility order flow softens materially.', '["전력 인프라 수요 견조", "카탈리스트와 추세가 동시에 우호"]'::jsonb, '{"catalysts":["grid demand","utility capex"],"drivers":["power","infrastructure"]}'::jsonb, 'v1-baseline'),
  (timestamptz '2026-03-30 07:00:00+09', 'GEV', 64, 69, 'SCALE_IN', 'buy', 0.72, 'Power equipment demand is constructive but less clean than PWR.', 'Hold off if backlog narrative weakens or rates spike again.', '["가스터빈/그리드 수요 우호", "추가 확신은 backlog 확인 필요"]'::jsonb, '{"catalysts":["grid equipment","gas turbines"],"drivers":["power","rates"]}'::jsonb, 'v1-baseline'),
  (timestamptz '2026-03-30 07:00:00+09', 'CAT', 64, 57, 'WATCH', 'hold', 0.58, 'Demand is intact, but rates still cap upside.', 'Reduce if construction demand proxies soften.', '["장기 수요는 양호", "단기 금리 부담 상존"]'::jsonb, '{"catalysts":["construction","equipment"],"drivers":["rates","infrastructure"]}'::jsonb, 'v1-baseline'),
  (timestamptz '2026-03-30 07:00:00+09', 'VMC', 64, 55, 'WATCH', 'hold', 0.55, 'Construction demand is steady but catalyst intensity is limited.', 'Reduce if infrastructure order flow slips.', '["건설 수요 유지", "강한 상방 모멘텀은 부족"]'::jsonb, '{"catalysts":["aggregates","construction"],"drivers":["materials","infrastructure"]}'::jsonb, 'v1-baseline'),
  (timestamptz '2026-03-30 07:00:00+09', 'SLB', 64, 48, 'REDUCE', 'sell', 0.62, 'Energy cycle is still okay, but short-term volatility is elevated.', 'Move back to hold if international capex improves.', '["오프쇼어 수요는 유지", "단기 이벤트 변동성 확대"]'::jsonb, '{"catalysts":["international capex","offshore"],"drivers":["energy","policy"]}'::jsonb, 'v1-baseline'),
  (timestamptz '2026-03-30 07:00:00+09', 'FCX', 64, 41, 'REDUCE', 'sell', 0.75, 'Dollar strength and copper softness are both working against the thesis.', 'Recover only if copper momentum reaccelerates and dollar pressure fades.', '["달러 강세 + 구리 둔화", "소재주 감점 구간"]'::jsonb, '{"catalysts":["copper","usd"],"drivers":["materials","macro"]}'::jsonb, 'v1-baseline')
on conflict do nothing;

insert into positions (ticker, quantity, avg_price, current_price, target_weight, notes, source)
values
  ('PWR', 35, 251.2, 287.14, 0.18, '비중이 높아 신규 매수는 보류', 'manual'),
  ('GEV', 28, 158.4, 175.8, 0.14, '우호 시나리오 유지 시 추가 가능', 'manual'),
  ('VLO', 22, 152.7, 164.28, 0.12, '크랙스프레드 유지 시 추가 매수 가능', 'manual')
on conflict do nothing;

insert into order_intents (ticker, side, quantity, notional, intent_reason, status, broker, metadata)
values
  ('GEV', 'buy', 4, 703.2, '전력 설비 모멘텀 강화 구간에서 shadow 대비 선행 진입', 'draft', 'alpaca-paper', '{"source":"portfolio-page"}'::jsonb),
  ('FCX', 'reduce', 10, 391.1, '달러 강세 구간에서 소재주 익스포저 축소', 'draft', 'alpaca-paper', '{"source":"signal-engine"}'::jsonb)
on conflict do nothing;

insert into journal_entries (entry_type, ticker, title, body, tags)
values
  ('trade_note', 'GEV', 'Add on power backlog signal', '전력 설비 backlog와 시그널 정합성이 높아져 소량 추가를 고려.', '{"power","gev","note"}'),
  ('macro_note', null, 'Rates still the main swing factor', '10Y 상단이 다시 열리면 산업재 비중 확대는 느리게 간다.', '{"rates","macro"}')
on conflict do nothing;

insert into forecast_records (
  as_of,
  target_type,
  target_id,
  horizon,
  predicted_direction,
  confidence,
  expected_range_low,
  expected_range_high,
  top_drivers,
  rule_version,
  batch_id
)
values
  (timestamptz '2026-03-28 22:00:00+09', 'ticker', 'FCX', '3d', 'down', 0.73, -0.05, -0.01, '["usd strength","copper softness"]'::jsonb, 'v1-baseline', 'evening-2026-03-28'),
  (timestamptz '2026-03-27 22:00:00+09', 'ticker', 'PWR', '1w', 'up', 0.68, 0.02, 0.06, '["grid capex","relative strength"]'::jsonb, 'v1-baseline', 'evening-2026-03-27')
on conflict do nothing;

insert into forecast_outcomes (
  forecast_id,
  resolved_at,
  actual_direction,
  actual_return,
  actual_range_low,
  actual_range_high,
  hit_or_miss,
  magnitude_error,
  confidence_error,
  timing_error,
  miss_reason,
  notes
)
select id,
       timestamptz '2026-03-30 22:00:00+09',
       case target_id when 'FCX' then 'down' else 'up' end,
       case target_id when 'FCX' then -0.023 else 0.041 end,
       case target_id when 'FCX' then -0.031 else 0.018 end,
       case target_id when 'FCX' then -0.012 else 0.052 end,
       true,
       0.012,
       0.05,
       case target_id when 'FCX' then 1 else 0 end,
       case target_id when 'FCX' then 'timing_early' else null end,
       case target_id when 'FCX' then '방향은 맞았지만 하루 빨랐다.' else '전력 주도주 흐름 유지.' end
from forecast_records
where target_id in ('FCX', 'PWR')
on conflict do nothing;

insert into experiment_runs (
  batch_id,
  candidate_id,
  parent_rule_version,
  candidate_rule_version,
  status,
  score,
  max_drawdown,
  turnover,
  notes,
  metrics
)
values
  ('night-2026-03-29', 'cand-001', 'v1-baseline', 'v1-shadow-001', 'keep', 0.6675, 0.11, 0.14, '정유 카탈리스트 가중치 상향이 효과적이었다.', '{"hit_rate":0.6675,"recurring_miss":"timing_early"}'::jsonb),
  ('night-2026-03-29', 'cand-002', 'v1-baseline', 'v1-candidate-002', 'discard', 0.541, 0.16, 0.21, '구리 규칙이 과적합 징후를 보였다.', '{"hit_rate":0.541,"recurring_miss":"driver_miss"}'::jsonb)
on conflict do nothing;

insert into alert_logs (channel, alert_type, payload, status, sent_at)
values
  ('telegram', 'morning_brief', '{"buy_top3":["PWR","GEV","VLO"],"risk_top3":["FCX","SLB","rates"]}'::jsonb, 'sent', timestamptz '2026-03-30 07:01:00+09'),
  ('telegram', 'night_lab_summary', '{"kept":1,"shadow_promoted":1,"recurring_miss":"timing_early"}'::jsonb, 'prepared', null)
on conflict do nothing;
