from __future__ import annotations

import unittest

from night_runner.runner import build_report


class RunnerTests(unittest.TestCase):
    def test_build_report_tracks_candidate_statuses(self) -> None:
        report = build_report("packages/config/nightlab")
        self.assertGreaterEqual(report["total_runs"], 1)
        self.assertEqual(4, len(report["mutatedFiles"]))
        self.assertTrue(all(item["status"] in {"keep", "discard", "crash"} for item in report["experiments"]))

    def test_build_report_contains_summary_fields(self) -> None:
        report = build_report("packages/config/nightlab")
        self.assertIn("baseline", report)
        self.assertIn("morning_summary_markdown", report)
        self.assertIn("best_summary", report)


if __name__ == "__main__":
    unittest.main()
