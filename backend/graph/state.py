"""
Strongly typed AgentState definition for the TaskPilot LangGraph workflow.
Guarantees clean state transitions and isolates individual task states.
"""
from typing import Any, Dict, List, Optional, TypedDict

class AgentState(TypedDict, total=False):
    session_id: str
    goal_id: str
    user_input: str
    goal: str
    goal_summary: str
    clarification_needed: bool
    clarification_questions: List[str]
    clarification_answers: Dict[str, str]
    tasks: List[Dict[str, Any]]
    current_task_index: int
    current_task: Optional[Dict[str, Any]]
    plan: Dict[str, Any]
    assigned_agent: Optional[str]
    execution_result: Optional[Dict[str, Any]]
    validation_result: Optional[Dict[str, Any]]
    task_status: str
    memory: Dict[str, Any]
    history: List[Dict[str, Any]]
    error: Optional[str]
    replan_reason: Optional[str]
    retry_count: int
    final_response: Optional[str]
    current_step: str
    agent_trace: List[Dict[str, Any]]
    requires_confirmation: bool
    pending_action: Optional[Dict[str, Any]]
