# CHESSBOARD Data Source Policy v1

## 1. 원칙
1. 공식 소스 우선
2. 무료 소스 우선
3. 추상화된 adapter 뒤에 붙일 것
4. v1에서는 유료 데이터 도입 금지
5. yfinance는 연구/프로토타입 단계로만 사용
6. paper/live 단계에서는 시장데이터와 주문 소스를 분리 가능하게 설계

## 2. 소스 우선순위
### Macro / Rates / Liquidity
- Primary: FRED
- 목적: 금리, 유동성, 장단기, 통화량, 주요 거시 시계열

### Energy
- Primary: EIA
- 목적: WTI, 천연가스, crack spread 관련 데이터

### Filings / Fundamentals
- Primary: SEC EDGAR / data.sec.gov
- 목적: submissions, filing metadata, extracted XBRL

### Price / Quote (MVP)
- Primary: yfinance
- 목적: 대시보드 MVP와 연구용 가격 데이터

### Paper Trading / Execution Prep
- Primary: Alpaca
- 목적: paper trading, order intent 이후 확장

### Alerts
- Primary: Telegram
- Secondary: Browser / Email
- Future: Kakao

## 3. 데이터별 매핑
| 데이터 | v1 소스 | 비고 |
|---|---|---|
| 주가 OHLCV | yfinance | MVP 전용, 추후 교체 가능 |
| 금리/유동성 | FRED | 공식 거시 데이터 |
| 에너지 시계열 | EIA | 공식 에너지 데이터 |
| 공시 메타데이터 | SEC | JSON API |
| 종목 설명/펀더멘털 보조 | SEC / yfinance | MVP에서 보조적으로 사용 |
| paper order | Alpaca | v1 후반 준비 |

## 4. 종목별 맞춤 프록시
### VLO
- crack spread
- 정유 마진 관련 에너지 데이터
- 변동성 확대/축소

### SLB
- 에너지 서비스 관련 이벤트
- 지역별 정책/오퍼레이션 재개 이벤트

### PWR / GEV
- 전력 인프라 수요
- 천연가스 / 전력 병목 관련 이벤트

### CAT
- 인프라/건설 수요
- 재건/설비투자 내러티브

### VMC
- 건설 수요 프록시
- 인프라 발주 / 건설소재 수요

### FCX
- 구리
- 전력 인프라 수요
- 경기민감/원자재 흐름

## 5. Adapter 규칙
각 소스는 직접 호출이 아니라 adapter 뒤에서 사용한다.

예시:
```python
class MacroProvider:
    def get_series(self, series_id: str, start: str, end: str): ...
```

## 6. 업데이트 주기
### Ingest
- 종가/일중 요약: 주기적 적재
- 매크로: 일간/주간 갱신
- 공시: 일정 주기 polling
- Night Lab용 실험 데이터: 장 마감 후 freeze snapshot

## 7. 금지 사항
- 유료 API 추가
- 무분별한 HTML 스크래핑
- adapter 없이 서비스 코드에서 직접 소스 호출
- 실험과 운영 데이터 스키마 섞기

## 8. 환경 변수
`.env.example`에 최소 아래 항목을 문서화한다.

```env
FRED_API_KEY=
EIA_API_KEY=
SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
ALPACA_API_KEY=
ALPACA_SECRET_KEY=
ALPACA_BASE_URL=
```

## 9. Alert Provider 정책
### Telegram
- v1 기본 채널
- 빠르고 구현이 단순함

### Kakao
- v1 확장 후보
- provider abstraction 뒤에서만 구현
- UI/로그인/권한 제약을 별도 문서로 다룸

## 10. 변경 절차
새 소스를 추가하거나 교체할 때는:
1. 이 문서 업데이트
2. adapter 인터페이스 확인
3. API 계약 영향 검토
4. Night Lab / 운영 경로 분리 여부 검토
