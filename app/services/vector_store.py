import chromadb

from app.core.config import settings
from app.ingestion.chunker import EvidenceChunk


class EvidenceStore:
    def __init__(self) -> None:
        self.client = chromadb.PersistentClient(path=settings.chroma_path)
        self.collection = self.client.get_or_create_collection(
            name="curriculum_evidence",
            metadata={"description": "Programme booklet evidence"},
        )

    def add(self, chunks: list[EvidenceChunk]) -> None:
        if not chunks:
            return
        self.collection.upsert(
            ids=[chunk.id for chunk in chunks],
            documents=[chunk.text for chunk in chunks],
            metadatas=[
                {"source_file": chunk.source_file, "page": chunk.page}
                for chunk in chunks
            ],
        )

    def query(self, question: str, n_results: int = 5) -> list[dict]:
        result = self.collection.query(query_texts=[question], n_results=n_results)
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        ids = result.get("ids", [[]])[0]

        return [
            {"chunk_id": chunk_id, "text": text, **metadata}
            for chunk_id, text, metadata in zip(ids, documents, metadatas)
        ]
