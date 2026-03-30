# CHESSBOARD Master Doc v1

이 문서는 CHESSBOARD v1의 전체 그림을 빠르게 잡기 위한 overview 문서다.
세부 canonical source of truth 는 아래 분할 문서다.

- `docs/product/prd_v1.md`
- `docs/product/development_stages_v1.md`
- `docs/architecture/system_architecture_v1.md`
- `docs/contracts/api_contracts_v1.md`

## 1. 한 줄 정의
CHESSBOARD v1은 정책·에너지·전력·원자재 체스판을 읽고, 7개 핵심 종목의 Buy/Hold/Sell을 아침·저녁으로 정리하며, 기록과 Night Lab 개선 루프를 거쳐 이후 paper trading으로 확장하는 개인 투자 운영체제다.

## 2. 이번 라운드의 제품 해석
- 첫 화면은 3분 안에 읽히는 summary-first 대시보드다.
- 판단은 설명과 함께 남아야 한다.
- 기록은 forecast, outcome, journal, signal snapshot, experiment, order intent 로 이어진다.
- `order_intents` 는 paper-ready draft 레이어다.
- 실계좌 주문과 실브로커 집행은 v1 범위에서 제외한다.

## 3. 핵심 화면 흐름
### Home
- Buy 3 / Risk 3 / Scenario 3 / Night Lab 을 가장 먼저 보여준다.
- 오늘의 핵심 이벤트와 포트폴리오 미니 요약을 함께 둔다.

### Market
- 금리, 달러, 변동성, 유동성, 에너지, 구리, 크랙스프레드를 카드로 압축한다.
- 숫자보다 “오늘 왜 이런 상태인지” 해석을 우선한다.

### The Seven
- 고정 7종목을 같은 순서로 읽는 카드 보드다.
- 가격, 액션, why_now, invalidation, catalyst 를 한 카드에 묶는다.

### Portfolio
- 현재 포지션, 리밸런싱 메모, 저널, draft order intent 를 같은 맥락에서 본다.
- signal 에서 바로 paper-ready 판단으로 이어지는 화면이다.

### History & Lab
- forecast vs actual, signal snapshot, journal history, experiment history, rule stage, alert 로그를 함께 본다.
- 개선 루프가 어느 지점에서 막히는지 추적하는 화면이다.

## 4. 일일 운영 루프
### Morning (KST 07:00)
1. 오버나잇 요약 확인
2. 시장 레짐과 Buy 3 / Risk 3 확인
3. Night Lab 결과와 반복 miss 패턴 확인
4. 포트폴리오 메모와 draft intent 검토

### Evening (KST 22:00)
1. 장 마감 요약 확인
2. forecast vs actual 차이 확인
3. miss reason 태깅
4. 다음 실험 포인트를 `research/program.md` 에 남김

## 5. 단계 기준
- Phase 0-6 은 대시보드, 데이터, 시그널, 기록, Night Lab, 알림까지를 고정한다.
- Phase 7 에서 `order intent`, `BrokerAdapter`, paper simulation 준비를 붙인다.
- Phase 8 live trading readiness 는 v1 범위 밖이다.

## 6. 구현 원칙
- monorepo 구조는 유지한다.
- `/api/v1` 계약은 additive change 만 허용한다.
- 프런트는 fallback-first 로 동작하고, API 가 붙으면 같은 계약으로 대체된다.
- Night Lab 은 config-only mutation 원칙을 지킨다.
- 문서, 계약, 테스트, 샘플 payload 를 함께 맞춘다.
