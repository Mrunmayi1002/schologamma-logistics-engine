# Schologamma & BUILD.exe Logistics Engine

Internal departmental forum & hackathon operations portal built for **JDCOEM CSE** (**Schologamma** & **BUILD.exe**), featuring dual **Kanban / Spreadsheet** tracking, live INR budget rollups, **NAAC/NBA Criterion tagging**, one-click CSV audit exports, and a document-grounded **Circular & NAAC/NBA RAG Vault** powered by Gemini.

## Architecture & Stack
- **Backend:** FastAPI + SQLite (pp/main.py)
- **Frontend:** Jinja2 dual Kanban/Spreadsheet dashboard (pp/templates/index.html)
- **AI / RAG:** Google GenAI SDK (gemini-3.5-flash-lite) with strict file-cited retrieval over docs/
- **Testing & CI:** Pytest suite (	ests/test_app.py) + GitHub Actions (.github/workflows/ci.yml)

## Local Setup
`ash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn jinja2 python-multipart python-dotenv pypdf google-genai pytest httpx
echo "GEMINI_API_KEY=your_api_key_here" > .env
uvicorn app.main:app --reload
