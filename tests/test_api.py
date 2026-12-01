"""
Tests for FastAPI Endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from backend.api.server import app

client = TestClient(app)

def test_api_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert "service" in data

def test_api_goal_analyze():
    res = client.post("/api/goal/analyze", json={
        "user_prompt": "Prepare my final year project for submission."
    })
    assert res.status_code == 200
    data = res.json()
    assert data["clarification_needed"] is False
    assert len(data["tasks"]) >= 3

def test_api_goal_plan():
    res = client.post("/api/goal/plan", json={
        "user_prompt": "Create a project task tracker in Excel with 10 tasks."
    })
    assert res.status_code == 200
    data = res.json()
    assert "plan" in data
    assert data["plan"]["total_tasks"] >= 2

def test_api_list_sessions_and_output_files():
    res_sess = client.get("/api/sessions")
    assert res_sess.status_code == 200
    
    res_files = client.get("/api/output-files")
    assert res_files.status_code == 200
    assert isinstance(res_files.json(), list)
