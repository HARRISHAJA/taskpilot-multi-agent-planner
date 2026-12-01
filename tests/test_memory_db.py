"""
Tests for SQLite Persistence and Session Isolation.
"""
import pytest
from backend.memory.database import db

def test_session_creation_and_isolation():
    s1 = db.create_session(name="Session 1")
    s2 = db.create_session(name="Session 2")
    
    assert s1 != s2
    
    # Create goals for each session
    g1 = db.create_goal("g1", s1, "Prompt 1", "Goal 1")
    g2 = db.create_goal("g2", s2, "Prompt 2", "Goal 2")

    # Tasks for session 1
    tasks1 = [{"task_id": "T001", "title": "Task for S1", "status": "COMPLETED"}]
    db.save_tasks(g1, s1, tasks1)

    # Tasks for session 2
    tasks2 = [{"task_id": "T001", "title": "Task for S2", "status": "PENDING"}]
    db.save_tasks(g2, s2, tasks2)

    # Query tasks
    res1 = db.get_tasks_for_goal(g1)
    res2 = db.get_tasks_for_goal(g2)

    assert res1[0]["title"] == "Task for S1"
    assert res2[0]["title"] == "Task for S2"
    assert res1[0]["status"] == "COMPLETED"
    assert res2[0]["status"] == "PENDING"

def test_logs_and_traces():
    s_id = db.create_session(name="Trace Test")
    db.add_log(session_id=s_id, agent_name="Coordinator", message="Testing log", log_level="INFO")
    db.add_trace(session_id=s_id, agent_name="Coordinator", status="ACTIVE", message="Active trace")

    logs = db.get_logs(session_id=s_id)
    traces = db.get_traces(session_id=s_id)

    assert len(logs) >= 1
    assert logs[-1]["message"] == "Testing log"
    assert len(traces) >= 1
    assert traces[-1]["status"] == "ACTIVE"
