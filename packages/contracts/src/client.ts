import type {
  AlertLogsPayload,
  BriefingPayload,
  EntryBoardPayload,
  ForecastsPayload,
  LabExperimentsPayload,
  LabRulesPayload,
  LabSummaryPayload,
  MarketSummaryPayload,
  OrderIntentsPayload,
  PortfolioSummaryPayload,
  SectorDetailPayload,
  SectorSummaryPayload,
  SignalsPayload,
  StockDetailPayload,
  StocksCorePayload
} from "./types";

const DEFAULT_HEADERS = {
  "Content-Type": "application/json"
};

async function request<T>(baseUrl: string, path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${baseUrl}${path}`, {
    ...init,
    headers: {
      ...DEFAULT_HEADERS,
      ...init?.headers
    },
    cache: "no-store"
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status} ${response.statusText}`);
  }

  return response.json() as Promise<T>;
}

export const chessboardClient = {
  morningBriefing: (baseUrl: string) => request<BriefingPayload>(baseUrl, "/briefing/morning"),
  eveningBriefing: (baseUrl: string) => request<BriefingPayload>(baseUrl, "/briefing/evening"),
  marketSummary: (baseUrl: string) => request<MarketSummaryPayload>(baseUrl, "/market/summary"),
  sectorsSummary: (baseUrl: string) => request<SectorSummaryPayload>(baseUrl, "/sectors/summary"),
  sectorDetail: (baseUrl: string, sectorKey: string) => request<SectorDetailPayload>(baseUrl, `/sectors/${sectorKey}`),
  entryBoard: (baseUrl: string) => request<EntryBoardPayload>(baseUrl, "/opportunities/entry-board"),
  stocksCore: (baseUrl: string) => request<StocksCorePayload>(baseUrl, "/stocks/core"),
  stockDetail: (baseUrl: string, ticker: string) => request<StockDetailPayload>(baseUrl, `/stocks/${ticker}`),
  signalsLatest: (baseUrl: string) => request<SignalsPayload>(baseUrl, "/signals/latest"),
  signalsHistory: (baseUrl: string, query = "") => request<SignalsPayload>(baseUrl, `/signals/history${query}`),
  portfolioSummary: (baseUrl: string) => request<PortfolioSummaryPayload>(baseUrl, "/portfolio/summary"),
  forecasts: (baseUrl: string) => request<ForecastsPayload>(baseUrl, "/history/forecasts"),
  labSummary: (baseUrl: string) => request<LabSummaryPayload>(baseUrl, "/lab/summary"),
  labExperiments: (baseUrl: string) => request<LabExperimentsPayload>(baseUrl, "/lab/experiments"),
  labRules: (baseUrl: string) => request<LabRulesPayload>(baseUrl, "/lab/rules"),
  alertLogs: (baseUrl: string) => request<AlertLogsPayload>(baseUrl, "/alerts/logs"),
  orderIntents: (baseUrl: string) => request<OrderIntentsPayload>(baseUrl, "/orders/intents")
};
