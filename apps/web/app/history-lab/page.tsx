import { ActionBadge } from "../../components/action-badge";
import { AppShell } from "../../components/app-shell";
import { Panel } from "../../components/panel";
import {
  getAlertLogs,
  getForecasts,
  getLabExperiments,
  getLabRules,
  getLabSummary,
  getPortfolioSummary,
  getSignalsLatest
} from "../../lib/dashboard-data";

export default async function HistoryLabPage() {
  const [forecasts, summary, experiments, rules, alerts, signals, portfolio] = await Promise.all([
    getForecasts(),
    getLabSummary(),
    getLabExperiments(),
    getLabRules(),
    getAlertLogs(),
    getSignalsLatest(),
    getPortfolioSummary()
  ]);

  return (
    <AppShell
      eyebrow="History & Lab"
      title="Learning Loop Board"
      summary="예측, signal snapshot, 실험 결과, 룰 단계, 알림 로그를 한 화면에서 읽는 개선 루프 대시보드."
      asOf={summary.as_of}
      sourceLabel="night lab"
    >
      <Panel className="panel--span-12" kicker="Overview" title="Night Lab Recap">
        <div className="stat-grid stat-grid--four">
          <article className="stat-card">
            <span>Total Runs</span>
            <strong>{summary.total_runs}</strong>
          </article>
          <article className="stat-card">
            <span>Kept</span>
            <strong>{summary.kept}</strong>
          </article>
          <article className="stat-card">
            <span>Shadow</span>
            <strong>{summary.shadow_promoted}</strong>
          </article>
          <article className="stat-card">
            <span>Recurring Miss</span>
            <strong>{summary.recurring_miss ?? "none"}</strong>
          </article>
        </div>
        <p className="panel__lede">{summary.morning_report}</p>
      </Panel>

      <Panel className="panel--span-6" kicker="Forecast Review" title="Forecast Vs Actual">
        <div className="timeline">
          {forecasts.items.map((forecast) => (
            <article className="timeline__item" key={forecast.id}>
              <div className="timeline__meta">
                <strong>
                  {forecast.target_id} · {forecast.predicted_direction.toUpperCase()} · {forecast.horizon}
                </strong>
                <span>{forecast.as_of}</span>
              </div>
              <p className="panel__lede">confidence {forecast.confidence}</p>
              <p className="panel__caption">{forecast.notes ?? "no note"}</p>
              {forecast.miss_reason ? <span className="chip">{forecast.miss_reason}</span> : <span className="chip">clean hit</span>}
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-6" kicker="Signals" title="Recent Signal Snapshots">
        <div className="timeline">
          {signals.items.map((signal) => (
            <article className="timeline__item" key={`${signal.ticker}-${signal.as_of}`}>
              <div className="timeline__meta">
                <strong>{signal.ticker}</strong>
                <ActionBadge displayAction={signal.display_action} internalAction={signal.internal_action} />
              </div>
              <p className="panel__lede">{signal.why_now}</p>
              <p className="panel__caption">
                regime {signal.regime_score} / stock {signal.stock_score} / {signal.as_of}
              </p>
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-6" kicker="Decision Memory" title="Journal + Draft Intents">
        <div className="matrix matrix--two">
          <div className="card">
            <p className="panel__kicker">Draft Intents</p>
            <div className="timeline">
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
          </div>
          <div className="card">
            <p className="panel__kicker">Journal</p>
            <div className="timeline">
              {portfolio.journal_entries.slice(0, 3).map((entry) => (
                <article className="timeline__item" key={entry.id}>
                  <div className="timeline__meta">
                    <strong>{entry.title ?? entry.entry_type}</strong>
                    <span>{entry.created_at}</span>
                  </div>
                  <p className="panel__lede">{entry.body}</p>
                </article>
              ))}
            </div>
          </div>
        </div>
      </Panel>

      <Panel className="panel--span-6" kicker="Experiments" title="Experiment Timeline">
        <div className="timeline">
          {experiments.items.map((experiment) => (
            <article className="timeline__item" key={experiment.id}>
              <div className="timeline__meta">
                <strong>{experiment.candidate_rule_version}</strong>
                <span>{experiment.status}</span>
              </div>
              <p className="panel__lede">{experiment.notes ?? "no note"}</p>
              <p className="panel__caption">
                score {experiment.score ?? "-"} / drawdown {experiment.max_drawdown ?? "-"} / turnover {experiment.turnover ?? "-"}
              </p>
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-6" kicker="Rules" title="Rule Version History">
        <div className="timeline">
          {rules.items.map((rule) => (
            <article className="timeline__item" key={rule.rule_version}>
              <div className="timeline__meta">
                <strong>{rule.rule_version}</strong>
                <span>{rule.stage}</span>
              </div>
              <p className="panel__lede">{rule.summary ?? "no summary"}</p>
              <p className="panel__caption">{rule.created_at}</p>
            </article>
          ))}
        </div>
      </Panel>

      <Panel className="panel--span-6" kicker="Alerts" title="Alert Logs">
        <div className="timeline">
          {alerts.items.map((alert) => (
            <article className="timeline__item" key={alert.id}>
              <div className="timeline__meta">
                <strong>
                  {alert.channel} · {alert.alert_type}
                </strong>
                <span>{alert.status}</span>
              </div>
              <p className="panel__caption">created {alert.created_at}</p>
            </article>
          ))}
        </div>
      </Panel>
    </AppShell>
  );
}
