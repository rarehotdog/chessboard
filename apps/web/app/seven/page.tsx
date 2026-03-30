import Link from "next/link";

import { ActionBadge } from "../../components/action-badge";
import { AppShell } from "../../components/app-shell";
import { Panel } from "../../components/panel";
import { Sparkline } from "../../components/sparkline";
import { getStocksCore } from "../../lib/dashboard-data";

export default async function SevenPage() {
  const stocks = await getStocksCore();

  return (
    <AppShell
      eyebrow="The Seven"
      title="Core Universe Board"
      summary="고정 7종목의 가격, 액션, catalyst, invalidation 을 같은 밀도로 읽는 종목 모니터."
      asOf={stocks.as_of}
      sourceLabel="core signals"
    >
      <Panel kicker="Core Universe" title="Seven Cards">
        <div className="seven-grid">
          {stocks.items.map((card) => (
            <Link className="card seven-card card--link" href={`/seven/${card.ticker}`} key={card.ticker}>
              <div className="seven-card__top">
                <div>
                  <h3>{card.ticker}</h3>
                  <p className="panel__lede">{card.company_name}</p>
                </div>
                <div className="card__side">
                  <ActionBadge displayAction={card.display_action} internalAction={card.internal_action} />
                  <p className="panel__caption">
                    {card.price} · {card.change_pct}
                  </p>
                </div>
              </div>
              <Sparkline points={card.mini_chart} />
              <div className="chip-row">
                {card.catalysts.map((catalyst) => (
                  <span className="chip" key={catalyst}>
                    {catalyst}
                  </span>
                ))}
              </div>
              <p className="panel__lede">{card.why_now}</p>
              <p className="panel__caption">{card.invalidation}</p>
            </Link>
          ))}
        </div>
      </Panel>
    </AppShell>
  );
}
