# Elderly Care Assistant
An intelligent ADK-powered assistant that manages medication schedules and coordinates doctor visits for the elderly.

## Prerequisites
- Python 3.11+
- `uv` package manager
- Gemini API key (Get one here: [aistudio.google.com/apikey](https://aistudio.google.com/apikey))

## Quick Start
```bash
git clone <repo-url>
cd elderly-care-assistant
cp .env.example .env   # add your GOOGLE_API_KEY
make install
make playground        # opens UI at http://localhost:8080
```

## Architecture Diagram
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

## How to Run
- `make playground` → Launches the interactive ADK Playground UI
- `make run` → Runs the FastAPI backend in local web server mode

## Sample Test Cases

### 1. Medication Scheduling (Auto-Approved)
**Input:** `"Log that I took my morning Aspirin."`
**Expected:** The Orchestrator delegates to `medication_assistant`, which uses the `log_medication_taken` MCP tool. No scheduling or complex changes are requested, so the Router skips human approval.
**Check:** In the playground, the graph proceeds directly from `orchestrator` -> `routing_node` -> `finalizer` without pausing.

### 2. Doctor Appointment (Requires Approval)
**Input:** `"Please book a cardiology appointment for my father next week."`
**Expected:** The Orchestrator delegates to `doctor_visit_assistant`, which uses `find_available_doctors` and `book_appointment`. The Orchestrator flags this as a schedule change, setting `requires_approval=True`.
**Check:** The graph stops at `human_approval`. A `RequestInput` event appears in the UI asking for permission to approve the plan. Once you type "yes", the `finalizer` executes.

### 3. Complex Multi-Tool Request
**Input:** `"Find an available neurologist, book a visit, and update the daily medication schedule with 10mg donepezil every evening."`
**Expected:** The Orchestrator utilizes both sub-agents. They interact with the MCP tools to check doctors, book visits, and track medication. The plan requires approval.
**Check:** Watch the agent traces in the UI. You will see both `find_available_doctors` and `get_medication_schedule` executed in parallel/sequential delegation before hitting the approval node.

## Troubleshooting
1. **"Failed to build ... pydantic errors" during `make install`**
   - **Fix:** Ensure you are using Python 3.11+. The ADK relies on modern type annotations. Run `uv python pin 3.11` before `make install`.
2. **"API Key not found" or "Authentication Error"**
   - **Fix:** Make sure you copied `.env.example` to `.env` and populated `GOOGLE_API_KEY`. Also verify `GOOGLE_GENAI_USE_VERTEXAI=False` if using a standard API key.
3. **"MCP Server tool execution failed"**
   - **Fix:** The MCP server expects to be run in the project root. Ensure you are starting the app with `make playground` from the root directory so the MCP subprocess resolves correctly.

## GitHub Push Instructions
1. git init
2. git add .
3. git commit -m "Initial commit of Elderly Care Assistant"
4. git branch -M main
5. git remote add origin https://github.com/shaiksaniyaafrien-afk/elderly-care-assistant.git
6. git push -u origin main
