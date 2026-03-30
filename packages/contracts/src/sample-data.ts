import type {
  AlertLogsPayload,
  BriefingPayload,
  EntryBoardPayload,
  ForecastsPayload,
  LabExperimentsPayload,
  LabRulesPayload,
  LabSummaryPayload,
  MarketSummaryPayload,
  PortfolioSummaryPayload,
  QualityProfile,
  SectorDetailPayload,
  SectorSummaryPayload,
  StockCard,
  StockDetailPayload,
  SignalsPayload,
  StocksCorePayload
} from "./types";

const asOf = "2026-03-30T07:00:00+09:00";

export const sampleQualityProfiles: QualityProfile[] = [
  { ticker: "HANWHA-AERO", display_name: "Hanwha Aerospace", sector_key: "kr-defense", brand_score: 82, industry_leadership_score: 90, growth_runway_score: 85, operating_years: 48, quality_score: 90, notes: "수출과 증익 레버리지 모두 강한 방산 주도주" },
  { ticker: "HYUNDAI-ROTEM", display_name: "Hyundai Rotem", sector_key: "kr-defense", brand_score: 74, industry_leadership_score: 84, growth_runway_score: 80, operating_years: 46, quality_score: 84, notes: "지상 무기 체계와 철도 노출을 같이 보유" },
  { ticker: "HANWHA-SYSTEMS", display_name: "Hanwha Systems", sector_key: "kr-defense", brand_score: 71, industry_leadership_score: 78, growth_runway_score: 77, operating_years: 24, quality_score: 79, notes: "전자전과 시스템 계열 확장 옵션" },
  { ticker: "HD-HHI", display_name: "HD Hyundai Heavy Industries", sector_key: "kr-shipbuilding", brand_score: 83, industry_leadership_score: 88, growth_runway_score: 76, operating_years: 52, quality_score: 88, notes: "고부가 선박 비중과 수주 잔고 질이 좋다" },
  { ticker: "HANWHA-OCEAN", display_name: "Hanwha Ocean", sector_key: "kr-shipbuilding", brand_score: 72, industry_leadership_score: 80, growth_runway_score: 74, operating_years: 46, quality_score: 81, notes: "방산/조선 결합 시너지가 남아 있다" },
  { ticker: "HD-KSOE", display_name: "HD Korea Shipbuilding & Offshore", sector_key: "kr-shipbuilding", brand_score: 76, industry_leadership_score: 82, growth_runway_score: 72, operating_years: 51, quality_score: 82, notes: "조선 지주 성격으로 변동성은 상대적으로 낮다" },
  { ticker: "HD-HELECTRIC", display_name: "HD Hyundai Electric", sector_key: "kr-power-grid", brand_score: 78, industry_leadership_score: 86, growth_runway_score: 84, operating_years: 47, quality_score: 87, notes: "변압기 수출과 북미 전력 CAPEX 수혜" },
  { ticker: "LS-ELECTRIC", display_name: "LS Electric", sector_key: "kr-power-grid", brand_score: 77, industry_leadership_score: 83, growth_runway_score: 79, operating_years: 50, quality_score: 84, notes: "스마트그리드와 전력기기 조합이 안정적" },
  { ticker: "HYOSUNG-HEAVY", display_name: "Hyosung Heavy Industries", sector_key: "kr-power-grid", brand_score: 68, industry_leadership_score: 74, growth_runway_score: 75, operating_years: 8, quality_score: 76, notes: "전력기기 턴어라운드와 수출 믹스 개선" },
  { ticker: "PWR", display_name: "Quanta Services", sector_key: "us-power-grid", brand_score: 84, industry_leadership_score: 88, growth_runway_score: 84, operating_years: 28, quality_score: 88, notes: "미국 전력 인프라 최상단 execution 리더" },
  { ticker: "GEV", display_name: "GE Vernova", sector_key: "us-power-grid", brand_score: 76, industry_leadership_score: 82, growth_runway_score: 85, operating_years: 132, quality_score: 87, notes: "에너지 전환과 가스 터빈 수요를 함께 받는다" },
  { ticker: "ETN", display_name: "Eaton", sector_key: "us-power-grid", brand_score: 88, industry_leadership_score: 86, growth_runway_score: 81, operating_years: 113, quality_score: 89, notes: "전력기기와 자동화 양쪽 모두에서 강하다" },
  { ticker: "VLO", display_name: "Valero Energy", sector_key: "us-energy", brand_score: 78, industry_leadership_score: 82, growth_runway_score: 67, operating_years: 45, quality_score: 80, notes: "현금흐름과 주주환원 강점" },
  { ticker: "CVX", display_name: "Chevron", sector_key: "us-energy", brand_score: 90, industry_leadership_score: 88, growth_runway_score: 64, operating_years: 146, quality_score: 90, notes: "메가캡 안정성과 저변동 에너지 대표주" },
  { ticker: "SLB", display_name: "Schlumberger", sector_key: "us-energy", brand_score: 82, industry_leadership_score: 84, growth_runway_score: 62, operating_years: 99, quality_score: 84, notes: "서비스 업종 리더지만 사이클 민감도가 높다" },
  { ticker: "GE", display_name: "GE Aerospace", sector_key: "us-defense", brand_score: 89, industry_leadership_score: 87, growth_runway_score: 78, operating_years: 132, quality_score: 91, notes: "엔진 및 항공 수요 회복의 중심" },
  { ticker: "RTX", display_name: "RTX", sector_key: "us-defense", brand_score: 85, industry_leadership_score: 83, growth_runway_score: 72, operating_years: 105, quality_score: 86, notes: "미사일과 항공 시스템 포지션이 넓다" },
  { ticker: "LMT", display_name: "Lockheed Martin", sector_key: "us-defense", brand_score: 92, industry_leadership_score: 90, growth_runway_score: 65, operating_years: 114, quality_score: 91, notes: "브랜드와 실행력은 최고 수준이지만 성장률은 완만" }
];

export const sampleSectorsSummary: SectorSummaryPayload = {
  as_of: asOf,
  feed_status: "fallback",
  source_label: "sample seed",
  refresh_seconds: 60,
  regions: [
    {
      region: "KR",
      label: "Korea",
      sectors: [
        {
          region: "KR",
          sector_key: "kr-defense",
          sector_label: "Defense",
          proxy_symbol: "012450.KS",
          as_of: asOf,
          volume_change_pct: 0.48,
          ytd_return_pct: 0.11,
          distance_from_high_pct: -0.22,
          distance_from_low_pct: 0.25,
          sector_flow_score: 66,
          entry_score: 73,
          source_label: "sample seed",
          summary: "수출 모멘텀이 살아 있고 거래량이 강하게 붙는 구간.",
          leaders: [
            { ticker: "HANWHA-AERO", display_name: "Hanwha Aerospace", entry_score: 76, stock_score: 81, display_action: "buy", quality_score: 90 },
            { ticker: "HYUNDAI-ROTEM", display_name: "Hyundai Rotem", entry_score: 74, stock_score: 76, display_action: "buy", quality_score: 84 },
            { ticker: "HANWHA-SYSTEMS", display_name: "Hanwha Systems", entry_score: 72, stock_score: 69, display_action: "hold", quality_score: 79 }
          ]
        },
        {
          region: "KR",
          sector_key: "kr-shipbuilding",
          sector_label: "Shipbuilding",
          proxy_symbol: "329180.KS",
          as_of: asOf,
          volume_change_pct: 0.36,
          ytd_return_pct: 0.06,
          distance_from_high_pct: -0.15,
          distance_from_low_pct: 0.18,
          sector_flow_score: 64,
          entry_score: 71,
          source_label: "sample seed",
          summary: "수주잔고와 해운 사이클이 받쳐 주는 리레이팅 구간.",
          leaders: [
            { ticker: "HD-HHI", display_name: "HD Hyundai Heavy Industries", entry_score: 73, stock_score: 77, display_action: "buy", quality_score: 88 },
            { ticker: "HANWHA-OCEAN", display_name: "Hanwha Ocean", entry_score: 72, stock_score: 74, display_action: "buy", quality_score: 81 },
            { ticker: "HD-KSOE", display_name: "HD Korea Shipbuilding & Offshore", entry_score: 69, stock_score: 68, display_action: "hold", quality_score: 82 }
          ]
        },
        {
          region: "KR",
          sector_key: "kr-power-grid",
          sector_label: "Power Equipment",
          proxy_symbol: "267260.KS",
          as_of: asOf,
          volume_change_pct: 0.32,
          ytd_return_pct: 0.08,
          distance_from_high_pct: -0.18,
          distance_from_low_pct: 0.20,
          sector_flow_score: 62,
          entry_score: 70,
          source_label: "sample seed",
          summary: "전력 인프라와 수출 수주 흐름이 함께 받쳐 주는 테마.",
          leaders: [
            { ticker: "HD-HELECTRIC", display_name: "HD Hyundai Electric", entry_score: 73, stock_score: 79, display_action: "buy", quality_score: 87 },
            { ticker: "LS-ELECTRIC", display_name: "LS Electric", entry_score: 70, stock_score: 72, display_action: "buy", quality_score: 84 },
            { ticker: "HYOSUNG-HEAVY", display_name: "Hyosung Heavy Industries", entry_score: 68, stock_score: 67, display_action: "hold", quality_score: 76 }
          ]
        }
      ]
    },
    {
      region: "US",
      label: "United States",
      sectors: [
        {
          region: "US",
          sector_key: "us-power-grid",
          sector_label: "Power & Grid",
          proxy_symbol: "XLU",
          as_of: asOf,
          volume_change_pct: 0.35,
          ytd_return_pct: 0.05,
          distance_from_high_pct: -0.18,
          distance_from_low_pct: 0.18,
          sector_flow_score: 66,
          entry_score: 72,
          source_label: "sample seed",
          summary: "데이터센터 전력 수요와 grid capex 가 동시에 살아 있는 구간.",
          leaders: [
            { ticker: "PWR", display_name: "Quanta Services", entry_score: 74, stock_score: 75, display_action: "buy", quality_score: 88 },
            { ticker: "ETN", display_name: "Eaton", entry_score: 74, stock_score: 74, display_action: "buy", quality_score: 89 },
            { ticker: "GEV", display_name: "GE Vernova", entry_score: 72, stock_score: 69, display_action: "buy", quality_score: 87 }
          ]
        },
        {
          region: "US",
          sector_key: "us-defense",
          sector_label: "Defense",
          proxy_symbol: "ITA",
          as_of: asOf,
          volume_change_pct: 0.24,
          ytd_return_pct: 0.04,
          distance_from_high_pct: -0.19,
          distance_from_low_pct: 0.16,
          sector_flow_score: 63,
          entry_score: 69,
          source_label: "sample seed",
          summary: "주문 backlog 와 지정학 리스크 프리미엄이 같이 받쳐 준다.",
          leaders: [
            { ticker: "GE", display_name: "GE Aerospace", entry_score: 71, stock_score: 73, display_action: "buy", quality_score: 91 },
            { ticker: "RTX", display_name: "RTX", entry_score: 68, stock_score: 66, display_action: "hold", quality_score: 86 },
            { ticker: "LMT", display_name: "Lockheed Martin", entry_score: 67, stock_score: 63, display_action: "hold", quality_score: 91 }
          ]
        },
        {
          region: "US",
          sector_key: "us-energy",
          sector_label: "Energy",
          proxy_symbol: "XLE",
          as_of: asOf,
          volume_change_pct: 0.42,
          ytd_return_pct: 0.09,
          distance_from_high_pct: -0.13,
          distance_from_low_pct: 0.28,
          sector_flow_score: 60,
          entry_score: 65,
          source_label: "sample seed",
          summary: "유가와 정제마진이 버텨 줄 때 현금흐름 주도 섹터.",
          leaders: [
            { ticker: "VLO", display_name: "Valero Energy", entry_score: 67, stock_score: 72, display_action: "buy", quality_score: 80 },
            { ticker: "CVX", display_name: "Chevron", entry_score: 63, stock_score: 61, display_action: "hold", quality_score: 90 },
            { ticker: "SLB", display_name: "Schlumberger", entry_score: 58, stock_score: 48, display_action: "sell", quality_score: 84 }
          ]
        }
      ]
    }
  ]
};

export const sampleEntryBoard: EntryBoardPayload = {
  as_of: asOf,
  feed_status: "fallback",
  source_label: "sample seed",
  items: sampleSectorsSummary.regions
    .flatMap((region) =>
      region.sectors.flatMap((sector) =>
        sector.leaders.map((leader) => ({
          region: sector.region,
          sector_key: sector.sector_key,
          sector_label: sector.sector_label,
          ticker: leader.ticker,
          display_name: leader.display_name,
          entry_score: leader.entry_score,
          stock_score: leader.stock_score,
          sector_flow_score: sector.sector_flow_score,
          regime_alignment_score: 64,
          display_action: leader.display_action,
          quality_score: leader.quality_score
        }))
      )
    )
    .sort((left, right) => right.entry_score - left.entry_score)
};

const sectorContextByTicker = Object.fromEntries(
  sampleSectorsSummary.regions.flatMap((region) =>
    region.sectors.flatMap((sector) =>
      sector.leaders.map((leader) => [
        leader.ticker,
        {
          sector_key: sector.sector_key,
          sector_label: sector.sector_label,
          sector_flow_score: sector.sector_flow_score,
          entry_score: leader.entry_score,
          quality_score: leader.quality_score
        }
      ])
    )
  )
);

export const sampleSectorDetails: Record<string, SectorDetailPayload> = Object.fromEntries(
  sampleSectorsSummary.regions.flatMap((region) =>
    region.sectors.map((sector) => [
      sector.sector_key,
      {
        as_of: asOf,
        feed_status: sampleSectorsSummary.feed_status,
        source_label: sampleSectorsSummary.source_label,
        sector,
        quality_profiles: sampleQualityProfiles.filter((profile) => profile.sector_key === sector.sector_key)
      }
    ])
  )
);

const stockCards: StockCard[] = [
  {
    as_of: asOf,
    ticker: "VLO",
    company_name: "Valero Energy",
    price: "$164.28",
    change_pct: "+1.9%",
    internal_action: "BUY",
    display_action: "buy",
    confidence: 0.78,
    regime_score: 64,
    stock_score: 72,
    why_now: "Regime is supportive and crack spread has recovered.",
    invalidation: "Reduce if crack spread collapses again or margins turn negative.",
    catalysts: ["crack spread", "cash flow"],
    mini_chart: [42, 44, 43, 47, 49, 51, 55],
    ...sectorContextByTicker["VLO"]
  },
  {
    as_of: asOf,
    ticker: "SLB",
    company_name: "Schlumberger",
    price: "$51.16",
    change_pct: "-0.4%",
    internal_action: "REDUCE",
    display_action: "sell",
    confidence: 0.62,
    regime_score: 64,
    stock_score: 48,
    why_now: "Energy cycle is okay, but near-term event volatility is elevated.",
    invalidation: "Move back to hold if international capex improves materially.",
    catalysts: ["international capex", "offshore"],
    mini_chart: [55, 53, 54, 52, 51, 50, 49],
    ...sectorContextByTicker["SLB"]
  },
  {
    as_of: asOf,
    ticker: "PWR",
    company_name: "Quanta Services",
    price: "$287.14",
    change_pct: "+2.3%",
    internal_action: "BUY",
    display_action: "buy",
    confidence: 0.81,
    regime_score: 64,
    stock_score: 75,
    why_now: "Grid capex and backlog trends remain strong.",
    invalidation: "Reduce if utility order flow softens materially.",
    catalysts: ["grid demand", "utility capex"],
    mini_chart: [50, 52, 54, 58, 61, 65, 70],
    ...sectorContextByTicker["PWR"]
  },
  {
    as_of: asOf,
    ticker: "GEV",
    company_name: "GE Vernova",
    price: "$175.80",
    change_pct: "+1.1%",
    internal_action: "SCALE_IN",
    display_action: "buy",
    confidence: 0.72,
    regime_score: 64,
    stock_score: 69,
    why_now: "Power equipment demand is constructive, though less clean than PWR.",
    invalidation: "Hold off if backlog narrative weakens or rates spike again.",
    catalysts: ["grid equipment", "gas turbines"],
    mini_chart: [45, 47, 46, 50, 55, 59, 63],
    ...sectorContextByTicker["GEV"]
  },
  {
    as_of: asOf,
    ticker: "CAT",
    company_name: "Caterpillar",
    price: "$338.42",
    change_pct: "+0.3%",
    internal_action: "WATCH",
    display_action: "hold",
    confidence: 0.58,
    regime_score: 64,
    stock_score: 57,
    why_now: "Demand is intact, but rates still cap upside.",
    invalidation: "Reduce if construction demand proxies soften.",
    catalysts: ["construction", "equipment"],
    mini_chart: [60, 61, 60, 62, 61, 63, 64],
    sector_key: "us-industrials",
    sector_label: "Industrials",
    sector_flow_score: 56,
    entry_score: 59,
    quality_score: 82
  },
  {
    as_of: asOf,
    ticker: "VMC",
    company_name: "Vulcan Materials",
    price: "$274.06",
    change_pct: "+0.8%",
    internal_action: "WATCH",
    display_action: "hold",
    confidence: 0.55,
    regime_score: 64,
    stock_score: 55,
    why_now: "Construction demand is steady, but catalyst intensity is limited.",
    invalidation: "Reduce if infrastructure order flow slips.",
    catalysts: ["aggregates", "construction"],
    mini_chart: [48, 49, 50, 51, 52, 53, 54],
    sector_key: "us-materials",
    sector_label: "Materials",
    sector_flow_score: 52,
    entry_score: 57,
    quality_score: 78
  },
  {
    as_of: asOf,
    ticker: "FCX",
    company_name: "Freeport-McMoRan",
    price: "$39.11",
    change_pct: "-1.7%",
    internal_action: "REDUCE",
    display_action: "sell",
    confidence: 0.75,
    regime_score: 64,
    stock_score: 41,
    why_now: "Dollar strength and copper softness are both working against the thesis.",
    invalidation: "Recover only if copper reaccelerates and dollar pressure fades.",
    catalysts: ["copper", "usd"],
    mini_chart: [71, 69, 66, 63, 60, 57, 54],
    sector_key: "us-materials",
    sector_label: "Materials",
    sector_flow_score: 46,
    entry_score: 50,
    quality_score: 81
  }
];

export const sampleMorningBriefing: BriefingPayload = {
  as_of: asOf,
  market_regime_score: 64,
  scenario_cards: [
    { type: "base", title: "에너지/전력 우위 유지", summary: "금리 안정 + 에너지 변수 중립", watch_for: "10Y 안정, utility capex" },
    { type: "bull", title: "전력 인프라가 주도", summary: "PWR, GEV 중심 강세 지속", watch_for: "grid backlog, data center demand" },
    { type: "bear", title: "달러 급등과 소재 약세", summary: "FCX, SLB 비중 축소 압력", watch_for: "dollar spike, copper softness" }
  ],
  buy_top3: stockCards.filter((card) => card.display_action === "buy").slice(0, 3).map((card) => ({
    ticker: card.ticker,
    company_name: card.company_name,
    display_action: card.display_action,
    internal_action: card.internal_action,
    confidence: card.confidence,
    why_now: card.why_now,
    invalidation: card.invalidation
  })),
  risk_top3: stockCards.filter((card) => card.display_action === "sell").slice(0, 2).map((card) => ({
    ticker: card.ticker,
    company_name: card.company_name,
    display_action: card.display_action,
    internal_action: card.internal_action,
    confidence: card.confidence,
    why_now: card.why_now,
    invalidation: card.invalidation
  })),
  events: ["Utility capex momentum remains firm", "Refining spread recovery"],
  night_lab_summary: {
    runs: 24,
    kept: 2,
    shadow_promoted: 1,
    recurring_miss: "timing_early",
    morning_report: "정유/전력 가중치 조정안이 keep 되었고, VLO false SELL 완화 후보가 shadow 로 승격됐다."
  },
  portfolio_mini: {
    total_value: 286400,
    focus: "PWR 과비중 관리, GEV 추가 intent 검토"
  }
};

export const sampleEveningBriefing: BriefingPayload = {
  ...sampleMorningBriefing,
  as_of: "2026-03-30T22:00:00+09:00",
  night_lab_summary: {
    ...sampleMorningBriefing.night_lab_summary,
    morning_report: "예측 vs 실제 차이 중 timing_early 를 내일 실험 입력으로 넘긴다."
  }
};

export const sampleMarketSummary: MarketSummaryPayload = {
  as_of: asOf,
  explanation: "오늘 시장은 금리와 에너지 가격이 같이 오르며 선택적 강세가 나타난다.",
  feed_status: "fallback",
  source_label: "sample seed",
  refresh_seconds: 60,
  metrics: [
    { key: "us10y", label: "U.S. 10Y", value: "4.18%", change: "+6bp", explanation: "금리 상방 압력 지속" },
    { key: "dxy", label: "Dollar", value: "121.4", change: "+0.6%", explanation: "원자재 역풍 가능성" },
    { key: "vix", label: "VIX", value: "16.8", change: "-0.9", explanation: "패닉은 아님" },
    { key: "wti", label: "WTI", value: "$81.2", change: "+1.4%", explanation: "정유/에너지 우호" },
    { key: "natgas", label: "Nat Gas", value: "$2.41", change: "-1.1%", explanation: "가스 모멘텀 약화" },
    { key: "copper", label: "Copper", value: "$9,082", change: "-0.5%", explanation: "FCX 상대 부담" },
    { key: "crack", label: "3:2:1 Crack", value: "$27.6", change: "+3.2%", explanation: "VLO 우호" }
  ]
};

export const sampleStocksCore: StocksCorePayload = {
  as_of: asOf,
  items: stockCards
};

export const sampleStockDetails: Record<string, StockDetailPayload> = Object.fromEntries(
  stockCards.map((card) => [
    card.ticker,
    {
      as_of: card.as_of,
      ticker: card.ticker,
      company_name: card.company_name,
      latest_signal: card,
      history: [
        {
          as_of: "2026-03-27T22:00:00+09:00",
          internal_action: card.internal_action,
          display_action: card.display_action,
          regime_score: Math.max(45, card.regime_score - 3),
          stock_score: Math.max(38, card.stock_score - 4)
        },
        {
          as_of: "2026-03-28T22:00:00+09:00",
          internal_action: card.internal_action,
          display_action: card.display_action,
          regime_score: Math.max(48, card.regime_score - 1),
          stock_score: Math.max(39, card.stock_score - 2)
        },
        {
          as_of: asOf,
          internal_action: card.internal_action,
          display_action: card.display_action,
          regime_score: card.regime_score,
          stock_score: card.stock_score
        }
      ],
      catalyst_timeline: [
        { at: "2026-03-28T08:00:00+09:00", title: `${card.ticker} thesis catalyst update`, status: "active" },
        { at: "2026-03-30T07:00:00+09:00", title: `${card.ticker} daily signal refresh`, status: "active" }
      ],
      scenario_cards: sampleMorningBriefing.scenario_cards,
      invalidation_rules: [card.invalidation],
      sector: card.sector_key ? sampleSectorDetails[card.sector_key]?.sector ?? null : null,
      quality_profile: sampleQualityProfiles.find((profile) => profile.ticker === card.ticker) ?? null
    }
  ])
);

export const sampleSignalsPayload: SignalsPayload = {
  as_of: asOf,
  items: stockCards
};

export const samplePortfolioSummary: PortfolioSummaryPayload = {
  as_of: asOf,
  total_value: 286400,
  pnl: 18240,
  exposure: 0.82,
  rebalance_suggestions: [
    "PWR 신규 매수는 보류하고 비중 과열 여부를 점검",
    "GEV 는 shadow rule 확인 후 추가 intent 검토",
    "FCX 는 달러 압력 완화 전까지 reduce 유지"
  ],
  positions: [
    { ticker: "PWR", quantity: 35, avg_price: 251.2, current_price: 287.14, target_weight: 0.18, market_value: 10049.9, note: "비중이 높아 신규 매수는 보류" },
    { ticker: "GEV", quantity: 28, avg_price: 158.4, current_price: 175.8, target_weight: 0.14, market_value: 4922.4, note: "우호 시나리오 유지 시 추가 가능" },
    { ticker: "VLO", quantity: 22, avg_price: 152.7, current_price: 164.28, target_weight: 0.12, market_value: 3614.16, note: "크랙스프레드 유지 시 추가 가능" }
  ],
  journal_entries: [
    { id: "journal-1", entry_type: "trade_note", ticker: "GEV", title: "Add on power backlog signal", body: "전력 설비 backlog 와 시그널 정합성이 높아져 소량 추가를 고려.", tags: ["power", "gev"], created_at: "2026-03-30T07:10:00+09:00" },
    { id: "journal-2", entry_type: "macro_note", ticker: null, title: "Rates still the main swing factor", body: "10Y 상단이 다시 열리면 산업재 확대는 느리게 간다.", tags: ["rates", "macro"], created_at: "2026-03-30T07:15:00+09:00" }
  ],
  order_intents: [
    { id: "intent-1", ticker: "GEV", side: "buy", quantity: 4, notional: 703.2, intent_reason: "전력 설비 모멘텀 강화 구간에서 shadow 대비 선행 진입", status: "draft", broker: "alpaca-paper", created_at: "2026-03-30T07:20:00+09:00" },
    { id: "intent-2", ticker: "FCX", side: "reduce", quantity: 10, notional: 391.1, intent_reason: "달러 강세 구간에서 소재주 익스포저 축소", status: "draft", broker: "alpaca-paper", created_at: "2026-03-30T07:25:00+09:00" }
  ]
};

export const sampleForecasts: ForecastsPayload = {
  as_of: asOf,
  items: [
    {
      id: "forecast-1",
      as_of: "2026-03-28T22:00:00+09:00",
      target_type: "ticker",
      target_id: "FCX",
      horizon: "3d",
      predicted_direction: "down",
      confidence: 0.73,
      miss_reason: "timing_early",
      notes: "방향은 맞았지만 하락 시작은 하루 늦었다."
    },
    {
      id: "forecast-2",
      as_of: "2026-03-27T22:00:00+09:00",
      target_type: "ticker",
      target_id: "PWR",
      horizon: "1w",
      predicted_direction: "up",
      confidence: 0.68,
      miss_reason: null,
      notes: "전력 주도주 흐름이 유지되며 적중했다."
    }
  ]
};

export const sampleLabSummary: LabSummaryPayload = {
  as_of: asOf,
  total_runs: 24,
  kept: 2,
  shadow_promoted: 1,
  recurring_miss: "timing_early",
  morning_report: "정유/전력 가중치 조정안이 keep 되었고, VLO false SELL 완화 후보가 shadow 로 승격됐다."
};

export const sampleLabExperiments: LabExperimentsPayload = {
  as_of: asOf,
  items: [
    {
      id: "lab-1",
      batch_id: "night-2026-03-29",
      candidate_id: "cand-001",
      candidate_rule_version: "v1-shadow-001",
      parent_rule_version: "v1-baseline",
      status: "keep",
      score: 0.6675,
      max_drawdown: 0.11,
      turnover: 0.14,
      notes: "정유 카탈리스트 가중치 상향이 효과적이었다."
    },
    {
      id: "lab-2",
      batch_id: "night-2026-03-29",
      candidate_id: "cand-002",
      candidate_rule_version: "v1-candidate-002",
      parent_rule_version: "v1-baseline",
      status: "discard",
      score: 0.541,
      max_drawdown: 0.16,
      turnover: 0.21,
      notes: "구리 규칙이 과적합 징후를 보였다."
    }
  ]
};

export const sampleLabRules: LabRulesPayload = {
  as_of: asOf,
  items: [
    { rule_version: "v1-baseline", parent_rule_version: null, stage: "active", summary: "Initial canonical rule pack for CHESSBOARD v1.", created_at: "2026-03-01T00:00:00+09:00" },
    { rule_version: "v1-shadow-001", parent_rule_version: "v1-baseline", stage: "shadow", summary: "Lighter SELL override for temporary crack spread dips.", created_at: "2026-03-30T01:05:00+09:00" }
  ]
};

export const sampleAlertLogs: AlertLogsPayload = {
  as_of: asOf,
  items: [
    { id: "alert-1", channel: "telegram", alert_type: "morning_brief", status: "sent", sent_at: "2026-03-30T07:01:00+09:00", created_at: "2026-03-30T07:00:30+09:00" },
    { id: "alert-2", channel: "telegram", alert_type: "night_lab_summary", status: "prepared", sent_at: null, created_at: "2026-03-30T06:55:00+09:00" }
  ]
};
