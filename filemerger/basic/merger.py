"""Merger module — merge PDF files and Word (.docx) documents.

Supports two formats:
- PDF     -> uses pypdf (PdfWriter)
- Word    -> uses python-docx (merges body elements into one document)
"""
import os
from pypdf import PdfReader, PdfWriter


SUPPORTED_PDF = (".pdf",)
SUPPORTED_WORD = (".docx",)


class MergeError(Exception):
    pass


def merge_pdf(files, output):
    """Merge a list of PDF files into one PDF."""
    files = _validate_files(files, SUPPORTED_PDF)
    writer = PdfWriter()
    for path in files:
        reader = PdfReader(path)
        for page in reader.pages:
            writer.add_page(page)
    with open(output, "wb") as fh:
        writer.write(fh)
    return output


def merge_word(files, output):
    """Merge a list of .docx files into one Word document."""
    from docx import Document

    files = _validate_files(files, SUPPORTED_WORD)
    merged = Document(files[0])
    for path in files[1:]:
        doc = Document(path)
        for element in list(doc.element.body):
            # skip the trailing section properties (sectPr) of each source
            if element.tag.endswith("}sectPr"):
                continue
            merged.element.body.append(element)
    merged.save(output)
    return output


def merge(files, output):
    """Auto-detect format from the first file's extension."""
    if not files:
        raise MergeError("No files provided.")
    ext = os.path.splitext(files[0])[1].lower()
    if ext in SUPPORTED_PDF:
        return merge_pdf(files, output)
    if ext in SUPPORTED_WORD:
        return merge_word(files, output)
    raise MergeError(
        f"Unsupported format '{ext}'. Supported: {SUPPORTED_PDF + SUPPORTED_WORD}"
    )


def _validate_files(files, extensions):
    cleaned = []
    for path in files:
        if not os.path.isfile(path):
            raise MergeError(f"File not found: {path}")
        ext = os.path.splitext(path)[1].lower()
        if ext not in extensions:
            raise MergeError(f"Wrong type '{ext}' for this operation: {path}")
        cleaned.append(path)
    if len(cleaned) < 2:
        raise MergeError("You need at least two files to merge.")
    return cleaned


if __name__ == "__main__":
    print("This module is meant to be imported by the app.")