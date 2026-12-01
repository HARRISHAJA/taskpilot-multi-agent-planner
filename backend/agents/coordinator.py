"""
Coordinator Agent for TaskPilot.
Orchestrates overall workflow lifecycle, monitors task states, tracks progress metrics,
and synthesizes the final execution summary.
"""
import logging
import uuid
from typing import Any, Dict, List, Optional
from datetime import datetime
from ..memory.database import db

logger = logging.getLogger("TaskPilot.Coordinator")

class CoordinatorAgent:
    """Central conductor managing agent interactions and global execution state."""

    def __init__(self):
        self.name = "Coordinator Agent"

    def initialize_session(self, user_prompt: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        """Initialize session and register primary goal."""
        s_id = session_id or f"sess_{uuid.uuid4().hex[:10]}"
        db.create_session(session_id=s_id, name=f"Goal: {user_prompt[:30]}")
        goal_id = f"goal_{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:6]}"
        db.create_goal(
            goal_id=goal_id,
            session_id=s_id,
            user_prompt=user_prompt,
            title=f"Goal: {user_prompt[:45]}",
            summary="Multi-agent productivity workflow initiated."
        )
        
        db.add_log(
            session_id=s_id,
            goal_id=goal_id,
            agent_name="Coordinator",
            message=f"Received goal: '{user_prompt}'. Initializing multi-agent execution pipeline.",
            log_level="INFO"
        )
        db.add_trace(
            session_id=s_id,
            goal_id=goal_id,
            agent_name="Coordinator",
            status="ACTIVE",
            message="Workflow initialized. Forwarding goal to Task Analyzer."
        )

        return {
            "session_id": s_id,
            "goal_id": goal_id,
            "status": "INITIALIZED",
            "message": "Workflow initialized successfully."
        }

    def compute_progress(self, tasks: List[Dict[str, Any]]) -> int:
        """Compute overall progress percentage based on task statuses."""
        if not tasks:
            return 0
        completed = sum(1 for t in tasks if t.get("status") == "COMPLETED")
        return int((completed / len(tasks)) * 100)

    def finalize_execution(self, session_id: str, goal_id: str, tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Synthesize final results and mark goal status."""
        total = len(tasks)
        completed = sum(1 for t in tasks if t.get("status") == "COMPLETED")
        failed = sum(1 for t in tasks if t.get("status") == "FAILED")
        
        progress = self.compute_progress(tasks)
        final_status = "COMPLETED" if completed == total and total > 0 else ("FAILED" if failed > 0 else "IN_PROGRESS")
        
        db.update_goal_progress(goal_id=goal_id, progress=progress, status=final_status)
        db.update_session(session_id=session_id, status=final_status)

        summary_msg = f"Workflow finished: {completed}/{total} tasks completed successfully. (Overall progress: {progress}%)"
        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Coordinator",
            message=summary_msg,
            log_level="INFO" if final_status == "COMPLETED" else "WARNING"
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Coordinator",
            status="COMPLETED" if final_status == "COMPLETED" else "FAILED",
            message=summary_msg
        )

        return {
            "session_id": session_id,
            "goal_id": goal_id,
            "final_status": final_status,
            "progress": progress,
            "total_tasks": total,
            "completed_tasks": completed,
            "failed_tasks": failed,
            "summary": summary_msg
        }

coordinator_agent = CoordinatorAgent()
