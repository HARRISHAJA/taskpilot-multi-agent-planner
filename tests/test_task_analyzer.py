"""
Tests for Goal & Task Analyzer Agent.
"""
import pytest
from backend.agents.task_analyzer import task_analyzer_agent
from backend.memory.database import db

def test_goal_decomposition():
    session_id = "test_sess_analyzer"
    goal_id = "test_goal_analyzer"
    
    result = task_analyzer_agent.analyze_and_decompose(
        session_id=session_id,
        goal_id=goal_id,
        user_prompt="Prepare my final year project for submission."
    )
    
    assert "tasks" in result
    assert len(result["tasks"]) >= 3
    
    for task in result["tasks"]:
        assert "task_id" in task
        assert "title" in task
        assert "priority" in task
        assert "assigned_agent" in task
        assert task["priority"] in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

def test_requirement_checker():
    # Ambiguous prompt
    ambiguous = task_analyzer_agent.check_requirements("make a presentation")
    assert ambiguous["clarification_needed"] is True
    assert len(ambiguous["questions"]) > 0

    # Specific clear prompt
    clear = task_analyzer_agent.check_requirements("Create a 5-slide presentation on Machine Learning for my project.")
    assert clear["clarification_needed"] is False
