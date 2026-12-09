from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_dashboard_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "Schologamma & BUILD.exe Logistics Engine" in response.text


def test_spreadsheet_view_loads():
    response = client.get("/?view=sheet")
    assert response.status_code == 200
    assert "NAAC/NBA Tag" in response.text


def test_create_and_update_task():
    create_resp = client.post(
        "/tasks",
        data={
            "title": "Pytest CI Verification Task",
            "track": "Schologamma",
            "owner": "Mrunmayi Somalkar",
            "status": "Backlog",
            "budget_inr": "500",
            "naac_tag": "Criterion 5 - Student Support",
        },
        follow_redirects=False,
    )
    assert create_resp.status_code == 303

    board_resp = client.get("/")
    assert "Pytest CI Verification Task" in board_resp.text


def test_rag_empty_or_indexed_query(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    resp = client.post("/rag/ask", data={"query": "What is the invoice approval limit?"})
    assert resp.status_code == 200
    assert "Circular & NAAC/NBA RAG Vault" in resp.text

def test_export_csv():
    resp = client.get("/export/csv")
    assert resp.status_code == 200
    assert "text/csv" in resp.headers["content-type"]
    assert "NAAC/NBA Criterion" in resp.text