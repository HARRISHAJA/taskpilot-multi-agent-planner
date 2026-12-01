"""
Desktop Agent for TaskPilot.
Executes real filesystem and desktop tasks within safe boundaries,
handles folder structuring, file classification, and workspace organization.
"""
import logging
from typing import Any, Dict, List, Optional
from ..tools.desktop_tools import desktop_tools
from ..memory.database import db

logger = logging.getLogger("TaskPilot.DesktopAgent")

class DesktopAgent:
    """Specialized worker for filesystem and desktop automation."""

    def __init__(self):
        self.name = "Desktop Agent"

    def execute(self, session_id: str, goal_id: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute desktop file operations according to task definition."""
        task_id = task.get("task_id", "T000")
        action = task.get("action_type", "")
        params = task.get("parameters", {})

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Desktop Agent",
            message=f"Executing desktop task '{task.get('title')}': action={action}"
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Desktop Agent",
            status="ACTIVE",
            message=f"Executing {action or 'filesystem operation'}..."
        )

        result: Dict[str, Any] = {"success": False, "message": "Unknown action"}

        try:
            if action == "create_folders":
                folders = params.get("folders", ["Documents", "Reports", "Presentations"])
                base_dir = params.get("base_dir", "")
                result = desktop_tools.create_multiple_directories(folder_names=folders, base_dir=base_dir)

            elif action == "organize_files":
                target_dir = params.get("target_dir", "")
                result = desktop_tools.organize_workspace_files(target_dir=target_dir)

            elif action == "write_file":
                filename = params.get("filename", "output.txt")
                content = params.get("content", "TaskPilot generated artifact.")
                result = desktop_tools.write_text_file(file_path=filename, content=content)

            elif action == "move_file":
                src = params.get("src", "")
                dest = params.get("dest", "")
                result = desktop_tools.move_file(src_path=src, dest_path=dest)

            elif action == "copy_file":
                src = params.get("src", "")
                dest = params.get("dest", "")
                result = desktop_tools.copy_file(src_path=src, dest_path=dest)

            elif action == "list_dir":
                dir_path = params.get("dir_path", "")
                result = desktop_tools.list_directory(dir_path=dir_path)

            else:
                # Default fallback: ensure standard workspace directories exist
                folders = ["Documents", "Reports", "Presentations", "Source_Code"]
                result = desktop_tools.create_multiple_directories(folder_names=folders)

        except Exception as e:
            logger.error(f"Desktop Agent error on task {task_id}: {e}")
            result = {"success": False, "error": str(e)}

        is_success = result.get("success", False)
        status_str = "COMPLETED" if is_success else "FAILED"

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Desktop Agent",
            message=result.get("message", f"Desktop task {status_str}"),
            log_level="INFO" if is_success else "ERROR",
            payload=result
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Desktop Agent",
            status=status_str,
            message=result.get("message", f"Finished {action}")
        )

        return result

desktop_agent = DesktopAgent()
