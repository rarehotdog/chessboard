# CHESSBOARD API Contracts v1

모든 endpoint는 `/api/v1` prefix를 사용한다고 가정한다.

## 1. Briefing
### GET `/briefing/morning`
아침 브리핑 payload

```json
{
  "as_of": "2026-03-30T07:00:00+09:00",
  "market_regime_score": 64,
  "scenario_cards": [
    {
      "type": "base",
      "title": "에너지/전력 우위 유지",
      "summary": "금리 안정 + 에너지 변수 중립"
    }
  ],
  "buy_top3": [],
  "risk_top3": [],
  "events": [],
  "night_lab_summary": {
    "runs": 24,
    "kept": 2,
    "shadow_promoted": 1,
    "recurring_miss": "timing_early",
    "morning_report": "정유/전력 가중치 조정안이 keep 되었다."
  },
  "portfolio_mini": {
    "total_value": 286400,
    "focus": "PWR 과비중 관리, GEV 추가 intent 검토"
  }
}
```

### GET `/briefing/evening`
저녁 리포트 payload

## 2. Market
### GET `/market/summary`
- 금리
- 달러
- VIX
- 유동성
- WTI
- 천연가스
- 구리
- crack spread
- 한 줄 설명

## 3. Stocks
### GET `/stocks/core`
7개 핵심 종목 카드 요약
- `price`
- `change_pct`
- `internal_action`
- `display_action`
- `confidence`
- `why_now`
- `invalidation`
- `catalysts`
- `mini_chart`

### GET `/stocks/{ticker}`
종목 상세
- latest signal
- history
- catalyst timeline
- scenario cards
- invalidation rules

## 4. Signals
### GET `/signals/latest`
최신 시그널 피드

### GET `/signals/history`
필터:
- ticker
- action (`display_action` 기준)
- from
- to

## 5. Portfolio
### GET `/portfolio/summary`
- total value
- pnl
- exposure
- rebalance suggestions
- positions
- journal_entries
- order_intents

### GET `/portfolio/positions`
### POST `/portfolio/positions`
### POST `/portfolio/journal`

## 6. Forecast / Actual
### GET `/history/forecasts`
### GET `/history/forecasts/{forecast_id}`

### POST `/history/forecasts`
새 forecast 기록

### POST `/history/forecast-outcomes/reconcile`
종료된 forecast와 실제를 매칭

## 7. Night Lab
### GET `/lab/summary`
### GET `/lab/experiments`
### GET `/lab/rules`
### POST `/lab/program`
오늘 밤 program.md 업데이트

## 8. Alerts
### POST `/alerts/test`
### GET `/alerts/logs`

## 9. Order Intent
### GET `/orders/intents`
### POST `/orders/intents`

`order_intents` 는 paper-ready draft 저장소다.
v1의 공개 API는 live order semantics 를 노출하지 않는다.

## 10. 응답 규칙
- 모든 응답에는 `as_of` 포함
- time zone은 ISO 8601
- nullable 필드는 명시
- 에러 응답은 아래 형식 고정

```json
{
  "error": {
    "code": "INVALID_INPUT",
    "message": "ticker is required"
  }
}
```

## 11. 버전 관리
- breaking change 시 `/v2`
- additive change는 현재 버전 유지
- 프론트 타입은 OpenAPI에서 생성 or 동기화
