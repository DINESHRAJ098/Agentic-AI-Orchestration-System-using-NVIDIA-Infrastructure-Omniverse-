"""End-to-end tests for the Smart Factory Agentic AI Orchestration System."""

from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)


def test_factory_state_and_tick() -> None:
    res = client.get("/api/factory/state")
    assert res.status_code == 200
    data = res.json()
    assert len(data["machines"]) == 4

    tick_res = client.post("/api/factory/tick")
    assert tick_res.status_code == 200
    assert tick_res.json()["readings_count"] == 4


def test_critical_anomaly_and_hitl_approval() -> None:
    res = client.post("/api/factory/inject-anomaly/CNC-01?severity=critical")
    assert res.status_code == 200
    wf = res.json()["workflow"]
    assert wf is not None
    assert wf["approval_status"] == "PENDING"
    assert wf["decision"]["requires_human_approval"] is True

    # Approve via Human-in-the-Loop endpoint
    approve_res = client.post(
        f"/api/workflows/{wf['workflow_id']}/approve",
        json={"approved": True, "reviewer": "Lead_Engineer"},
    )
    assert approve_res.status_code == 200
    resolved = approve_res.json()["workflow"]
    assert resolved["approval_status"] == "APPROVED"
    assert resolved["approved_by"] == "Lead_Engineer"

    # Verify OpenUSD (.usda) reflects MAINTENANCE status
    usd_res = client.get("/api/omniverse/scene.usda")
    assert usd_res.status_code == 200
    assert 'string status = "MAINTENANCE"' in usd_res.text


def test_warning_anomaly_auto_executes() -> None:
    res = client.post("/api/factory/inject-anomaly/PRESS-03?severity=warning")
    assert res.status_code == 200
    wf = res.json()["workflow"]
    assert wf is not None
    assert wf["approval_status"] == "AUTO_EXECUTED"
    assert wf["decision"]["requires_human_approval"] is False
