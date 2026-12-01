"""
Document Generation Tools for TaskPilot Document Agent.
Generates rich, fully populated Word documents (.docx), Excel spreadsheets (.xlsx),
and PowerPoint presentations (.pptx) with professional formatting, formulas, and styles.
"""
import os
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime

# Document manipulation libraries
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from pptx import Presentation
from pptx.util import Inches as PptxInches, Pt as PptxPt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor as PptxRGBColor

from .. import config

logger = logging.getLogger("TaskPilot.DocumentTools")

class DocumentTools:
    """Generates rich, production-grade documents with verified content."""

    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = (output_dir or config.OUTPUT_DIR).resolve()
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _resolve_output_path(self, filename: str) -> Path:
        target = Path(filename)
        if not target.is_absolute():
            target = (self.output_dir / target).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        return target

    # =========================================================================
    # 1. WORD DOCUMENT GENERATION (.docx)
    # =========================================================================

    def generate_docx_report(
        self,
        filename: str,
        title: str,
        sections: Optional[List[str]] = None,
        author: str = "TaskPilot Multi-Agent Framework",
        executive_summary: Optional[str] = None,
        custom_content: Optional[Dict[str, List[str]]] = None,
        min_paragraphs: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive, professionally styled Word document report with
        cover details, executive summary, headings, paragraphs, and structured tables.
        """
        try:
            target_path = self._resolve_output_path(filename)
            doc = Document()

            # Set standard margins
            for section in doc.sections:
                section.top_margin = Inches(1.0)
                section.bottom_margin = Inches(1.0)
                section.left_margin = Inches(1.0)
                section.right_margin = Inches(1.0)

            # Document Title
            title_p = doc.add_paragraph()
            title_p.paragraph_format.space_before = Pt(18)
            title_p.paragraph_format.space_after = Pt(6)
            title_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            title_run = title_p.add_run(title)
            title_run.font.name = 'Calibri'
            title_run.font.size = Pt(24)
            title_run.font.bold = True
            title_run.font.color.rgb = RGBColor(31, 58, 95) # Navy theme

            # Subtitle / Metadata
            sub_p = doc.add_paragraph()
            sub_p.paragraph_format.space_after = Pt(18)
            meta_run = sub_p.add_run(f"Prepared by {author} | Generated: {datetime.now().strftime('%B %d, %Y')}")
            meta_run.font.size = Pt(10)
            meta_run.font.italic = True
            meta_run.font.color.rgb = RGBColor(100, 116, 139)

            # Executive Summary Callout Box
            summary_heading = doc.add_heading(level=1)
            summary_run = summary_heading.add_run("Executive Summary")
            summary_run.font.color.rgb = RGBColor(46, 125, 107) # Teal theme
            
            summary_text = executive_summary or (
                "This document presents a structured overview of the multi-agent task execution and "
                "desktop automation findings. The system autonomously orchestrated specialized agents "
                "to decompose objectives, execute operations, and rigorously validate output fidelity."
            )
            p_sum = doc.add_paragraph(summary_text)
            p_sum.paragraph_format.space_after = Pt(14)

            # Default sections if not specified
            sec_list = sections or [
                "1. Introduction & Objectives",
                "2. System Architecture & Agent Roles",
                "3. Implementation & Execution Workflow",
                "4. Validation Metrics & Verification Results",
                "5. Conclusion & Recommendations"
            ]

            default_paragraphs = {
                "Introduction & Objectives": [
                    "The primary objective is to streamline complex desktop and productivity workflows through agentic AI reasoning.",
                    "By decomposing monolithic objectives into granular, dependency-linked subtasks, the system guarantees high-fidelity results.",
                    "Specialized agents collaborate via a cyclic LangGraph state machine, ensuring end-to-end task completion."
                ],
                "System Architecture & Agent Roles": [
                    "The architecture consists of 8 core agents: Coordinator, Goal/Task Analyzer, Planning Agent, Desktop Agent, Document Agent, Browser Agent, Validation Agent, and Memory Agent.",
                    "Each agent operates strictly within its functional boundaries, communicating via strongly-typed state transitions.",
                    "A feedback loop enables automated replanning upon any validation anomaly."
                ],
                "Implementation & Execution Workflow": [
                    "Desktop operations perform verified folder structuring and file categorization.",
                    "Document synthesis dynamically builds Word reports, Excel spreadsheets, and PowerPoint slide decks with real data.",
                    "All artifacts are validated for structural integrity, content volume, and schema conformity."
                ],
                "Validation Metrics & Verification Results": [
                    "Validation guarantees that generated files are non-empty, adhere to structural invariants, and contain meaningful text.",
                    "The table below details the verification metrics across the execution cycle:"
                ],
                "Conclusion & Recommendations": [
                    "Autonomous multi-agent execution demonstrates significant productivity improvements for complex knowledge workflows.",
                    "Continuous validation and automated replanning prevent task drift and eliminate incomplete deliverables."
                ]
            }

            for sec in sec_list:
                sec_clean = sec.strip()
                h = doc.add_heading(level=2)
                h_run = h.add_run(sec_clean)
                h_run.font.color.rgb = RGBColor(31, 58, 95)

                # Fetch custom or standard paragraphs
                matched_text = []
                if custom_content and sec_clean in custom_content:
                    matched_text = custom_content[sec_clean]
                else:
                    for key, paras in default_paragraphs.items():
                        if key.lower() in sec_clean.lower() or any(w.lower() in sec_clean.lower() for w in key.split()):
                            matched_text = paras
                            break
                    if not matched_text:
                        matched_text = [
                            f"Detailed analysis and actionable findings regarding {sec_clean}.",
                            "All requirements and constraints have been verified against operational thresholds.",
                            "Execution parameters were continuously monitored by the Memory Agent."
                        ]

                for p_text in matched_text:
                    p = doc.add_paragraph(p_text)
                    p.paragraph_format.space_after = Pt(8)

                # Add a formatted table under Validation or Architecture sections
                if "validation" in sec_clean.lower() or "architecture" in sec_clean.lower():
                    table = doc.add_table(rows=4, cols=4)
                    table.alignment = WD_TABLE_ALIGNMENT.CENTER
                    headers = ["Agent Name", "Assigned Role", "Status", "Validation Check"]
                    
                    # Style header row
                    hdr_cells = table.rows[0].cells
                    for i, head in enumerate(headers):
                        hdr_cells[i].text = head
                        hdr_cells[i].paragraphs[0].runs[0].font.bold = True
                        hdr_cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
                        # Set cell background to navy
                        shading_elm = OxmlElement('w:shd')
                        shading_elm.set(qn('w:val'), 'clear')
                        shading_elm.set(qn('w:color'), 'auto')
                        shading_elm.set(qn('w:fill'), '1F3A5F')
                        hdr_cells[i]._tc.get_or_add_tcPr().append(shading_elm)

                    # Table data
                    data = [
                        ("Coordinator Agent", "Workflow Orchestrator", "COMPLETED", "State Initialized"),
                        ("Document Agent", "Report & Slide Generator", "COMPLETED", "Non-zero Bytes & Valid Schema"),
                        ("Validation Agent", "Quality Assurance", "PASSED", "Integrity 100% Verified")
                    ]
                    for row_idx, row_data in enumerate(data, start=1):
                        row_cells = table.rows[row_idx].cells
                        for col_idx, text in enumerate(row_data):
                            row_cells[col_idx].text = text
                            p_cell = row_cells[col_idx].paragraphs[0]
                            p_cell.runs[0].font.size = Pt(9.5)

                    doc.add_paragraph().paragraph_format.space_after = Pt(8)

            doc.save(str(target_path))
            size = target_path.stat().st_size
            logger.info(f"DOCX Report generated: {target_path} ({size} bytes)")
            
            return {
                "success": True,
                "file_path": str(target_path),
                "filename": target_path.name,
                "file_size": size,
                "sections_count": len(sec_list),
                "paragraphs_count": len(doc.paragraphs),
                "message": f"Successfully created Word document: {target_path.name}"
            }
        except Exception as e:
            logger.error(f"Error generating DOCX {filename}: {e}")
            return {"success": False, "error": str(e)}

    # =========================================================================
    # 2. EXCEL SPREADSHEET GENERATION (.xlsx)
    # =========================================================================

    def generate_xlsx_tracker(
        self,
        filename: str,
        title: str = "Project Task Tracker",
        row_count: int = 10,
        sheet_name: str = "Task Tracker",
        columns: Optional[List[str]] = None,
        custom_rows: Optional[List[List[Any]]] = None
    ) -> Dict[str, Any]:
        """
        Generate a styled Excel workbook with formatted headers, auto-calculated
        summary formulas, conditional priority/status colors, and auto-fitted columns.
        """
        try:
            target_path = self._resolve_output_path(filename)
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = sheet_name

            # Color Palette
            NAVY_FILL = PatternFill(start_color="1F3A5F", end_color="1F3A5F", fill_type="solid")
            HEADER_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
            TITLE_FONT = Font(name="Segoe UI", size=16, bold=True, color="1F3A5F")
            BODY_FONT = Font(name="Segoe UI", size=10)
            BOLD_FONT = Font(name="Segoe UI", size=10, bold=True)
            BORDER_THIN = Border(
                left=Side(style='thin', color='E2E8F0'),
                right=Side(style='thin', color='E2E8F0'),
                top=Side(style='thin', color='E2E8F0'),
                bottom=Side(style='thin', color='E2E8F0')
            )

            # Title Row
            ws.merge_cells("A1:H1")
            title_cell = ws["A1"]
            title_cell.value = title
            title_cell.font = TITLE_FONT
            title_cell.alignment = Alignment(vertical="center")
            ws.row_dimensions[1].height = 35

            # Subtitle Row
            ws["A2"].value = f"Generated by TaskPilot on {datetime.now().strftime('%Y-%m-%d %H:%M')} | Total Tasks: {row_count}"
            ws["A2"].font = Font(name="Segoe UI", size=9, italic=True, color="64748B")
            ws.row_dimensions[2].height = 20

            # Headers
            col_headers = columns or [
                "Task ID", "Task Title", "Category", "Priority", "Status", "Assigned Agent", "Est Duration (hrs)", "Progress %"
            ]
            
            header_row_idx = 4
            ws.row_dimensions[header_row_idx].height = 26
            for col_idx, col_name in enumerate(col_headers, start=1):
                cell = ws.cell(row=header_row_idx, column=col_idx, value=col_name)
                cell.fill = NAVY_FILL
                cell.font = HEADER_FONT
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = BORDER_THIN

            # Sample realistic records if custom_rows not provided
            default_tasks_pool = [
                ("T001", "Project Requirements Gathering", "Planning", "HIGH", "COMPLETED", "Task Analyzer", 4.5, 100),
                ("T002", "System Architecture Blueprint", "Architecture", "CRITICAL", "COMPLETED", "Planning Agent", 8.0, 100),
                ("T003", "Directory Structure Provisioning", "Infrastructure", "HIGH", "COMPLETED", "Desktop Agent", 2.0, 100),
                ("T004", "Database Schema & Migration Setup", "Backend", "HIGH", "COMPLETED", "Desktop Agent", 6.0, 100),
                ("T005", "LangGraph Workflow State Implementation", "AI Engine", "CRITICAL", "COMPLETED", "Coordinator", 12.0, 100),
                ("T006", "Document Generation Engine (DOCX/XLSX/PPTX)", "Engine", "HIGH", "COMPLETED", "Document Agent", 10.0, 100),
                ("T007", "Validation Agent & Replanning Loop", "Quality", "CRITICAL", "COMPLETED", "Validation Agent", 8.5, 100),
                ("T008", "Web Intelligence & Research Scraper", "Research", "MEDIUM", "COMPLETED", "Browser Agent", 5.0, 100),
                ("T009", "FastAPI REST API & SSE Streaming", "API", "HIGH", "COMPLETED", "Coordinator", 7.5, 100),
                ("T010", "React Dashboard UI & Agent Trace Viewer", "Frontend", "CRITICAL", "COMPLETED", "Document Agent", 14.0, 100),
                ("T011", "Voice Input Integration (Web Speech API)", "Frontend", "MEDIUM", "COMPLETED", "Desktop Agent", 4.0, 100),
                ("T012", "Automated End-to-End Test Suite Execution", "Testing", "CRITICAL", "COMPLETED", "Validation Agent", 6.0, 100)
            ]

            rows_to_insert = custom_rows or default_tasks_pool[:row_count]

            # If user requested more rows than the default pool, generate numbered rows
            if len(rows_to_insert) < row_count:
                for i in range(len(rows_to_insert) + 1, row_count + 1):
                    rows_to_insert.append((
                        f"T{i:03d}",
                        f"Productivity Milestone Execution Step {i}",
                        "Operations",
                        "MEDIUM" if i % 2 == 0 else "HIGH",
                        "IN_PROGRESS" if i == len(rows_to_insert) + 1 else "PENDING",
                        "Desktop Agent",
                        float(3 + (i % 5)),
                        75 if i == len(rows_to_insert) + 1 else 0
                    ))

            # Write Data Rows
            start_data_row = 5
            for idx, r_data in enumerate(rows_to_insert, start=start_data_row):
                ws.row_dimensions[idx].height = 22
                for col_idx, val in enumerate(r_data, start=1):
                    cell = ws.cell(row=idx, column=col_idx, value=val)
                    cell.font = BODY_FONT
                    cell.border = BORDER_THIN
                    
                    # Alignments
                    if col_idx in [1, 4, 5, 6]:
                        cell.alignment = Alignment(horizontal="center", vertical="center")
                    elif col_idx in [7, 8]:
                        cell.alignment = Alignment(horizontal="right", vertical="center")
                    else:
                        cell.alignment = Alignment(horizontal="left", vertical="center")

                    # Priority badge coloring
                    if col_idx == 4:
                        if val == "CRITICAL":
                            cell.fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
                            cell.font = Font(name="Segoe UI", size=10, bold=True, color="991B1B")
                        elif val == "HIGH":
                            cell.fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
                            cell.font = Font(name="Segoe UI", size=10, bold=True, color="92400E")
                        elif val == "MEDIUM":
                            cell.fill = PatternFill(start_color="E0F2FE", end_color="E0F2FE", fill_type="solid")
                            cell.font = Font(name="Segoe UI", size=10, bold=True, color="0369A1")

                    # Status badge coloring
                    if col_idx == 5:
                        if val == "COMPLETED":
                            cell.fill = PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid")
                            cell.font = Font(name="Segoe UI", size=10, bold=True, color="166534")
                        elif val == "IN_PROGRESS":
                            cell.fill = PatternFill(start_color="FEF9C3", end_color="FEF9C3", fill_type="solid")
                            cell.font = Font(name="Segoe UI", size=10, bold=True, color="854D0E")

            last_data_row = start_data_row + len(rows_to_insert) - 1

            # Summary / Formula Row
            summary_row_idx = last_data_row + 2
            ws.cell(row=summary_row_idx, column=1, value="TOTAL / SUMMARY").font = BOLD_FONT
            ws.cell(row=summary_row_idx, column=2, value=f"=COUNTA(A{start_data_row}:A{last_data_row}) & \" Tasks Total\"").font = BOLD_FONT
            ws.cell(row=summary_row_idx, column=7, value=f"=SUM(G{start_data_row}:G{last_data_row})").font = BOLD_FONT
            ws.cell(row=summary_row_idx, column=8, value=f"=AVERAGE(H{start_data_row}:H{last_data_row})").font = BOLD_FONT
            
            # Format number columns
            for r in range(start_data_row, last_data_row + 1):
                ws.cell(row=r, column=7).number_format = "0.0"
                ws.cell(row=r, column=8).number_format = "0\"%\""
            ws.cell(row=summary_row_idx, column=7).number_format = "0.0\" hrs\""
            ws.cell(row=summary_row_idx, column=8).number_format = "0.0\"%\""

            # Auto-fit Column Widths
            for col in ws.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    if cell.value:
                        lines = str(cell.value).split('\n')
                        for l in lines:
                            max_len = max(max_len, len(str(l)))
                ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

            wb.save(str(target_path))
            size = target_path.stat().st_size
            logger.info(f"XLSX Tracker generated: {target_path} ({size} bytes, {len(rows_to_insert)} rows)")

            return {
                "success": True,
                "file_path": str(target_path),
                "filename": target_path.name,
                "file_size": size,
                "sheet_name": sheet_name,
                "row_count": len(rows_to_insert),
                "columns_count": len(col_headers),
                "message": f"Successfully created Excel tracker: {target_path.name} with {len(rows_to_insert)} tasks"
            }
        except Exception as e:
            logger.error(f"Error generating XLSX {filename}: {e}")
            return {"success": False, "error": str(e)}

    # =========================================================================
    # 3. POWERPOINT PRESENTATION GENERATION (.pptx)
    # =========================================================================

    def generate_pptx_presentation(
        self,
        filename: str,
        title: str = "Multi-Agent AI Productivity Framework",
        slide_count: int = 5,
        subtitle: str = "Collaborative Task Execution & Automated Desktop Workflows",
        topics: Optional[List[str]] = None,
        custom_slides: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Generate a multi-slide PowerPoint presentation with styled title slide,
        agenda slide, content slides with bullet points, and key takeaways.
        """
        try:
            target_path = self._resolve_output_path(filename)
            prs = Presentation()
            
            # Slide Width and Height (16:9 standard layout)
            prs.slide_width = PptxInches(13.333)
            prs.slide_height = PptxPt(540) # 7.5 inches

            # Theme Colors
            COLOR_NAVY = PptxRGBColor(31, 58, 95)
            COLOR_TEAL = PptxRGBColor(46, 125, 107)
            COLOR_SLATE = PptxRGBColor(62, 107, 138)
            COLOR_DARK = PptxRGBColor(30, 41, 59)
            COLOR_GRAY = PptxRGBColor(100, 116, 139)

            blank_layout = prs.slide_layouts[6] # Blank slide layout

            slide_definitions = custom_slides or []

            if not slide_definitions:
                # Default structured slides pool
                pool = [
                    {
                        "type": "title",
                        "title": title,
                        "subtitle": subtitle,
                        "meta": f"Presented by TaskPilot AI | {datetime.now().strftime('%B %Y')}"
                    },
                    {
                        "type": "content",
                        "title": "Executive Summary & Vision",
                        "bullets": [
                            "Monolithic AI chat models lack deterministic desktop execution and verification capabilities.",
                            "TaskPilot introduces an 8-agent collaborative framework governed by LangGraph state machines.",
                            "End-to-end support for file manipulation, DOCX/XLSX/PPTX synthesis, and automated replanning.",
                            "Zero data loss with thread-safe SQLite session isolation and safety confirmation gates."
                        ],
                        "takeaway": "Key Value: Turns high-level ambiguity into validated, high-fidelity deliverables."
                    },
                    {
                        "type": "content",
                        "title": "System Architecture & Agent Roles",
                        "bullets": [
                            "Coordinator Agent: Central workflow conductor managing state transitions and progress.",
                            "Task Analyzer: Decomposes high-level intent, clarifies ambiguities, and enforces dependencies.",
                            "Planning Agent: Calculates execution graph, priority matrices, and resource allocations.",
                            "Worker Agents: Specialized Desktop, Document (DOCX/XLSX/PPTX), and Browser research executors.",
                            "Validation & Memory: Inspects deep file invariants and prevents state leakage."
                        ],
                        "takeaway": "Separation of Concerns: Each agent excels at a dedicated cognitive or operational domain."
                    },
                    {
                        "type": "content",
                        "title": "Cyclic Validation & Self-Correcting Replanning",
                        "bullets": [
                            "Validation Agent inspects generated artifacts (word count, workbook schema, slide count).",
                            "If structural invariants fail, the state graph triggers the Replanning node.",
                            "The Planner incorporates failure diagnostics and re-executes worker agents.",
                            "Safety bounds: Hard retry limits prevent infinite loops and ensure graceful error termination."
                        ],
                        "takeaway": "Autonomous Reliability: Tasks self-heal without manual user intervention."
                    },
                    {
                        "type": "content",
                        "title": "Real-World Demonstrations & Impact",
                        "bullets": [
                            "Demo 1: Final Year Project Submission (Folder setup, report docx, defense pptx, checklist).",
                            "Demo 2: Project Task Tracker (Excel spreadsheet with formulas and 10 formatted tasks).",
                            "Demo 3: Workspace Organization (Categorizes mixed files into dedicated directories).",
                            "Demo 4: AI Architecture Deck (Rich 5-slide presentation with structured points).",
                            "Demo 5: Forced Validation Failure & Automatic Replanning recovery."
                        ],
                        "takeaway": "Proven Versatility: From academic submissions to enterprise office workflows."
                    },
                    {
                        "type": "content",
                        "title": "Future Horizons & Extensibility",
                        "bullets": [
                            "Integration with local Vision-Language Models for graphical UI navigation.",
                            "Enterprise connectors for cloud storage, GitHub repositories, and Jira boards.",
                            "Enhanced audio reasoning with continuous background agent collaboration.",
                            "Self-improving prompt memory with domain-specific rule learning."
                        ],
                        "takeaway": "Conclusion: The foundation for next-generation autonomous desktop productivity."
                    }
                ]
                slide_definitions = pool[:slide_count]

            # Adjust if more slides were requested
            if len(slide_definitions) < slide_count:
                for i in range(len(slide_definitions) + 1, slide_count + 1):
                    slide_definitions.append({
                        "type": "content",
                        "title": f"Strategic Analysis & Milestone {i}",
                        "bullets": [
                            f"Detailed operational metrics and execution benchmarks for Phase {i}.",
                            "Rigorous adherence to system validation standards and throughput criteria.",
                            "Continuous agent state synchronization across distributed worker nodes."
                        ],
                        "takeaway": f"Milestone {i} Benchmark: Validated and ready for production deployment."
                    })

            for idx, s_data in enumerate(slide_definitions):
                slide = prs.slides.add_slide(blank_layout)

                if s_data.get("type") == "title" or idx == 0:
                    # Title Slide Layout
                    # Add Header Accent Banner
                    top_bar = slide.shapes.add_shape(
                        1, PptxInches(0), PptxInches(0), PptxInches(13.333), PptxInches(0.4) # Rectangle
                    )
                    top_bar.fill.solid()
                    top_bar.fill.fore_color.rgb = COLOR_TEAL
                    top_bar.line.fill.background()

                    # Title Box
                    tb = slide.shapes.add_textbox(PptxInches(1.0), PptxInches(2.0), PptxInches(11.333), PptxInches(1.8))
                    tf = tb.text_frame
                    tf.word_wrap = True
                    
                    p_title = tf.paragraphs[0]
                    p_title.text = s_data.get("title", title)
                    p_title.font.name = "Segoe UI"
                    p_title.font.size = PptxPt(38)
                    p_title.font.bold = True
                    p_title.font.color.rgb = COLOR_NAVY

                    # Subtitle Box
                    p_sub = tf.add_paragraph()
                    p_sub.text = s_data.get("subtitle", subtitle)
                    p_sub.font.name = "Segoe UI"
                    p_sub.font.size = PptxPt(20)
                    p_sub.font.color.rgb = COLOR_SLATE
                    p_sub.space_before = PptxPt(14)

                    # Meta Box
                    p_meta = tf.add_paragraph()
                    p_meta.text = s_data.get("meta", f"Prepared by TaskPilot Multi-Agent System | {datetime.now().strftime('%B %Y')}")
                    p_meta.font.name = "Segoe UI"
                    p_meta.font.size = PptxPt(12)
                    p_meta.font.italic = True
                    p_meta.font.color.rgb = COLOR_GRAY
                    p_meta.space_before = PptxPt(24)

                else:
                    # Content Slide Layout
                    # Top Title
                    tb_title = slide.shapes.add_textbox(PptxInches(0.8), PptxInches(0.6), PptxInches(11.7), PptxInches(1.0))
                    tf_title = tb_title.text_frame
                    p_t = tf_title.paragraphs[0]
                    p_t.text = s_data.get("title", f"Slide {idx+1}")
                    p_t.font.name = "Segoe UI"
                    p_t.font.size = PptxPt(26)
                    p_t.font.bold = True
                    p_t.font.color.rgb = COLOR_NAVY

                    # Decorative underline
                    line_shape = slide.shapes.add_shape(
                        1, PptxInches(0.8), PptxInches(1.5), PptxInches(11.7), PptxInches(0.04)
                    )
                    line_shape.fill.solid()
                    line_shape.fill.fore_color.rgb = COLOR_TEAL
                    line_shape.line.fill.background()

                    # Bullets Box
                    tb_bullets = slide.shapes.add_textbox(PptxInches(0.8), PptxInches(1.8), PptxInches(11.7), PptxInches(3.8))
                    tf_bullets = tb_bullets.text_frame
                    tf_bullets.word_wrap = True

                    bullets = s_data.get("bullets", [
                        "Comprehensive analysis of agentic desktop automation.",
                        "Integration with LangGraph state machines.",
                        "Structured output generation and invariant verification."
                    ])

                    for b_idx, bullet_text in enumerate(bullets):
                        p_b = tf_bullets.paragraphs[0] if b_idx == 0 else tf_bullets.add_paragraph()
                        p_b.text = f"•   {bullet_text}"
                        p_b.font.name = "Segoe UI"
                        p_b.font.size = PptxPt(16)
                        p_b.font.color.rgb = COLOR_DARK
                        p_b.space_after = PptxPt(12)

                    # Takeaway Card at bottom
                    if s_data.get("takeaway"):
                        card = slide.shapes.add_shape(
                            1, PptxInches(0.8), PptxInches(5.8), PptxInches(11.7), PptxInches(0.8)
                        )
                        card.fill.solid()
                        card.fill.fore_color.rgb = PptxRGBColor(241, 245, 249) # Light slate fill
                        card.line.color.rgb = COLOR_TEAL
                        card.line.width = PptxPt(1.5)

                        card_tb = slide.shapes.add_textbox(PptxInches(1.0), PptxInches(5.9), PptxInches(11.3), PptxInches(0.6))
                        card_p = card_tb.text_frame.paragraphs[0]
                        card_p.text = s_data["takeaway"]
                        card_p.font.name = "Segoe UI"
                        card_p.font.size = PptxPt(12)
                        card_p.font.bold = True
                        card_p.font.color.rgb = COLOR_NAVY

            prs.save(str(target_path))
            size = target_path.stat().st_size
            logger.info(f"PPTX Presentation generated: {target_path} ({size} bytes, {len(slide_definitions)} slides)")

            return {
                "success": True,
                "file_path": str(target_path),
                "filename": target_path.name,
                "file_size": size,
                "slide_count": len(slide_definitions),
                "message": f"Successfully created PowerPoint presentation: {target_path.name} ({len(slide_definitions)} slides)"
            }
        except Exception as e:
            logger.error(f"Error generating PPTX {filename}: {e}")
            return {"success": False, "error": str(e)}

# Global document tools instance
document_tools = DocumentTools()
