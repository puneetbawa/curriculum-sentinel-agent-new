from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader


@dataclass
class PageText:
    page: int
    text: str


class UnsupportedDocumentError(ValueError):
    pass


def parse_document(filename: str, content: bytes) -> list[PageText]:
    suffix = Path(filename).suffix.lower()

    if suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        return [
            PageText(page=index + 1, text=(page.extract_text() or "").strip())
            for index, page in enumerate(reader.pages)
        ]

    if suffix == ".docx":
        document = Document(BytesIO(content))
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
        return [PageText(page=1, text=text.strip())]

    if suffix in {".txt", ".md"}:
        return [PageText(page=1, text=content.decode("utf-8", errors="replace"))]

    raise UnsupportedDocumentError(f"Unsupported file type: {suffix}")
