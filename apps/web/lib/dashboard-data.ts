import {
  chessboardClient,
  sampleAlertLogs,
  sampleEntryBoard,
  sampleEveningBriefing,
  sampleForecasts,
  sampleLabExperiments,
  sampleLabRules,
  sampleLabSummary,
  sampleMarketSummary,
  sampleMorningBriefing,
  samplePortfolioSummary,
  sampleSectorDetails,
  sampleSectorsSummary,
  sampleSignalsPayload,
  sampleStockDetails,
  sampleStocksCore,
  type AlertLogsPayload,
  type BriefingPayload,
  type EntryBoardPayload,
  type ForecastsPayload,
  type LabExperimentsPayload,
  type LabRulesPayload,
  type LabSummaryPayload,
  type MarketSummaryPayload,
  type PortfolioSummaryPayload,
  type SectorDetailPayload,
  type SectorSummaryPayload,
  type SignalsPayload,
  type StockDetailPayload,
  type StocksCorePayload
} from "@chessboard/contracts";

export const navigation = [
  { href: "/", label: "Home" },
  { href: "/market", label: "Market" },
  { href: "/seven", label: "The Seven" },
  { href: "/portfolio", label: "Portfolio" },
  { href: "/history-lab", label: "History & Lab" }
];

function baseUrl() {
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";
}

async function withFallback<T>(loader: () => Promise<T>, fallback: T): Promise<T> {
  try {
    return await loader();
  } catch {
    return fallback;
  }
}

export async function getMorningBriefing(): Promise<BriefingPayload> {
  return withFallback(() => chessboardClient.morningBriefing(baseUrl()), sampleMorningBriefing);
}

export async function getEveningBriefing(): Promise<BriefingPayload> {
  return withFallback(() => chessboardClient.eveningBriefing(baseUrl()), sampleEveningBriefing);
}

export async function getMarketSummary(): Promise<MarketSummaryPayload> {
  return withFallback(() => chessboardClient.marketSummary(baseUrl()), sampleMarketSummary);
}

export async function getSectorsSummary(): Promise<SectorSummaryPayload> {
  return withFallback(() => chessboardClient.sectorsSummary(baseUrl()), sampleSectorsSummary);
}

export async function getSectorDetail(sectorKey: string): Promise<SectorDetailPayload | undefined> {
  return withFallback(() => chessboardClient.sectorDetail(baseUrl(), sectorKey), sampleSectorDetails[sectorKey]);
}

export async function getEntryBoard(): Promise<EntryBoardPayload> {
  return withFallback(() => chessboardClient.entryBoard(baseUrl()), sampleEntryBoard);
}

export async function getStocksCore(): Promise<StocksCorePayload> {
  return withFallback(() => chessboardClient.stocksCore(baseUrl()), sampleStocksCore);
}

export async function getStockDetail(ticker: string): Promise<StockDetailPayload | undefined> {
  return withFallback(() => chessboardClient.stockDetail(baseUrl(), ticker), sampleStockDetails[ticker]);
}

export async function getSignalsLatest(): Promise<SignalsPayload> {
  return withFallback(() => chessboardClient.signalsLatest(baseUrl()), sampleSignalsPayload);
}

export async function getPortfolioSummary(): Promise<PortfolioSummaryPayload> {
  return withFallback(() => chessboardClient.portfolioSummary(baseUrl()), samplePortfolioSummary);
}

export async function getForecasts(): Promise<ForecastsPayload> {
  return withFallback(() => chessboardClient.forecasts(baseUrl()), sampleForecasts);
}

export async function getLabSummary(): Promise<LabSummaryPayload> {
  return withFallback(() => chessboardClient.labSummary(baseUrl()), sampleLabSummary);
}

export async function getLabExperiments(): Promise<LabExperimentsPayload> {
  return withFallback(() => chessboardClient.labExperiments(baseUrl()), sampleLabExperiments);
}

export async function getLabRules(): Promise<LabRulesPayload> {
  return withFallback(() => chessboardClient.labRules(baseUrl()), sampleLabRules);
}

export async function getAlertLogs(): Promise<AlertLogsPayload> {
  return withFallback(() => chessboardClient.alertLogs(baseUrl()), sampleAlertLogs);
}
