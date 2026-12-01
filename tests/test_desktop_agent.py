"""
Tests for Desktop Agent & File Operations Tools.
"""
import pytest
from pathlib import Path
from backend.agents.desktop_agent import desktop_agent
from backend.tools.desktop_tools import desktop_tools
from backend import config

def test_folder_creation_and_file_ops():
    session_id = "test_sess_desktop"
    goal_id = "test_goal_desktop"
    
    # 1. Create folders
    task_folders = {
        "task_id": "T001",
        "title": "Create Test Directories",
        "action_type": "create_folders",
        "parameters": {"folders": ["Test_Docs", "Test_Reports"]}
    }
    res_folders = desktop_agent.execute(session_id, goal_id, task_folders)
    assert res_folders["success"] is True
    assert (config.OUTPUT_DIR / "Test_Docs").exists()
    assert (config.OUTPUT_DIR / "Test_Reports").exists()

    # 2. Write file
    task_file = {
        "task_id": "T002",
        "title": "Write Readme Artifact",
        "action_type": "write_file",
        "parameters": {
            "filename": "Test_Docs/README.txt",
            "content": "Real desktop file operation test."
        }
    }
    res_file = desktop_agent.execute(session_id, goal_id, task_file)
    assert res_file["success"] is True
    file_path = config.OUTPUT_DIR / "Test_Docs" / "README.txt"
    assert file_path.exists()
    assert file_path.stat().st_size > 0

    # 3. List directory
    list_res = desktop_tools.list_directory("Test_Docs")
    assert list_res["success"] is True
    assert any(item["name"] == "README.txt" for item in list_res["items"])
