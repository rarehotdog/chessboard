import { sampleMarketSummary, type MarketFeedStatus, type MarketSummaryPayload } from "@chessboard/contracts";

const DEFAULT_API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export function getMarketApiBaseUrl(): string {
  return DEFAULT_API_BASE_URL;
}

export function getFeedLabel(status?: MarketFeedStatus): string {
  if (status === "live") {
    return "LIVE";
  }
  if (status === "stale") {
    return "STALE";
  }
  return "FALLBACK";
}

export function getFeedTone(status?: MarketFeedStatus): "positive" | "negative" | "neutral" {
  if (status === "live") {
    return "positive";
  }
  if (status === "stale") {
    return "negative";
  }
  return "neutral";
}

export function formatBoardTimestamp(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }
  return new Intl.DateTimeFormat("ko-KR", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
    timeZone: "Asia/Seoul"
  }).format(date);
}

export function marketFallback(): MarketSummaryPayload {
  return {
    ...sampleMarketSummary,
    feed_status: "fallback",
    source_label: sampleMarketSummary.source_label ?? "sample seed",
    refresh_seconds: sampleMarketSummary.refresh_seconds ?? 60
  };
}

export async function requestMarketSummary(baseUrl = getMarketApiBaseUrl()): Promise<MarketSummaryPayload> {
  const response = await fetch(`${baseUrl}/market/summary`, {
    cache: "no-store"
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status} ${response.statusText}`);
  }

  return response.json() as Promise<MarketSummaryPayload>;
}
