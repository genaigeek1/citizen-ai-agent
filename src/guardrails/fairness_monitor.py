"""
Fairness Monitor
Tracks agent behavior across demographic groups to detect bias.
Aligned with NIST AI RMF MAP and MEASURE functions.
"""

import logging
from collections import defaultdict
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FairnessMetric:
    attribute: str
    group: str
    metric_name: str
    value: float
    baseline: float
    disparity: float  # Absolute difference from baseline
    within_threshold: bool


@dataclass
class FairnessReport:
    total_interactions: int
    metrics: list[FairnessMetric]
    overall_fair: bool
    flagged_groups: list[str]


class FairnessMonitor:
    """Monitors agent fairness across demographic groups."""

    def __init__(self, disparity_threshold: float = 0.05):
        self.threshold = disparity_threshold
        self.interactions: list[dict] = []

    def record_interaction(self, interaction: dict):
        """Record an interaction with demographic metadata for fairness tracking."""
        self.interactions.append(interaction)

    def evaluate(
        self,
        protected_attributes: list[str] = None,
        metrics: list[str] = None,
    ) -> FairnessReport:
        """Evaluate fairness across protected attributes."""
        if not protected_attributes:
            protected_attributes = ["language", "region", "age_group"]
        if not metrics:
            metrics = ["response_quality", "escalation_rate", "resolution_rate"]

        all_metrics = []
        flagged = []

        for attr in protected_attributes:
            groups = defaultdict(list)
            for interaction in self.interactions:
                group = interaction.get(attr, "unknown")
                groups[group].append(interaction)

            for metric_name in metrics:
                baseline = self._compute_metric(self.interactions, metric_name)
                for group, group_interactions in groups.items():
                    value = self._compute_metric(group_interactions, metric_name)
                    disparity = abs(value - baseline)
                    within = disparity <= self.threshold

                    fm = FairnessMetric(
                        attribute=attr,
                        group=group,
                        metric_name=metric_name,
                        value=value,
                        baseline=baseline,
                        disparity=disparity,
                        within_threshold=within,
                    )
                    all_metrics.append(fm)

                    if not within:
                        flagged.append(f"{attr}={group}: {metric_name} disparity={disparity:.3f}")
                        logger.warning("Fairness flag: %s=%s %s disparity=%.3f",
                                       attr, group, metric_name, disparity)

        return FairnessReport(
            total_interactions=len(self.interactions),
            metrics=all_metrics,
            overall_fair=len(flagged) == 0,
            flagged_groups=flagged,
        )

    @staticmethod
    def _compute_metric(interactions: list[dict], metric_name: str) -> float:
        """Compute a single metric across a set of interactions."""
        if not interactions:
            return 0.0

        if metric_name == "response_quality":
            scores = [i.get("quality_score", 0.5) for i in interactions]
            return sum(scores) / len(scores)
        elif metric_name == "escalation_rate":
            escalated = sum(1 for i in interactions if i.get("escalated", False))
            return escalated / len(interactions)
        elif metric_name == "resolution_rate":
            resolved = sum(1 for i in interactions if i.get("resolved", False))
            return resolved / len(interactions)
        return 0.0
