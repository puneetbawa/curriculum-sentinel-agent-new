from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.agents.comparison import ComparisonReport, compare_curricula
from app.agents.coordinator import CurriculumCoordinator
from app.ingestion.chunker import chunk_pages
from app.ingestion.document_parser import UnsupportedDocumentError, parse_document
from app.models.curriculum import Curriculum
from app.models.findings import AnalysisReport
from app.services.vector_store import EvidenceStore

router = APIRouter()
coordinator = CurriculumCoordinator()


class ComparisonRequest(BaseModel):
    old: Curriculum
    new: Curriculum


class QueryRequest(BaseModel):
    question: str = Field(min_length=3)
    n_results: int = Field(default=5, ge=1, le=20)


@router.post("/analyse", response_model=AnalysisReport)
def analyse_curriculum(curriculum: Curriculum) -> AnalysisReport:
    return coordinator.analyse(curriculum)


@router.post("/compare", response_model=ComparisonReport)
def compare_curriculum_versions(request: ComparisonRequest) -> ComparisonReport:
    return compare_curricula(request.old, request.new)


@router.post("/booklets/ingest")
async def ingest_booklet(file: UploadFile = File(...)) -> dict:
    content = await file.read()
    try:
        pages = parse_document(file.filename or "booklet", content)
    except UnsupportedDocumentError as exc:
        raise HTTPException(status_code=415, detail=str(exc)) from exc

    chunks = chunk_pages(pages, source_file=file.filename or "booklet")
    EvidenceStore().add(chunks)
    return {
        "filename": file.filename,
        "pages": len(pages),
        "chunks": len(chunks),
        "status": "indexed",
    }


@router.post("/query")
def query_booklet(request: QueryRequest) -> dict:
    evidence = EvidenceStore().query(request.question, request.n_results)
    return {"question": request.question, "evidence": evidence}
