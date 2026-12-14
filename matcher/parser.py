"""
Reading resume / job-description files.

Supported inputs:
- .txt and .md  -> read as UTF-8 text (errors ignored, never crash)
- .pdf          -> text extracted with pypdf, page by page

If pypdf is not installed, PDF input raises a clear error telling the user
to either install the requirements or paste the text instead. Plain-text
input always works, so the tool is usable even with a minimal install.
"""

import io
import os


class UnsupportedFileError(ValueError):
    """Raised when a file type cannot be read by this tool."""


def _read_pdf_bytes(data):
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise UnsupportedFileError(
            "PDF support needs the 'pypdf' package. Run "
            "'pip install -r requirements.txt', or paste the resume "
            "text instead of uploading a PDF."
        ) from exc

    reader = PdfReader(io.BytesIO(data))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()


def extract_text_from_bytes(filename, data):
    """Extract text from raw file bytes, based on the file extension."""
    extension = os.path.splitext(filename or "")[1].lower()
    if extension in (".txt", ".md", ""):
        return data.decode("utf-8", errors="ignore").strip()
    if extension == ".pdf":
        return _read_pdf_bytes(data)
    raise UnsupportedFileError(
        f"Unsupported file type '{extension}'. Please use a .txt, .md or .pdf file."
    )


def read_file(path):
    """Read a resume / job-description file from disk and return its text."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File not found: {path}")
    with open(path, "rb") as handle:
        return extract_text_from_bytes(path, handle.read())
