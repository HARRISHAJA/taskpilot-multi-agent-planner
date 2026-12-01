"""
Validation Agent for TaskPilot.
Executes rigorous verification checks on all generated artifacts.
Guarantees file existence, schema compliance, content sufficiency, and structural integrity.
"""
import logging
from typing import Any, Dict, List, Optional
from ..tools.validation_tools import validation_tools
from ..memory.database import db

logger = logging.getLogger("TaskPilot.ValidationAgent")

class ValidationAgent:
    """Specialized worker for invariant validation and quality verification."""

    def __init__(self):
        self.name = "Validation Agent"

    def validate_task_result(
        self,
        session_id: str,
        goal_id: str,
        task: Dict[str, Any],
        execution_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Verify whether task output meets all required criteria."""
        task_id = task.get("task_id", "T000")
        action = task.get("action_type", "")
        params = task.get("parameters", {})

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Validation Agent",
            message=f"Validating task result for '{task.get('title')}'..."
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Validation Agent",
            status="ACTIVE",
            message="Inspecting disk artifacts and verifying structural invariants..."
        )

        validation_res: Dict[str, Any] = {"valid": True, "reason": "No validation required."}

        try:
            # 1. DOCX Verification
            if action in ["generate_docx", "validate_docx"] or "docx" in action:
                filename = execution_result.get("file_path") or params.get("filename", "Final_Project_Report.docx")
                min_paras = params.get("min_paragraphs", 3)
                validation_res = validation_tools.validate_docx(file_path=str(filename), min_paragraphs=min_paras)

            # 2. XLSX Verification
            elif action in ["generate_xlsx", "validate_xlsx"] or "xlsx" in action:
                filename = execution_result.get("file_path") or params.get("filename", "Project_Task_Tracker.xlsx")
                expected_rows = params.get("row_count") or params.get("expected_min_rows", 5)
                validation_res = validation_tools.validate_xlsx(file_path=str(filename), expected_min_rows=expected_rows)

            # 3. PPTX Verification
            elif action in ["generate_pptx", "validate_pptx"] or "pptx" in action:
                filename = execution_result.get("file_path") or params.get("filename", "Project_Defense_Presentation.pptx")
                expected_slides = params.get("slide_count") or params.get("expected_slide_count", 5)
                validation_res = validation_tools.validate_pptx(file_path=str(filename), expected_slide_count=expected_slides)

            # 4. Folder / Directory Structure Verification
            elif action in ["create_folders", "validate_folders"]:
                folders = params.get("folders") or params.get("expected_folders", ["Documents", "Reports"])
                base_dir = params.get("base_dir", "")
                validation_res = validation_tools.validate_folders(expected_folders=folders, base_dir=base_dir)

            # 5. Overall Batch Validation for composite workflows
            elif action == "validate_all":
                targets = params.get("targets", [])
                all_valid = True
                failed_reasons = []
                for target in targets:
                    if str(target).endswith(".docx"):
                        sub_val = validation_tools.validate_docx(str(target))
                    elif str(target).endswith(".xlsx"):
                        sub_val = validation_tools.validate_xlsx(str(target))
                    elif str(target).endswith(".pptx"):
                        sub_val = validation_tools.validate_pptx(str(target))
                    else:
                        sub_val = validation_tools.validate_file_basic(str(target))
                    
                    if not sub_val.get("valid", False):
                        all_valid = False
                        failed_reasons.append(f"{target}: {sub_val.get('reason')}")

                validation_res = {
                    "valid": all_valid,
                    "reason": "All submission artifacts successfully verified." if all_valid else "; ".join(failed_reasons),
                    "metrics": {"targets_checked": len(targets), "failed_count": len(failed_reasons)}
                }

            # 6. Generic File Validation
            elif "file_path" in execution_result or "filename" in params:
                file_target = execution_result.get("file_path") or params.get("filename")
                validation_res = validation_tools.validate_file_basic(file_path=str(file_target))

        except Exception as e:
            logger.error(f"Validation Agent failed on task {task_id}: {e}")
            validation_res = {"valid": False, "reason": f"Validation execution exception: {e}"}

        is_valid = validation_res.get("valid", False)
        status_str = "COMPLETED" if is_valid else "FAILED"

        db.add_log(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Validation Agent",
            message=validation_res.get("reason", "Validation finished."),
            log_level="INFO" if is_valid else "WARNING",
            payload=validation_res
        )
        db.add_trace(
            session_id=session_id,
            goal_id=goal_id,
            task_id=task_id,
            agent_name="Validation Agent",
            status=status_str,
            message=f"{'✓' if is_valid else '✗'} {validation_res.get('reason', '')}"
        )

        return validation_res

validation_agent = ValidationAgent()
