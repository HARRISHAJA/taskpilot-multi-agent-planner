"""
LangGraph Nodes for TaskPilot Multi-Agent Workflow.
Each node wraps an agent's execution, logs state transitions, and updates strongly typed AgentState.
"""
import logging
from typing import Any, Dict
from .state import AgentState
from ..agents.coordinator import coordinator_agent
from ..agents.task_analyzer import task_analyzer_agent
from ..agents.planner import planning_agent
from ..agents.desktop_agent import desktop_agent
from ..agents.document_agent import document_agent
from ..agents.browser_agent import browser_agent
from ..agents.validation_agent import validation_agent
from ..agents.memory_agent import memory_agent
from .. import config

logger = logging.getLogger("TaskPilot.GraphNodes")

def coordinator_init_node(state: AgentState) -> Dict[str, Any]:
    """Initialize workflow session and register goal."""
    user_input = state.get("user_input", "")
    session_id = state.get("session_id")
    
    init_res = coordinator_agent.initialize_session(user_prompt=user_input, session_id=session_id)
    return {
        "session_id": init_res["session_id"],
        "goal_id": init_res["goal_id"],
        "current_step": "coordinator_initialized",
        "current_task_index": 0,
        "retry_count": 0,
        "tasks": state.get("tasks", [])
    }

def task_analyzer_node(state: AgentState) -> Dict[str, Any]:
    """Decompose user goal into structured tasks."""
    session_id = state["session_id"]
    goal_id = state["goal_id"]
    user_input = state["user_input"]
    clarifications = state.get("clarification_answers", {})

    # If tasks are already provided (e.g. pre-set in tests or demos), keep them
    existing_tasks = state.get("tasks")
    if existing_tasks and len(existing_tasks) > 0:
        return {
            "current_step": "tasks_analyzed",
            "goal": state.get("goal", user_input),
            "goal_summary": state.get("goal_summary", f"Tasks for {user_input}")
        }

    decomp = task_analyzer_agent.analyze_and_decompose(
        session_id=session_id,
        goal_id=goal_id,
        user_prompt=user_input,
        clarification_answers=clarifications
    )

    return {
        "goal": decomp["goal_title"],
        "goal_summary": decomp["goal_summary"],
        "tasks": decomp["tasks"],
        "current_step": "tasks_analyzed"
    }

def requirement_check_node(state: AgentState) -> Dict[str, Any]:
    """Check if clarification questions are needed before planning."""
    user_input = state.get("user_input", "")
    clarifications = state.get("clarification_answers")

    # If user already provided answers, don't ask again
    if clarifications:
        return {"clarification_needed": False, "current_step": "requirements_verified"}

    req = task_analyzer_agent.check_requirements(user_prompt=user_input)
    return {
        "clarification_needed": req["clarification_needed"],
        "clarification_questions": req["questions"],
        "current_step": "requirements_verified"
    }

def planning_node(state: AgentState) -> Dict[str, Any]:
    """Order tasks by dependencies, assign priorities, and build execution plan."""
    session_id = state["session_id"]
    goal_id = state["goal_id"]
    tasks = state.get("tasks", [])
    replan_reason = state.get("replan_reason")

    plan = planning_agent.build_execution_plan(
        session_id=session_id,
        goal_id=goal_id,
        tasks=tasks,
        replan_reason=replan_reason
    )

    return {
        "plan": plan,
        "tasks": plan["tasks"],
        "current_task_index": state.get("current_task_index", 0),
        "current_step": "planning_completed"
    }

def task_selector_node(state: AgentState) -> Dict[str, Any]:
    """Select the current task to execute and route to the appropriate worker agent."""
    tasks = state.get("tasks", [])
    idx = state.get("current_task_index", 0)

    if idx < len(tasks):
        current_t = tasks[idx]
        agent_name = current_t.get("assigned_agent", "desktop_agent")
        return {
            "current_task": current_t,
            "assigned_agent": agent_name,
            "current_step": f"executing_{agent_name}"
        }
    else:
        return {
            "current_task": None,
            "assigned_agent": None,
            "current_step": "all_tasks_finished"
        }

def desktop_worker_node(state: AgentState) -> Dict[str, Any]:
    """Desktop Agent execution node."""
    session_id = state["session_id"]
    goal_id = state["goal_id"]
    task = state["current_task"]

    result = desktop_agent.execute(session_id=session_id, goal_id=goal_id, task=task)
    return {
        "execution_result": result,
        "current_step": "desktop_executed"
    }

def document_worker_node(state: AgentState) -> Dict[str, Any]:
    """Document Agent execution node."""
    session_id = state["session_id"]
    goal_id = state["goal_id"]
    task = state["current_task"]

    result = document_agent.execute(session_id=session_id, goal_id=goal_id, task=task)
    return {
        "execution_result": result,
        "current_step": "document_executed"
    }

def browser_worker_node(state: AgentState) -> Dict[str, Any]:
    """Browser Agent execution node."""
    session_id = state["session_id"]
    goal_id = state["goal_id"]
    task = state["current_task"]

    result = browser_agent.execute(session_id=session_id, goal_id=goal_id, task=task)
    return {
        "execution_result": result,
        "current_step": "browser_executed"
    }

def validation_node(state: AgentState) -> Dict[str, Any]:
    """Validation Agent execution node."""
    session_id = state["session_id"]
    goal_id = state["goal_id"]
    task = state["current_task"]
    exec_res = state.get("execution_result", {})

    val_res = validation_agent.validate_task_result(
        session_id=session_id,
        goal_id=goal_id,
        task=task,
        execution_result=exec_res
    )

    is_valid = val_res.get("valid", False)
    return {
        "validation_result": val_res,
        "task_status": "COMPLETED" if is_valid else "VALIDATION_FAILED",
        "replan_reason": None if is_valid else val_res.get("reason", "Validation failed"),
        "current_step": "validation_completed"
    }

def replanning_node(state: AgentState) -> Dict[str, Any]:
    """Adjusts task parameters and triggers re-execution upon validation failure."""
    current_t = state["current_task"]
    replan_reason = state.get("replan_reason", "Validation check failed.")
    retry_count = state.get("retry_count", 0) + 1

    adjusted = planning_agent.adjust_task_for_replanning(
        task=current_t,
        replan_reason=replan_reason,
        retry_count=retry_count
    )

    # Update task in current tasks list
    tasks = list(state.get("tasks", []))
    idx = state.get("current_task_index", 0)
    if idx < len(tasks):
        tasks[idx] = adjusted

    return {
        "current_task": adjusted,
        "tasks": tasks,
        "retry_count": retry_count,
        "current_step": "replanning_completed"
    }

def memory_node(state: AgentState) -> Dict[str, Any]:
    """Persist task outcome to SQLite and advance to next task."""
    session_id = state["session_id"]
    goal_id = state["goal_id"]
    current_t = state["current_task"]
    exec_res = state.get("execution_result")
    val_res = state.get("validation_result")
    is_success = state.get("task_status") == "COMPLETED"
    retry_count = state.get("retry_count", 0)

    if current_t:
        memory_agent.record_task_outcome(
            session_id=session_id,
            goal_id=goal_id,
            task=current_t,
            execution_result=exec_res,
            validation_result=val_res,
            is_success=is_success,
            retry_count=retry_count
        )

    # Reset per-task states and increment task index
    next_idx = state.get("current_task_index", 0) + 1
    
    # Update status in tasks list
    tasks = list(state.get("tasks", []))
    if 0 <= state.get("current_task_index", 0) < len(tasks):
        tasks[state["current_task_index"]]["status"] = "COMPLETED" if is_success else "FAILED"

    return {
        "current_task_index": next_idx,
        "current_task": None,
        "execution_result": None,
        "validation_result": None,
        "retry_count": 0,
        "replan_reason": None,
        "tasks": tasks,
        "current_step": "memory_saved"
    }

def coordinator_finalize_node(state: AgentState) -> Dict[str, Any]:
    """Finalize workflow execution, summarize outputs, and update goal record."""
    session_id = state["session_id"]
    goal_id = state["goal_id"]
    tasks = state.get("tasks", [])

    final_res = coordinator_agent.finalize_execution(
        session_id=session_id,
        goal_id=goal_id,
        tasks=tasks
    )

    return {
        "final_response": final_res["summary"],
        "current_step": "workflow_completed"
    }
