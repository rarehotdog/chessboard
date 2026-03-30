export type SignalActionInternal = "BUY" | "SCALE_IN" | "REDUCE" | "WATCH";
export type SignalActionDisplay = "buy" | "hold" | "sell";
export type OrderIntentSide = "buy" | "sell" | "reduce" | "exit";
export type OrderIntentStatus = "draft" | "queued" | "archived";
export type LabRunStatus = "baseline" | "keep" | "discard" | "crash" | "shadow";
export type RuleStage = "candidate" | "shadow" | "active" | "retired";
export type MarketFeedStatus = "live" | "fallback" | "stale";
export type MarketRegion = "KR" | "US";
export type MissTag =
  | "regime_miss"
  | "driver_miss"
  | "timing_early"
  | "timing_late"
  | "data_lag"
  | "shock_unmodeled"
  | "overfit_suspected";

export interface ScenarioCard {
  type: "base" | "bull" | "bear";
  title: string;
  summary: string;
  watch_for?: string;
}

export interface BriefingSignal {
  ticker: string;
  company_name: string;
  display_action: SignalActionDisplay;
  internal_action: SignalActionInternal;
  confidence: number;
  why_now: string;
  invalidation: string;
}

export interface NightLabSummary {
  runs: number;
  kept: number;
  shadow_promoted: number;
  recurring_miss: MissTag | null;
  morning_report: string;
}

export interface BriefingPayload {
  as_of: string;
  market_regime_score: number;
  scenario_cards: ScenarioCard[];
  buy_top3: BriefingSignal[];
  risk_top3: BriefingSignal[];
  events: string[];
  night_lab_summary: NightLabSummary;
  portfolio_mini?: {
    total_value: number;
    focus: string;
  };
}

export interface MarketMetric {
  key: string;
  label: string;
  value: string;
  change: string;
  explanation: string;
}

export interface MarketSummaryPayload {
  as_of: string;
  explanation: string;
  metrics: MarketMetric[];
  feed_status?: MarketFeedStatus;
  source_label?: string;
  refresh_seconds?: number;
}

export interface StockCard {
  as_of: string;
  ticker: string;
  company_name: string;
  price: string;
  change_pct: string;
  internal_action: SignalActionInternal;
  display_action: SignalActionDisplay;
  confidence: number;
  regime_score: number;
  stock_score: number;
  why_now: string;
  invalidation: string;
  catalysts: string[];
  mini_chart: number[];
  sector_key?: string;
  sector_label?: string;
  sector_flow_score?: number;
  entry_score?: number;
  quality_score?: number;
}

export interface StocksCorePayload {
  as_of: string;
  items: StockCard[];
}

export interface SectorLeader {
  ticker: string;
  display_name: string;
  entry_score: number;
  stock_score: number;
  display_action: SignalActionDisplay;
  quality_score?: number;
}

export interface QualityProfile {
  ticker: string;
  display_name: string;
  sector_key?: string | null;
  brand_score: number;
  industry_leadership_score: number;
  growth_runway_score: number;
  operating_years: number;
  quality_score: number;
  notes?: string;
}

export interface SectorSnapshot {
  region: MarketRegion;
  sector_key: string;
  sector_label: string;
  proxy_symbol: string;
  as_of: string;
  volume_change_pct: number;
  ytd_return_pct: number;
  distance_from_high_pct: number;
  distance_from_low_pct: number;
  sector_flow_score: number;
  entry_score: number;
  source_label?: string;
  summary?: string;
  leaders: SectorLeader[];
}

export interface SectorSummaryPayload {
  as_of: string;
  feed_status?: MarketFeedStatus;
  source_label?: string;
  refresh_seconds?: number;
  regions: Array<{
    region: MarketRegion;
    label: string;
    sectors: SectorSnapshot[];
  }>;
}

export interface SectorDetailPayload {
  as_of: string;
  feed_status?: MarketFeedStatus;
  source_label?: string;
  sector: SectorSnapshot;
  quality_profiles: QualityProfile[];
}

export interface EntryBoardItem {
  region: MarketRegion;
  sector_key: string;
  sector_label: string;
  ticker: string;
  display_name: string;
  entry_score: number;
  stock_score: number;
  sector_flow_score: number;
  regime_alignment_score: number;
  display_action: SignalActionDisplay;
  quality_score?: number;
}

export interface EntryBoardPayload {
  as_of: string;
  feed_status?: MarketFeedStatus;
  source_label?: string;
  items: EntryBoardItem[];
}

export interface StockHistoryPoint {
  as_of: string;
  internal_action: SignalActionInternal;
  display_action: SignalActionDisplay;
  regime_score: number;
  stock_score: number;
}

export interface StockDetailPayload {
  as_of: string;
  ticker: string;
  company_name: string;
  latest_signal: StockCard;
  history: StockHistoryPoint[];
  catalyst_timeline: Array<{
    at: string;
    title: string;
    status: string;
  }>;
  scenario_cards: ScenarioCard[];
  invalidation_rules: string[];
  sector?: SectorSnapshot | null;
  quality_profile?: QualityProfile | null;
}

export interface SignalsPayload {
  as_of: string;
  items: StockCard[];
}

export interface PositionRecord {
  ticker: string;
  quantity: number;
  avg_price: number;
  current_price: number;
  target_weight: number;
  market_value: number;
  note: string;
}

export interface JournalEntry {
  id: string;
  entry_type: string;
  ticker?: string | null;
  title?: string | null;
  body: string;
  tags: string[];
  created_at: string;
}

export interface OrderIntent {
  id: string;
  ticker: string;
  side: OrderIntentSide;
  quantity?: number | null;
  notional?: number | null;
  intent_reason: string;
  status: OrderIntentStatus;
  broker: string;
  created_at: string;
}

export interface OrderIntentsPayload {
  as_of: string;
  items: OrderIntent[];
}

export interface PortfolioSummaryPayload {
  as_of: string;
  total_value: number;
  pnl: number;
  exposure: number;
  rebalance_suggestions: string[];
  positions: PositionRecord[];
  journal_entries: JournalEntry[];
  order_intents: OrderIntent[];
}

export interface ForecastItem {
  id: string;
  as_of: string;
  target_type: string;
  target_id: string;
  horizon: string;
  predicted_direction: string;
  confidence: number;
  rule_version?: string;
  miss_reason?: string | null;
  notes?: string | null;
}

export interface ForecastsPayload {
  as_of: string;
  items: ForecastItem[];
}

export interface LabExperiment {
  id: string;
  batch_id: string;
  candidate_id: string;
  candidate_rule_version: string;
  parent_rule_version?: string | null;
  status: LabRunStatus;
  score?: number | null;
  max_drawdown?: number | null;
  turnover?: number | null;
  notes?: string | null;
}

export interface LabSummaryPayload {
  as_of: string;
  total_runs: number;
  kept: number;
  shadow_promoted: number;
  recurring_miss: MissTag | null;
  morning_report: string;
}

export interface LabExperimentsPayload {
  as_of: string;
  items: LabExperiment[];
}

export interface LabRuleVersion {
  rule_version: string;
  parent_rule_version?: string | null;
  stage: RuleStage;
  summary?: string | null;
  created_at: string;
}

export interface LabRulesPayload {
  as_of: string;
  items: LabRuleVersion[];
}

export interface AlertLog {
  id: string;
  channel: string;
  alert_type: string;
  status: string;
  sent_at?: string | null;
  created_at: string;
}

export interface AlertLogsPayload {
  as_of: string;
  items: AlertLog[];
}

export interface ApiError {
  error: {
    code: string;
    message: string;
  };
}
