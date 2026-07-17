from io import BytesIO
from pathlib import Path
from typing import Any

import pandas as pd
from docx import Document
from pypdf import PdfReader


def _read_pdf(data: bytes) -> dict[str, Any]:
    reader = PdfReader(BytesIO(data))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return {"text": "\n".join(pages), "tables": []}


def _read_docx(data: bytes) -> dict[str, Any]:
    document = Document(BytesIO(data))
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
    tables = []
    for table in document.tables:
        rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
        if rows:
            tables.append(rows)
    table_text = "\n".join(" | ".join(row) for table in tables for row in table)
    return {"text": "\n".join(paragraphs + [table_text]), "tables": tables}


def _read_csv(data: bytes) -> dict[str, Any]:
    dataframe = pd.read_csv(BytesIO(data))
    return {
        "text": dataframe.to_csv(index=False),
        "tables": [dataframe.fillna("").astype(str).values.tolist()],
    }


def extract_document(uploaded_file) -> dict[str, Any]:
    filename = uploaded_file.name
    suffix = Path(filename).suffix.lower()
    data = uploaded_file.getvalue()

    if suffix == ".pdf":
        result = _read_pdf(data)
    elif suffix == ".docx":
        result = _read_docx(data)
    elif suffix == ".csv":
        result = _read_csv(data)
    elif suffix == ".txt":
        result = {"text": data.decode("utf-8", errors="replace"), "tables": []}
    else:
        raise ValueError("Unsupported file type.")

    if not result["text"].strip():
        raise ValueError(
            "No readable text was found. The PDF may be scanned; convert it to a searchable PDF first."
        )

    result["filename"] = filename
    return result
