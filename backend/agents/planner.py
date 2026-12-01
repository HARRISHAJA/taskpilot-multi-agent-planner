"""
Planning Agent for TaskPilot.
Builds the execution plan, enforces DAG topological dependency resolution,
assigns priorities, and handles replanning parameter adjustments.
"""
import logging
from typing import Any, Dict, List, Optional
from ..memory.database import db

logger = logging.getLogger("TaskPilot.Planner")

class PlanningAgent:
    """Calculates optimal task schedules, dependency DAG ordering, and worker assignments."""

    def __init__(self):
        self.name = "Planning Agent"

    def order_tasks_by_dependencies(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Sort tasks topologically based on dependencies.
        Ensures prerequisite tasks run before dependent tasks.
        """
        task_map = {t["task_id"]: t for t in tasks}
        visited = set()
        order = []

        def visit(task_id: str):
            if task_id in visited:
                return
            if task_id not in task_map:
                return
            
            task = task_map[task_id]
            for dep in task.get("dependencies", []):
                if dep in task_map and dep not in visited:
                    visit(dep)
                    
            visited.add(task_id)
            order.append(task)

        for t in tasks:
            visit(t["task_id"])

        # Update step_order attribute
        for idx, t in enumerate(order):
            t["step_order"] = idx

        return order

    def build_execution_plan(
        self,
        session_id: str,
        goal_id: str,
        tasks: List[Dict[str, Any]],
        replan_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate structured execution plan and persist to database."""
        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Planning Agent",
            message="Building dependency-ordered execution plan..." if not replan_reason else f"Replanning triggered: {replan_reason}"
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Planning Agent",
            status="ACTIVE",
            message="Sorting task DAG and assigning agent workloads..."
        )

        ordered_tasks = self.order_tasks_by_dependencies(tasks)

        # Persist tasks into SQLite database
        db.save_tasks(goal_id=goal_id, session_id=session_id, tasks=ordered_tasks)

        total_est_minutes = 0
        for t in ordered_tasks:
            dur_str = t.get("estimated_duration", "10 min")
            try:
                import re
                nums = re.findall(r"\d+", dur_str)
                if nums:
                    total_est_minutes += int(nums[0])
                else:
                    total_est_minutes += 10
            except Exception:
                total_est_minutes += 10

        plan = {
            "session_id": session_id,
            "goal_id": goal_id,
            "total_tasks": len(ordered_tasks),
            "estimated_total_time": f"{total_est_minutes} minutes",
            "execution_order": [t["task_id"] for t in ordered_tasks],
            "tasks": ordered_tasks,
            "replan_adjusted": bool(replan_reason)
        }

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Planning Agent",
            message=f"Plan generated: {len(ordered_tasks)} tasks scheduled. Estimated duration: {total_est_minutes} mins.",
            payload={"order": plan["execution_order"]}
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Planning Agent",
            status="COMPLETED",
            message=f"Plan finalized with {len(ordered_tasks)} tasks in topological execution order."
        )

        return plan

    def adjust_task_for_replanning(
        self,
        task: Dict[str, Any],
        replan_reason: str,
        retry_count: int
    ) -> Dict[str, Any]:
        """Modify task parameters in response to validation failure."""
        logger.info(f"Adjusting task {task['task_id']} for retry #{retry_count}. Reason: {replan_reason}")
        adjusted_task = dict(task)
        params = dict(adjusted_task.get("parameters", {}))
        
        # If slide count was incomplete
        if "slides" in replan_reason.lower() or "slide_count" in replan_reason.lower():
            import re
            match = re.search(r"expected\s*(\d+)", replan_reason.lower())
            if match:
                params["slide_count"] = int(match.group(1))
            else:
                params["slide_count"] = 5 # default standard

        # If Excel rows were insufficient
        if "rows" in replan_reason.lower() or "row_count" in replan_reason.lower():
            import re
            match = re.search(r"expected\s*(\d+)", replan_reason.lower())
            if match:
                params["row_count"] = int(match.group(1))
            else:
                params["row_count"] = 10

        # If Word paragraphs were insufficient
        if "paragraph" in replan_reason.lower():
            params["min_paragraphs"] = 6

        adjusted_task["parameters"] = params
        adjusted_task["status"] = "IN_PROGRESS"
        adjusted_task["retry_count"] = retry_count
        return adjusted_task

planning_agent = PlanningAgent()
