"""
Form Pre-fill
Generates pre-populated form data from conversation context
to reduce citizen data entry burden.
"""

from dataclasses import dataclass


@dataclass
class FormPrefill:
    program: str
    fields: dict[str, str]
    documents_needed: list[str]
    application_url: str
    estimated_time: str


def generate_form_prefill(
    program: str,
    state: str,
    monthly_income: float | None = None,
    household_size: int | None = None,
) -> FormPrefill:
    """
    Generate pre-filled form data and document checklist from conversation context.

    Args:
        program: Benefit program name
        state: State code
        monthly_income: Monthly income if provided during conversation
        household_size: Household size if provided

    Returns:
        FormPrefill with pre-populated fields and required documents
    """
    fields = {"state": state, "program": program}
    if monthly_income is not None:
        fields["monthly_gross_income"] = f"${monthly_income:,.2f}"
        fields["annual_gross_income"] = f"${monthly_income * 12:,.2f}"
    if household_size is not None:
        fields["household_size"] = str(household_size)

    documents = _get_required_documents(program)
    url = _get_application_url(program, state)

    return FormPrefill(
        program=program,
        fields=fields,
        documents_needed=documents,
        application_url=url,
        estimated_time="15-30 minutes",
    )


def _get_required_documents(program: str) -> list[str]:
    """Return required documents for a program application."""
    common = [
        "Government-issued photo ID (driver's license, state ID, passport)",
        "Proof of income (pay stubs, tax return, employer letter)",
        "Proof of residency (utility bill, lease agreement)",
    ]

    program_specific = {
        "medicaid": ["Social Security card or number", "Immigration status documentation (if applicable)"],
        "snap": ["Bank statements (last 30 days)", "Proof of shelter costs (rent/mortgage)"],
        "housing": ["Rental history (last 3 years)", "Credit authorization form"],
        "childcare": ["Child's birth certificate", "Proof of childcare provider enrollment"],
    }

    return common + program_specific.get(program.lower(), [])


def _get_application_url(program: str, state: str) -> str:
    """Return the application URL for a program in a given state."""
    # In production, this maps to actual state portal URLs
    return f"https://apply.{state.lower()}.gov/{program.lower()}"
