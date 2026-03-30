import Link from "next/link";

import { ActionBadge } from "../components/action-badge";
import { AppShell } from "../components/app-shell";
import { MarketPulseBoard } from "../components/market-pulse-board";
import { Panel } from "../components/panel";
import { SectorFlowSummary } from "../components/sector-flow-summary";
import { getMarketSummary, getMorningBriefing, getPortfolioSummary, getSectorsSummary, getStocksCore } from "../lib/dashboard-data";
import { getFeedLabel, getFeedTone } from "../lib/market-feed";

function actionPriority(displayAction: "buy" | "hold" | "sell"): number {
  if (displayAction === "buy") {
    return 0;
  }
  if (displayAction === "hold") {
    return 1;
  }
  return 2;
}

export default async function HomePage() {
  const [briefing, market, portfolio, sectors, stocks] = await Promise.all([
    getMorningBriefing(),
    getMarketSummary(),
    getPortfolioSummary(),
    getSectorsSummary(),
    getStocksCore()
  ]);
  const stockContext = Object.fromEntries(stocks.items.map((item) => [item.ticker, item]));

  const rankedStocks = [...stocks.items].sort((left, right) => {
    const actionGap = actionPriority(left.display_action) - actionPriority(right.display_action);
    if (actionGap !== 0) {
      return actionGap;
    }
    return right.confidence - left.confidence;
  });

  return (
    <AppShell
      eyebrow="Home"
      title="Daily Operating Board"
      summary="실시간 시황, 오늘의 액션, 포트폴리오 상태를 한 화면에서 바로 읽는 paper-ready 투자 대시보드."
      asOf={market.as_of}
      sourceLabel={market.source_label}
      statusLabel={getFeedLabel(market.feed_status)}
      statusTone={getFeedTone(market.feed_status)}
    >
      <MarketPulseBoard initialData={market} events={briefing.events} />

      <SectorFlowSummary summary={sectors} compact />

      <Panel className="panel--span-4" kicker="Action Board" title="Buy 3">
        <div className="dashboard-list">
          {briefing.buy_top3.map((item) => (
            <article className="dashboard-list__item" key={item.ticker}>
              <div className="dashboard-list__top">
                <div>
                  <strong className="dashboard-list__title">{item.ticker}</strong>
                  <p className="panel__caption">{item.company_name}</p>
                </div>
                <ActionBadge displayAction={item.display_action} internalAction={item.internal_action} />
              </div>
              <div className="chip-row">
                {stockContext[item.ticker]?.sector_label ? <span className="chip">{stockContext[item.ticker].sector_label}</span> : null}
                {stockContext[item.ticker]?.sector_flow_score ? <span className="chip chip--neutral">Flow {stockContext[item.ticker].sector_flow_score}</span> : null}
                <span className="chip chip--neutral">Conf {Math.round(item.confidence * 100)}%</span>
              </div>
              <p className="panel__lede">{item.why_now}</p>
              <p className="panel__caption">invalidates on {item.invalidation}</p>
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-4" kicker="Risk Watch" title="Risk 3">
        <div className="dashboard-list">
          {briefing.risk_top3.map((item) => (
            <article className="dashboard-list__item" key={item.ticker}>
              <div className="dashboard-list__top">
                <div>
                  <strong className="dashboard-list__title">{item.ticker}</strong>
                  <p className="panel__caption">{item.company_name}</p>
                </div>
                <ActionBadge displayAction={item.display_action} internalAction={item.internal_action} />
              </div>
              <div className="chip-row">
                {stockContext[item.ticker]?.sector_label ? <span className="chip">{stockContext[item.ticker].sector_label}</span> : null}
                {stockContext[item.ticker]?.sector_flow_score ? <span className="chip chip--neutral">Flow {stockContext[item.ticker].sector_flow_score}</span> : null}
                <span className="chip chip--neutral">Conf {Math.round(item.confidence * 100)}%</span>
              </div>
              <p className="panel__lede">{item.why_now}</p>
              <p className="panel__caption">watch for {item.invalidation}</p>
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-4" kicker="Scenario Map" title="Scenario 3">
        <div className="dashboard-list">
          {briefing.scenario_cards.map((scenario) => (
            <article className="dashboard-list__item" key={scenario.type}>
              <div className="dashboard-list__top">
                <strong className="dashboard-list__title">{scenario.title}</strong>
                <span className="chip">{scenario.type}</span>
              </div>
              <p className="panel__lede">{scenario.summary}</p>
              {scenario.watch_for ? <p className="panel__caption">watch: {scenario.watch_for}</p> : null}
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-6" kicker="Portfolio" title="Portfolio Snapshot">
        <div className="stat-grid stat-grid--three">
          <article className="stat-card">
            <span>Total Value</span>
            <strong>${portfolio.total_value.toLocaleString()}</strong>
          </article>
          <article className="stat-card">
            <span>PnL</span>
            <strong className={portfolio.pnl >= 0 ? "tone-positive" : "tone-negative"}>${portfolio.pnl.toLocaleString()}</strong>
          </article>
          <article className="stat-card">
            <span>Exposure</span>
            <strong>{(portfolio.exposure * 100).toFixed(0)}%</strong>
          </article>
        </div>
        <div className="stack">
          {portfolio.rebalance_suggestions.map((suggestion) => (
            <div className="line-item" key={suggestion}>
              <strong className="line-item__label">Rebalance</strong>
              <div className="line-item__text">{suggestion}</div>
            </div>
          ))}
        </div>
        <table className="table table--compact">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>Qty</th>
              <th>Current</th>
              <th>Target</th>
            </tr>
          </thead>
          <tbody>
            {portfolio.positions.slice(0, 4).map((position) => (
              <tr key={position.ticker}>
                <td>{position.ticker}</td>
                <td>{position.quantity}</td>
                <td>{position.current_price}</td>
                <td>{(position.target_weight * 100).toFixed(0)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Panel>

      <Panel className="panel--span-3" kicker="Execution" title="Draft Intents">
        <div className="timeline timeline--compact">
          {portfolio.order_intents.slice(0, 3).map((intent) => (
            <article className="timeline__item" key={intent.id}>
              <div className="timeline__meta">
                <strong>
                  {intent.ticker} · {intent.side.toUpperCase()}
                </strong>
                <span>{intent.status}</span>
              </div>
              <p className="panel__lede">{intent.intent_reason}</p>
              <p className="panel__caption">{intent.created_at}</p>
            </article>
          ))}
        </div>
        <div className="panel__links">
          <Link className="inline-link" href="/portfolio">
            Open portfolio ledger
          </Link>
        </div>
      </Panel>

      <Panel className="panel--span-3" kicker="Monitor" title="Night Lab + The Seven">
        <div className="stat-grid">
          <article className="stat-card">
            <span>Runs / Kept</span>
            <strong>
              {briefing.night_lab_summary.runs} / {briefing.night_lab_summary.kept}
            </strong>
          </article>
          <article className="stat-card">
            <span>Shadow</span>
            <strong>{briefing.night_lab_summary.shadow_promoted}</strong>
          </article>
        </div>
        <p className="panel__lede">{briefing.night_lab_summary.morning_report}</p>
        <table className="table table--compact">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>Action</th>
              <th>Conf</th>
            </tr>
          </thead>
          <tbody>
            {rankedStocks.slice(0, 4).map((card) => (
              <tr key={card.ticker}>
                <td>{card.ticker}</td>
                <td>{card.display_action.toUpperCase()}</td>
                <td>{Math.round(card.confidence * 100)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="panel__links">
          <Link className="inline-link" href="/seven">
            Open The Seven
          </Link>
          <Link className="inline-link" href="/history-lab">
            Open History & Lab
          </Link>
        </div>
      </Panel>
    </AppShell>
  );
}
