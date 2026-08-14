"""Merger module — merge PDF files and Word (.docx) documents (used by the GUI).

- PDF     -> pypdf (PdfWriter)
- Word    -> python-docx (merges body elements into one document)
"""
import os
from pypdf import PdfReader, PdfWriter


SUPPORTED_PDF = (".pdf",)
SUPPORTED_WORD = (".docx",)


class MergeError(Exception):
    pass


def merge_pdf(files, output):
    writer = PdfWriter()
    for path in files:
        reader = PdfReader(path)
        for page in reader.pages:
            writer.add_page(page)
    with open(output, "wb") as fh:
        writer.write(fh)
    return output


def merge_word(files, output):
    from docx import Document

    merged = Document(files[0])
    for path in files[1:]:
        doc = Document(path)
        for element in list(doc.element.body):
            if element.tag.endswith("}sectPr"):
                continue
            merged.element.body.append(element)
    merged.save(output)
    return output


def merge(files, output):
    if not files:
        raise MergeError("No files selected.")
    ext = os.path.splitext(files[0])[1].lower()
    if ext in SUPPORTED_PDF:
        return merge_pdf(files, output)
    if ext in SUPPORTED_WORD:
        return merge_word(files, output)
    raise MergeError(f"Unsupported format '{ext}'. Only PDF and .docx are supported.")


def detect_format(files):
    if not files:
        return None
    ext = os.path.splitext(files[0])[1].lower()
    if ext in SUPPORTED_PDF:
        return "pdf"
    if ext in SUPPORTED_WORD:
        return "word"
    return None
