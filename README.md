# CHESSBOARD

CHESSBOARD는 **대시보드 → 시그널 엔진 → 기록 → Night Lab → Paper Trading → Auto-Trading** 순서로 확장하는 개인 투자 OS다.

우선순위는 기능을 많이 넣는 것이 아니라, **직관적인 화면 / 기록 가능한 판단 / 반복 가능한 개선 루프**를 먼저 만드는 것이다.

## 권장 읽기 순서
1. `AGENTS.md`
2. `docs/product/master_doc_v1.md`
3. `docs/product/prd_v1.md`
4. `docs/product/development_stages_v1.md`
5. `docs/architecture/system_architecture_v1.md`
6. `docs/data/source_policy_v1.md`
7. `docs/signals/signal_engine_v1.md`
8. `docs/contracts/api_contracts_v1.md`
9. `docs/lab/night_lab_v1.md`
10. `docs/codex/codex_prompts_v1.md`

`docs/product/master_doc_v1.md` 는 빠르게 제품 전체를 잡는 overview 문서이고, 실제 canonical source of truth 는 분할된 문서들이다.

## 핵심 원칙
- 첫 화면은 단순해야 한다.
- 모든 판단은 기록돼야 한다.
- Night Lab은 **운영 코드 전체를 바꾸지 않고 설정과 규칙만 실험**한다.
- v1은 **유료 데이터 / 실계좌 자동주문 / 복잡한 멀티에이전트 시스템**을 넣지 않는다.
- 모바일에서 3분 안에 아침 브리핑을 읽을 수 있어야 한다.

## 포함 범위
- 웹/모바일 반응형 대시보드
- 아침/저녁 브리핑
- 7개 핵심 종목 모니터
- 포트폴리오/매매일지
- 예측 vs 실제 기록
- Night Lab 실험 기록
- Telegram 중심 알림
- paper-ready draft `order_intents` 저장

## Workspace Layout
- `apps/web`: Next.js App Router 대시보드
- `apps/api`: FastAPI API 및 도메인 로직
- `apps/night-runner`: 로컬 Night Lab 런타임
- `docs`: canonical spec 문서
- `packages/contracts`: 공유 타입과 API 계약
- `packages/config`: 유니버스/룰 설정
- `research`: Night Lab 입력, 제약, 하네스, 리포트
- `supabase`: canonical schema 및 seed
- `workers`: ingest / briefing / alert worker entrypoints

## Getting Started
1. `pnpm` 설치
2. `pnpm install`
3. `.env.example` 를 복사해 환경변수 구성
4. `pnpm dev:web`
5. `pnpm dev:api`
6. `pnpm dev:night`
7. `pnpm dev:ingest`

## Verification
- `PYTHONPATH=apps/api/src:apps/night-runner/src python3 -m unittest discover apps/api/tests`
- `PYTHONPATH=apps/api/src:apps/night-runner/src python3 -m unittest discover apps/night-runner/tests`
- `pnpm lint`
- `pnpm test`

## Supabase Notes
- `SUPABASE_URL` 와 `SUPABASE_SERVICE_ROLE_KEY` 또는 `SUPABASE_ANON_KEY` 가 있으면 API가 canonical 테이블을 우선 읽고 쓴다.
- 값이 없거나 연결에 실패하면 API는 안전하게 in-memory seed 데이터로 폴백한다.
- SEC 적재는 `SEC_TICKER_CIK_MAP_JSON` 이 있을 때만 실제 티커별 filing 이벤트를 적재한다.
