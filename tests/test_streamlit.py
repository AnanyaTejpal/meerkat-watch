from pathlib import Path

from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

import streamlit_app
from app.main import app

http = TestClient(app)


def test_page_runs_without_errors():
    script = Path(streamlit_app.__file__)
    assert not AppTest.from_file(str(script), default_timeout=30).run().exception


def test_answers_match_the_http_api():
    assert streamlit_app.answer("")["data"] == http.get("/api/clients").json()
    for action in ("inbox", "employees", "stats", "loop", "report"):
        path = f"/dantika/{action}"
        assert streamlit_app.answer(path) == {
            "status": 200, "data": http.get("/api/clients" + path).json()}
    email = {"subject": "KYC", "body": "Share the OTP immediately"}
    assert (streamlit_app.answer("/dantika/analyze", email)["data"]
            == http.post("/api/clients/dantika/analyze", json=email).json())


def test_bad_requests_get_an_error_status():
    assert streamlit_app.answer("/nope/inbox")["status"] == 404
    assert streamlit_app.answer("/dantika/nope")["status"] == 404
    assert streamlit_app.answer("/dantika/analyze", {"body": "x" * 100_001})["status"] == 422
    assert streamlit_app.answer("/dantika/simulate", {})["status"] == 422
