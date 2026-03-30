# CHESSBOARD Development Stages v1

이 문서는 Codex가 **현재 무엇을 만들고 있는지**를 잃지 않도록 단계별 범위를 고정하는 문서다.

## Phase 0 — 설계 고정
### 목표
코드보다 먼저 문서를 고정한다.

### 산출물
- `AGENTS.md`
- `docs/product/prd_v1.md`
- `docs/architecture/system_architecture_v1.md`
- `docs/data/source_policy_v1.md`
- `docs/signals/signal_engine_v1.md`
- `docs/contracts/api_contracts_v1.md`

### 체크리스트
- [ ] 5탭 구조 확정
- [ ] 데이터 소스 우선순위 확정
- [ ] 시그널 로직 초안 확정
- [ ] Night Lab 범위 확정
- [ ] DB 초안 확정

### 종료 조건
- Codex가 문서만 보고 첫 구현을 시작할 수 있다.

---

## Phase 1 — Data Foundation
### 목표
데이터가 안정적으로 들어오고 저장되게 한다.

### 산출물
- DB 스키마
- ingest worker
- 기초 시계열 적재
- 시그널 계산용 최소 데이터 파이프라인

### 작업
1. `macro_series`
2. `market_prices`
3. `thesis_events`
4. `signal_snapshots`
5. `positions`
6. `journal_entries`
7. `forecast_records`
8. `forecast_outcomes`
9. `experiment_runs`
10. `alert_logs`

### 구현 순서
1. FRED adapter
2. EIA adapter
3. yfinance adapter
4. normalized storage service
5. ingest job runner

### 종료 조건
- 하루 1회 이상 데이터가 정상 적재된다.
- 최소 30일치 테스트 데이터가 누적된다.

---

## Phase 2 — Dashboard MVP
### 목표
사용 가능한 웹/모바일 대시보드를 만든다.

### 산출물
- Home
- Market
- The Seven
- Portfolio
- History & Lab

### 작업
1. Layout + navigation
2. Home briefing cards
3. Market summary cards
4. The Seven card grid
5. Portfolio summary table
6. History & Lab timeline
7. responsive optimization

### 종료 조건
- 모바일에서 Home이 읽힌다.
- 7개 카드가 정상 렌더링된다.
- dummy 데이터가 아닌 실제 API 데이터가 보인다.

---

## Phase 3 — Signal Engine
### 목표
Buy/Sell/Hold를 계산하는 엔진을 붙인다.

### 산출물
- regime_score
- stock_score
- sell_override
- action_decision
- explanation strings

### 작업
1. 점수 함수 구현
2. 종목별 카탈리스트 맵핑
3. action label 매핑
4. 기록 저장
5. 브리핑과 카드에 설명 텍스트 노출

### 종료 조건
- 7종목 모두 점수/행동/설명 생성 가능
- 일자별 snapshot 저장 가능

---

## Phase 4 — History & Memory
### 목표
예측과 실제 차이를 기록하는 메모리 레이어를 붙인다.

### 산출물
- forecast registry
- actual outcome matcher
- miss classification
- history views

### 작업
1. 예측 저장
2. horizon 종료 시 outcome 계산
3. miss reason tagging
4. 종목별/시장별 history 화면
5. journal과 연결

### 종료 조건
- 사용자가 “왜 틀렸는지”를 볼 수 있다.
- 기록이 반복 개선 루프의 입력으로 사용된다.

---

## Phase 5 — Night Lab v1
### 목표
autoresearch-inspired 로컬 실험실을 구현한다.

### 산출물
- `research/program.md`
- `research/constraints.md`
- `research/search_space.yaml`
- `eval_harness.py`
- `runner.py`
- `judge.py`
- morning experiment report

### 작업
1. baseline run
2. candidate generation
3. fixed-budget evaluation
4. keep/discard/crash logging
5. shadow promotion
6. Home 카드 반영

### 종료 조건
- 밤새 실험 후 아침에 요약이 보인다.
- 운영 코드가 아니라 설정만 실험한다.

---

## Phase 6 — Alerts
### 목표
브리핑과 신호를 알림으로 보낸다.

### 산출물
- AlertProvider interface
- Telegram provider
- notification templates
- preference settings

### 작업
1. morning summary push
2. evening summary push
3. signal alert
4. Night Lab summary alert
5. opt-in / opt-out

### 종료 조건
- 브리핑과 핵심 신호가 Telegram으로 전송된다.

---

## Phase 7 — Paper Trading Prep
### 목표
자동매매가 아니라 paper-ready 구조를 만든다.

### 산출물
- order intent
- broker adapter
- risk policy
- paper simulation integration

### 작업
1. order intent schema
2. broker adapter interface
3. Alpaca paper adapter
4. risk caps
5. trade journal integration

### 종료 조건
- 사용자가 신호를 paper intent로 변환할 수 있다.
- 실계좌 주문은 아직 없다.

---

## Phase 8 — Live Trading Readiness (v1 범위 밖)
### 목표
소액 실거래 전환 준비

### 포함 예정
- live broker adapter
- kill switch
- daily loss limit
- position cap
- retry / reconciliation

### 주의
이 단계는 v1 완료 후 별도 문서에서 승인받고 시작한다.

## Codex 운영 규칙
- 현재 phase 범위를 넘는 구현은 하지 않는다.
- 미래를 위한 추상화는 허용하되, 실제 기능은 현재 phase 안에만 구현한다.
- phase마다 문서, 테스트, 샘플 응답 또는 스크린샷을 남긴다.
