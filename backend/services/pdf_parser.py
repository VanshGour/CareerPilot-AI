"""PDF validation and text extraction utilities backed by PyMuPDF."""

import fitz
from fastapi import HTTPException, UploadFile

MAX_PDF_BYTES = 5 * 1024 * 1024


def extract_resume_text(pdf_bytes: bytes) -> str:
    """Extract and concatenate readable text from an uploaded PDF byte payload."""
    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")
        text = ""
        for page in document:
            text += page.get_text()
        document.close()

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
