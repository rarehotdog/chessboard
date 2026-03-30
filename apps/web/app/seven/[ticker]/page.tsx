import { notFound } from "next/navigation";

import { ActionBadge } from "../../../components/action-badge";
import { AppShell } from "../../../components/app-shell";
import { Panel } from "../../../components/panel";
import { Sparkline } from "../../../components/sparkline";
import { getStockDetail } from "../../../lib/dashboard-data";

export default async function StockDetailPage({ params }: { params: Promise<{ ticker: string }> }) {
  const { ticker } = await params;
  const detail = await getStockDetail(ticker);

  if (!detail) {
    notFound();
  }

  return (
    <AppShell
      eyebrow={detail.ticker}
      title={`${detail.company_name} Detail`}
      summary="latest signal, catalyst, scenario, invalidation 을 한 화면에서 이어 보는 종목 상세 보드."
      asOf={detail.as_of}
      sourceLabel="stock detail"
    >
      <Panel className="panel--hero" kicker="Latest Signal" title={`${detail.ticker} snapshot`}>
        <div>
          <div className="card__headline">
            <h3>{detail.latest_signal.price}</h3>
            <ActionBadge displayAction={detail.latest_signal.display_action} internalAction={detail.latest_signal.internal_action} />
          </div>
          <p className="panel__lede">{detail.latest_signal.why_now}</p>
          <p className="panel__caption">{detail.latest_signal.invalidation}</p>
        </div>
        <div className="card">
          <Sparkline points={detail.latest_signal.mini_chart} />
          <div className="chip-row">
            {detail.latest_signal.catalysts.map((catalyst) => (
              <span className="chip" key={catalyst}>
                {catalyst}
              </span>
            ))}
          </div>
        </div>
      </Panel>

      <Panel kicker="History" title="Signal History">
        <div className="timeline">
          {detail.history.map((item) => (
            <article className="timeline__item" key={item.as_of}>
              <div className="timeline__meta">
                <strong>{item.as_of}</strong>
                <ActionBadge displayAction={item.display_action} internalAction={item.internal_action} />
              </div>
              <p className="panel__caption">
                regime {item.regime_score} / stock {item.stock_score}
              </p>
            </article>
          ))}
        </div>
      </Panel>

      <Panel kicker="Scenarios" title="Scenario Cards">
        <div className="matrix matrix--three">
          {detail.scenario_cards.map((scenario) => (
            <article className="card" key={scenario.type}>
              <h3>{scenario.title}</h3>
              <p className="panel__lede">{scenario.summary}</p>
              {scenario.watch_for ? <p className="panel__caption">Watch: {scenario.watch_for}</p> : null}
            </article>
          ))}
        </div>
      </Panel>

      <Panel kicker="Invalidation" title="Rules">
        <div className="timeline">
          {detail.invalidation_rules.map((rule) => (
            <article className="timeline__item" key={rule}>
              <p className="panel__lede">{rule}</p>
            </article>
          ))}
        </div>
      </Panel>
    </AppShell>
  );
}
