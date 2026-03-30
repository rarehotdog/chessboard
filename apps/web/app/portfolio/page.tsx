import { AppShell } from "../../components/app-shell";
import { Panel } from "../../components/panel";
import { getPortfolioSummary } from "../../lib/dashboard-data";

export default async function PortfolioPage() {
  const portfolio = await getPortfolioSummary();

  return (
    <AppShell
      eyebrow="Portfolio"
      title="Portfolio Command View"
      summary="총자산, 손익, 노출도, 리밸런스, draft intents 를 숫자 중심으로 읽고 바로 판단하는 포트폴리오 보드."
      asOf={portfolio.as_of}
      sourceLabel="portfolio ledger"
    >
      <Panel className="panel--span-12" kicker="Overview" title="Portfolio Snapshot">
        <div className="stat-grid stat-grid--four">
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
          <article className="stat-card">
            <span>Draft Intents</span>
            <strong>{portfolio.order_intents.length}</strong>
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
      </Panel>

      <Panel className="panel--span-8" kicker="Positions" title="Current Positions">
        <table className="table">
          <thead>
            <tr>
              <th>Ticker</th>
              <th>Qty</th>
              <th>Avg Price</th>
              <th>Current</th>
              <th>Target</th>
              <th>Value</th>
              <th>Note</th>
            </tr>
          </thead>
          <tbody>
            {portfolio.positions.map((position) => (
              <tr key={position.ticker}>
                <td>{position.ticker}</td>
                <td>{position.quantity}</td>
                <td>{position.avg_price}</td>
                <td>{position.current_price}</td>
                <td>{(position.target_weight * 100).toFixed(0)}%</td>
                <td>{position.market_value.toFixed(2)}</td>
                <td>{position.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Panel>

      <Panel className="panel--span-4" kicker="Order Intent" title="Paper-ready Drafts">
        <div className="timeline">
          {portfolio.order_intents.map((intent) => (
            <article className="timeline__item" key={intent.id}>
              <div className="timeline__meta">
                <strong>
                  {intent.ticker} · {intent.side.toUpperCase()}
                </strong>
                <span>{intent.status}</span>
              </div>
              <p className="panel__lede">{intent.intent_reason}</p>
              <p className="panel__caption">
                qty {intent.quantity ?? "-"} / notional {intent.notional ?? "-"} / broker {intent.broker}
              </p>
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-12" kicker="Journal" title="Decision Journal">
        <div className="timeline">
          {portfolio.journal_entries.map((entry) => (
            <article className="timeline__item" key={entry.id}>
              <div className="timeline__meta">
                <strong>{entry.title ?? entry.entry_type}</strong>
                <span>{entry.created_at}</span>
              </div>
              <p className="panel__lede">{entry.body}</p>
              <div className="chip-row">
                {entry.tags.map((tag) => (
                  <span className="chip" key={tag}>
                    {tag}
                  </span>
                ))}
              </div>
            </article>
          ))}
        </div>
      </Panel>
    </AppShell>
  );
}
