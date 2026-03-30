from __future__ import annotations

import unittest
from pathlib import Path

from night_runner.config_loader import load_config_bundle, load_program_markdown, load_search_space, validate_mutated_files


class ConfigLoaderTests(unittest.TestCase):
    def test_bundle_loads_all_expected_files(self) -> None:
        bundle = load_config_bundle(Path("packages/config/nightlab"))
        self.assertIn("signal_config.yaml", bundle)
        self.assertIn("factor_weights.json", bundle)
        self.assertIn("ranking_rules.yaml", bundle)

    def test_validate_mutated_files_rejects_non_config_entries(self) -> None:
        with self.assertRaises(ValueError):
            validate_mutated_files(["signal_config.yaml", "src/app/main.py"])

    def test_research_inputs_can_be_loaded(self) -> None:
        search_space = load_search_space(Path("research/search_space.yaml"))
        program = load_program_markdown(Path("research/program.md"))
        self.assertIn("regime_score", search_space)
        self.assertIn("Tonight's Program", program)


if __name__ == "__main__":
    unittest.main()
