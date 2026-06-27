# Elderly Care Assistant - Submission Write-Up

## Problem Statement
Managing daily care for elderly individuals—specifically tracking complex medication schedules and coordinating frequent doctor visits—is a highly stressful and error-prone process for families and caregivers. Missed doses or mismanaged appointments can lead to severe health consequences. The Elderly Care Assistant solves this by providing an intelligent, natural-language interface that securely manages these critical schedules and integrates safely with the family's existing care routine.

## Solution Architecture
```mermaid
graph TD
    User([User]) --> Start[START Node]
    Start --> Orchestrator[Orchestrator Agent]
    
    Orchestrator -->|Delegates to| MedAsst[Medication Assistant]
    Orchestrator -->|Delegates to| DocAsst[Doctor Visit Assistant]
    
    MedAsst -.->|MCP| MCPServer[MCP Server stdio]
    DocAsst -.->|MCP| MCPServer
    
    MCPServer --> DB[(SQLite DB)]
    
    Orchestrator --> Router[Routing Node]
    Router -->|requires_approval| SecNode{Human Approval Node}
    Router -->|auto_approve| Finalizer[Finalizer Node]
    SecNode --> Finalizer
    Finalizer --> Output([Final Plan])
```

## Concepts Used
- **ADK Workflow:** Implemented the core graph structure using `google.adk.workflow.Workflow` in `app/agent.py` to deterministically route between orchestration, human approval, and finalization.
- **LlmAgent & AgentTool:** Used `LlmAgent` for specialized tasks (`medication_assistant`, `doctor_visit_assistant`) and wired them into the root `orchestrator` via `AgentTool` for intelligent delegation (`app/agent.py`).
- **MCP Server:** Developed a Model Context Protocol server in `app/mcp_server.py` to cleanly abstract the domain-specific capabilities (booking, logging, fetching schedules).
- **Security Checkpoint:** The `human_approval` node in `app/agent.py` acts as a security checkpoint, preventing the agent from finalizing medical plans without user consent.
- **Agents CLI:** Utilized `agents-cli scaffold` to rapidly bootstrap the project structure and best practices.

## Security Design
The domain of elderly care requires strict safety controls. 
- **Tool Abstraction:** By placing operations behind an MCP server, agents only have access to narrow, well-defined tool parameters, reducing the risk of prompt injection manipulating the database.
- **Human-in-the-Loop (HITL):** A dedicated approval node is hardcoded into the ADK workflow graph. Any significant change (like booking a new doctor or altering a schedule) sets a flag that routes the workflow unconditionally to the human approval node. This ensures the AI cannot autonomously make medical schedule changes without a caregiver reviewing it.

## MCP Server Design
The `app/mcp_server.py` server exposes four core tools to the sub-agents:
1. `get_medication_schedule`: Fetches the day's expected routine so the agent can answer questions accurately.
2. `log_medication_taken`: A discrete mutation tool to mark a specific dose as completed.
3. `find_available_doctors`: A read-only tool to search for specialists without modifying state.
4. `book_appointment`: A mutation tool that commits a doctor visit to the calendar/database.

## HITL Flow
The HITL flow is placed immediately after the `orchestrator` formulates its plan. If the plan includes scheduling changes (`requires_approval=True`), the workflow edges route the state to the `human_approval` node. This node pauses the execution using `RequestInput`. The agent waits in a suspended state until the caregiver provides explicit confirmation ("yes") through the UI, at which point the workflow resumes and finalizes.

## Demo Walkthrough
When running the assistant via `make playground`, users can experience different flows:
1. **Simple Status Logging:** Entering *"Log that I took my morning Aspirin"* delegates securely to the Medication Assistant. The Orchestrator recognizes this is low-risk, bypassing human approval and updating the status instantly.
2. **Scheduling requiring Approval:** Entering *"Please book a cardiology appointment for my father next week"* triggers the Doctor Visit Assistant. Because a new commitment is made, the Orchestrator flags it for approval, pausing the execution until the caregiver types "yes".
3. **Complex Coordination:** A prompt like *"Find an available neurologist, book a visit, and update the daily medication schedule with 10mg donepezil every evening"* triggers both sub-agents in a coordinated manner before safely pausing for final review.

## Impact / Value Statement
The Elderly Care Assistant significantly reduces the cognitive load on family caregivers. By allowing them to use natural language to log events and schedule appointments—while maintaining the safety of a human-in-the-loop review—it minimizes scheduling errors, ensures medication compliance, and ultimately improves the quality of care and peace of mind for the family.
