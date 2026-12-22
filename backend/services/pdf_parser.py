"""PDF validation and layout-aware text extraction utilities backed by PyMuPDF."""

from typing import List, Optional, Tuple

import fitz
from fastapi import HTTPException, UploadFile

MAX_PDF_BYTES = 5 * 1024 * 1024

TextBlock = Tuple[float, float, float, float, str]


def _find_column_gutter(narrow_blocks: List[TextBlock], page_width: float) -> Optional[float]:
    """
    Detect a vertical column gutter x-coordinate separating left and right columns.

    Tests candidate split positions at the right edge of narrow blocks within
    25%-70% of the page width, ensuring both sides contain vertically overlapping blocks
    without any narrow block crossing the gutter.
    """
    if len(narrow_blocks) < 4 or page_width <= 0:
        return None

    min_x = 0.25 * page_width
    max_x = 0.70 * page_width
    candidates = sorted({b[2] + 2.0 for b in narrow_blocks if min_x <= b[2] <= max_x})

    best_split: Optional[float] = None
    best_balance = -1

    for split_x in candidates:
        left = [b for b in narrow_blocks if b[2] <= split_x]
        right = [b for b in narrow_blocks if b[0] >= split_x - 2.0]
        crossing = [b for b in narrow_blocks if b[0] < split_x - 2.0 and b[2] > split_x]

        if crossing or len(left) < 2 or len(right) < 2:
            continue

        # Verify columns actually sit side-by-side vertically rather than stacked sections
        left_top, left_bottom = min(b[1] for b in left), max(b[3] for b in left)
        right_top, right_bottom = min(b[1] for b in right), max(b[3] for b in right)
        vertical_overlap = min(left_bottom, right_bottom) - max(left_top, right_top)
        if vertical_overlap <= 10.0:
            continue

        balance = min(len(left), len(right))
        if balance > best_balance:
            best_balance = balance
            best_split = split_x

    return best_split


def _extract_page_text_layout_aware(page: fitz.Page) -> str:
    """
    Extract text from a PDF page while preserving reading order across 1- and 2-column layouts.
    """
    raw_blocks = page.get_text("blocks") or []
    text_blocks: List[TextBlock] = [
        (float(b[0]), float(b[1]), float(b[2]), float(b[3]), str(b[4]).strip())
        for b in raw_blocks
        if len(b) >= 7 and b[6] == 0 and str(b[4]).strip()
    ]

    if not text_blocks:
        return page.get_text()

    page_width = float(page.rect.width) if page.rect else max(b[2] for b in text_blocks)
    spanning_threshold = 0.70 * page_width

    spanning_blocks = [b for b in text_blocks if (b[2] - b[0]) >= spanning_threshold]
    narrow_blocks = [b for b in text_blocks if (b[2] - b[0]) < spanning_threshold]

    split_x = _find_column_gutter(narrow_blocks, page_width)
    if split_x is None:
        ordered = sorted(text_blocks, key=lambda b: (round(b[1] / 4.0), b[0]))
        return "\n".join(b[4] for b in ordered)

    left_blocks = sorted([b for b in narrow_blocks if b[2] <= split_x], key=lambda b: (b[1], b[0]))
    right_blocks = sorted([b for b in narrow_blocks if b[0] >= split_x - 2.0], key=lambda b: (b[1], b[0]))

    col_top_y = min(b[1] for b in narrow_blocks)
    top_spanning = sorted([b for b in spanning_blocks if b[1] < col_top_y], key=lambda b: (b[1], b[0]))
    bottom_spanning = sorted([b for b in spanning_blocks if b[1] >= col_top_y], key=lambda b: (b[1], b[0]))

    ordered = top_spanning + left_blocks + right_blocks + bottom_spanning
    return "\n".join(b[4] for b in ordered)


def extract_resume_text(pdf_bytes: bytes) -> str:
    """Extract and concatenate readable text from an uploaded PDF byte payload."""
    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
        page_texts = [_extract_page_text_layout_aware(page) for page in document]
        document.close()

        text = "\n\n".join(t for t in page_texts if t.strip())
        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF.",
            )
        return text

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read this PDF file.",
        )


async def read_and_extract_pdf(resume: UploadFile) -> str:
    """Validate an uploaded PDF file (extension, size, non-empty) and extract its text."""
    if not resume.filename or not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF resume.")

    pdf_bytes = await resume.read()

    if len(pdf_bytes) > MAX_PDF_BYTES:
        raise HTTPException(status_code=400, detail="Resume must be smaller than 5 MB.")

    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    return extract_resume_text(pdf_bytes)
