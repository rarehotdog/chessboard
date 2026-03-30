from __future__ import annotations


def render_morning_summary(report: dict[str, object]) -> str:
    shadow_text = report["promoted_shadow_version"] if report["promoted_shadow_version"] else "none"
    return "\n".join(
        [
            "# Morning Lab Summary",
            "",
            f"- batch_id: {report['batch_id']}",
            f"- total_runs: {report['total_runs']}",
            f"- kept: {report['kept']}",
            f"- recurring_miss: {report['recurring_miss']}",
            f"- promoted_shadow_version: {shadow_text}",
            f"- best_summary: {report['best_summary']}",
        ]
    )
