"""Office format reader tests that generate fixtures at runtime."""

from __future__ import annotations

from pathlib import Path

import pytest

from hschunk import chunk_file, read_text
from hschunk.exceptions import ReaderError


@pytest.mark.integration
def test_pdf_with_reportlab_or_skip(tmp_path: Path) -> None:
    pytest.importorskip("pypdf")
    try:
        from reportlab.pdfgen import canvas
    except ImportError:
        pytest.skip("reportlab not installed; PDF generation skipped")

    path = tmp_path / "sample.pdf"
    c = canvas.Canvas(str(path))
    c.drawString(72, 720, "Hello HSChunk PDF")
    c.save()
    text = read_text(path)
    assert "HSChunk" in text
    chunks = chunk_file(path, chunk_size=40, chunk_overlap=5)
    assert chunks


@pytest.mark.integration
def test_docx(tmp_path: Path) -> None:
    pytest.importorskip("docx")
    from docx import Document

    path = tmp_path / "sample.docx"
    doc = Document()
    doc.add_heading("HSChunk", level=1)
    doc.add_paragraph("DOCX integration paragraph.")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "col1"
    table.rows[0].cells[1].text = "col2"
    doc.save(path)
    text = read_text(path)
    assert "HSChunk" in text
    assert "col1" in text


@pytest.mark.integration
def test_pptx(tmp_path: Path) -> None:
    pytest.importorskip("pptx")
    from pptx import Presentation

    path = tmp_path / "sample.pptx"
    prs = Presentation()
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)
    box = slide.shapes.add_textbox(0, 0, 3000000, 1000000)
    box.text_frame.text = "HSChunk Slide"
    prs.save(path)
    assert "HSChunk" in read_text(path)


@pytest.mark.integration
def test_xlsx_and_xlsm_flag(tmp_path: Path) -> None:
    pytest.importorskip("openpyxl")
    from openpyxl import Workbook

    path = tmp_path / "sample.xlsx"
    wb = Workbook()
    ws = wb.active
    assert ws is not None
    ws["A1"] = "HSChunk"
    ws["B1"] = "value"
    wb.save(path)
    text = read_text(path)
    assert "HSChunk" in text
    chunks = chunk_file(path, output="chunks")
    assert chunks[0].metadata.get("macros_executed") is False


@pytest.mark.integration
def test_rtf(tmp_path: Path) -> None:
    pytest.importorskip("striprtf")
    path = tmp_path / "sample.rtf"
    path.write_text(
        r"{\rtf1\ansi\deff0 {\fonttbl {\f0 Times New Roman;}} \f0\fs24 HSChunk RTF test.}",
        encoding="utf-8",
    )
    text = read_text(path)
    assert "HSChunk" in text


@pytest.mark.integration
def test_empty_docx_errors(tmp_path: Path) -> None:
    pytest.importorskip("docx")
    from docx import Document

    path = tmp_path / "empty.docx"
    Document().save(path)
    with pytest.raises(ReaderError):
        read_text(path)


@pytest.mark.integration
def test_odt(tmp_path: Path) -> None:
    pytest.importorskip("odf")
    from odf.opendocument import OpenDocumentText
    from odf.text import P

    path = tmp_path / "sample.odt"
    document = OpenDocumentText()
    document.text.addElement(P(text="HSChunk ODT test"))
    document.save(str(path))
    text = read_text(path)
    assert "HSChunk" in text
