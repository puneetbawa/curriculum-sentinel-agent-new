# Deploying CURRICULUM SENTINEL on Render

## Option A: Render Blueprint

The repository includes `render.yaml`.

1. Push the repository to GitHub.
2. Sign in to Render.
3. Select **New → Blueprint**.
4. Connect the GitHub repository.
5. Render detects `render.yaml`.
6. Enter `OPENAI_API_KEY` when prompted.
7. Apply the Blueprint.

## Option B: Manual Web Service

Create a new **Web Service** connected to the GitHub repository.

Use these settings:

| Setting | Value |
|---|---|
| Language | Python 3 |
| Build Command | `pip install -e .` |
| Start Command | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Health Check Path | `/health` |

Set these environment variables:

```text
APP_ENV=production
PYTHON_VERSION=3.11.11
ENABLE_LLM=true
OPENAI_MODEL=gpt-5-mini
OPENAI_API_KEY=<your-secret-key>
CHROMA_PATH=/tmp/chroma
```

## Git commands

```bash
git init
git add .
git commit -m "Initial CURRICULUM SENTINEL agent"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/curriculum-sentinel-agent.git
git push -u origin main
```

## Local verification before deployment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

On Windows activate the environment with:

```powershell
.venv\Scripts\activate
```

## Verify the deployed service

```bash
curl https://YOUR-SERVICE.onrender.com/health
```

Expected response:

```json
{"status":"ok","service":"CURRICULUM SENTINEL"}
```

API documentation:

```text
https://YOUR-SERVICE.onrender.com/docs
```

## Persistence warning

The default Blueprint stores Chroma data under `/tmp/chroma`. This is suitable for demonstrations but is not durable. For production, attach a Render persistent disk or replace Chroma with a managed database/vector store.
