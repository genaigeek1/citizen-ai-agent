"""
Citizen AI Agent — Main ADK Agent Definition
Orchestrates citizen service interactions with Responsible AI guardrails.
"""

from google.adk import Agent
from google.adk.tools import FunctionTool

from src.agent.system_prompt import SYSTEM_PROMPT
from src.guardrails.audit_logger import AuditLogger
from src.guardrails.content_safety import ContentSafetyGuardrail
from src.guardrails.grounding_check import GroundingGuardrail
from src.guardrails.hitl_escalation import HITLEscalation
from src.tools.case_status import lookup_case_status
from src.tools.eligibility_engine import check_medicaid_eligibility, check_snap_eligibility
from src.tools.form_prefill import generate_form_prefill
from src.tools.knowledge_base import search_policy_kb

# Initialize guardrails
content_safety = ContentSafetyGuardrail()
grounding = GroundingGuardrail()
hitl = HITLEscalation()
audit = AuditLogger()


# Define the agent
citizen_agent = Agent(
    model="gemini-2.5-flash",
    name="citizen_service_agent",
    description="Government citizen services agent with Responsible AI guardrails",
    instruction=SYSTEM_PROMPT,
    tools=[
        FunctionTool(check_medicaid_eligibility),
        FunctionTool(check_snap_eligibility),
        FunctionTool(lookup_case_status),
        FunctionTool(search_policy_kb),
        FunctionTool(generate_form_prefill),
    ],
    before_tool_callback=content_safety.check_input,
    after_tool_callback=grounding.verify_output,
    before_model_callback=hitl.assess_risk,
    after_model_callback=audit.log_interaction,
)


def main():
    """Run the agent in interactive chat mode."""
    print("Citizen AI Agent — Type 'quit' to exit")
    print("=" * 50)

    session_id = audit.create_session()

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            break

        response = citizen_agent.send(user_input, session_id=session_id)
        print(f"\nAgent: {response.text}")

        if response.metadata.get("hitl_triggered"):
            print("\n⚠️  This conversation has been escalated to a human caseworker.")
            print(f"   Reference: #{response.metadata['escalation_id']}")


if __name__ == "__main__":
    main()
