import type { EntryBoardPayload, SectorSummaryPayload } from "@chessboard/contracts";

import { ActionBadge } from "./action-badge";
import { Panel } from "./panel";

function formatPct(value: number): string {
  const pct = value * 100;
  const sign = pct > 0 ? "+" : "";
  return `${sign}${pct.toFixed(0)}%`;
}

export function SectorFlowSummary({
  summary,
  entryBoard,
  compact = false
}: {
  summary: SectorSummaryPayload;
  entryBoard?: EntryBoardPayload;
  compact?: boolean;
}) {
  return (
    <Panel className="panel--span-12" kicker="SectorFlow" title="SectorFlow Summary">
      <div className={compact ? "sector-board sector-board--compact" : "sector-board"}>
        {summary.regions.map((region) => (
          <section className="sector-board__region" key={region.region}>
            <div className="sector-board__region-head">
              <div>
                <h3>{region.label}</h3>
                <p className="panel__caption">Top sectors ranked by volume, YTD heat, 52w drawdown, and low-base distance.</p>
              </div>
              <span className="chip">{region.region}</span>
            </div>
            <div className="sector-board__grid">
              {region.sectors.map((sector) => (
                <article className="sector-card" key={sector.sector_key}>
                  <div className="sector-card__top">
                    <div>
                      <strong className="dashboard-list__title">{sector.sector_label}</strong>
                      <p className="panel__caption">{sector.summary}</p>
                    </div>
                    <div className="sector-card__score">
                      <span>Flow {sector.sector_flow_score}</span>
                      <strong>{sector.entry_score}</strong>
                    </div>
                  </div>
                  <div className="sector-card__metrics">
                    <div>
                      <span>Volume</span>
                      <strong>{formatPct(sector.volume_change_pct)}</strong>
                    </div>
                    <div>
                      <span>YTD</span>
                      <strong>{formatPct(sector.ytd_return_pct)}</strong>
                    </div>
                    <div>
                      <span>vs High</span>
                      <strong>{formatPct(sector.distance_from_high_pct)}</strong>
                    </div>
                    <div>
                      <span>vs Low</span>
                      <strong>{formatPct(sector.distance_from_low_pct)}</strong>
                    </div>
                  </div>
                  <div className="dashboard-list">
                    {sector.leaders.slice(0, 3).map((leader) => (
                      <article className="dashboard-list__item dashboard-list__item--dense" key={leader.ticker}>
                        <div className="dashboard-list__top">
                          <div>
                            <strong className="dashboard-list__title">{leader.ticker}</strong>
                            <p className="panel__caption">{leader.display_name}</p>
                          </div>
                          <ActionBadge displayAction={leader.display_action} />
                        </div>
                        <div className="score-row">
                          <span>Entry {leader.entry_score}</span>
                          <span>Stock {leader.stock_score}</span>
                          {leader.quality_score ? <span>Quality {leader.quality_score}</span> : null}
                        </div>
                      </article>
                    ))}
                  </div>
                </article>
              ))}
            </div>
          </section>
        ))}
      </div>

      {entryBoard ? (
        <div className="sector-entry-table">
          <div className="panel__header panel__header--tight">
            <p className="panel__kicker">Entry Board</p>
            <h3>Best Entries Right Now</h3>
          </div>
          <table className="table table--compact">
            <thead>
              <tr>
                <th>Region</th>
                <th>Sector</th>
                <th>Ticker</th>
                <th>Action</th>
                <th>Entry</th>
                <th>Flow</th>
                <th>Quality</th>
              </tr>
            </thead>
            <tbody>
              {entryBoard.items.slice(0, 10).map((item) => (
                <tr key={`${item.sector_key}-${item.ticker}`}>
                  <td>{item.region}</td>
                  <td>{item.sector_label}</td>
                  <td>
                    <strong>{item.ticker}</strong>
                    <div className="table__subtle">{item.display_name}</div>
                  </td>
                  <td>{item.display_action.toUpperCase()}</td>
                  <td>{item.entry_score}</td>
                  <td>{item.sector_flow_score}</td>
                  <td>{item.quality_score ?? "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </Panel>
  );
}
