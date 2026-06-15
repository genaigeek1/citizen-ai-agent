"""Tests for the eligibility engine."""

import pytest
from src.tools.eligibility_engine import (
    check_medicaid_eligibility,
    check_snap_eligibility,
    get_fpl,
)


class TestFPL:
    def test_household_of_1(self):
        assert get_fpl(1) == 15_650

    def test_household_of_4(self):
        assert get_fpl(4) == 32_150

    def test_household_above_8(self):
        assert get_fpl(9) == 54_150 + 5_500
        assert get_fpl(10) == 54_150 + 5_500 * 2


class TestMedicaidEligibility:
    def test_clearly_eligible_expansion_state(self):
        result = check_medicaid_eligibility(
            monthly_income=1000, household_size=3, state="MN"
        )
        assert result.eligible is True
        assert result.confidence == "likely"
        assert result.program == "Medicaid"
        assert "disclaimer" in result.disclaimer.lower() or "determination" in result.disclaimer.lower()

    def test_clearly_ineligible(self):
        result = check_medicaid_eligibility(
            monthly_income=8000, household_size=1, state="MN"
        )
        assert result.eligible is False
        assert result.confidence == "unlikely"

    def test_edge_case(self):
        # 138% FPL for household of 3 = $26,650 * 1.38 = $36,777/year = $3,064/month
        result = check_medicaid_eligibility(
            monthly_income=3050, household_size=3, state="MN"
        )
        # Should be near the edge
        assert result.fpl_percentage > 130

    def test_pregnant_higher_threshold(self):
        result = check_medicaid_eligibility(
            monthly_income=3000, household_size=1, state="MN", pregnant=True
        )
        # Pregnant threshold is 200% FPL, so $3000/month = $36000/year vs $31,300 threshold
        assert "pregnant" in result.explanation.lower()

    def test_non_expansion_state_lower_threshold(self):
        # Texas is not in EXPANSION_STATES
        result = check_medicaid_eligibility(
            monthly_income=1500, household_size=1, state="TX"
        )
        assert "100% FPL" in result.explanation or "Standard Medicaid" in result.explanation

    def test_next_steps_included(self):
        result = check_medicaid_eligibility(
            monthly_income=1000, household_size=2, state="CA"
        )
        assert len(result.next_steps) > 0

    def test_source_cited(self):
        result = check_medicaid_eligibility(
            monthly_income=1000, household_size=2, state="CA"
        )
        assert result.source != ""


class TestSNAPEligibility:
    def test_clearly_eligible(self):
        result = check_snap_eligibility(
            monthly_income=800, household_size=3, state="OH"
        )
        assert result.eligible is True
        assert result.program == "SNAP"

    def test_clearly_ineligible(self):
        result = check_snap_eligibility(
            monthly_income=5000, household_size=1, state="OH"
        )
        assert result.eligible is False

    def test_source_cited(self):
        result = check_snap_eligibility(
            monthly_income=1000, household_size=2, state="OH"
        )
        assert "USDA" in result.source or "SNAP" in result.source
