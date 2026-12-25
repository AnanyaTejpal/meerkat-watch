from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_landing_is_the_front_page():
    r = client.get("/")
    assert r.status_code == 200
    body = r.text
    assert "meerkat-watch" in body
    assert "console.html" in body
    assert "report.html?client=kesarwood" in body


def test_console_and_report_pages_serve():
    assert client.get("/console").status_code == 200
    assert "meerkat-watch console" in client.get("/console").text
    assert client.get("/report").status_code == 200


def test_portfolio_api_lists_all_clients():
    data = client.get("/api/clients").json()
    assert {c["id"] for c in data["clients"]} == {"kesarwood", "dantika", "hisaabdeep"}


def test_unknown_client_is_404():
    assert client.get("/api/clients/nope/inbox").status_code == 404


def test_pasted_internal_email_is_safe():
    r = client.post("/api/clients/kesarwood/analyze", json={
        "from_name": "Rajesh Malhotra", "from_addr": "rajesh.malhotra@kesarwood-logistics.in",
        "subject": "Lunch", "body": "Hi Kavita, lunch on Friday?"})
    assert r.json()["score"] == 0


def test_oversized_email_is_rejected():
    r = client.post("/api/clients/kesarwood/analyze", json={"body": "x" * 100_001})
    assert r.status_code == 422


def test_static_files_serve():
    for name in ("theme.css", "meerkats.js", "api.js", "console.html", "report.html"):
        assert client.get(f"/{name}").status_code == 200
