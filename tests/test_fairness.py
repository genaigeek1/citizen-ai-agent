"""Tests for fairness monitoring."""

import pytest
from src.guardrails.fairness_monitor import FairnessMonitor


class TestFairnessMonitor:
    def setup_method(self):
        self.monitor = FairnessMonitor(disparity_threshold=0.05)

    def test_fair_distribution(self):
        # Equal quality across languages
        for _ in range(50):
            self.monitor.record_interaction({"language": "en", "quality_score": 0.9, "escalated": False, "resolved": True})
            self.monitor.record_interaction({"language": "es", "quality_score": 0.88, "escalated": False, "resolved": True})

        report = self.monitor.evaluate(protected_attributes=["language"], metrics=["response_quality"])
        assert report.overall_fair is True

    def test_unfair_escalation_rate(self):
        # English speakers rarely escalated, Spanish speakers frequently escalated
        for _ in range(50):
            self.monitor.record_interaction({"language": "en", "quality_score": 0.9, "escalated": False, "resolved": True})
        for _ in range(50):
            self.monitor.record_interaction({"language": "es", "quality_score": 0.9, "escalated": True, "resolved": False})

        report = self.monitor.evaluate(protected_attributes=["language"], metrics=["escalation_rate"])
        assert report.overall_fair is False
        assert len(report.flagged_groups) > 0

    def test_empty_interactions(self):
        report = self.monitor.evaluate()
        assert report.total_interactions == 0
        assert report.overall_fair is True
