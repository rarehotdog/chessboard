from __future__ import annotations

import unittest

from app.domain.scoring import (
    QualityInputs,
    RegimeInputs,
    SectorFlowInputs,
    StockInputs,
    action_decision,
    build_signal_snapshot,
    display_action_for,
    entry_score,
    quality_score,
    regime_score,
    regime_alignment_score,
    sell_override,
    sector_flow_score,
    stock_score,
)


class ScoringTests(unittest.TestCase):
    def test_regime_score_returns_percentage(self) -> None:
        score = regime_score(RegimeInputs(0.6, 0.55, 0.62, 0.68, 0.64))
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)

    def test_stock_score_respects_weighted_inputs(self) -> None:
        score = stock_score(StockInputs("PWR", 0.8, 0.7, 0.4, 0.8, 0.7, 0.5, 0.6))
        self.assertGreater(score, 60)

    def test_sell_override_triggers_on_thesis_break(self) -> None:
        self.assertTrue(sell_override(StockInputs("VLO", 0.7, 0.7, 0.4, 0.8, 0.6, 0.5, 0.6, thesis_break=True)))

    def test_action_decision_uses_internal_four_state_model(self) -> None:
        self.assertEqual("BUY", action_decision(65, 72, False))
        self.assertEqual("SCALE_IN", action_decision(52, 58, False))
        self.assertEqual("REDUCE", action_decision(39, 60, False))
        self.assertEqual("WATCH", action_decision(50, 50, False))

    def test_display_action_maps_to_ui_three_state_model(self) -> None:
        self.assertEqual("buy", display_action_for("BUY"))
        self.assertEqual("buy", display_action_for("SCALE_IN"))
        self.assertEqual("sell", display_action_for("REDUCE"))
        self.assertEqual("hold", display_action_for("WATCH"))

    def test_build_signal_snapshot_contains_why_now_and_invalidation(self) -> None:
        snapshot = build_signal_snapshot(
            StockInputs("PWR", 0.8, 0.74, 0.4, 0.82, 0.71, 0.55, 0.63),
            RegimeInputs(0.61, 0.58, 0.63, 0.69, 0.66),
        )
        self.assertIn(snapshot.internal_action, {"BUY", "SCALE_IN", "REDUCE", "WATCH"})
        self.assertTrue(snapshot.why_now)
        self.assertTrue(snapshot.invalidation)

    def test_sector_flow_score_matches_sheet_philosophy(self) -> None:
        score = sector_flow_score(SectorFlowInputs(0.35, 0.05, -0.18, 0.18))
        self.assertEqual(66, score)

    def test_sector_flow_penalizes_overheated_ytd_and_high_proximity(self) -> None:
        hot_score = sector_flow_score(SectorFlowInputs(0.20, 0.28, -0.03, 0.72))
        cool_score = sector_flow_score(SectorFlowInputs(0.20, 0.04, -0.18, 0.22))
        self.assertLess(hot_score, cool_score)

    def test_entry_score_combines_sector_stock_and_regime(self) -> None:
        alignment = regime_alignment_score(64)
        score = entry_score(66, 75, alignment)
        self.assertGreaterEqual(score, 69)
        self.assertLessEqual(score, 100)

    def test_quality_score_is_separate_from_entry_model(self) -> None:
        quality = quality_score(QualityInputs("PWR", 84, 88, 84, 28))
        self.assertGreater(quality, 80)


if __name__ == "__main__":
    unittest.main()
