# CHESSBOARD Night Lab v1

## 1. 목적
Night Lab은 Karpathy식 autoresearch 패턴을 CHESSBOARD에 맞게 변환한 로컬 자동 연구실이다.

핵심은 이것이다.
- 사람은 `program.md`에 방향만 쓴다.
- 시스템은 정해진 search space 안에서 실험한다.
- 고정된 평가 하네스 아래에서 baseline 대비 개선된 것만 남긴다.
- 결과는 아침에 짧게 요약된다.

## 2. 절대 원칙
1. 운영 앱 코드를 밤마다 수정하지 않는다.
2. config-only mutation만 허용한다.
3. 평가 하네스는 고정한다.
4. 거래비용/리스크 가정은 고정한다.
5. 실험 결과는 keep/discard/crash로 분류한다.
6. active rule은 바로 바꾸지 않고 shadow 단계를 거친다.

## 3. 구성 파일
- `research/program.md`
- `research/constraints.md`
- `research/search_space.yaml`
- `research/current_rules.yaml`
- `research/eval_harness.py`
- `research/runner.py`
- `research/judge.py`
- `research/reporter.py`

## 4. 런타임
Night Lab은 로컬 환경에서 실행한다.

### 이유
- 비용 최소화
- 반복 실행 가능
- 긴 루프/실험에 유리
- 운영 대시보드와 분리 가능

## 5. 실험 대상
### 변경 가능
- regime weights
- stock weights
- thresholds
- catalyst decay
- ranking weights
- event-to-stock mapping coefficients

### 변경 금지
- live order code
- risk policy
- transaction cost assumptions
- eval harness
- production web/app logic

## 6. 실험 흐름
```text
1. Freeze latest data snapshot
2. Read program.md
3. Run baseline
4. Generate candidates
5. Evaluate each candidate with fixed budget
6. Judge keep/discard/crash
7. Save best candidates
8. Optionally promote to shadow
9. Generate morning report
10. Sync summary to dashboard
```

## 7. 결과 저장
### experiment_runs
- batch_id
- candidate_id
- rule_version
- status (keep/discard/crash)
- score
- max_drawdown
- turnover
- notes

### rule_versions
- rule_version
- parent_version
- stage (candidate/shadow/active)
- summary
- created_at

## 8. Morning Report 출력
아침에 아래만 보이면 된다.
- 총 실험 수
- keep 수
- 최고 개선 1~3개
- 반복 miss 패턴 1개
- shadow 승격 여부
- 오늘 반영 여부

## 9. Forecast vs Actual 연동
Night Lab은 단순 백테스트만 하지 않는다.
전일 예측과 실제 결과 차이를 다음 실험의 입력으로 사용한다.

### miss 분류 예시
- regime_miss
- driver_miss
- timing_early
- timing_late
- data_lag
- shock_unmodeled
- overfit_suspected

## 10. 승격 정책
### candidate
실험에서 좋아 보이는 규칙

### shadow
실전과 같은 데이터로 관찰 중인 규칙
운영 신호를 바꾸지 않는다.

### active
검증 후 실제 기본 규칙으로 승격된 규칙

## 11. 심판 규칙 예시
```python
keep = (
    holdout_score > active_score + epsilon
    and max_drawdown <= active_max_drawdown + dd_tolerance
    and turnover <= turnover_cap
)
```

### tie-break
- 더 단순한 규칙 우선
- 작은 변경 우선
- false positive 감소 우선

## 12. v1 범위
- program.md 텍스트 입력
- baseline run
- 5분 고정 예산 또는 고정 실험 예산
- keep/discard/crash
- morning summary
- dashboard 표시

## 13. v1 범위 밖
- 운영 코드 자동 수정
- 유료 LLM 무한 호출
- 복잡한 agent swarm
- live trading auto-optimization
