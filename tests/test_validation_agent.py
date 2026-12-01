"""
Tests for Validation Agent invariant and schema checks.
"""
import pytest
from backend.agents.validation_agent import validation_agent
from backend.tools.validation_tools import validation_tools
from backend.tools.document_tools import document_tools

def test_docx_validation():
    # Generate valid docx
    document_tools.generate_docx_report("Val_Test_Doc.docx", "Valid Title")
    
    # Validate valid
    val_res = validation_tools.validate_docx("Val_Test_Doc.docx", min_paragraphs=3)
    assert val_res["valid"] is True
    assert val_res["metrics"]["word_count"] > 30

    # Validate non-existent
    val_missing = validation_tools.validate_docx("Non_Existent_File.docx")
    assert val_missing["valid"] is False

def test_xlsx_validation():
    # Generate valid xlsx with 10 rows
    document_tools.generate_xlsx_tracker("Val_Test_Tracker.xlsx", row_count=10)
    
    # Validate valid
    val_res = validation_tools.validate_xlsx("Val_Test_Tracker.xlsx", expected_min_rows=10)
    assert val_res["valid"] is True

    # Validate with excessively high row requirement
    val_high = validation_tools.validate_xlsx("Val_Test_Tracker.xlsx", expected_min_rows=50)
    assert val_high["valid"] is False

def test_pptx_validation():
    # Generate valid 5 slides pptx
    document_tools.generate_pptx_presentation("Val_Test_Deck.pptx", slide_count=5)
    
    # Validate valid
    val_res = validation_tools.validate_pptx("Val_Test_Deck.pptx", expected_slide_count=5)
    assert val_res["valid"] is True

    # Validate mismatch slide count
    val_mismatch = validation_tools.validate_pptx("Val_Test_Deck.pptx", expected_slide_count=8)
    assert val_mismatch["valid"] is False
