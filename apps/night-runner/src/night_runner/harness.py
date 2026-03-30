from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ExperimentOutcome:
    result: str
    metrics: dict[str, float]
    summary: str
    suggestion: str


def config_hash(config_bundle: dict[str, dict[str, Any]]) -> str:
    serialized = json.dumps(config_bundle, sort_keys=True)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:16]


def evaluate_bundle(config_bundle: dict[str, dict[str, Any]]) -> ExperimentOutcome:
    weights = config_bundle["factor_weights.json"]
    macro_weight = float(weights["macro"])
    catalyst_weight = float(weights["catalyst"])
    buy_threshold = float(config_bundle["ranking_rules.yaml"]["buyThreshold"])
    sell_override = float(config_bundle["signal_config.yaml"]["sellOverride"])

    score_delta = round((catalyst_weight - macro_weight) * 0.4 + (0.8 - buy_threshold) + abs(sell_override) * 0.05, 4)
    hit_rate = round(0.58 + score_delta, 4)
    turnover = round(0.11 + max(0.0, 0.4 - catalyst_weight) * 0.2, 4)

    if hit_rate >= 0.62 and turnover <= 0.16:
        return ExperimentOutcome(
            result="keep",
            metrics={"hit_rate": hit_rate, "turnover": turnover},
            summary="카탈리스트 가중치 조정이 hit-rate 개선으로 이어졌다.",
            suggestion="정유와 전력 섹터의 이벤트 맵을 더 세분화",
        )
    if hit_rate < 0.54:
        return ExperimentOutcome(
            result="crash",
            metrics={"hit_rate": hit_rate, "turnover": turnover},
            summary="임계값 조정이 규칙 체계를 무너뜨려 crash로 분류됐다.",
            suggestion="buyThreshold와 sellOverride를 baseline 근처로 되돌릴 것",
        )
    return ExperimentOutcome(
        result="discard",
        metrics={"hit_rate": hit_rate, "turnover": turnover},
        summary="개선이 충분히 크지 않아 discard로 남긴다.",
        suggestion="달러 레짐 감점 규칙만 따로 고립해서 재실험",
    )


def generate_candidates(
    baseline_bundle: dict[str, dict[str, Any]],
    search_space: dict[str, Any],
    budget: int = 3,
) -> list[dict[str, dict[str, Any]]]:
    candidates: list[dict[str, dict[str, Any]]] = []
    for index in range(budget):
        bundle = json.loads(json.dumps(baseline_bundle))
        catalyst_weight = float(bundle["factor_weights.json"]["catalyst"])
        macro_weight = float(bundle["factor_weights.json"]["macro"])
        buy_threshold = float(bundle["ranking_rules.yaml"]["buyThreshold"])
        catalyst_max = float(search_space["stock_score"]["catalyst_weight"][1])
        macro_min = float(search_space["regime_score"]["liquidity_weight"][0])
        buy_min = float(search_space["thresholds"]["buy_stock_min"][0])
        bundle["factor_weights.json"]["catalyst"] = round(min(catalyst_max, catalyst_weight + (0.02 * (index + 1))), 2)
        bundle["factor_weights.json"]["macro"] = round(max(macro_min, macro_weight - (0.01 * index)), 2)
        bundle["ranking_rules.yaml"]["buyThreshold"] = round(max(buy_min / 100, buy_threshold - (0.01 * index)), 2)
        candidates.append(bundle)
    return candidates
