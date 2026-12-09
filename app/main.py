import csv
import io
import os
import sqlite3
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from google import genai
from pypdf import PdfReader

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "logistics.db"
DOCS_DIR = BASE_DIR / "docs"
DOCS_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Schologamma & BUILD.exe Logistics Engine")
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            track TEXT NOT NULL,
            owner TEXT NOT NULL,
            status TEXT NOT NULL,
            budget_inr INTEGER DEFAULT 0,
            naac_tag TEXT DEFAULT 'Criterion 5 - Student Support'
        )
        """
    )
    count = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    if count == 0:
        seed_tasks = [
            (
                "Schologamma Forum Installation Anchoring Script",
                "Schologamma",
                "Mrunmayi Somalkar",
                "Done",
                1500,
                "Criterion 5 - Student Support",
            ),
            (
                "NAAC/NBA Event Attendance & Geo-Tagged Report",
                "Schologamma",
                "Joint Secretary",
                "Review",
                800,
                "Criterion 5 - Student Support",
            ),
            (
                "BUILD.exe 24-Hr Hackathon Venue & Power Backup",
                "BUILD.exe",
                "Operations Team",
                "In Progress",
                12000,
                "Criterion 3 - Innovation & Ecosystem",
            ),
            (
                "Sponsor Outreach & MoU Deck Verification",
                "BUILD.exe",
                "Content & PR",
                "Backlog",
                0,
                "Criterion 6 - Governance & Leadership",
            ),
        ]
        conn.executemany(
            "INSERT INTO tasks (title, track, owner, status, budget_inr, naac_tag) VALUES (?, ?, ?, ?, ?, ?)",
            seed_tasks,
        )
    conn.commit()
    conn.close()


init_db()


def read_all_docs_context() -> str:
    chunks = []
    for file_path in sorted(DOCS_DIR.glob("*")):
        if not file_path.is_file():
            continue
        suffix = file_path.suffix.lower()
        try:
            if suffix == ".pdf":
                reader = PdfReader(str(file_path))
                text = "\n".join(page.extract_text() or "" for page in reader.pages)
            elif suffix in {".txt", ".md", ".csv"}:
                text = file_path.read_text(encoding="utf-8", errors="ignore")
            else:
                continue
            if text.strip():
                chunks.append(f"--- FILE: {file_path.name} ---\n{text.strip()}")
        except Exception as exc:
            chunks.append(f"--- FILE: {file_path.name} (Read error: {exc}) ---")
    return "\n\n".join(chunks)


def render_dashboard(
    request: Request,
    view: str = "board",
    rag_answer: Optional[str] = None,
    rag_query: Optional[str] = None,
) -> HTMLResponse:
    conn = get_db()
    tasks = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    total_budget = conn.execute("SELECT COALESCE(SUM(budget_inr), 0) FROM tasks").fetchone()[0]
    conn.close()
    uploaded_docs = [f.name for f in sorted(DOCS_DIR.glob("*")) if f.is_file()]
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "tasks": tasks,
            "view": view,
            "total_budget": total_budget,
            "uploaded_docs": uploaded_docs,
            "rag_answer": rag_answer,
            "rag_query": rag_query,
        },
    )


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, view: str = "board"):
    return render_dashboard(request=request, view=view)


@app.post("/tasks")
def create_task(
    title: str = Form(...),
    track: str = Form("Schologamma"),
    owner: str = Form("Mrunmayi Somalkar"),
    status: str = Form("Backlog"),
    budget_inr: int = Form(0),
    naac_tag: str = Form("Criterion 5 - Student Support"),
):
    conn = get_db()
    conn.execute(
        "INSERT INTO tasks (title, track, owner, status, budget_inr, naac_tag) VALUES (?, ?, ?, ?, ?, ?)",
        (title.strip(), track, owner.strip() or "Unassigned", status, budget_inr, naac_tag),
    )
    conn.commit()
    conn.close()
    return RedirectResponse(url="/", status_code=303)


@app.post("/tasks/{task_id}/status")
def update_status(task_id: int, status: str = Form(...), view: str = Form("board")):
    conn = get_db()
    conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
    conn.commit()
    conn.close()
    return RedirectResponse(url=f"/?view={view}", status_code=303)


@app.get("/export/csv")
def export_csv():
    conn = get_db()
    rows = conn.execute(
        "SELECT id, title, track, owner, status, budget_inr, naac_tag FROM tasks ORDER BY id ASC"
    ).fetchall()
    conn.close()

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["ID", "Deliverable Title", "Track", "Owner", "Status", "Budget (INR)", "NAAC/NBA Criterion"])
    for r in rows:
        writer.writerow([r["id"], r["title"], r["track"], r["owner"], r["status"], r["budget_inr"], r["naac_tag"]])

    return Response(
        content=buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=jdcoem_logistics_naac_report.csv"},
    )


@app.post("/docs/upload")
async def upload_doc(file: UploadFile = File(...)):
    dest = DOCS_DIR / file.filename
    content = await file.read()
    dest.write_bytes(content)
    return RedirectResponse(url="/", status_code=303)


@app.post("/rag/ask", response_class=HTMLResponse)
def ask_rag(request: Request, query: str = Form(...)):
    load_dotenv(override=True)
    context = read_all_docs_context()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "YOUR_GEMINI_API_KEY_HERE":
        answer = "Set your GEMINI_API_KEY in .env to query uploaded circulars."
    elif not context.strip():
        answer = "No circulars or budget files uploaded yet. Upload a PDF/TXT/CSV circular first."
    else:
        try:
            client = genai.Client(api_key=api_key)
            prompt = (
                "You are the Departmental Logistics & NAAC/NBA Compliance Assistant for JDCOEM CSE (Schologamma & BUILD.exe). "
                "Answer strictly using the uploaded documents below. Cite the exact filename(s) in your answer.\n\n"
                f"DOCUMENTS:\n{context}\n\nQUESTION: {query}"
            )
            resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
            answer = resp.text
        except Exception as exc:
            answer = f"Gemini API Error: {exc}"

    return render_dashboard(request=request, view="board", rag_answer=answer, rag_query=query)