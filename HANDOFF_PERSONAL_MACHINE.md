# CHESSBOARD Personal Machine Handoff

이 문서는 `/Users/tyler.th/Desktop/Codex/Storage` 소스를 개인 컴퓨터로 옮겨서 바로 개발을 이어가기 위한 빠른 안내서다.

## 포함 범위
- Next.js 대시보드: `apps/web`
- FastAPI API: `apps/api`
- Night Lab 러너: `apps/night-runner`
- canonical 문서: `docs`
- Supabase 스키마와 seed: `supabase`
- 공유 계약과 설정: `packages/contracts`, `packages/config`
- worker entrypoints: `workers`

## 추출 번들에서 제외한 것
- `.git`
- `node_modules`
- `__pycache__`
- 로컬 환경변수 파일
- 빌드 캐시

## 현재 상태
- 5탭 대시보드 골격 완료
- `/api/v1` canonical API 완료
- internal 4-state signal, UI 3-state mapping 완료
- Night Lab canonical 구조 완료
- Supabase REST fallback-aware repository layer 완료
- ingest worker 초안 완료

## 옮긴 뒤 바로 할 일
1. 압축을 풀고 프로젝트 루트로 이동
2. `.env.example` 를 참고해서 `.env` 생성
3. Node 의존성 설치
4. Python 런타임 확인
5. web/api/night runner 실행

## 권장 실행 순서
```bash
cd chessboard-v1-source
corepack enable
corepack pnpm install
cp .env.example .env
pnpm dev:web
```

별도 터미널에서:

```bash
cd chessboard-v1-source
PYTHONPATH=apps/api/src python3 -m uvicorn app.main:app --reload
```

Night Lab:

```bash
cd chessboard-v1-source
PYTHONPATH=apps/night-runner/src python3 research/runner.py
```

ingest dry-run:

```bash
cd chessboard-v1-source
PYTHONPATH=apps/api/src python3 workers/ingest/run_ingest.py all
```

## 실제 데이터 적재에 필요한 환경변수
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY` 또는 `SUPABASE_ANON_KEY`
- `SUPABASE_SCHEMA`
- `FRED_API_KEY`
- `EIA_API_KEY`
- `SEC_USER_AGENT`
- `SEC_TICKER_CIK_MAP_JSON`
- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`

## 검증 결과
- `PYTHONPATH=apps/api/src:apps/night-runner/src python3 -m unittest discover apps/api/tests`
- `PYTHONPATH=apps/api/src:apps/night-runner/src python3 -m unittest discover apps/night-runner/tests`
- `corepack pnpm --filter @chessboard/web lint`
- `corepack pnpm --filter @chessboard/web build`

위 검증은 마지막 작업 시점 기준 통과했다.

## 바로 보면 좋은 파일
- `README.md`
- `AGENTS.md`
- `docs/product/prd_v1.md`
- `docs/contracts/api_contracts_v1.md`
- `apps/api/src/app/main.py`
- `apps/api/src/app/services/store.py`
- `apps/api/src/app/services/ingestion.py`
- `apps/web/app/page.tsx`
- `research/program.md`
