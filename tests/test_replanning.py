"""
Tests for Agentic Replanning and Feedback Loops.
"""
import pytest
from backend.agents.planner import planning_agent
from backend.agents.document_agent import document_agent
from backend.agents.validation_agent import validation_agent
from backend.graph.workflow import run_workflow

def test_replanning_loop_recovers_from_validation_failure():
    """
    Test that an initial partial generation (e.g. 2 slides instead of 5)
    fails validation, triggers replanning adjustments, and succeeds on re-execution.
    """
    session_id = "test_sess_replanning"
    goal_id = "test_goal_replanning"

    # Step 1: Initial task with partial failure flag (generates only 2 slides)
    task = {
        "task_id": "T001",
        "title": "Generate Presentation",
        "action_type": "generate_pptx",
        "parameters": {
            "filename": "Replan_Test_Deck.pptx",
            "title": "AI Project",
            "slide_count": 5,
            "simulate_partial_failure": True
        },
        "retry_count": 0
    }

    # Execute Document Agent -> Generates 2 slides
    exec_res_1 = document_agent.execute(session_id, goal_id, task)
    assert exec_res_1["success"] is True

    # Validate against required 5 slides -> Fails!
    val_res_1 = validation_agent.validate_task_result(session_id, goal_id, task, exec_res_1)
    assert val_res_1["valid"] is False
    assert "Expected 5 slides" in val_res_1["reason"]

    # Step 2: Planning Agent adjusts task parameters
    adjusted_task = planning_agent.adjust_task_for_replanning(
        task=task,
        replan_reason=val_res_1["reason"],
        retry_count=1
    )
    assert adjusted_task["retry_count"] == 1
    # Note: simulate_partial_failure was only active for retry_count == 0

    # Step 3: Re-execute Document Agent with adjusted parameters
    exec_res_2 = document_agent.execute(session_id, goal_id, adjusted_task)
    assert exec_res_2["success"] is True

    # Re-validate -> Passes!
    val_res_2 = validation_agent.validate_task_result(session_id, goal_id, adjusted_task, exec_res_2)
    assert val_res_2["valid"] is True
    assert val_res_2["metrics"]["slide_count"] == 5

def test_workflow_demo5_replan_execution():
    """Test full LangGraph execution of the Demo 5 replanning workflow."""
    result = run_workflow(
        user_input="Create a 5-slide presentation about my AI project (Forced Validation Replan Demo)",
        session_id="test_sess_graph_demo5",
        predefined_tasks=[
            {
                "task_id": "T001",
                "title": "Generate AI Presentation",
                "action_type": "generate_pptx",
                "assigned_agent": "document_agent",
                "parameters": {
                    "filename": "Graph_Demo5_Replan_Deck.pptx",
                    "title": "Self Healing AI System",
                    "slide_count": 5,
                    "simulate_partial_failure": True
                }
            },
            {
                "task_id": "T002",
                "title": "Validate AI Presentation Deck",
                "action_type": "validate_pptx",
                "assigned_agent": "validation_agent",
                "dependencies": ["T001"],
                "parameters": {
                    "filename": "Graph_Demo5_Replan_Deck.pptx",
                    "expected_slide_count": 5
                }
            }
        ]
    )
    assert result["current_step"] == "workflow_completed"
    assert len(result["tasks"]) == 2
    assert result["tasks"][0]["status"] == "COMPLETED"
    assert result["tasks"][1]["status"] == "COMPLETED"
