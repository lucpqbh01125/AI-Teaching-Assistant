"""Text extraction utility for uploaded academic documents (PDF, DOCX, PPTX, TXT)."""

import logging
from pathlib import Path
from typing import Tuple

logger = logging.getLogger(__name__)

MAX_EXTRACTED_CHARS = 100_000


def extract_text_from_file(file_path: Path) -> Tuple[str, str | None]:
    """
    Extract plain text from a supported document on disk.
    Returns (extracted_text, error_message).
    """
    if not file_path.exists() or not file_path.is_file():
        return "", "File does not exist on server"

    ext = file_path.suffix.lower()
    try:
        if ext == ".txt":
            text = file_path.read_text(encoding="utf-8", errors="replace")
        elif ext == ".pdf":
            text = _extract_pdf(file_path)
        elif ext == ".docx":
            text = _extract_docx(file_path)
        elif ext == ".pptx":
            text = _extract_pptx(file_path)
        elif ext in {".png", ".jpg", ".jpeg", ".webp", ".xlsx"}:
            # Supported for storage/preview; metadata-only indexing when OCR/sheet parser is not configured
            text = f"[{ext.lstrip('.').upper()} file: {file_path.name}]"
        else:
            return "", f"Unsupported extraction format: {ext}"

        cleaned = "\n".join(line.strip() for line in text.splitlines() if line.strip())
        if len(cleaned) > MAX_EXTRACTED_CHARS:
            cleaned = cleaned[:MAX_EXTRACTED_CHARS]
        return cleaned, None
    except Exception as exc:
        logger.exception("Failed to extract text from %s", file_path)
        return "", str(exc)[:500]


def _extract_pdf(file_path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(file_path))
    parts = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        if page_text.strip():
            parts.append(page_text)
    return "\n\n".join(parts)


def _extract_docx(file_path: Path) -> str:
    from docx import Document as DocxDocument

    doc = DocxDocument(str(file_path))
    parts = [p.text for p in doc.paragraphs if p.text and p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)
    return "\n".join(parts)


def _extract_pptx(file_path: Path) -> str:
    from pptx import Presentation

    prs = Presentation(str(file_path))
    parts = []
    for idx, slide in enumerate(prs.slides, start=1):
        slide_lines = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text and shape.text.strip():
                slide_lines.append(shape.text.strip())
        if slide_lines:
            parts.append(f"[Slide {idx}]\n" + "\n".join(slide_lines))
    return "\n\n".join(parts)
