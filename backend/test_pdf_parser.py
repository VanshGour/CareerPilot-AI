"""Unit tests for layout-aware single- and multi-column PDF resume text extraction."""

import fitz

from services.pdf_parser import extract_resume_text


def _build_two_column_pdf() -> bytes:
    """Create an in-memory two-column resume PDF with a full-width header and 35/65 split body."""
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)

    # Full-width top header
    page.insert_textbox(
        fitz.Rect(36, 30, 560, 75),
        "VANSH GOUR\nSoftware Engineer | vanshgour52@gmail.com | github.com/VanshGour",
        fontsize=12,
    )

    # Left sidebar column (x: 36..195)
    page.insert_textbox(fitz.Rect(36, 100, 195, 160), "SKILLS\nJava, Python, SQL", fontsize=10)
    page.insert_textbox(fitz.Rect(36, 180, 195, 250), "EDUCATION\nB.Tech Data Science\nCGPA 7.95", fontsize=10)

    # Right main column (x: 225..560) placed at identical Y coordinates
    page.insert_textbox(
        fitz.Rect(225, 100, 560, 160),
        "EXPERIENCE\nBackend Intern at TechCorp handling distributed caching.",
        fontsize=10,
    )
    page.insert_textbox(
        fitz.Rect(225, 180, 560, 260),
        "PROJECTS\nSpeedLink URL Shortener sustaining 3000 req/s.",
        fontsize=10,
    )

    pdf_bytes = doc.write()
    doc.close()
    return pdf_bytes


def _build_single_column_pdf() -> bytes:
    """Create a standard single-column resume PDF."""
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    page.insert_textbox(fitz.Rect(40, 40, 550, 80), "ALEX MORGAN\nalex@example.com", fontsize=12)
    page.insert_textbox(fitz.Rect(40, 100, 550, 150), "SUMMARY\nFull-stack engineer.", fontsize=10)
    page.insert_textbox(fitz.Rect(40, 170, 550, 220), "SKILLS\nPython, FastAPI, React, PostgreSQL", fontsize=10)
    pdf_bytes = doc.write()
    doc.close()
    return pdf_bytes


def test_two_column_reading_order_keeps_columns_separate():
    """Verify left column blocks precede right column blocks without horizontal interleaving."""
    pdf_bytes = _build_two_column_pdf()
    text = extract_resume_text(pdf_bytes)

    header_idx = text.index("VANSH GOUR")
    skills_idx = text.index("SKILLS")
    edu_idx = text.index("EDUCATION")
    exp_idx = text.index("EXPERIENCE")
    proj_idx = text.index("PROJECTS")

    assert header_idx < skills_idx < edu_idx < exp_idx < proj_idx, (
        f"Expected header -> left column -> right column order, got:\n{text}"
    )


def test_single_column_reading_order():
    """Verify standard top-to-bottom order on single-column resumes."""
    pdf_bytes = _build_single_column_pdf()
    text = extract_resume_text(pdf_bytes)

    assert text.index("ALEX MORGAN") < text.index("SUMMARY") < text.index("SKILLS")


def test_single_column_with_right_dates_preserves_row_order():
    """Verify right-aligned dates on a single-column resume are not treated as a separate column."""
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    page.insert_textbox(fitz.Rect(40, 60, 320, 90), "B.Tech Data Science, IPS Academy", fontsize=10)
    page.insert_textbox(fitz.Rect(480, 60, 560, 90), "2023 - 2027", fontsize=10)
    page.insert_textbox(fitz.Rect(40, 120, 320, 150), "Backend Intern, TechCorp", fontsize=10)
    page.insert_textbox(fitz.Rect(480, 120, 560, 150), "May 2026", fontsize=10)
    pdf_bytes = doc.write()
    doc.close()

    text = extract_resume_text(pdf_bytes)
    assert text.index("2023 - 2027") < text.index("Backend Intern") < text.index("May 2026")


if __name__ == "__main__":
    test_two_column_reading_order_keeps_columns_separate()
    test_single_column_reading_order()
    test_single_column_with_right_dates_preserves_row_order()
    print("All multi-column and single-column PDF parsing tests passed!")
