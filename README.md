# Curriculum Verification Agent

A Streamlit application that treats an uploaded four-year programme booklet as the primary source of truth and performs:

- PDF, DOCX, TXT and CSV extraction
- Semester, course and credit detection
- Rule-based curriculum coverage checks
- Gap and improvement recommendations
- Optional OpenAI-enhanced review
- Downloadable Word and PDF reports
- Render deployment through `render.yaml`

## 1. Run locally

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install and run:

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 2. Upload to GitHub

Extract the ZIP, open the extracted project folder and upload all files and folders to a new GitHub repository.

## 3. Deploy on Render

Create a new Blueprint and connect the GitHub repository. Render reads `render.yaml`.

Manual configuration:

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port $PORT
```

## 4. Optional OpenAI integration

In Render, open **Environment** and add:

```text
OPENAI_API_KEY=your_secret_key
```

Never upload the real key to GitHub.

## Important limitation

The application provides automated screening, not final regulatory certification. Scanned PDFs require OCR or conversion to searchable PDF before upload.
