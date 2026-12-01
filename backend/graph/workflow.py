"""
LangGraph Multi-Agent Workflow Definition for TaskPilot.
Assembles the complete state machine with cyclic validation-replanning loops.
"""
import logging
from typing import Any, Dict, Optional
from langgraph.graph import StateGraph, START, END

from .state import AgentState
from . import nodes
from . import router

logger = logging.getLogger("TaskPilot.Workflow")

def build_taskpilot_graph():
    """Construct and compile the LangGraph multi-agent execution graph."""
    workflow = StateGraph(AgentState)

    # 1. Add all Agent Nodes
    workflow.add_node("coordinator_init", nodes.coordinator_init_node)
    workflow.add_node("task_analyzer", nodes.task_analyzer_node)
    workflow.add_node("requirement_check", nodes.requirement_check_node)
    workflow.add_node("planner", nodes.planning_node)
    workflow.add_node("task_selector", nodes.task_selector_node)
    
    # Worker Nodes
    workflow.add_node("desktop_worker", nodes.desktop_worker_node)
    workflow.add_node("document_worker", nodes.document_worker_node)
    workflow.add_node("browser_worker", nodes.browser_worker_node)
    
    # Validation, Replanning, Memory, Finalize Nodes
    workflow.add_node("validation", nodes.validation_node)
    workflow.add_node("replanning", nodes.replanning_node)
    workflow.add_node("memory", nodes.memory_node)
    workflow.add_node("coordinator_finalize", nodes.coordinator_finalize_node)

    # 2. Add Fixed Edges
    workflow.add_edge(START, "coordinator_init")
    workflow.add_edge("coordinator_init", "task_analyzer")
    workflow.add_edge("task_analyzer", "requirement_check")

    # 3. Add Conditional Edge after Requirement Check
    workflow.add_conditional_edges(
        "requirement_check",
        router.route_after_requirements,
        {
            "planner": "planner",
            "end": END
        }
    )

    workflow.add_edge("planner", "task_selector")

    # 4. Add Conditional Edge after Task Selection
    workflow.add_conditional_edges(
        "task_selector",
        router.route_after_task_selection,
        {
            "desktop_worker": "desktop_worker",
            "document_worker": "document_worker",
            "browser_worker": "browser_worker",
            "coordinator_finalize": "coordinator_finalize"
        }
    )

    # 5. Workers forward to Validation
    workflow.add_edge("desktop_worker", "validation")
    workflow.add_edge("document_worker", "validation")
    workflow.add_edge("browser_worker", "validation")

    # 6. Add Conditional Edge after Validation (Self-Healing Replanning Loop)
    workflow.add_conditional_edges(
        "validation",
        router.route_after_validation,
        {
            "memory": "memory",
            "replanning": "replanning"
        }
    )

    # 7. Add Conditional Edge after Replanning
    workflow.add_conditional_edges(
        "replanning",
        router.route_after_replanning,
        {
            "desktop_worker": "desktop_worker",
            "document_worker": "document_worker",
            "browser_worker": "browser_worker"
        }
    )

    # 8. Memory loops back to Task Selector
    workflow.add_edge("memory", "task_selector")

    # 9. Finalize to END
    workflow.add_edge("coordinator_finalize", END)

    return workflow.compile()

# Compile global runnable graph instance
taskpilot_graph = build_taskpilot_graph()

def run_workflow(
    user_input: str,
    session_id: Optional[str] = None,
    clarifications: Optional[Dict[str, str]] = None,
    predefined_tasks: Optional[list] = None
) -> Dict[str, Any]:
    """Execute the full multi-agent LangGraph workflow."""
    initial_state: AgentState = {
        "user_input": user_input,
        "session_id": session_id or "",
        "clarification_answers": clarifications or {},
        "tasks": predefined_tasks or [],
        "current_task_index": 0,
        "retry_count": 0
    }
    
    logger.info(f"Starting TaskPilot LangGraph workflow for: '{user_input[:40]}'")
    final_state = taskpilot_graph.invoke(initial_state)
    return final_state
