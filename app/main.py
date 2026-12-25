"""API and pages for the MSP console. Run with: uvicorn app.main:app --reload"""

from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import data, detector, loop, report, scoring, simulator

app = FastAPI(title="meerkat-watch", version="0.2.0")
STATIC = Path(__file__).parent / "static"


class EmailIn(BaseModel):
    from_name: str = Field("", max_length=320)
    from_addr: str = Field("", max_length=320)
    subject: str = Field("", max_length=1000)
    body: str = Field("", max_length=100_000)
    spf: str = Field("unknown", max_length=20)
    dkim: str = Field("unknown", max_length=20)
    dmarc: str = Field("unknown", max_length=20)


class SimIn(BaseModel):
    employee_email: str
    difficulty: str = "medium"


def _client_or_404(cid):
    client = data.get_client(cid)
    if client is None:
        raise HTTPException(status_code=404, detail="unknown client")
    return client


def _summary(client):
    analyses = [detector.analyze(e, client) for e in client["inbox"]]
    emp = scoring.employee_scores(client["employees"], client["events"])
    avg_risk = round(sum(e["human_risk"] for e in emp) / len(emp)) if emp else 0
    dangerous = sum(1 for a in analyses if a["verdict"] == "dangerous")
    if dangerous or any(e["band"] == "high" for e in emp):
        band = "high"
    elif any(a["verdict"] == "suspicious" for a in analyses) or avg_risk >= 40:
        band = "medium"
    else:
        band = "low"
    return {
        "id": client["id"], "name": client["name"], "sector": client["sector"],
        "domain": client["domain"], "employees": len(client["employees"]),
        "scanned": len(analyses), "dangerous": dangerous,
        "suspicious": sum(1 for a in analyses if a["verdict"] == "suspicious"),
        "avg_human_risk": avg_risk, "band": band,
    }


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.get("/console")
def console():
    return FileResponse(STATIC / "console.html")


@app.get("/report")
def report_page():
    return FileResponse(STATIC / "report.html")


@app.get("/api/clients")
def clients():
    return {"clients": [_summary(c) for c in data.list_clients()]}


@app.get("/api/clients/{cid}/inbox")
def inbox(cid: str):
    client = _client_or_404(cid)
    return [{**e, "analysis": detector.analyze(e, client)} for e in client["inbox"]]


@app.get("/api/clients/{cid}/employees")
def employees(cid: str):
    client = _client_or_404(cid)
    return scoring.employee_scores(client["employees"], client["events"])


@app.get("/api/clients/{cid}/stats")
def stats(cid: str):
    return _summary(_client_or_404(cid))


@app.post("/api/clients/{cid}/analyze")
def analyze_one(cid: str, email: EmailIn):
    client = _client_or_404(cid)
    record = {
        "from_name": email.from_name, "from_addr": email.from_addr,
        "subject": email.subject, "body": email.body,
        "auth": {"spf": email.spf, "dkim": email.dkim, "dmarc": email.dmarc},
    }
    return detector.analyze(record, client)


@app.post("/api/clients/{cid}/simulate")
def simulate(cid: str, req: SimIn):
    client = _client_or_404(cid)
    persona = next((e for e in client["employees"] if e["email"] == req.employee_email), None)
    if persona is None:
        raise HTTPException(status_code=404, detail="unknown employee")
    return simulator.generate(persona, req.difficulty, client)


@app.get("/api/clients/{cid}/loop")
def self_improving_loop(cid: str, rounds: int = 5):
    client = _client_or_404(cid)
    return loop.run_loop(rounds=rounds, seed=client["loop_seed"])


@app.get("/api/clients/{cid}/report")
def compliance_report(cid: str):
    client = _client_or_404(cid)
    loop_result = loop.run_loop(rounds=5, seed=client["loop_seed"])
    return report.build(client, loop_result, date.today().strftime("%B %Y"))


# last, so the routes above win
app.mount("/", StaticFiles(directory=STATIC), name="static")
