from fastapi.testclient import TestClient

from backend.app import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_run_and_approve_case() -> None:
    run_response = client.post("/api/cases/policy-exception/run")
    approval_response = client.post(
        "/api/cases/policy-exception/approval",
        json={"approved": True, "reviewer_note": "Evidence matches policy."},
    )

    assert run_response.status_code == 200
    assert run_response.json()["resolution"]["action"] == "expedited_replacement"
    assert approval_response.status_code == 200
    assert approval_response.json()["status"] == "approved"
    assert approval_response.json()["executed"] is False


def test_unknown_case_returns_not_found() -> None:
    response = client.post("/api/cases/unknown/run")

    assert response.status_code == 404
