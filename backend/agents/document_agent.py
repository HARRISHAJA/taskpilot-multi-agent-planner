"""
Document Agent for TaskPilot.
Synthesizes professional Word reports (.docx), Excel workbooks (.xlsx),
and PowerPoint decks (.pptx) with verified styling and data integrity.
"""
import logging
from typing import Any, Dict, List, Optional
from ..tools.document_tools import document_tools
from ..memory.database import db

logger = logging.getLogger("TaskPilot.DocumentAgent")

class DocumentAgent:
    """Specialized worker for Word, Excel, and PowerPoint generation."""

    def __init__(self):
        self.name = "Document Agent"

    def execute(self, session_id: str, goal_id: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute document synthesis task according to action_type and parameters."""
        task_id = task.get("task_id", "T000")
        action = task.get("action_type", "")
        params = task.get("parameters", {})

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Document Agent",
            message=f"Generating document for task '{task.get('title')}': action={action}"
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Document Agent",
            status="ACTIVE",
            message=f"Synthesizing {action} artifact..."
        )

        result: Dict[str, Any] = {"success": False, "message": "Unknown document action"}

        try:
            if action == "generate_docx" or "docx" in action:
                filename = params.get("filename", "Final_Project_Report.docx")
                title = params.get("title", task.get("title", "Project Report"))
                sections = params.get("sections")
                summary = params.get("summary")
                result = document_tools.generate_docx_report(
                    filename=filename,
                    title=title,
                    sections=sections,
                    executive_summary=summary
                )

            elif action == "generate_xlsx" or "xlsx" in action:
                filename = params.get("filename", "Project_Task_Tracker.xlsx")
                title = params.get("title", task.get("title", "Project Task Tracker"))
                rows = params.get("row_count", 10)
                sheet_name = params.get("sheet_name", "Task Tracker")
                columns = params.get("columns")
                
                # Check for forced failure simulation (Demo 5)
                if params.get("simulate_partial_failure") and task.get("retry_count", 0) == 0:
                    rows = 2 # Intentionally only create 2 rows to trigger validation failure
                    
                result = document_tools.generate_xlsx_tracker(
                    filename=filename,
                    title=title,
                    row_count=rows,
                    sheet_name=sheet_name,
                    columns=columns
                )

            elif action == "generate_pptx" or "pptx" in action:
                filename = params.get("filename", "Project_Defense_Presentation.pptx")
                title = params.get("title", task.get("title", "Project Presentation"))
                slide_count = params.get("slide_count", 5)
                
                # Check for forced failure simulation (Demo 5)
                if params.get("simulate_partial_failure") and task.get("retry_count", 0) == 0:
                    slide_count = 2 # Intentionally generate only 2 slides on first try
                    logger.warning("DEMO 5 FORCED PARTIAL FAILURE: Generated 2 slides instead of required 5.")

                result = document_tools.generate_pptx_presentation(
                    filename=filename,
                    title=title,
                    slide_count=slide_count
                )

            else:
                # Fallback: create standard docx report
                filename = f"{task_id}_Deliverable.docx"
                result = document_tools.generate_docx_report(filename=filename, title=task.get("title", "Deliverable"))

        except Exception as e:
            logger.error(f"Document Agent error on task {task_id}: {e}")
            result = {"success": False, "error": str(e)}

        is_success = result.get("success", False)
        status_str = "COMPLETED" if is_success else "FAILED"

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Document Agent",
            message=result.get("message", f"Document generation {status_str}"),
            log_level="INFO" if is_success else "ERROR",
            payload=result
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Document Agent",
            status=status_str,
            message=result.get("message", f"Generated {action}")
        )

        return result

document_agent = DocumentAgent()
