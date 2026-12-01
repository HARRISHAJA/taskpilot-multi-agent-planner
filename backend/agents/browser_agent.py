"""
Browser Agent for TaskPilot.
Executes live web research, scrapes documentation, and compiles structured findings.
"""
import logging
from typing import Any, Dict, List, Optional
from ..tools.browser_tools import browser_tools
from ..memory.database import db

logger = logging.getLogger("TaskPilot.BrowserAgent")

class BrowserAgent:
    """Specialized worker for online intelligence and technical research."""

    def __init__(self):
        self.name = "Browser Agent"

    def execute(self, session_id: str, goal_id: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute web intelligence task according to task parameters."""
        task_id = task.get("task_id", "T000")
        action = task.get("action_type", "web_search")
        params = task.get("parameters", {})

        query = params.get("query", task.get("title", "Multi-Agent Systems"))
        max_results = params.get("max_results", 5)

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Browser Agent",
            message=f"Conducting web research for: '{query}'"
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Browser Agent",
            status="ACTIVE",
            message=f"Searching web resources for '{query[:30]}...' "
        )

        try:
            result = browser_tools.search_web(query=query, max_results=max_results)
        except Exception as e:
            logger.error(f"Browser Agent error on task {task_id}: {e}")
            result = {"success": False, "error": str(e)}

        is_success = result.get("success", False)
        status_str = "COMPLETED" if is_success else "FAILED"

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Browser Agent",
            message=result.get("summary", f"Browser task {status_str}"),
            log_level="INFO" if is_success else "WARNING",
            payload=result
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Browser Agent",
            status=status_str,
            message=result.get("summary", "Web research completed.")
        )

        return result

browser_agent = BrowserAgent()
