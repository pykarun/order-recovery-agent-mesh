from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.data import CASES
from backend.models import ApprovalRequest, CaseRun
from backend.orchestrator import CaseOrchestrator

app = FastAPI(title="Order Recovery Agent Mesh", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_runs: dict[str, CaseRun] = {}


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "timestamp": datetime.now(UTC).isoformat()}


@app.get("/api/cases")
def list_cases() -> list[dict[str, object]]:
    return [case.model_dump() for case in CASES.values()]


@app.post("/api/cases/{case_id}/run", response_model=CaseRun)
def run_case(case_id: str) -> CaseRun:
    case = CASES.get(case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    result = CaseOrchestrator().run(case)
    _runs[case_id] = result
    return result


@app.post("/api/cases/{case_id}/approval")
def approve_case(case_id: str, request: ApprovalRequest) -> dict[str, object]:
    if case_id not in _runs:
        raise HTTPException(status_code=404, detail="Run the case before requesting approval")
    return {
        "case_id": case_id,
        "status": "approved" if request.approved else "rejected",
        "reviewer_note": request.reviewer_note,
        "executed": False,
        "message": "Demo only: no real refund or replacement is executed.",
    }


@app.get("/", response_model=None)
def root() -> FileResponse | dict[str, str]:
    built_index = Path(__file__).resolve().parent.parent / "dist" / "index.html"
    if built_index.exists():
        return FileResponse(built_index)
    return {"service": "order-recovery-agent-mesh", "docs": "/docs"}
