# CHESSBOARD Product Requirements Document v1

## 1. 제품 정의
**CHESSBOARD v1**은 아침/저녁 시황, 7개 핵심 종목의 Buy/Sell/Hold, 포트폴리오, 기록, Night Lab 개선 이력을 하나의 흐름으로 묶는 개인 투자 OS다.

한 줄 정의:
> 정책·에너지·전력·원자재 체스판을 읽고, 7개 핵심 종목의 Buy/Sell/Hold를 아침·저녁으로 정리해주며, 이후 paper trading과 자동매매로 확장하는 개인 투자 운영체제

## 2. v1 목표
### 핵심 목표
1. 매일 아침/저녁 3분 안에 시장과 포지션을 파악할 수 있다.
2. 7개 핵심 종목의 상태를 30초 안에 파악할 수 있다.
3. 매매 판단과 예측이 모두 기록된다.
4. 예측과 실제 결과의 차이를 분석해 다음 판단 개선에 반영한다.
5. 이후 paper trading과 auto-trading으로 확장 가능한 구조를 갖춘다.

### 비목표
- v1에서 실계좌 자동매매 완성
- 유료 뉴스/대체데이터 파이프라인
- 초고빈도/초단타 시스템
- 복잡한 멀티에이전트 연구실

## 3. 주요 사용자
### Primary
- Tyler(김태현): 매일 직접 사용하는 1인용 운영체제 사용자

### Secondary (추후)
- 소규모 스터디/커뮤니티 공유 사용자
- 공개 대시보드 구독자

## 4. 제품 원칙
1. **Simple First**
   첫 화면은 짧고 명확해야 한다.
2. **Explainable**
   모든 Buy/Sell/Hold는 이유와 카탈리스트를 동반해야 한다.
3. **History Visible**
   과거 예측, 과거 시그널, 과거 오차, 과거 실험 결과를 볼 수 있어야 한다.
4. **Mobile First**
   출퇴근길에 읽을 수 있어야 한다.
5. **Low Cost First**
   무료/공식 데이터와 로컬 실행을 우선한다.
6. **Safe Progression**
   대시보드 → 기록 → Night Lab → paper trading → live 순서로만 간다.

## 5. 투자 유니버스
### Core Seven
1. VLO — Valero Energy
2. SLB — Schlumberger
3. PWR — Quanta Services
4. GEV — GE Vernova
5. CAT — Caterpillar
6. VMC — Vulcan Materials
7. FCX — Freeport-McMoRan

### Optional Watchlist
- CVX
- COP
- MP
- 기타 사용자 지정 관심종목

## 6. 정보 구조 (5 Tabs)
## 6.1 Home
가장 중요한 한 화면.

### 상단
- 오늘 날짜 / 장 상태 / 마지막 동기화 시각
- 체스판 종합 점수
- 오늘의 Base / Bull / Bear 시나리오 3개

### 중단
- Buy 3
- Risk 3
- 오늘의 핵심 이벤트
- Night Lab 요약
  - 실험 수
  - keep 수
  - 반복 miss 패턴
  - shadow 승격 여부

### 하단
- 오버나잇 요약
- 내 포트폴리오 변화
- 전일 예측 vs 실제 바로가기

## 6.2 Market
assetx2 스타일의 시장 상태판이지만, 액션 중심으로 재구성한다.

### 섹션
- 금리 / 달러 / 유동성
- 변동성 / 신용 스트레스
- 에너지 / 구리 / 천연가스 / 크랙스프레드
- 지수 드로우다운
- "오늘 왜 이런 상태인지" 설명 카드

## 6.3 The Seven
7개 핵심 종목 카드 보드.

### 카드에 포함할 것
- 가격 / 등락률
- 미니 차트
- Buy / Hold / Sell
- stock_score
- regime 영향
- 핵심 카탈리스트
- invalidation 조건
- 최근 기록 보기 버튼

## 6.4 Portfolio
- 총 평가액
- 실현/미실현 손익
- 현재 비중 vs 목표 비중
- 리밸런싱 제안
- 매매일지
- 수동 메모
- paper-ready draft order intent 기록

## 6.5 History & Lab
- forecast vs actual
- miss 이유 태그
- signal history
- journal history
- draft intent review
- experiment history
- rule version history
- candidate/shadow/active 승격 로그

## 7. 시나리오 레이어
Home과 각 종목 상세에는 항상 3개 시나리오가 있다.

### Base
가장 현실적인 기본 시나리오

### Bull
상방 시나리오
- 트리거
- 기대 반응
- 수혜 종목

### Bear
하방 시나리오
- 트리거
- 무효화 조건
- 피해 종목

## 8. 일일 사용 흐름
### Morning (KST 07:00)
1. 오버나잇 요약 확인
2. 체스판 점수 확인
3. Buy 3 / Risk 3 확인
4. Night Lab 결과 확인
5. 내 포트 액션 메모

### Evening (KST 22:00)
1. 장 마감 요약
2. 예측 vs 실제 차이 확인
3. miss 이유 태그
4. 내일 연구 포인트를 `program.md`에 남김

## 9. v1 기능 상세
### 9.1 브리핑
- 아침 브리핑
- 저녁 브리핑
- 시나리오 카드
- 설명 텍스트

### 9.2 시그널
- regime_score
- stock_score
- sell_override
- action_decision

### 9.3 기록
- forecast 기록
- actual 결과 기록
- miss 이유 기록
- journal 기록
- order intent 기록
- experiment 기록

### 9.4 Night Lab
- program.md 기반 실험
- 고정 평가 하네스
- keep/discard/crash
- morning report 생성

### 9.5 알림
- Telegram 우선
- 브라우저/이메일 확장 가능
- Kakao는 provider 추상화로 이후 추가

### 9.6 Paper-ready Decision Layer
- signal 을 order intent 로 변환할 수 있어야 한다.
- order intent 는 저장과 검토까지가 v1 범위다.
- 실브로커 제출과 실계좌 주문은 v1 범위에 포함하지 않는다.

## 10. v1 UX 원칙
- summary first, detail later
- 1 카드 = 1 판단
- 텍스트는 짧게
- 숫자는 맥락과 함께
- 모든 중요 판단에는 “왜?”가 붙어야 한다
- 기록은 숨기지 말고 History/Lab에서 쉽게 찾게 한다

## 11. 성공 기준
### 운영 기준
- 아침 루틴에서 매일 열어보게 되는가
- 감 매매가 줄어드는가
- 7종목 상태를 빠르게 파악하는가

### 시스템 기준
- 브리핑이 자동 생성되는가
- 시그널과 기록이 누적되는가
- Night Lab 결과가 아침에 보이는가
- draft intent 를 남기고 paper trading으로 확장 가능한 구조인가

## 12. v1 이후
### v1.5
- Telegram 알림 정교화
- 종목 상세 히스토리 개선
- shadow rule 운영

### v2
- order intent -> paper order
- broker adapter
- 리스크 엔진
