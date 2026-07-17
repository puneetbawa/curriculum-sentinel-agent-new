# CURRICULUM SENTINEL

**AI-powered programme curriculum analysis, verification, comparison, and improvement agent**

CURRICULUM SENTINEL analyses a complete four-year programme booklet and treats it as the primary institutional source of truth. It extracts programme and course information, checks structural and academic consistency, retrieves evidence from the booklet, compares curriculum versions, and generates review-ready recommendations.

## Core capabilities

- Parse PDF/DOCX programme booklets
- Extract programme structure, courses, credits, COs, POs, PSOs, units, assessments, and prerequisites
- Verify semester-wise credits and workload
- Detect duplicated course codes and overlapping course content
- Build and validate prerequisite chains
- Review Course Outcomes for measurable verbs and Bloom's Taxonomy alignment
- Audit CO-PO/PSO mappings
- Check assessment-to-outcome alignment
- Compare current and proposed curriculum versions
- Produce evidence-backed curriculum audit reports
- Keep a human curriculum committee as the final authority

## Architecture

```mermaid
flowchart LR
    A[Four-Year Programme Booklet] --> B[Document Parser]
    B --> C[Structured Extractor]
    C --> D[(Curriculum JSON / Database)]
    B --> E[(Evidence Vector Store)]
    D --> F[Deterministic Verification Engine]
    E --> G[RAG Evidence Retriever]
    F --> H[Coordinator Agent]
    G --> H
    H --> I[LLM Recommendation Layer]
    I --> J[Audit Report]
    H --> K[Human Academic Review]
```

## Repository structure

```text
curriculum-sentinel-agent/
├── app/
│   ├── agents/
│   ├── api/
│   ├── core/
│   ├── ingestion/
│   ├── models/
│   ├── prompts/
│   ├── reporting/
│   └── services/
├── config/
├── data/
├── docs/
├── examples/
├── tests/
├── .github/workflows/
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── pyproject.toml
└── README.md
```

## Quick start

### 1. Create the environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -e ".[dev]"
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Add an API key only when LLM-generated explanations are required. Core rule checks work without an LLM.

### 4. Start the API

```bash
uvicorn app.main:app --reload
```

Open:

- API documentation: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`

### 5. Analyse a structured curriculum

```bash
curl -X POST "http://localhost:8000/api/v1/analyse" \
  -H "Content-Type: application/json" \
  --data @examples/sample_curriculum.json
```

### 6. Upload a booklet

```bash
curl -X POST "http://localhost:8000/api/v1/booklets/ingest" \
  -F "file=@data/raw/programme_booklet.pdf"
```

## Important design principle

The booklet is the **institutional source of truth**, but not automatically proof of academic quality. The agent distinguishes:

1. **Booklet fact** — directly stated in the source.
2. **Rule finding** — produced by a deterministic check.
3. **Inference** — generated from the available evidence.
4. **Recommendation** — proposed for human consideration.

Every major finding should include evidence references.

## Sample request

```json
{
  "programme": {
    "name": "B.Tech Computer Science and Engineering",
    "duration_years": 4,
    "total_credits": 160
  },
  "semesters": [
    {
      "number": 1,
      "courses": [
        {
          "code": "CSE101",
          "title": "Programming Fundamentals",
          "credits": 4,
          "course_outcomes": [
            {
              "code": "CO1",
              "statement": "Apply programming constructs to solve elementary problems",
              "bloom_level": "Apply"
            }
          ]
        }
      ]
    }
  ]
}
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Service health |
| POST | `/api/v1/analyse` | Run programme verification |
| POST | `/api/v1/compare` | Compare two curriculum versions |
| POST | `/api/v1/booklets/ingest` | Extract text and evidence chunks |
| POST | `/api/v1/query` | Ask evidence-grounded questions |

## Verification modules

- `CreditRule`
- `CourseCodeUniquenessRule`
- `OutcomeVerbRule`
- `PrerequisiteRule`
- `AssessmentCoverageRule`
- `MappingEvidenceRule`
- `SemesterBalanceRule`
- `ContentDuplicationRule`

## Governance

This system is decision support, not an autonomous approving authority. High-impact conclusions should be reviewed by faculty, programme coordinators, Boards of Studies, IQAC, and relevant statutory bodies.

## Licence

MIT. Replace with the institution's preferred licence before publication.


## Deploy on Render

The repository includes a Render Blueprint (`render.yaml`).

```bash
git init
git add .
git commit -m "Initial CURRICULUM SENTINEL agent"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/curriculum-sentinel-agent.git
git push -u origin main
```

In Render, select **New → Blueprint**, connect the GitHub repository, and enter the `OPENAI_API_KEY` secret when prompted.

Manual Render settings:

```text
Build Command: pip install -e .
Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
Health Check Path: /health
```

See `docs/RENDER_DEPLOYMENT.md` for complete instructions.
