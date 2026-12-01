"""
Memory Agent for TaskPilot.
Manages persistent state snapshots, audit history, session records,
and enforces strict state isolation between active tasks and session memory.
"""
import logging
from typing import Any, Dict, List, Optional
from ..memory.database import db

logger = logging.getLogger("TaskPilot.MemoryAgent")

class MemoryAgent:
    """Specialized agent ensuring session persistence and task state isolation."""

    def __init__(self):
        self.name = "Memory Agent"

    def record_task_outcome(
        self,
        session_id: str,
        goal_id: str,
        task: Dict[str, Any],
        execution_result: Optional[Dict[str, Any]],
        validation_result: Optional[Dict[str, Any]],
        is_success: bool,
        retry_count: int = 0
    ) -> Dict[str, Any]:
        """Update task outcome in SQLite and log memory event."""
        task_id = task.get("task_id", "T000")
        status = "COMPLETED" if is_success else "FAILED"

        db.update_task_status(
            task_id=task_id,
            goal_id=goal_id,
            status=status,
            execution_result=execution_result,
            validation_result=validation_result,
            retry_count=retry_count
        )

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Memory Agent",
            message=f"Persisted task '{task_id}' state: {status} (Retries: {retry_count})"
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Memory Agent",
            status="COMPLETED",
            message=f"Saved state for task {task_id} into persistent storage."
        )

        return {
            "task_id": task_id,
            "status": status,
            "recorded": True
        }

    def get_session_history(self, session_id: str) -> Dict[str, Any]:
        """Retrieve full audit history for a session."""
        session = db.get_session(session_id)
        goals = db.list_goals(session_id=session_id)
        logs = db.get_logs(session_id=session_id)
        traces = db.get_traces(session_id=session_id)

        all_tasks = []
        for g in goals:
            t_list = db.get_tasks_for_goal(goal_id=g["id"])
            all_tasks.extend(t_list)

        return {
            "session": session,
            "goals": goals,
            "tasks": all_tasks,
            "logs": logs,
            "traces": traces
        }

memory_agent = MemoryAgent()
