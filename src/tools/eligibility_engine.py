"""
Eligibility Engine
FPL-based eligibility screening for Medicaid, CHIP, SNAP, and other programs.
Uses current Federal Poverty Level guidelines.
"""

from dataclasses import dataclass

import yaml

# FPL 2025 guidelines (48 contiguous states + DC)
FPL_2025 = {
    1: 15_650, 2: 21_150, 3: 26_650, 4: 32_150,
    5: 37_650, 6: 43_150, 7: 48_650, 8: 54_150,
}
FPL_PER_ADDITIONAL = 5_500

# Medicaid expansion states (as of 2025)
EXPANSION_STATES = {
    "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "HI", "ID", "IL", "IN",
    "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MO", "MT",
    "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR",
    "PA", "RI", "SD", "UT", "VT", "VA", "WA", "WV", "WI",
}


@dataclass
class EligibilityResult:
    """Result of an eligibility screening."""
    program: str
    eligible: bool | None  # None = unable to determine
    confidence: str        # "likely", "unlikely", "uncertain", "edge_case"
    fpl_percentage: float
    income_threshold: float
    explanation: str
    next_steps: list[str]
    source: str
    disclaimer: str = (
        "This is informational guidance, not an official determination. "
        "Final eligibility is decided by your state agency."
    )


def get_fpl(household_size: int) -> float:
    """Get Federal Poverty Level for a given household size."""
    if household_size <= 8:
        return FPL_2025[household_size]
    return FPL_2025[8] + FPL_PER_ADDITIONAL * (household_size - 8)


def check_medicaid_eligibility(
    monthly_income: float,
    household_size: int,
    state: str,
    age: int | None = None,
    pregnant: bool = False,
) -> EligibilityResult:
    """
    Check estimated Medicaid eligibility based on income and household size.

    Args:
        monthly_income: Gross monthly household income in dollars
        household_size: Number of people in household
        state: Two-letter state code
        age: Age of primary applicant (optional)
        pregnant: Whether applicant is pregnant (affects thresholds)

    Returns:
        EligibilityResult with estimated eligibility and explanation
    """
    annual_income = monthly_income * 12
    fpl = get_fpl(household_size)
    fpl_pct = (annual_income / fpl) * 100

    # Determine threshold based on state and circumstances
    if state.upper() in EXPANSION_STATES:
        threshold_pct = 138
        threshold_label = "Medicaid expansion (138% FPL)"
    else:
        threshold_pct = 100
        threshold_label = "Standard Medicaid (100% FPL)"

    if pregnant:
        threshold_pct = max(threshold_pct, 200)
        threshold_label = "Medicaid for pregnant individuals (200% FPL)"

    income_threshold = fpl * (threshold_pct / 100)

    # Determine eligibility
    margin = fpl_pct - threshold_pct
    if margin < -10:
        eligible, confidence = True, "likely"
    elif margin < 0:
        eligible, confidence = True, "likely"
    elif margin < 5:
        eligible, confidence = None, "edge_case"
    else:
        eligible, confidence = False, "unlikely"

    explanation = (
        f"Household of {household_size} with ${monthly_income:,.0f}/month "
        f"(${annual_income:,.0f}/year) is at {fpl_pct:.0f}% of the Federal Poverty Level "
        f"(FPL for household of {household_size}: ${fpl:,.0f}). "
        f"The {threshold_label} threshold is ${income_threshold:,.0f}/year."
    )

    next_steps = [
        f"Apply at your state's Medicaid portal",
        "Gather proof of income (pay stubs, tax return, employer letter)",
        "Have identification ready (state ID, birth certificate)",
    ]

    if confidence == "edge_case":
        next_steps.insert(0, "Your income is near the threshold — apply and let your state make the determination")

    # Check if children might qualify for CHIP
    if not eligible and age and age > 18:
        next_steps.append(
            "Your children may qualify for CHIP (covers up to 200-300% FPL in most states)"
        )

    return EligibilityResult(
        program="Medicaid",
        eligible=eligible,
        confidence=confidence,
        fpl_percentage=round(fpl_pct, 1),
        income_threshold=income_threshold,
        explanation=explanation,
        next_steps=next_steps,
        source="CMS.gov FPL Guidelines 2025; State Medicaid expansion status",
    )


def check_snap_eligibility(
    monthly_income: float,
    household_size: int,
    state: str,
) -> EligibilityResult:
    """
    Check estimated SNAP (food stamps) eligibility.

    Args:
        monthly_income: Gross monthly household income
        household_size: Number of people in household
        state: Two-letter state code

    Returns:
        EligibilityResult with estimated eligibility
    """
    annual_income = monthly_income * 12
    fpl = get_fpl(household_size)
    fpl_pct = (annual_income / fpl) * 100

    # SNAP gross income limit: 130% FPL (most states)
    threshold_pct = 130
    income_threshold = fpl * (threshold_pct / 100)

    margin = fpl_pct - threshold_pct
    if margin < -10:
        eligible, confidence = True, "likely"
    elif margin < 0:
        eligible, confidence = True, "likely"
    elif margin < 5:
        eligible, confidence = None, "edge_case"
    else:
        eligible, confidence = False, "unlikely"

    explanation = (
        f"Household of {household_size} with ${monthly_income:,.0f}/month "
        f"(${annual_income:,.0f}/year) is at {fpl_pct:.0f}% FPL. "
        f"SNAP gross income limit is 130% FPL (${income_threshold:,.0f}/year)."
    )

    next_steps = [
        "Apply at your state's SNAP portal or local SNAP office",
        "Gather proof of income and household expenses",
        "Net income (after deductions) may also qualify you even if gross income is above limit",
    ]

    return EligibilityResult(
        program="SNAP",
        eligible=eligible,
        confidence=confidence,
        fpl_percentage=round(fpl_pct, 1),
        income_threshold=income_threshold,
        explanation=explanation,
        next_steps=next_steps,
        source="USDA FNS SNAP Eligibility Guidelines 2025",
    )
