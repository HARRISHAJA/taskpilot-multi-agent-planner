"""
Tests for Planning Agent and DAG Dependency Resolution.
"""
import pytest
from backend.agents.planner import planning_agent

def test_topological_dependency_ordering():
    unordered_tasks = [
        {"task_id": "T003", "title": "Validate All Deliverables", "dependencies": ["T002", "T001"], "assigned_agent": "validation_agent"},
        {"task_id": "T001", "title": "Create Submission Folders", "dependencies": [], "assigned_agent": "desktop_agent"},
        {"task_id": "T002", "title": "Generate Final Report", "dependencies": ["T001"], "assigned_agent": "document_agent"},
    ]
    
    ordered = planning_agent.order_tasks_by_dependencies(unordered_tasks)
    order_ids = [t["task_id"] for t in ordered]
    
    assert order_ids.index("T001") < order_ids.index("T002")
    assert order_ids.index("T002") < order_ids.index("T003")

def test_build_execution_plan():
    session_id = "test_sess_planner"
    goal_id = "test_goal_planner"
    sample_tasks = [
        {"task_id": "T001", "title": "Step 1", "dependencies": [], "estimated_duration": "5 min"},
        {"task_id": "T002", "title": "Step 2", "dependencies": ["T001"], "estimated_duration": "10 min"},
    ]
    plan = planning_agent.build_execution_plan(session_id, goal_id, sample_tasks)
    
    assert plan["total_tasks"] == 2
    assert "execution_order" in plan
    assert plan["execution_order"] == ["T001", "T002"]
