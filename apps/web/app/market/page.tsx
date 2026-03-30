import { AppShell } from "../../components/app-shell";
import { MarketPulseBoard } from "../../components/market-pulse-board";
import { Panel } from "../../components/panel";
import { SectorFlowSummary } from "../../components/sector-flow-summary";
import { getEntryBoard, getMarketSummary, getSectorsSummary } from "../../lib/dashboard-data";
import { getFeedLabel, getFeedTone } from "../../lib/market-feed";

export default async function MarketPage() {
  const [market, sectors, entryBoard] = await Promise.all([getMarketSummary(), getSectorsSummary(), getEntryBoard()]);
  const groups = [
    {
      title: "Rates",
      items: market.metrics.filter((metric) => ["us10y"].includes(metric.key))
    },
    {
      title: "FX",
      items: market.metrics.filter((metric) => metric.key.includes("dxy") || metric.label.toLowerCase().includes("dollar"))
    },
    {
      title: "Volatility",
      items: market.metrics.filter((metric) => ["vix"].includes(metric.key))
    },
    {
      title: "Commodities",
      items: market.metrics.filter(
        (metric) => !["us10y", "vix"].includes(metric.key) && !metric.key.includes("dxy") && !metric.label.toLowerCase().includes("dollar")
      )
    }
  ].filter((group) => group.items.length > 0);

  return (
    <AppShell
      eyebrow="Market"
      title="Macro Monitor"
      summary="금리, 달러, 변동성, 원자재를 그룹별로 묶어 오늘 시장의 방향과 업종 read-through 를 빠르게 읽는 화면."
      asOf={market.as_of}
      sourceLabel={market.source_label}
      statusLabel={getFeedLabel(market.feed_status)}
      statusTone={getFeedTone(market.feed_status)}
    >
      <MarketPulseBoard initialData={market} title="Macro Tape" kicker="Live Board" />

      <SectorFlowSummary summary={sectors} entryBoard={entryBoard} />

      <Panel className="panel--span-8" kicker="Read Through" title="Grouped Monitor">
        <div className="matrix matrix--two">
          {groups.map((group) => (
            <article className="card" key={group.title}>
              <div className="card__headline">
                <h3>{group.title}</h3>
                <span className="chip">{group.items.length} metrics</span>
              </div>
              <div className="dashboard-list">
                {group.items.map((metric) => (
                  <div className="dashboard-list__item" key={metric.key}>
                    <div className="dashboard-list__top">
                      <strong className="dashboard-list__title">{metric.label}</strong>
                      <span>{metric.value}</span>
                    </div>
                    <p className="panel__caption">{metric.change}</p>
                    <p className="panel__lede">{metric.explanation}</p>
                  </div>
                ))}
              </div>
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-4" kicker="Context" title="Desk Notes">
        <div className="dashboard-list">
          <article className="dashboard-list__item">
            <strong className="dashboard-list__title">Market Read</strong>
            <p className="panel__lede">{market.explanation}</p>
          </article>
          <article className="dashboard-list__item">
            <strong className="dashboard-list__title">Operator Note</strong>
            <p className="panel__lede">금리와 원자재가 동시에 움직이는 날은 업종보다 종목 선택의 격차가 크게 벌어집니다.</p>
          </article>
          <article className="dashboard-list__item">
            <strong className="dashboard-list__title">Routing</strong>
            <p className="panel__lede">Home 에서 액션 우선순위를 확인하고, The Seven 에서 종목별 디테일을 이어서 검토합니다.</p>
          </article>
        </div>
      </Panel>
    </AppShell>
  );
}
