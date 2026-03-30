# CHESSBOARD Signal Engine v1

## 1. 목적
시그널 엔진은 단순 보조지표 합산기가 아니다.
CHESSBOARD는 **매크로 레짐 + 종목별 카탈리스트 + 리스크 오버라이드**의 3단 구조로 판단한다.

## 2. 구성
1. `regime_score`
2. `stock_score`
3. `sell_override`
4. `action_decision`

## 3. regime_score
현재 시장 환경이 우리 테제에 우호적인지를 평가한다.

### 입력 예시
- 금리
- 달러
- 유동성
- 변동성
- 신용 스트레스
- WTI
- 천연가스
- 구리
- thesis event state

### 예시 가중치
```python
regime_score = (
    liquidity_score * 0.20 +
    rates_usd_score * 0.25 +
    vol_credit_score * 0.20 +
    energy_materials_score * 0.20 +
    thesis_event_score * 0.15
) * 100
```

## 4. stock_score
각 종목의 기술/상대강도/카탈리스트/기초체력을 합산한다.

### 공통 팩터
- trend_score
- relative_strength_score
- mean_reversion_score
- catalyst_score
- fundamentals_score
- valuation_score
- risk_score

### 예시
```python
stock_score = (
    trend_score * 0.20 +
    relative_strength_score * 0.15 +
    mean_reversion_score * 0.10 +
    catalyst_score * 0.20 +
    fundamentals_score * 0.15 +
    valuation_score * 0.10 +
    risk_score * 0.10
) * 100
```

## 5. sell_override
Sell은 Buy의 반대가 아니라 별도 override다.

### override 조건 예시
- thesis_break
- risk_limit_breach
- spread_collapse
- technical_break
- event_invalidates_story

## 6. action_decision
```python
if thesis_break or risk_limit_breach:
    action = "SELL"
elif regime_score >= 60 and stock_score >= 70:
    action = "BUY"
elif regime_score >= 45 and stock_score >= 55:
    action = "SCALE_IN"
elif regime_score < 40 or stock_score < 45:
    action = "REDUCE"
else:
    action = "WATCH"
```

## 7. UI 표시 규칙
각 시그널은 아래를 같이 보여줘야 한다.
- label: BUY / HOLD / SELL / WATCH
- confidence
- why_now
- invalidation
- last_changed_at

## 8. 종목별 카탈리스트 예시
### VLO
- crack spread
- 정유마진 관련 이벤트

### SLB
- 에너지 서비스 관련 뉴스
- 지역 정책/재개 이벤트

### PWR
- 송전/전력 인프라 수요
- 데이터센터 전력 병목

### GEV
- 가스터빈/전력 수요
- backlog narrative

### CAT
- 건설/재건 수요
- 장비 수요

### VMC
- 건설소재 수요
- 인프라 발주

### FCX
- 구리 / 전력 인프라 수요
- 자원 사이클

## 9. Explanation 문자열 규칙
모든 판단에는 최소 2개의 근거가 들어간다.

형식:
```text
BUY — regime 우호 + FCX 구리 모멘텀 강화
REDUCE — stock 약화 + VLO spread 악화
WATCH — PWR 추세 유지 but catalyst 약함
```

## 10. 기록 규칙
매일 snapshot을 저장한다.
- regime_score
- stock_score
- action
- explanations
- inputs summary
- rule_version

## 11. Night Lab과의 관계
Night Lab은 아래만 조정 가능하다.
- factor weights
- thresholds
- catalyst decay
- ranking priority

Night Lab이 조정하면 안 되는 것:
- risk cap
- transaction cost
- live order logic
- eval harness
