from __future__ import annotations

from dataclasses import dataclass

from night_runner.harness import ExperimentOutcome


@dataclass(frozen=True)
class JudgedOutcome:
    status: str
    promote_to_shadow: bool


def judge_candidate(candidate: ExperimentOutcome, baseline: ExperimentOutcome) -> JudgedOutcome:
    baseline_hit_rate = baseline.metrics["hit_rate"]
    candidate_hit_rate = candidate.metrics["hit_rate"]
    candidate_turnover = candidate.metrics["turnover"]

    if candidate.result == "crash":
        return JudgedOutcome(status="crash", promote_to_shadow=False)
    if candidate_hit_rate > baseline_hit_rate + 0.01 and candidate_turnover <= 0.18:
        return JudgedOutcome(status="keep", promote_to_shadow=True)
    return JudgedOutcome(status="discard", promote_to_shadow=False)
