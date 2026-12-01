"""
Tests for Document Agent (Word, Excel, PowerPoint generation).
"""
import pytest
from pathlib import Path
from backend.agents.document_agent import document_agent
from backend import config

def test_generate_docx_report():
    session_id = "test_sess_doc"
    goal_id = "test_goal_doc"
    task = {
        "task_id": "T001",
        "title": "Create Test Project Report",
        "action_type": "generate_docx",
        "parameters": {
            "filename": "Test_Project_Report.docx",
            "title": "Collaborative Multi-Agent AI Framework",
            "sections": ["Abstract", "Architecture", "Validation", "Conclusion"]
        }
    }
    res = document_agent.execute(session_id, goal_id, task)
    assert res["success"] is True
    target = config.OUTPUT_DIR / "Test_Project_Report.docx"
    assert target.exists()
    assert target.stat().st_size > 5000 # DOCX with styles/tables is substantial

def test_generate_xlsx_tracker():
    session_id = "test_sess_doc"
    goal_id = "test_goal_doc"
    task = {
        "task_id": "T002",
        "title": "Create Test Excel Tracker",
        "action_type": "generate_xlsx",
        "parameters": {
            "filename": "Test_Project_Task_Tracker.xlsx",
            "title": "Project Task Tracker",
            "row_count": 10
        }
    }
    res = document_agent.execute(session_id, goal_id, task)
    assert res["success"] is True
    target = config.OUTPUT_DIR / "Test_Project_Task_Tracker.xlsx"
    assert target.exists()
    assert target.stat().st_size > 4000

def test_generate_pptx_presentation():
    session_id = "test_sess_doc"
    goal_id = "test_goal_doc"
    task = {
        "task_id": "T003",
        "title": "Create Test AI Presentation",
        "action_type": "generate_pptx",
        "parameters": {
            "filename": "Test_AI_Presentation.pptx",
            "title": "Multi-Agent System Architecture",
            "slide_count": 5
        }
    }
    res = document_agent.execute(session_id, goal_id, task)
    assert res["success"] is True
    target = config.OUTPUT_DIR / "Test_AI_Presentation.pptx"
    assert target.exists()
    assert target.stat().st_size > 10000
