import type { ReactNode } from "react";

import { formatBoardTimestamp } from "../lib/market-feed";
import { AppNav } from "./app-nav";

export function AppShell({
  eyebrow,
  title,
  summary,
  asOf,
  sourceLabel,
  statusLabel,
  statusTone = "neutral",
  children
}: {
  eyebrow: string;
  title: string;
  summary: string;
  asOf?: string;
  sourceLabel?: string;
  statusLabel?: string;
  statusTone?: "positive" | "negative" | "neutral";
  children: ReactNode;
}) {
  const nowKst = new Intl.DateTimeFormat("ko-KR", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
    timeZone: "Asia/Seoul"
  }).format(new Date());

  return (
    <div className="shell">
      <div className="shell__topbar">
        <div className="shell__brand">
          <strong>CHESSBOARD</strong>
          <span className="shell__brand-context">{eyebrow}</span>
        </div>
        <div className="shell__utility">
          <span className="meta-chip meta-chip--subtle">KST {nowKst}</span>
          {sourceLabel ? <span className="meta-chip meta-chip--subtle">{sourceLabel}</span> : null}
          {asOf ? <span className="meta-chip meta-chip--subtle">as of {formatBoardTimestamp(asOf)}</span> : null}
          {statusLabel ? <span className={`status-pill status-pill--${statusTone}`}>{statusLabel}</span> : null}
        </div>
      </div>
      <AppNav />
      <header className="shell__header">
        <div className="shell__intro">
          <p className="eyebrow">{eyebrow}</p>
          <h1>{title}</h1>
          <p className="summary">{summary}</p>
        </div>
      </header>
      <main className="page-grid">{children}</main>
    </div>
  );
}
