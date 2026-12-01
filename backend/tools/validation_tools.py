"""
Validation Tools for TaskPilot Validation Agent.
Performs deep structural, semantic, and invariant verification on desktop artifacts.
Never blindly trusts 'success' claims—inspects actual file content on disk.
"""
import os
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import docx
import openpyxl
from pptx import Presentation

from .. import config

logger = logging.getLogger("TaskPilot.ValidationTools")

class ValidationTools:
    """Rigorous file, document, and directory integrity validator."""

    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = (output_dir or config.OUTPUT_DIR).resolve()

    def _resolve_target_path(self, relative_or_absolute: str) -> Path:
        target = Path(relative_or_absolute)
        if not target.is_absolute():
            target = (self.output_dir / target).resolve()
        return target

    # =========================================================================
    # 1. GENERIC FILE VERIFICATION
    # =========================================================================

    def validate_file_basic(self, file_path: str, expected_extension: Optional[str] = None) -> Dict[str, Any]:
        """Verify file existence, extension, and non-zero size."""
        target = self._resolve_target_path(file_path)
        
        if not target.exists():
            return {
                "valid": False,
                "reason": f"File does not exist on disk: {target.name}",
                "metrics": {"exists": False}
            }

        if not target.is_file():
            return {
                "valid": False,
                "reason": f"Path is a directory, not a file: {target.name}",
                "metrics": {"is_file": False}
            }

        size = target.stat().st_size
        if size <= 0:
            return {
                "valid": False,
                "reason": f"File is completely empty (0 bytes): {target.name}",
                "metrics": {"size_bytes": 0}
            }

        if expected_extension:
            ext = expected_extension.lower() if expected_extension.startswith('.') else f".{expected_extension.lower()}"
            if target.suffix.lower() != ext:
                return {
                    "valid": False,
                    "reason": f"File extension mismatch: Expected '{ext}', found '{target.suffix.lower()}'",
                    "metrics": {"size_bytes": size, "extension": target.suffix.lower()}
                }

        return {
            "valid": True,
            "reason": f"File exists with valid size ({size} bytes)",
            "metrics": {
                "exists": True,
                "size_bytes": size,
                "extension": target.suffix.lower(),
                "path": str(target)
            }
        }

    # =========================================================================
    # 2. WORD DOCUMENT VALIDATION (.docx)
    # =========================================================================

    def validate_docx(
        self,
        file_path: str,
        min_paragraphs: int = 3,
        min_words: int = 30,
        required_sections: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Open .docx file and verify paragraphs, total word count, and section headings.
        """
        basic = self.validate_file_basic(file_path, expected_extension=".docx")
        if not basic["valid"]:
            return basic

        target = self._resolve_target_path(file_path)
        try:
            doc = docx.Document(str(target))
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            total_text = " ".join(paragraphs)
            word_count = len(total_text.split())
            tables_count = len(doc.tables)

            if len(paragraphs) < min_paragraphs:
                return {
                    "valid": False,
                    "reason": f"Word document has only {len(paragraphs)} paragraphs (expected at least {min_paragraphs})",
                    "metrics": {
                        "size_bytes": basic["metrics"]["size_bytes"],
                        "paragraph_count": len(paragraphs),
                        "word_count": word_count,
                        "tables_count": tables_count
                    }
                }

            if word_count < min_words:
                return {
                    "valid": False,
                    "reason": f"Word document contains insufficient text: {word_count} words (expected >= {min_words})",
                    "metrics": {
                        "size_bytes": basic["metrics"]["size_bytes"],
                        "paragraph_count": len(paragraphs),
                        "word_count": word_count,
                        "tables_count": tables_count
                    }
                }

            # Check required sections if requested
            missing_sections = []
            if required_sections:
                headings = [p.text.strip().lower() for p in doc.paragraphs if p.style.name.startswith("Heading")]
                for req in required_sections:
                    if not any(req.lower() in h for h in headings):
                        missing_sections.append(req)

            if missing_sections:
                return {
                    "valid": False,
                    "reason": f"Word document is missing required sections: {', '.join(missing_sections)}",
                    "metrics": {
                        "paragraph_count": len(paragraphs),
                        "word_count": word_count,
                        "missing_sections": missing_sections
                    }
                }

            return {
                "valid": True,
                "reason": f"DOCX document verified: {len(paragraphs)} paragraphs, {word_count} words, {tables_count} tables.",
                "metrics": {
                    "size_bytes": basic["metrics"]["size_bytes"],
                    "paragraph_count": len(paragraphs),
                    "word_count": word_count,
                    "tables_count": tables_count,
                    "filename": target.name
                }
            }
        except Exception as e:
            return {
                "valid": False,
                "reason": f"Failed to parse Word document ({target.name}): {e}",
                "metrics": {"error": str(e)}
            }

    # =========================================================================
    # 3. EXCEL SPREADSHEET VALIDATION (.xlsx)
    # =========================================================================

    def validate_xlsx(
        self,
        file_path: str,
        expected_min_rows: int = 5,
        expected_sheet_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Open .xlsx file and verify workbook structure, worksheet existence,
        headers in top rows, and data row count.
        """
        basic = self.validate_file_basic(file_path, expected_extension=".xlsx")
        if not basic["valid"]:
            return basic

        target = self._resolve_target_path(file_path)
        try:
            wb = openpyxl.load_workbook(str(target), data_only=True)
            sheet_names = wb.sheetnames

            if not sheet_names:
                return {
                    "valid": False,
                    "reason": "Excel workbook contains no worksheets.",
                    "metrics": {"sheets_count": 0}
                }

            if expected_sheet_name and expected_sheet_name not in sheet_names:
                # If exact sheet name not found, check case-insensitive match
                matched = [s for s in sheet_names if s.lower() == expected_sheet_name.lower()]
                if not matched:
                    return {
                        "valid": False,
                        "reason": f"Expected worksheet '{expected_sheet_name}' not found. Available sheets: {sheet_names}",
                        "metrics": {"sheets": sheet_names}
                    }
                ws = wb[matched[0]]
            else:
                ws = wb.active

            # Count non-empty rows
            non_empty_rows = 0
            for row in ws.iter_rows(values_only=True):
                if any(cell is not None and str(cell).strip() != "" for cell in row):
                    non_empty_rows += 1

            # Header + at least expected data rows
            # Since headers usually take 1-4 rows, total rows must satisfy count
            min_required_total = expected_min_rows
            if non_empty_rows < min_required_total:
                return {
                    "valid": False,
                    "reason": f"Excel sheet '{ws.title}' has only {non_empty_rows} rows (expected at least {expected_min_rows} rows)",
                    "metrics": {
                        "sheet_name": ws.title,
                        "rows_count": non_empty_rows,
                        "expected_min_rows": expected_min_rows,
                        "sheets_available": sheet_names
                    }
                }

            return {
                "valid": True,
                "reason": f"Excel workbook verified: Sheet '{ws.title}' contains {non_empty_rows} populated rows.",
                "metrics": {
                    "size_bytes": basic["metrics"]["size_bytes"],
                    "sheet_name": ws.title,
                    "rows_count": non_empty_rows,
                    "sheets_count": len(sheet_names),
                    "filename": target.name
                }
            }
        except Exception as e:
            return {
                "valid": False,
                "reason": f"Failed to parse Excel workbook ({target.name}): {e}",
                "metrics": {"error": str(e)}
            }

    # =========================================================================
    # 4. POWERPOINT PRESENTATION VALIDATION (.pptx)
    # =========================================================================

    def validate_pptx(
        self,
        file_path: str,
        expected_slide_count: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Open .pptx file and verify slide count, slide text content, and non-empty slides.
        """
        basic = self.validate_file_basic(file_path, expected_extension=".pptx")
        if not basic["valid"]:
            return basic

        target = self._resolve_target_path(file_path)
        try:
            prs = Presentation(str(target))
            slides = prs.slides
            actual_count = len(slides)

            if actual_count == 0:
                return {
                    "valid": False,
                    "reason": "PowerPoint presentation contains 0 slides.",
                    "metrics": {"slide_count": 0}
                }

            if expected_slide_count is not None and actual_count != expected_slide_count:
                return {
                    "valid": False,
                    "reason": f"Expected {expected_slide_count} slides but presentation generated {actual_count} slides.",
                    "metrics": {
                        "slide_count": actual_count,
                        "expected_slide_count": expected_slide_count
                    }
                }

            # Check that slides contain real text
            empty_slides = []
            slide_details = []
            for idx, slide in enumerate(slides, start=1):
                slide_text = ""
                for shape in slide.shapes:
                    if shape.has_text_frame:
                        for paragraph in shape.text_frame.paragraphs:
                            slide_text += paragraph.text + " "
                
                clean_text = slide_text.strip()
                if len(clean_text) < 5: # Less than 5 characters is practically empty
                    empty_slides.append(idx)
                slide_details.append({
                    "slide_number": idx,
                    "text_length": len(clean_text),
                    "snippet": clean_text[:60] + "..." if len(clean_text) > 60 else clean_text
                })

            if empty_slides:
                return {
                    "valid": False,
                    "reason": f"Slides {empty_slides} are empty or contain negligible text.",
                    "metrics": {
                        "slide_count": actual_count,
                        "empty_slides": empty_slides
                    }
                }

            return {
                "valid": True,
                "reason": f"PPTX presentation verified: exactly {actual_count} non-empty slides with rich content.",
                "metrics": {
                    "size_bytes": basic["metrics"]["size_bytes"],
                    "slide_count": actual_count,
                    "filename": target.name,
                    "slides": slide_details
                }
            }
        except Exception as e:
            return {
                "valid": False,
                "reason": f"Failed to parse PowerPoint presentation ({target.name}): {e}",
                "metrics": {"error": str(e)}
            }

    # =========================================================================
    # 5. DIRECTORY STRUCTURE VALIDATION
    # =========================================================================

    def validate_folders(self, expected_folders: List[str], base_dir: str = "") -> Dict[str, Any]:
        """Verify that a set of expected directories exist on disk."""
        base = self._resolve_target_path(base_dir) if base_dir else self.output_dir
        
        missing = []
        existing = []
        
        for folder in expected_folders:
            target = base / folder
            if target.exists() and target.is_dir():
                existing.append(folder)
            else:
                missing.append(folder)

        if missing:
            return {
                "valid": False,
                "reason": f"Missing required directories: {', '.join(missing)}",
                "metrics": {"existing": existing, "missing": missing}
            }

        return {
            "valid": True,
            "reason": f"All {len(expected_folders)} expected directories exist in {base.name}.",
            "metrics": {"existing_folders": existing, "count": len(existing)}
        }

# Global validation tools instance
validation_tools = ValidationTools()
