<p align="center">
  <img src="docs/images/banner.svg" alt="Citizen AI Agent" width="100%"/>
</p>

<h1 align="center">Citizen AI Agent</h1>

<p align="center">
  <strong>Responsible AI agent for government citizen services &mdash; built with Google ADK, Gemini, and NIST AI RMF guardrails</strong>
</p>

<p align="center">
  <a href="#architecture"><img src="https://img.shields.io/badge/Framework-Google_ADK-4285F4?logo=google&logoColor=white" alt="Google ADK"/></a>
  <a href="#gemini-backbone"><img src="https://img.shields.io/badge/AI-Gemini_2.5-8E75B2?logo=google&logoColor=white" alt="Gemini"/></a>
  <a href="#responsible-ai-guardrails"><img src="https://img.shields.io/badge/Governance-NIST_AI_RMF-34A853" alt="NIST AI RMF"/></a>
  <a href="#human-in-the-loop"><img src="https://img.shields.io/badge/Safety-HITL-FF6F00" alt="HITL"/></a>
  <a href="#"><img src="https://img.shields.io/badge/License-Apache_2.0-green.svg" alt="License"/></a>
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#use-cases">Use Cases</a> •
  <a href="#responsible-ai-guardrails">Guardrails</a> •
  <a href="#deployment">Deploy</a>
</p>

---

## The Problem

Citizens interact with government through **fragmented, form-heavy processes** that haven't kept pace with how people expect digital services to work:

| Challenge | Impact |
|-----------|--------|
| **"Am I eligible?"** | Citizens can't answer basic eligibility questions without navigating 50-page policy manuals |
| **Form fatigue** | Applications require redundant data entry across multiple agency portals |
| **Call center bottleneck** | Wait times measured in hours; agents juggle dozens of policy PDFs |
| **Equity gap** | Non-English speakers, low-literacy populations, and rural residents are underserved |
| **No self-service** | Every question requires a human agent, regardless of complexity |

> Government AI must be **more careful**, not less capable. Every response touches someone's benefits, healthcare, or legal status.

---

## The Solution

**Citizen AI Agent** is an ADK-based conversational agent that helps citizens navigate government services — eligibility checks, benefit applications, licensing questions, and case status — with **Responsible AI guardrails** baked into every interaction.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CITIZEN AI AGENT                                    │
│                                                                             │
│   Citizen: "Am I eligible for Medicaid if I make $2,400/month               │
│             and have two kids?"                                             │
│                                                                             │
│   Agent:                                                                    │
│   ✅ Identifies intent (eligibility_check → Medicaid)                       │
│   ✅ Collects required slots (income, household_size, state)                │
│   ✅ Queries eligibility rules engine against current FPL thresholds        │
│   ✅ Guardrail: validates response against official policy source           │
│   ✅ Returns: "Based on current guidelines, a household of 3 with          │
│      $2,400/month income ($28,800/year) is at 148% FPL — within the        │
│      138% Medicaid expansion threshold in your state. You likely            │
│      qualify. Here's the application link: [apply.state.gov/medicaid]"      │
│   ⚠️ Disclaimer: "This is informational guidance, not a determination.      │
│      Final eligibility is decided by your state Medicaid office."           │
│                                                                             │
│   If high-risk decision detected → HITL escalation to human caseworker     │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Architecture

```mermaid
graph TB
    subgraph CITIZEN["👤 Citizen Interaction"]
        WEB["Web Chat"]
        VOICE["Voice / IVR"]
        SMS["SMS / WhatsApp"]
        KIOSK["Agency Kiosk"]
    end

    subgraph AGENT["🤖 ADK Agent — Orchestration Layer"]
        ROUTER["Intent Router<br/>Slot-filling DAG"]
        PLANNER["Task Planner<br/>Multi-step reasoning"]
        MEMORY["Session Memory<br/>Conversation state"]
    end

    subgraph TOOLS["🔧 Agent Tools"]
        ELIG["Eligibility Engine<br/>FPL, income, household rules"]
        CASE["Case Status Lookup<br/>Application tracking"]
        FORMS["Form Pre-fill<br/>Auto-populate from context"]
        KB["Knowledge Base<br/>Policy documents RAG"]
        TRANSLATE["Translation<br/>Multi-language support"]
    end

    subgraph GUARDRAILS["🛡️ Responsible AI Guardrails"]
        CONTENT["Content Safety<br/>Toxicity, PII filtering"]
        GROUND["Grounding Check<br/>Verify against policy source"]
        FAIRNESS["Fairness Monitor<br/>Bias detection per demographic"]
        HITL["HITL Escalation<br/>High-risk decision routing"]
        AUDIT["Audit Logger<br/>Every interaction logged"]
    end

    subgraph BACKEND["🏗️ Backend Services"]
        BQ["BigQuery<br/>Citizen service data"]
        POLICY["Policy Rules Engine<br/>Eligibility logic"]
        CRM["Case Management<br/>Agency CRM integration"]
        AUTH["Identity<br/>Login.gov / state SSO"]
    end

    WEB & VOICE & SMS & KIOSK --> ROUTER
    ROUTER --> PLANNER
    PLANNER --> MEMORY
    PLANNER --> ELIG & CASE & FORMS & KB & TRANSLATE
    ELIG & CASE & FORMS & KB & TRANSLATE --> CONTENT & GROUND & FAIRNESS
    CONTENT & GROUND & FAIRNESS --> HITL
    HITL --> AUDIT
    ELIG --> POLICY
    CASE --> CRM
    KB --> BQ
    ROUTER --> AUTH

    style CITIZEN fill:#E8F0FE,stroke:#4285F4
    style AGENT fill:#F3E8FD,stroke:#8E75B2
    style TOOLS fill:#FEF7E0,stroke:#F9AB00
    style GUARDRAILS fill:#E8F5E9,stroke:#388E3C
    style BACKEND fill:#FCE8E6,stroke:#EA4335
```

---

## How It Works

### 1. ADK Agent — Slot-Filling DAG

The agent uses Google's [Agent Development Kit (ADK)](https://google.github.io/adk-docs/) to orchestrate multi-turn conversations as a **directed acyclic graph (DAG)** of tasks:

```mermaid
graph LR
    subgraph DAG["Agent Task DAG"]
        START(("Start")) --> INTENT["Classify<br/>Intent"]
        INTENT -->|eligibility| SLOTS_E["Collect Slots<br/>income, household,<br/>state, program"]
        INTENT -->|case_status| SLOTS_C["Collect Slots<br/>case_id, SSN_last4"]
        INTENT -->|general_info| RAG["RAG Lookup<br/>Policy KB"]
        SLOTS_E --> RULES["Apply<br/>Eligibility Rules"]
        SLOTS_C --> LOOKUP["Query<br/>Case System"]
        RULES --> GUARD["Guardrail<br/>Check"]
        LOOKUP --> GUARD
        RAG --> GUARD
        GUARD -->|pass| RESPOND["Generate<br/>Response"]
        GUARD -->|fail| ESCALATE["HITL<br/>Escalation"]
        RESPOND --> END(("End"))
        ESCALATE --> END
    end

    style START fill:#4285F4,stroke:#1565c0,color:#fff
    style END fill:#4285F4,stroke:#1565c0,color:#fff
    style GUARD fill:#E8F5E9,stroke:#388E3C
    style ESCALATE fill:#FFF3E0,stroke:#FF6F00
```

**Slot-filling example — Medicaid eligibility:**

```python
@agent.tool
def check_medicaid_eligibility(
    monthly_income: float,      # Required — validated as positive number
    household_size: int,        # Required — validated 1-20
    state: str,                 # Required — validated against state list
    age: int | None = None,     # Optional — affects program variant
    pregnant: bool = False,     # Optional — affects income threshold
) -> EligibilityResult:
    """Check Medicaid eligibility based on current FPL thresholds."""
    ...
```

### 2. Gemini Backbone

The agent runs on **Gemini 2.5** with carefully engineered system prompts that enforce government communication standards:

```mermaid
graph TD
    subgraph GEMINI["Gemini 2.5 — Agent Backbone"]
        SYS["System Prompt<br/>Government tone, disclaimers,<br/>accuracy requirements"]
        TOOLS_DEF["Tool Definitions<br/>Structured I/O schemas"]
        CONTEXT["Grounding Context<br/>Policy documents,<br/>FPL tables, state rules"]
    end

    SYS --> RESPONSE["Agent Response"]
    TOOLS_DEF --> RESPONSE
    CONTEXT --> RESPONSE

    style GEMINI fill:#F3E8FD,stroke:#8E75B2
```

**System prompt principles:**
- Never fabricate eligibility criteria or benefit amounts
- Always cite the policy source for any factual claim
- Include disclaimers on all eligibility guidance
- Use plain language (8th-grade reading level)
- Support multi-language responses
- Refuse to make binding determinations — route to caseworker

### 3. Responsible AI Guardrails — NIST AI RMF Aligned

Every interaction passes through guardrails mapped to the **NIST AI Risk Management Framework** functions:

```mermaid
graph LR
    subgraph NIST["NIST AI RMF Functions"]
        GOVERN["GOVERN<br/>Policies, roles,<br/>accountability"]
        MAP["MAP<br/>Context, risks,<br/>stakeholder impact"]
        MEASURE["MEASURE<br/>Metrics, testing,<br/>bias detection"]
        MANAGE["MANAGE<br/>Mitigate, monitor,<br/>escalate"]
    end

    subgraph IMPL["Implementation"]
        G1["Audit logging<br/>Prompt/response archive"]
        G2["Fairness testing<br/>Demographic parity"]
        G3["Grounding checks<br/>Source verification"]
        G4["HITL escalation<br/>High-risk routing"]
        G5["Content safety<br/>PII/toxicity filters"]
        G6["Explainability<br/>Decision rationale"]
    end

    GOVERN --> G1
    MAP --> G2
    MEASURE --> G3 & G5
    MANAGE --> G4 & G6

    style NIST fill:#E8F5E9,stroke:#388E3C
    style IMPL fill:#FEF7E0,stroke:#F9AB00
```

| NIST Function | Guardrail | Implementation |
|---------------|-----------|----------------|
| **GOVERN** | Audit logging | Every prompt/response pair archived with metadata |
| **GOVERN** | Role-based access | Agent capabilities scoped by deployment context |
| **MAP** | Fairness testing | Automated bias detection across demographic groups |
| **MAP** | Stakeholder impact | High-risk decisions (benefit denial, eligibility) flagged |
| **MEASURE** | Grounding checks | Every factual claim verified against policy source |
| **MEASURE** | Content safety | PII detection, toxicity filtering, prompt injection defense |
| **MANAGE** | HITL escalation | Configurable rules for routing to human caseworkers |
| **MANAGE** | Explainability | Decision rationale logged with every eligibility response |

### 4. Human-in-the-Loop (HITL)

The agent **never makes binding decisions**. High-risk interactions are automatically escalated:

```mermaid
sequenceDiagram
    participant Citizen as 👤 Citizen
    participant Agent as 🤖 AI Agent
    participant Guard as 🛡️ Guardrail
    participant Human as 👩‍💼 Caseworker

    Citizen->>Agent: "I was denied Medicaid.<br/>I think there's an error."
    Agent->>Guard: Risk assessment
    Guard->>Guard: RISK: HIGH<br/>Reason: appeal/denial context<br/>→ HITL required
    Guard->>Agent: Escalation triggered
    Agent->>Citizen: "I understand this is important.<br/>I'm connecting you with a<br/>caseworker who can review<br/>your case. Reference: #CIT-28471"
    Agent->>Human: Transfer with full context:<br/>conversation history,<br/>citizen intent, case reference
    Human->>Citizen: "Hi, I've reviewed the context.<br/>Let me look into your case..."
```

**HITL triggers:**
- Benefit denial or appeal context
- Eligibility edge cases (within 5% of threshold)
- Legal or complaint-related language
- PII correction requests
- Agent confidence below threshold
- Citizen explicitly requests a human

---

## Use Cases

<table>
<tr>
<td width="50%" valign="top">

### 🏥 Benefits Eligibility
- Medicaid / CHIP income-based screening
- SNAP benefit estimation
- Housing assistance qualification
- Childcare subsidy eligibility

</td>
<td width="50%" valign="top">

### 📋 Application Assistance
- Pre-fill applications from conversation context
- Document checklist generation
- Status tracking and next-step guidance
- Multi-language form navigation

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🔍 Case Status & Tracking
- Application status lookup
- Appointment scheduling
- Document upload guidance
- Renewal reminders

</td>
<td width="50%" valign="top">

### 📖 Policy Q&A (RAG)
- Plain-language policy explanations
- Program comparison guidance
- Deadline and requirement lookups
- Cited sources for every answer

</td>
</tr>
</table>

---

## Repository Structure

```
citizen-ai-agent/
│
├── README.md
├── LICENSE
│
├── src/
│   ├── agent/
│   │   ├── citizen_agent.py              # Main ADK agent definition
│   │   ├── system_prompt.py              # Government-tuned system instructions
│   │   ├── intents.py                    # Intent classification definitions
│   │   └── slots.py                      # Slot definitions and validation
│   │
│   ├── tools/
│   │   ├── eligibility_engine.py         # FPL-based eligibility rules
│   │   ├── case_status.py                # Case/application status lookup
│   │   ├── knowledge_base.py             # Policy document RAG retrieval
│   │   ├── form_prefill.py               # Auto-populate application forms
│   │   └── translation.py                # Multi-language support
│   │
│   ├── guardrails/
│   │   ├── content_safety.py             # PII detection, toxicity filter
│   │   ├── grounding_check.py            # Verify claims against policy source
│   │   ├── fairness_monitor.py           # Demographic bias detection
│   │   ├── hitl_escalation.py            # Human-in-the-loop routing rules
│   │   └── audit_logger.py              # Interaction audit trail
│   │
│   └── orchestration/
│       ├── dag_runner.py                 # DAG-based task orchestration
│       └── session_manager.py            # Conversation state management
│
├── notebooks/
│   ├── 01_eligibility_demo.ipynb         # Interactive eligibility check demo
│   ├── 02_guardrails_testing.ipynb       # Guardrail validation walkthrough
│   └── 03_fairness_evaluation.ipynb      # Bias detection evaluation
│
├── infrastructure/
│   ├── main.tf                           # Vertex AI, BigQuery, IAM
│   ├── variables.tf
│   ├── outputs.tf
│   └── schemas/
│       └── audit_log.json                # BigQuery schema for audit trail
│
├── config/
│   ├── guardrail_rules.yaml              # HITL triggers and thresholds
│   ├── fpl_thresholds.yaml               # Federal Poverty Level tables
│   ├── supported_programs.yaml           # Program definitions and rules
│   └── nist_ai_rmf_mapping.yaml          # NIST AI RMF compliance mapping
│
├── data/
│   └── sample/
│       ├── sample_conversations.json     # Example multi-turn conversations
│       └── policy_documents.json         # Sample policy KB entries
│
├── tests/
│   ├── test_eligibility.py               # Eligibility engine unit tests
│   ├── test_guardrails.py                # Guardrail validation tests
│   └── test_fairness.py                  # Fairness metric tests
│
└── docs/
    ├── images/
    │   └── banner.svg
    ├── ARCHITECTURE.md
    ├── GUARDRAILS.md                     # Detailed guardrail documentation
    └── NIST_AI_RMF_MAPPING.md            # Full NIST AI RMF alignment
```

---

## Quick Start

### Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | >= 3.11 | Core runtime |
| Google Cloud SDK | latest | `gcloud` CLI |
| Google ADK | >= 1.0 | Agent framework |

### 1. Clone & Setup

```bash
git clone https://github.com/genaigeek1/citizen-ai-agent.git
cd citizen-ai-agent

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure

```bash
export GOOGLE_CLOUD_PROJECT="your-project-id"
export GOOGLE_CLOUD_LOCATION="us-central1"
```

### 3. Run the Agent Locally

```bash
# Interactive chat mode
python -m src.agent.citizen_agent

# Or start the ADK web UI
adk web src/agent/citizen_agent.py
```

### 4. Try a Conversation

```
You: Am I eligible for Medicaid? I make $2,400 a month and have two kids.

Agent: Based on current Federal Poverty Level (FPL) guidelines:
  • Household size: 3 (you + 2 children)
  • Annual income: $28,800
  • FPL percentage: 148% of FPL ($19,473 for household of 3)

  In states that expanded Medicaid, the income threshold is 138% FPL.
  Your income at 148% FPL is slightly above the standard Medicaid
  expansion threshold.

  However, your children may qualify for CHIP (Children's Health
  Insurance Program), which covers up to 200-300% FPL in most states.

  📋 Next steps:
  1. Apply at [your state's Medicaid portal]
  2. Include proof of income (pay stubs, tax return)
  3. Children's CHIP application can be filed simultaneously

  ⚠️ This is informational guidance based on federal guidelines.
  Final eligibility is determined by your state Medicaid office.
  Source: CMS.gov FPL Guidelines 2025
```

---

## Tech Stack

| Layer | Technology | Role |
|-------|-----------|------|
| **Agent Framework** | Google ADK | DAG orchestration, tool calling, multi-turn |
| **LLM** | Gemini 2.5 | Natural language understanding and generation |
| **Guardrails** | Custom + NIST AI RMF | Content safety, grounding, fairness, HITL |
| **Data** | BigQuery | Citizen service data, audit logs, policy rules |
| **RAG** | Vertex AI Search | Policy document retrieval and grounding |
| **Identity** | Login.gov / State SSO | Citizen authentication |
| **Infrastructure** | Terraform | Reproducible GCP resource provisioning |
| **Monitoring** | Cloud Monitoring + Logging | Agent performance and safety metrics |

---

## Responsible AI Guardrails

### Guardrail Pipeline

Every agent response passes through a five-stage guardrail pipeline before reaching the citizen:

```
User Input → [1. Content Safety] → [2. Intent Validation] → [3. Tool Execution]
          → [4. Grounding Check] → [5. HITL Assessment] → Response
```

| Stage | Guardrail | Blocks / Escalates |
|-------|-----------|-------------------|
| 1 | **Content Safety** | PII in prompts, toxic content, prompt injection attempts |
| 2 | **Intent Validation** | Out-of-scope requests, harmful intents |
| 3 | **Tool Execution** | Invalid parameters, data access violations |
| 4 | **Grounding Check** | Unverifiable claims, fabricated policy citations |
| 5 | **HITL Assessment** | High-risk decisions, low confidence, citizen request |

### Fairness Monitoring

The agent is continuously evaluated for **demographic parity** across:
- Race/ethnicity of service area
- Language of interaction
- Geographic region (urban vs. rural)
- Age group
- Disability status

```python
# Fairness metrics computed per evaluation cycle
fairness_report = fairness_monitor.evaluate(
    interactions=last_30_days,
    protected_attributes=["language", "region", "age_group"],
    metrics=["response_quality", "escalation_rate", "resolution_rate"],
    threshold=0.05,  # Max 5% disparity
)
```

---

## NIST AI RMF Alignment

This agent maps to all four NIST AI Risk Management Framework functions:

| NIST Function | Category | Implementation |
|---------------|----------|----------------|
| **GOVERN 1** | Policies and procedures | `config/guardrail_rules.yaml` — all rules codified |
| **GOVERN 2** | Accountability | `audit_logger.py` — every interaction archived |
| **MAP 1** | AI system context | `config/nist_ai_rmf_mapping.yaml` — risk context documented |
| **MAP 3** | Risks identified | Fairness risks, grounding risks, HITL triggers cataloged |
| **MEASURE 1** | Metrics defined | Accuracy, fairness, escalation rate, grounding score |
| **MEASURE 2** | Evaluated | `tests/test_fairness.py` — automated bias evaluation |
| **MANAGE 1** | Risk mitigated | Content safety, grounding checks active |
| **MANAGE 2** | Monitored | Cloud Monitoring dashboards, alert policies |
| **MANAGE 4** | Escalation | HITL pipeline for high-risk decisions |

---

## References

- [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/) — Agent orchestration framework
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) — AI governance standard
- [NIST AI RMF Playbook](https://airc.nist.gov/AI_RMF_Playbook) — Implementation guidance
- [CMS Federal Poverty Level Guidelines](https://www.cms.gov/) — Medicaid/CHIP eligibility thresholds
- [Login.gov](https://login.gov/) — Federal identity authentication
- [Vertex AI Search](https://cloud.google.com/vertex-ai-search-and-conversation) — RAG for policy documents
- [U.S. Digital Service — Design Principles](https://designsystem.digital.gov/) — Government UX standards

---

## License

Apache 2.0 — see [LICENSE](LICENSE) for details.

---

<p align="center">
  <strong>Government AI that's careful by design — not by afterthought.</strong><br/>
  <sub>Agent by ADK · LLM by Gemini · Guardrails by NIST AI RMF · Escalation by HITL</sub>
</p>
