# CHESSBOARD — Codex Agent Guide v1

CHESSBOARD는 Tyler(김태현)의 개인 투자 OS다.
이 저장소의 목표는 **복잡한 투자 툴**이 아니라, **직관적인 행동판 + 기록판 + 학습판**을 만드는 것이다.

## 0. Read Order
작업 전에 아래 순서로 반드시 읽는다.
1. `docs/product/prd_v1.md`
2. `docs/product/master_doc_v1.md`
3. `docs/product/development_stages_v1.md`
4. `docs/architecture/system_architecture_v1.md`
5. `docs/data/source_policy_v1.md`
6. 현재 작업과 관련된 하위 문서

`docs/product/master_doc_v1.md` 는 overview 용 보조 문서이고, 세부 기준은 분할 문서가 canonical 이다.

## 1. Product Rules
- v1의 최우선 목표는 **대시보드 MVP**다.
- 첫 화면은 단순해야 한다. 숫자를 많이 넣기보다 **Buy 3 / Risk 3 / 시나리오 3개**를 먼저 보여준다.
- 모든 판단은 기록돼야 한다. 신호, 예측, 실제 결과, 오차 이유, 실험 이력은 반드시 저장 가능해야 한다.
- 모바일 가독성을 우선한다.
- Night Lab은 운영 소스 전체를 수정하지 않는다. **config-only mutation** 원칙을 따른다.
- v1에서는 유료 API를 추가하지 않는다.
- v1에서는 실계좌 자동주문을 구현하지 않는다.
- Paper Trading 단계 전까지는 `order intent`까지만 저장한다.
- Home / Portfolio / History & Lab 은 시그널, 기록, draft intent 가 한 흐름으로 읽히게 유지한다.

## 2. Architecture Rules
- 웹은 `apps/web` (Next.js App Router)에서 구현한다.
- 백엔드는 `apps/api` (FastAPI)에서 구현한다.
- DB 스키마 변경은 `supabase/` 마이그레이션 또는 SQL 문서에 먼저 반영한다.
- 데이터 공급자는 추상화한다.
  - `PriceProvider`
  - `MacroProvider`
  - `AlertProvider`
  - `BrokerAdapter`
- 알림 채널은 provider abstraction 뒤에 둔다. 기본은 Telegram, Kakao는 확장이다.

## 3. Documentation Rules
- 새로운 의존성 추가 시 `docs/data/source_policy_v1.md`를 업데이트한다.
- API 계약 변경 시 `docs/contracts/api_contracts_v1.md`와 프론트 타입을 함께 수정한다.
- UI 구조가 바뀌면 `docs/product/prd_v1.md`를 먼저 갱신한다.
- Night Lab search space 변경 시 `research/search_space.yaml`와 `docs/lab/night_lab_v1.md`를 함께 수정한다.

## 4. Code Quality Rules
- 작은 단위로 작업하고, 되돌릴 수 있어야 한다.
- 하나의 PR/태스크에서 여러 서브시스템을 한 번에 크게 갈아엎지 않는다.
- 코드보다 계약과 테스트를 먼저 고정한다.
- 불확실하면 최소 구현을 먼저 만든다.

## 5. Test Rules
### Web
```bash
pnpm lint
pnpm --filter @chessboard/web build
```

### API
```bash
PYTHONPATH=apps/api/src:apps/night-runner/src python3 -m unittest discover apps/api/tests
PYTHONPATH=apps/api/src:apps/night-runner/src python3 -m unittest discover apps/night-runner/tests
```

### Shared
- 타입 변경 시 웹/백엔드 직렬화 포맷을 함께 확인한다.
- 날짜/시간은 UTC 저장, KST/ET는 표현 계층에서 변환한다.

## 6. Git Workflow
작업 전후 체크포인트를 남긴다.

```bash
# before task
git status
git add -A
git commit -m "checkpoint: before <task-name>"

# after task
git add -A
git commit -m "feat: <task-description>"
```

## 7. Night Lab Safety Rules
- Night Lab은 `research/constraints.md`를 절대 위반하면 안 된다.
- 변경 가능 대상:
  - `signal_config.yaml`
  - `factor_weights.json`
  - `event_mapping.yaml`
  - `ranking_rules.yaml`
- 변경 금지 대상:
  - 운영 앱 소스 전체
  - 거래비용 가정
  - 리스크 한도
  - live broker 코드
  - `eval_harness.py`
- 실험 결과는 `keep / discard / crash`로 기록한다.
- active rule은 바로 교체하지 말고 `candidate -> shadow -> active`로 승격한다.

## 8. UX Rules
- 모든 카드에는 “지금 상태”와 “왜 그런지”가 같이 보여야 한다.
- 사용자가 3초 안에 이해할 수 없는 UI는 줄인다.
- 과거 기록은 별도 History/Lab 탭과 drawer에서 볼 수 있어야 한다.
- 기본값은 collapsed summary, 필요할 때만 drill-down 한다.

## 9. Do Not
- 복잡한 멀티에이전트 구조를 먼저 넣지 말 것
- v1에서 실계좌 주문 라우팅 구현하지 말 것
- 공식/무료 소스 대신 임의 스크래핑을 먼저 쓰지 말 것
- Night Lab이 앱 코드를 마음대로 바꾸게 하지 말 것

## 10. Definition of Done
- 기능이 작동한다.
- 테스트 또는 최소 검증 경로가 있다.
- 관련 문서가 업데이트됐다.
- 모바일에서 읽을 수 있다.
