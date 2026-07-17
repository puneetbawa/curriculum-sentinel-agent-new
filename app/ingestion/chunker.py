from dataclasses import dataclass

from app.ingestion.document_parser import PageText


@dataclass
class EvidenceChunk:
    id: str
    source_file: str
    page: int
    text: str


def chunk_pages(
    pages: list[PageText],
    source_file: str,
    chunk_size: int = 1200,
    overlap: int = 150,
) -> list[EvidenceChunk]:
    chunks: list[EvidenceChunk] = []

    for page in pages:
        text = " ".join(page.text.split())
        start = 0
        index = 0
        while start < len(text):
            end = min(len(text), start + chunk_size)
            chunk = text[start:end]
            chunks.append(
                EvidenceChunk(
                    id=f"{source_file}-p{page.page}-c{index}",
                    source_file=source_file,
                    page=page.page,
                    text=chunk,
                )
            )
            if end >= len(text):
                break
            start = max(0, end - overlap)
            index += 1

    return chunks
