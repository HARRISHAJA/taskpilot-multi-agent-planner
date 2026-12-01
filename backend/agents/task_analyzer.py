"""
Goal & Task Analyzer Agent for TaskPilot.
Decomposes high-level natural language goals into structured subtasks,
detects missing required requirements, and identifies task dependencies.
"""
import logging
import json
from typing import Any, Dict, List, Optional
from ..llm_client import llm_client
from ..memory.database import db

logger = logging.getLogger("TaskPilot.TaskAnalyzer")

class TaskAnalyzerAgent:
    """Understands user intent, extracts core objectives, and identifies prerequisites."""

    def __init__(self):
        self.name = "Task Analyzer"

    def analyze_and_decompose(
        self,
        session_id: str,
        goal_id: str,
        user_prompt: str,
        clarification_answers: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Analyze user goal and generate structured task decomposition."""
        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Task Analyzer",
            message=f"Analyzing goal decomposition for: '{user_prompt}'"
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Task Analyzer",
            status="ACTIVE",
            message="Decomposing user goal into actionable subtasks..."
        )

        full_prompt = user_prompt
        if clarification_answers:
            answers_str = ", ".join(f"{k}: {v}" for k, v in clarification_answers.items())
            full_prompt += f"\nAdditional Clarifications: {answers_str}"

        system_prompt = (
            "You are the Goal & Task Analyzer Agent in the TaskPilot Multi-Agent System.\n"
            "Your role is to understand the user's high-level goal and decompose it into a structured set of actionable tasks.\n"
            "Each task must have: task_id, title, description, priority (LOW, MEDIUM, HIGH, CRITICAL), "
            "estimated_duration, dependencies (list of task_ids), assigned_agent (desktop_agent, document_agent, browser_agent, validation_agent), "
            "action_type, and parameters.\n"
            "Return valid JSON only."
        )

        decomposition = llm_client.query_json(
            system_prompt=system_prompt,
            user_prompt=full_prompt
        )

        tasks = decomposition.get("tasks", [])
        goal_title = decomposition.get("goal", user_prompt)
        goal_summary = decomposition.get("summary", f"Plan for: {user_prompt}")

        # Ensure tasks have valid schema and task_ids
        for idx, t in enumerate(tasks):
            if "task_id" not in t or not t["task_id"]:
                t["task_id"] = f"T{idx+1:03d}"
            if "status" not in t:
                t["status"] = "PENDING"
            if "dependencies" not in t:
                t["dependencies"] = []
            if "priority" not in t:
                t["priority"] = "MEDIUM"

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Task Analyzer",
            message=f"Goal decomposed into {len(tasks)} actionable tasks.",
            payload={"task_count": len(tasks), "tasks": [t["title"] for t in tasks]}
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            agent_name="Task Analyzer",
            status="COMPLETED",
            message=f"Generated {len(tasks)} structured tasks with dependency mapping."
        )

        return {
            "goal_title": goal_title,
            "goal_summary": goal_summary,
            "tasks": tasks
        }

    def check_requirements(self, user_prompt: str) -> Dict[str, Any]:
        """
        Evaluate if critical information is missing from the request.
        Distinguishes REQUIRED info from OPTIONAL info (avoids unnecessary questions).
        """
        system_prompt = (
            "You are the Requirement Analyzer. Determine if the user request is missing CRITICAL, non-inferrable information.\n"
            "Only request clarification if the request is ambiguous (e.g. 'make presentation' with no topic).\n"
            "If the goal can be reasonably inferred or has clear standard practices, clarification_needed must be false.\n"
            "Return JSON: {\"clarification_needed\": bool, \"questions\": [\"question 1\", ...], \"reason\": \"...\"}"
        )
        result = llm_client.query_json(
            system_prompt=system_prompt,
            user_prompt=f"Evaluate requirement clarity: {user_prompt}"
        )
        return {
            "clarification_needed": result.get("clarification_needed", False),
            "questions": result.get("questions", []),
            "reason": result.get("reason", "Requirements analyzed.")
        }

task_analyzer_agent = TaskAnalyzerAgent()
