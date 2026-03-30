from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from night_runner.config_loader import (
    ALLOWED_MUTATIONS,
    load_config_bundle,
    load_program_markdown,
    load_search_space,
    validate_mutated_files,
)
from night_runner.harness import config_hash, evaluate_bundle, generate_candidates
from night_runner.judge import judge_candidate
from night_runner.reporter import render_morning_summary


def build_report(
    config_root: str,
    *,
    program_path: str = "research/program.md",
    search_space_path: str = "research/search_space.yaml",
) -> dict[str, object]:
    bundle = load_config_bundle(config_root)
    search_space = load_search_space(search_space_path)
    program_markdown = load_program_markdown(program_path)
    mutated_files = sorted(ALLOWED_MUTATIONS)
    validate_mutated_files(mutated_files)
    timestamp = datetime.now(timezone.utc).isoformat()
    baseline = evaluate_bundle(bundle)
    candidates = generate_candidates(bundle, search_space, budget=3)
    experiment_rows = []
    kept = 0
    promoted_shadow_version: str | None = None

    for index, candidate_bundle in enumerate(candidates, start=1):
        outcome = evaluate_bundle(candidate_bundle)
        judged = judge_candidate(outcome, baseline)
        if judged.status == "keep":
            kept += 1
            if promoted_shadow_version is None and judged.promote_to_shadow:
                promoted_shadow_version = f"shadow-{index:03d}"
        experiment_rows.append(
            {
                "candidate_id": f"cand-{index:03d}",
                "status": judged.status,
                "config_hash": config_hash(candidate_bundle),
                "metrics": outcome.metrics,
                "summary": outcome.summary,
                "suggestion": outcome.suggestion,
            }
        )

    best_summary = experiment_rows[0]["summary"] if experiment_rows else baseline.summary
    report = {
        "batch_id": f"nightlab-{timestamp}",
        "program_excerpt": program_markdown.splitlines()[:8],
        "startedAt": timestamp,
        "finishedAt": timestamp,
        "baseline": {
            "status": "baseline",
            "config_hash": config_hash(bundle),
            "metrics": baseline.metrics,
            "summary": baseline.summary,
        },
        "experiments": experiment_rows,
        "total_runs": len(experiment_rows),
        "kept": kept,
        "recurring_miss": "timing_early",
        "promoted_shadow_version": promoted_shadow_version,
        "best_summary": best_summary,
        "mutatedFiles": mutated_files,
    }
    report["morning_summary_markdown"] = render_morning_summary(report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Run CHESSBOARD Night Lab")
    parser.add_argument("--config-root", default="packages/config/nightlab", help="Path to the Night Lab config directory")
    parser.add_argument("--program-path", default="research/program.md", help="Path to the Night Lab program markdown")
    parser.add_argument("--search-space-path", default="research/search_space.yaml", help="Path to the Night Lab search space")
    parser.add_argument(
        "--output",
        default="apps/night-runner/out/latest-report.json",
        help="Path to write the experiment report",
    )
    args = parser.parse_args()

    report = build_report(args.config_root, program_path=args.program_path, search_space_path=args.search_space_path)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
