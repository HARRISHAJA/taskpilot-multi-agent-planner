"""
Routing functions and conditional branching for the TaskPilot LangGraph StateGraph.
"""
from typing import Literal
from .state import AgentState
from .. import config

def route_after_requirements(state: AgentState) -> Literal["planner", "end"]:
    """Route to planner if requirements are clear, or end turn to request user clarification."""
    if state.get("clarification_needed", False):
        return "end"
    return "planner"

def route_after_task_selection(
    state: AgentState
) -> Literal["desktop_worker", "document_worker", "browser_worker", "coordinator_finalize"]:
    """Route current task to designated worker agent, or finalize if all tasks are complete."""
    current_task = state.get("current_task")
    if not current_task:
        return "coordinator_finalize"

    agent = current_task.get("assigned_agent", "desktop_agent")
    if agent == "document_agent":
        return "document_worker"
    elif agent == "browser_agent":
        return "browser_worker"
    else:
        return "desktop_worker"

def route_after_validation(state: AgentState) -> Literal["memory", "replanning"]:
    """Route to memory on success or max retry breach, or replanning on validation failure."""
    is_valid = state.get("task_status") == "COMPLETED"
    retries = state.get("retry_count", 0)

    if is_valid:
        return "memory"
    
    if retries < config.MAX_RETRIES:
        return "replanning"
    
    # If max retries reached, record failure and continue
    return "memory"

def route_after_replanning(
    state: AgentState
) -> Literal["desktop_worker", "document_worker", "browser_worker"]:
    """Route re-execution back to the target worker agent after parameter adjustment."""
    current_task = state.get("current_task") or {}
    agent = current_task.get("assigned_agent", "desktop_agent")
    if agent == "document_agent":
        return "document_worker"
    elif agent == "browser_agent":
        return "browser_worker"
    else:
        return "desktop_worker"
