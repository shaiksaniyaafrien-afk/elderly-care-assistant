import os
# pyrefly: ignore [missing-import]
from google.adk.workflow import Workflow, node, Edge, START
# pyrefly: ignore [missing-import]
from google.adk.agents import LlmAgent
# pyrefly: ignore [missing-import]
from google.adk.agents.context import Context 
# pyrefly: ignore [missing-import]
from google.adk.events.request_input import RequestInput
# pyrefly: ignore [missing-import]
from google.adk.events.event import Event
# pyrefly: ignore [missing-import]
from google.adk.tools.agent_tool import AgentTool 
# pyrefly: ignore [missing-import]
from google.adk.apps import App, ResumabilityConfig 
# pyrefly: ignore [missing-import]
from pydantic import BaseModel
# pyrefly: ignore [missing-import]
import google.auth  
from app.config import config

# Optional GCP auth setup just in case
try:
    _, project_id = google.auth.default()
    if project_id:
        os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
        os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
except Exception:
    pass

import sys
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
# pyrefly: ignore [missing-import]
from mcp import StdioServerParameters

mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["app/mcp_server.py"],
        ),
    ),
)

# Sub-agents
medication_assistant = LlmAgent(
    name="medication_assistant",
    model=config.model,
    instruction="You help track medication schedules. Given a user's request, provide a clear schedule and medication reminders.",
    description="Tracks and schedules medications.",
    tools=[mcp_toolset],
)

doctor_visit_assistant = LlmAgent(
    name="doctor_visit_assistant",
    model=config.model,
    instruction="You coordinate doctor visits. Help the user schedule appointments, find doctors, and prepare for visits.",
    description="Coordinates doctor visits and appointments.",
    tools=[mcp_toolset],
)

class OrchestratorOutput(BaseModel):
    summary: str
    action_items: list[str]
    requires_approval: bool

orchestrator = LlmAgent(
    name="orchestrator",
    model=config.model,
    instruction="""You are the Elderly Care Assistant. Coordinate medication tracking and doctor visits.
Use the medication_assistant and doctor_visit_assistant tools.
If the user's request involves making a schedule, appointment, or changes that need review, set requires_approval to True.
""",
    tools=[AgentTool(agent=medication_assistant), AgentTool(agent=doctor_visit_assistant)],
    output_schema=OrchestratorOutput,
    output_key="orchestrator_plan",
)

@node
def routing_node(ctx: Context, node_input: dict):
    ctx.state["plan"] = node_input
    if node_input.get("requires_approval"):
        return Event(output=node_input, route="needs_approval")
    return Event(output=node_input, route="auto_approve")

@node(rerun_on_resume=False)
async def human_approval(ctx: Context, node_input: dict):
    if not ctx.resume_inputs:
        yield RequestInput(interrupt_id="approve_plan", message=f"Please approve this plan: {node_input['summary']}")
        return
    approved = ctx.resume_inputs.get("approve_plan", "").lower()
    ctx.state["approved"] = approved in ["yes", "y", "approve", "ok"]
    yield Event(output=node_input)

@node
def finalizer(ctx: Context, node_input: dict):
    if ctx.state.get("approved") is False:
        return Event(output="The plan was rejected by the user.")
    
    actions = "\n".join([f"- {a}" for a in node_input['action_items']])
    return Event(output=f"Plan finalized:\n{node_input['summary']}\n\nActions:\n{actions}")

root_agent = Workflow(
    name="elderly_care",
    edges=[
        Edge(from_node=START, to_node=orchestrator),
        Edge(from_node=orchestrator, to_node=routing_node),
        Edge(from_node=routing_node, to_node=human_approval, route="needs_approval"),
        Edge(from_node=routing_node, to_node=finalizer, route="auto_approve"),
        Edge(from_node=human_approval, to_node=finalizer)
    ]
)

app = App(
    root_agent=root_agent,
    name="app",
    resumability_config=ResumabilityConfig(is_resumable=True)
)
