"""PDF validation and layout-aware text extraction utilities backed by PyMuPDF."""

from typing import List, Optional, Tuple

import fitz
from fastapi import HTTPException, UploadFile

MAX_PDF_BYTES = 5 * 1024 * 1024

TextBlock = Tuple[float, float, float, float, str]


def _detect_two_column_split(
    text_blocks: List[TextBlock], page_width: float
) -> Optional[Tuple[float, float, float]]:
    """
    Detect a side-by-side two-column body split `(split_x, col_top, col_bottom)`.

    Allows spanning headers above `col_top` or footers below `col_bottom` even when
    a header spans less than the full page width, while rejecting candidate splits
    if any block crosses the gutter inside the vertical column band.
    """
    if len(text_blocks) < 4 or page_width <= 0:
        return None

    min_x = 0.12 * page_width
    max_x = 0.72 * page_width
    candidates = sorted({b[2] + 2.0 for b in text_blocks if min_x <= (b[2] + 2.0) <= max_x})

    best_result: Optional[Tuple[float, float, float]] = None
    best_balance = -1

    for split_x in candidates:
        left = [b for b in text_blocks if b[2] <= split_x]
        right = [b for b in text_blocks if b[0] >= split_x - 2.0]
        if len(left) < 2 or len(right) < 2:
            continue

        left_top, left_bottom = min(b[1] for b in left), max(b[3] for b in left)
        right_top, right_bottom = min(b[1] for b in right), max(b[3] for b in right)
        col_top = max(left_top, right_top)
        col_bottom = min(left_bottom, right_bottom)
        if (col_bottom - col_top) <= 25.0:
            continue

        # Only consider blocks inside the vertical column band as column vs crossing blocks
        band_left = [b for b in left if b[3] > col_top - 4.0 and b[1] < col_bottom + 4.0]
        band_right = [b for b in right if b[3] > col_top - 4.0 and b[1] < col_bottom + 4.0]
        band_crossing = [
            b for b in text_blocks
            if b[0] < split_x - 2.0 and b[2] > split_x
            and b[3] > col_top + 4.0 and b[1] < col_bottom - 4.0
        ]

        if band_crossing or len(band_left) < 2 or len(band_right) < 2:
            continue

        # Require both columns to have meaningful width and content (avoid right-aligned dates)
        if max(b[2] - b[0] for b in band_left) < 0.12 * page_width or max(b[2] - b[0] for b in band_right) < 0.18 * page_width:
            continue
        if sum(len(b[4]) for b in band_left) < 25 or sum(len(b[4]) for b in band_right) < 40:
            continue

        balance = min(len(band_left), len(band_right))
        if balance > best_balance:
            best_balance = balance
            best_result = (split_x, col_top, col_bottom)

    return best_result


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
    split = _detect_two_column_split(text_blocks, page_width)

    if split is None:
        ordered = sorted(text_blocks, key=lambda b: (round(b[1] / 4.0), b[0]))
        return "\n".join(b[4] for b in ordered)

    split_x, col_top, col_bottom = split

    top_blocks = sorted(
        [b for b in text_blocks if b[3] <= col_top + 2.0 and b[0] < split_x - 2.0 and b[2] > split_x],
        key=lambda b: (b[1], b[0]),
    )
    bottom_blocks = sorted(
        [b for b in text_blocks if b[1] >= col_bottom - 2.0 and b[0] < split_x - 2.0 and b[2] > split_x],
        key=lambda b: (b[1], b[0]),
    )

    used = set(top_blocks) | set(bottom_blocks)
    body_blocks = [b for b in text_blocks if b not in used]

    left_blocks = sorted([b for b in body_blocks if b[2] <= split_x], key=lambda b: (b[1], b[0]))
    right_blocks = sorted([b for b in body_blocks if b[0] >= split_x - 2.0], key=lambda b: (b[1], b[0]))

    ordered = top_blocks + left_blocks + right_blocks + bottom_blocks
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
