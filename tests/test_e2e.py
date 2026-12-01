"""
End-to-End Multi-Agent Orchestration Tests.
Verifies the complete flow:
User Goal -> Coordinator -> Analyzer -> Planner -> Workers -> Validation -> Memory -> Completion.
"""
import pytest
from backend.graph.workflow import run_workflow
from backend.memory.database import db
from backend import config

def test_e2e_final_year_project_workflow():
    """
    End-to-end test of Demo 1:
    'Prepare my final year project for submission.'
    """
    session_id = "test_sess_e2e_final_year"
    prompt = "Prepare my final year project for submission."

    result = run_workflow(user_input=prompt, session_id=session_id)

    # 1. State machine completed
    assert result["current_step"] == "workflow_completed"
    assert result["final_response"] is not None

    # 2. Tasks completed
    tasks = result["tasks"]
    assert len(tasks) >= 3
    for t in tasks:
        assert t["status"] == "COMPLETED"

    # 3. Output files generated and on disk
    report_file = config.OUTPUT_DIR / "Reports" / "Final_Project_Report.docx"
    presentation_file = config.OUTPUT_DIR / "Presentations" / "Project_Defense_Presentation.pptx"
    tracker_file = config.OUTPUT_DIR / "Documents" / "Submission_Task_Tracker.xlsx"

    assert report_file.exists()
    assert report_file.stat().st_size > 0

    assert presentation_file.exists()
    assert presentation_file.stat().st_size > 0

    assert tracker_file.exists()
    assert tracker_file.stat().st_size > 0

    # 4. Database records persisted
    saved_tasks = db.get_tasks_for_goal(result["goal_id"])
    assert len(saved_tasks) == len(tasks)
    assert all(st["status"] == "COMPLETED" for st in saved_tasks)

def test_e2e_excel_tracker_workflow():
    """
    End-to-end test of Demo 2:
    'Create a project task tracker in Excel with 10 tasks.'
    """
    session_id = "test_sess_e2e_excel"
    prompt = "Create a project task tracker in Excel with 10 tasks."

    result = run_workflow(user_input=prompt, session_id=session_id)

    assert result["current_step"] == "workflow_completed"
    tracker_file = config.OUTPUT_DIR / "Project_Task_Tracker.xlsx"
    assert tracker_file.exists()
    assert tracker_file.stat().st_size > 0
