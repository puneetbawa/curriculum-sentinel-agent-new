# Architecture

## 1. Design goals

- Evidence-first analysis
- Deterministic checks for auditable rules
- LLM use limited to interpretation and recommendations
- Human approval for curriculum decisions
- Version comparison
- Modular agents and rules
- Institution-specific configuration

## 2. Components

### Document Parser

Reads PDF, DOCX, TXT, and Markdown. PDF text extraction works best for digitally generated files. Scanned files require an OCR extension.

### Structured Extractor

Converts booklet content into the canonical curriculum schema. In production, use a combination of:

1. section and table detection;
2. regular expressions for course codes and credits;
3. LLM structured extraction;
4. schema validation;
5. human correction interface.

### Evidence Store

Stores booklet chunks with:

- source filename;
- page number;
- section;
- chunk identifier;
- extracted text.

### Rule Engine

Runs deterministic validation rules. Each finding includes:

- rule identifier;
- severity;
- affected entity;
- explanation;
- recommendation;
- supporting evidence.

### Coordinator Agent

Combines rule findings, retrieved evidence, comparison output, and LLM-generated recommendations.

### Human Review Layer

Faculty or curriculum committee members accept, reject, edit, or defer recommendations.

## 3. Recommended production stack

- FastAPI API layer
- PostgreSQL for structured curriculum records
- Chroma or another vector store for evidence retrieval
- Object storage for booklets and reports
- Background task queue for large documents
- Role-based access control
- Audit log
- Versioned curriculum snapshots
- Monitoring and evaluation dashboard

## 4. Trust boundaries

The agent must never:

- alter an approved curriculum without authorisation;
- infer regulatory compliance without the applicable standard;
- hide uncertainty;
- cite evidence that does not support a finding;
- use confidential student or faculty data beyond the approved purpose.

## 5. Extension points

- NBA/NAAC/ABET policy packs
- AICTE model-curriculum comparison
- job-description skill extraction
- programme knowledge graph
- course similarity embeddings
- Bloom classifier
- rubric evaluator
- Board of Studies report generator
