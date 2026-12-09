"""Text extraction utility for uploaded academic documents (PDF, DOCX, PPTX, TXT)."""

import logging
import zipfile
from pathlib import Path
from typing import Tuple

from docx import Document as DocxDocument
from pptx import Presentation
from pypdf import PdfReader

from core.constants import ERR_DOCUMENT_EXTRACTION_FAILED

logger = logging.getLogger(__name__)

MAX_EXTRACTED_CHARS = 100_000
MAX_TXT_READ_BYTES = 512 * 1024  # 512 KB read cap before char truncation
MAX_ARCHIVE_UNCOMPRESSED_BYTES = 50 * 1024 * 1024  # 50 MB ZIP-bomb guard
MAX_ARCHIVE_ENTRIES = 2000  # Entry count cap against tiny-file ZIP bombs
MAX_PDF_PAGES = 500
MAX_PPTX_SLIDES = 500


def _check_office_archive_bounds(file_path: Path) -> None:
    """Verify OOXML ZIP archive entry count and uncompressed size are within safe bounds."""
    with zipfile.ZipFile(file_path, "r") as zf:
        entries = zf.infolist()
        if len(entries) > MAX_ARCHIVE_ENTRIES:
            raise ValueError("Archive entry count exceeds safety limit")
        total_uncompressed = sum(info.file_size for info in entries)
        if total_uncompressed > MAX_ARCHIVE_UNCOMPRESSED_BYTES:
            raise ValueError("Archive uncompressed size exceeds safety limit")


def extract_text_from_file(file_path: Path) -> Tuple[str, str | None]:
    """
    Extract plain text from a supported document on disk.
    Returns (extracted_text, safe_error_message).
    """
    if not file_path.exists() or not file_path.is_file():
        return "", "File does not exist on server"

    ext = file_path.suffix.lower()
    try:
        if ext == ".txt":
            text = _extract_txt(file_path)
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
    except Exception:
        logger.exception("Failed to extract text from %s", file_path)
        return "", ERR_DOCUMENT_EXTRACTION_FAILED


def _extract_txt(file_path: Path) -> str:
    with open(file_path, "rb") as fh:
        raw = fh.read(MAX_TXT_READ_BYTES)
    return raw.decode("utf-8", errors="replace")


def _extract_pdf(file_path: Path) -> str:
    parts = []
    total_chars = 0
    with open(file_path, "rb") as fh:
        reader = PdfReader(fh)
        for idx, page in enumerate(reader.pages):
            if idx >= MAX_PDF_PAGES or total_chars >= MAX_EXTRACTED_CHARS:
                break
            page_text = (page.extract_text() or "").strip()
            if page_text:
                parts.append(page_text)
                total_chars += len(page_text) + 2
    return "\n\n".join(parts)


def _extract_docx(file_path: Path) -> str:
    _check_office_archive_bounds(file_path)
    doc = DocxDocument(str(file_path))
    parts = []
    total_chars = 0
    for paragraph in doc.paragraphs:
        if total_chars >= MAX_EXTRACTED_CHARS:
            break
        if paragraph.text and paragraph.text.strip():
            text = paragraph.text.strip()
            parts.append(text)
            total_chars += len(text) + 1
    for table in doc.tables:
        if total_chars >= MAX_EXTRACTED_CHARS:
            break
        for row in table.rows:
            if total_chars >= MAX_EXTRACTED_CHARS:
                break
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)
                total_chars += len(row_text) + 1
    return "\n".join(parts)


def _extract_pptx(file_path: Path) -> str:
    _check_office_archive_bounds(file_path)
    prs = Presentation(str(file_path))
    parts = []
    total_chars = 0
    for idx, slide in enumerate(prs.slides, start=1):
        if idx > MAX_PPTX_SLIDES or total_chars >= MAX_EXTRACTED_CHARS:
            break
        slide_lines = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text and shape.text.strip():
                slide_lines.append(shape.text.strip())
        if slide_lines:
            chunk = f"[Slide {idx}]\n" + "\n".join(slide_lines)
            parts.append(chunk)
            total_chars += len(chunk) + 2
    return "\n\n".join(parts)
