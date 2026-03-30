# CHESSBOARD System Architecture v1

## 1. 아키텍처 요약
CHESSBOARD는 아래 4개 층으로 구성된다.

1. **Presentation Layer**
   Next.js App Router 기반 웹/모바일 대시보드

2. **Application Layer**
   FastAPI 기반 API, 브리핑 생성, 시그널 계산, 기록 조회

3. **Data Layer**
   Supabase Postgres + 스케줄링 + 저장소

4. **Research Layer**
   로컬 Night Lab 러너, 실험 결과를 요약하여 DB와 대시보드에 반영

## 2. 컴포넌트 구조
```text
[Web Dashboard]
  Home / Market / The Seven / Portfolio / History & Lab
          |
          v
[FastAPI]
  briefing service
  signal service
  portfolio service
  history service
  alert service
          |
          v
[Supabase Postgres]
  market_prices
  macro_series
  signal_snapshots
  positions
  journal_entries
  forecast_records
  forecast_outcomes
  experiment_runs
          ^
          |
[Workers]
  ingest/
  briefings/
  alerts/
          ^
          |
[Local Night Lab]
  program.md
  search_space.yaml
  eval_harness.py
  runner.py
  judge.py
```

## 3. 배포 전략
### Web
- Next.js App Router
- 배포: Vercel 권장
- 목적: 빠른 UI 배포와 모바일 친화 반응형 화면

### API
- FastAPI
- 별도 Python 런타임 환경
- 목적: Python 데이터 생태계 활용, 시그널 계산, 실험/백테스트 로직 공유

### Database & Scheduling
- Supabase Postgres
- Supabase Cron / pg_cron
- 목적: 저장 + 정기 실행 + 모니터링

### Night Lab
- 로컬 실행
- 목적: 비용 최소화, 실험 반복, 고정 예산 테스트

## 4. 스케줄링 분리 원칙
### Supabase Cron
담당:
- 일중 데이터 적재
- 아침/저녁 브리핑 트리거
- 알림 전송 트리거
- 기록 집계

### Local Night Runner
담당:
- 다회 실험 루프
- keep/discard/crash
- forecast vs actual 분석
- 아침용 Night Lab 요약 생성

### Vercel Cron
규칙:
- 핵심 반복 작업의 메인 스케줄러로 사용하지 않는다.
- Hobby 제약에 묶일 수 있으므로 선택적 fallback 용도만 고려한다.

## 5. 인터페이스 원칙
### PriceProvider
- get_history(symbol, start, end, interval)
- get_quote(symbol)

### MacroProvider
- get_series(series_id, start, end)

### AlertProvider
- send_morning_brief(payload)
- send_evening_wrap(payload)
- send_signal_alert(payload)
- send_lab_summary(payload)

### BrokerAdapter
- create_order_intent(payload)
- submit_paper_order(payload)
- cancel_paper_order(order_id)

v1에서는 `create_order_intent` 를 중심으로 paper-ready draft 레이어만 노출한다.
`submit_paper_order` 와 `cancel_paper_order` 는 다음 단계 확장을 위한 stub 인터페이스로만 유지한다.

## 6. 상태 흐름
### Morning
1. overnight data ingest
2. signal snapshot 계산
3. Home payload 생성
4. Telegram 알림 발송
5. 대시보드 갱신

### Evening
1. market close 데이터 저장
2. forecast outcome 매칭
3. miss reason 후보 생성
4. user review 유도

### Night
1. program.md 읽기
2. baseline 평가
3. candidate 실험
4. keep/discard/crash 기록
5. shadow 승격 후보 생성
6. morning report 생성

## 7. 기록 설계
CHESSBOARD는 “현재 상태”와 “과거 판단”을 분리해서 저장한다.

### 현재 상태
- latest market snapshot
- latest signal snapshot
- latest portfolio summary

### 과거 기록
- signal history
- forecast history
- journal history
- experiment history
- rule version history

## 8. UI-API 설계 원칙
- UI는 summary-first
- 상세 계산은 API 계층에서 수행
- 프론트는 가급적 표현 역할에 집중
- 설명 문자열(explanation)은 API에서 생성하여 UI에 바로 노출 가능하게 한다

## 9. 확장 원칙
- provider abstraction 유지
- Night Lab은 분리 런타임 유지
- live trading은 broker adapter 뒤로 캡슐화
- data contracts 우선, 구현은 그 뒤
