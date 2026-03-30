# CHESSBOARD Codex Prompts v1

아래 프롬프트는 Codex CLI / IDE에서 바로 사용할 수 있도록 작성했다.
각 프롬프트 실행 전 `AGENTS.md`와 관련 문서를 먼저 읽도록 지시한다.

---

## Prompt 1 — Initialize Monorepo
```text
Read AGENTS.md, docs/product/prd_v1.md, and docs/product/development_stages_v1.md first.

Initialize the CHESSBOARD monorepo for a dashboard-first personal investing OS.
Requirements:
- Next.js App Router app in apps/web
- FastAPI app in apps/api
- docs/, research/, supabase/, workers/, packages/ folders
- shared conventions for environment variables
- do not add paid dependencies
- keep the structure simple and mobile-first
Return the final tree and setup commands.
```

## Prompt 2 — Create Initial Database Schema
```text
Read AGENTS.md and docs/architecture/system_architecture_v1.md first.

Create the initial SQL schema for Supabase/Postgres for:
market_prices, macro_series, thesis_events, signal_snapshots, positions,
journal_entries, forecast_records, forecast_outcomes, experiment_runs,
rule_versions, alert_logs, order_intents.

Use clear primary keys, timestamps, and practical indexes.
Do not implement live trading tables yet.
```

## Prompt 3 — Build Data Adapters
```text
Read docs/data/source_policy_v1.md first.

Implement provider interfaces and initial adapters for:
- FRED
- EIA
- yfinance

Rules:
- adapters only, no direct calls from services
- include typed response normalization
- make room for future provider replacement
- add minimal tests or smoke checks
```

## Prompt 4 — Implement Signal Engine
```text
Read docs/signals/signal_engine_v1.md first.

Implement a v1 signal engine with:
- regime_score
- stock_score
- sell_override
- action_decision
- explanation strings

Use config-driven weights where possible.
Support the 7 core tickers.
Store signal snapshots with rule_version.
```

## Prompt 5 — Define API Contracts
```text
Read docs/contracts/api_contracts_v1.md first.

Implement FastAPI routers and Pydantic models for:
- /briefing/morning
- /briefing/evening
- /market/summary
- /stocks/core
- /stocks/{ticker}
- /signals/latest
- /signals/history
- /portfolio/summary
- /history/forecasts
- /lab/summary
- /orders/intents

Keep the API additive and documentation-friendly.
```

## Prompt 6 — Build Home Dashboard
```text
Read docs/product/prd_v1.md first.

Build the Home page in apps/web.
Requirements:
- mobile-first responsive layout
- summary-first UI
- scenario cards
- Buy 3 / Risk 3 cards
- Night Lab summary card
- portfolio mini summary
- use dark war-room theme
- keep the page visually simple and information-dense without clutter
```

## Prompt 7 — Build Market Page
```text
Build the Market page with:
- rates
- dollar
- volatility
- liquidity
- WTI
- natural gas
- copper
- crack spread
- short explanation blocks

Use reusable summary cards.
No overcomplicated charting yet.
```

## Prompt 8 — Build The Seven Page
```text
Build the The Seven page.
Requirements:
- 7 stock cards grid
- ticker, price, mini chart, action label
- explanation text
- catalyst summary
- invalidation summary
- click through to stock detail page
Prefer clear layout over feature volume.
```

## Prompt 9 — Build Portfolio and Journal
```text
Build the Portfolio page with:
- current positions table
- allocation summary
- rebalance suggestions
- journal entry form
- order intent list

Store data through the API.
Keep editing simple.
```

## Prompt 10 — Build History & Lab
```text
Read docs/lab/night_lab_v1.md first.

Build the History & Lab page with:
- forecast vs actual history
- miss reason tags
- experiment run timeline
- rule version history
- candidate/shadow/active badges

Focus on readability and filtering.
```

## Prompt 11 — Implement Telegram Alert Provider
```text
Implement AlertProvider and a Telegram provider.
Support:
- morning brief
- evening wrap
- signal alert
- Night Lab summary

Do not hardcode Telegram into business logic.
Keep provider abstraction for future Kakao/email/browser support.
```

## Prompt 12 — Build Night Lab Runner
```text
Read docs/lab/night_lab_v1.md and research/constraints.md first.

Build a local Night Lab runner with:
- program.md parsing
- baseline run
- candidate generation from search_space.yaml
- fixed-budget evaluation
- keep/discard/crash logging
- morning summary output

Important:
- mutate config only
- do not rewrite production app code
- keep eval_harness immutable
```

## Prompt 13 — Add Shadow Promotion
```text
Extend the Night Lab system to support:
- candidate
- shadow
- active

Rules:
- candidate never replaces active immediately
- shadow results are observable in the dashboard
- promotion requires explicit metrics checks
```

## Prompt 14 — Prepare Paper Trading Interfaces
```text
Read docs/product/development_stages_v1.md first.

Add paper-trading preparation only:
- BrokerAdapter interface
- AlpacaPaperAdapter stub
- order intent to paper-order mapping
- no live order submission
- no real-money trading logic
```

## Prompt 15 — Final Hardening Pass
```text
Perform a v1 hardening pass.
Tasks:
- verify docs match implementation
- run lint/build/tests
- simplify UI where clutter exists
- ensure mobile readability
- verify all important actions are recorded in history tables
Return a concise changelog and remaining gaps.
```
