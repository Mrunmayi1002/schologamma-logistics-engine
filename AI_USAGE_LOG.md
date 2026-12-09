# AI Usage & Engineering Log (Annexure A)

## Entry 01 — Project Scaffolding & Architecture Setup (2026-12-07)
- **Tool Used:** Gemini
- **Prompt / Intent:** Design a FastAPI + SQLite + Jinja2 departmental logistics and hackathon operations engine for JDCOEM CSE (Schologamma & BUILD.exe) with NAAC/NBA alignment.
- **Output Accepted:** Modular folder layout (pp/, docs/, 	ests/, .github/workflows/), SQLite schema for tasks and INR budgets, and .gitignore rules.
- **Human Verification:** Initialized local Git repository, configured Python virtual environment, and verified directory hygiene.

## Entry 02 — Full-Stack Kanban/Sheet Engine & Gemini RAG Vault (2026-12-08)
- **Tool Used:** Gemini
- **Prompt / Intent:** Implement FastAPI backend (pp/main.py) with SQLite persistence, dual Kanban/Spreadsheet Jinja2 UI (pp/templates/index.html), and document-grounded RAG over docs/ using google-genai.
- **Output Accepted:** Modular CRUD routes (/tasks, /tasks/{id}/status), live INR budget rollup, exception-safe RAG endpoint (gemini-3.5-flash-lite), and strict source-cited prompting.
- **Human Verification:** Sanitized pp/ directory paths, verified live server rendering at 127.0.0.1:8000, and authored sample JDCOEM NAAC/budget circular (docs/jdcoem_naac_circular_2026.txt).

## Entry 03 — Automated Testing & GitHub Actions CI Pipeline (2026-12-09)
- **Tool Used:** Gemini
- **Prompt / Intent:** Add pytest integration tests (	ests/test_app.py) and GitHub Actions workflow (.github/workflows/ci.yml) for Annexure A CI/CD compliance.
- **Output Accepted:** Four FastAPI TestClient tests covering dashboard rendering, spreadsheet view, task creation, and monkeypatched offline RAG endpoint verification, plus Ubuntu Python 3.11 CI workflow.
- **Human Verification:** Added pp/__init__.py, installed python-dotenv, verified 4 passed locally via python -m pytest -v, and ensured .env and logistics.db remain excluded via .gitignore.
