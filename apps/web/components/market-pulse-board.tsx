"use client";

import { startTransition, useEffect, useState } from "react";

import type { MarketSummaryPayload } from "@chessboard/contracts";

import { formatBoardTimestamp, getFeedLabel, getFeedTone, marketFallback, requestMarketSummary } from "../lib/market-feed";

function changeTone(change: string): "positive" | "negative" | "neutral" {
  if (change.startsWith("+")) {
    return "positive";
  }
  if (change.startsWith("-")) {
    return "negative";
  }
  return "neutral";
}

export function MarketPulseBoard({
  initialData,
  events = [],
  title = "Market Pulse",
  kicker = "Live Board"
}: {
  initialData: MarketSummaryPayload;
  events?: string[];
  title?: string;
  kicker?: string;
}) {
  const [summary, setSummary] = useState(initialData);

  useEffect(() => {
    setSummary(initialData);
  }, [initialData]);

  useEffect(() => {
    let active = true;
    const refreshMs = Math.max((summary.refresh_seconds ?? initialData.refresh_seconds ?? 60) * 1000, 15_000);

    async function refresh() {
      try {
        const next = await requestMarketSummary();
        if (!active) {
          return;
        }
        startTransition(() => setSummary(next));
      } catch {
        if (!active) {
          return;
        }
        startTransition(() => setSummary(marketFallback()));
      }
    }

    const intervalId = window.setInterval(refresh, refreshMs);
    return () => {
      active = false;
      window.clearInterval(intervalId);
    };
  }, [initialData.refresh_seconds, summary.refresh_seconds]);

  const headlines = events.length ? events : [summary.explanation];
  const feedTone = getFeedTone(summary.feed_status);

  return (
    <section className="panel panel--market-pulse">
      <div className="market-pulse__top">
        <div className="market-pulse__title">
          <p className="panel__kicker">{kicker}</p>
          <h2>{title}</h2>
          <p className="panel__lede">{summary.explanation}</p>
        </div>
        <div className="market-pulse__meta">
          <span className={`status-pill status-pill--${feedTone}`}>{getFeedLabel(summary.feed_status)}</span>
          <span className="meta-chip meta-chip--subtle">{summary.source_label ?? "local market feed"}</span>
          <span className="meta-chip meta-chip--subtle">KST {formatBoardTimestamp(summary.as_of)}</span>
        </div>
      </div>

      <div className="market-tape">
        {summary.metrics.map((metric) => {
          const tone = changeTone(metric.change);
          return (
            <article className="tape-card" key={metric.key}>
              <div className="tape-card__top">
                <span>{metric.label}</span>
                <span className={`tape-card__change tone-${tone}`}>{metric.change}</span>
              </div>
              <strong>{metric.value}</strong>
              <p>{metric.explanation}</p>
            </article>
          );
        })}
      </div>

      <div className="headline-ribbon">
        {headlines.map((headline) => (
          <div className="headline-ribbon__item" key={headline}>
            <span className="headline-ribbon__dot" />
            <span>{headline}</span>
          </div>
        ))}
        <div className="headline-ribbon__item headline-ribbon__item--meta">Updates every {summary.refresh_seconds ?? 60}s</div>
      </div>
    </section>
  );
}
