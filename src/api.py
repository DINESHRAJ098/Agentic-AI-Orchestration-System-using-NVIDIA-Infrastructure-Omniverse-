"""FastAPI REST API & Digital Twin Dashboard Server."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse

from src.agents.orchestrator import ExecutionOrchestrationAgent
from src.models import ApprovalRequest, MachineStatus
from src.simulator import SmartFactorySimulator

app = FastAPI(
    title="Smart Factory Agentic AI Orchestration System",
    description="Multi-Agent AI Orchestration with NVIDIA NIM/Nemotron & OpenUSD Digital Twin",
    version="1.0.0",
)

simulator = SmartFactorySimulator()
orchestrator = ExecutionOrchestrationAgent()

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@app.get("/")
def serve_dashboard() -> FileResponse:
    """Serve the interactive Smart Factory Digital Twin & Agentic Orchestration UI."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/factory/state")
def get_factory_state() -> Dict[str, Any]:
    """Return current machine states, active workflows, and inter-agent messages."""
    return {
        "machines": [m.model_dump() for m in simulator.machines.values()],
        "workflows": [w.model_dump() for w in reversed(list(orchestrator.workflows.values()))],
        "messages": [msg.model_dump() for msg in reversed(orchestrator.message_bus[-20:])],
    }


@app.post("/api/factory/tick")
def tick_simulation() -> Dict[str, Any]:
    """Advance the factory simulation by one normal telemetry step."""
    readings = simulator.step_normal()
    return {"status": "ok", "readings_count": len(readings)}


@app.post("/api/factory/inject-anomaly/{machine_id}")
def inject_anomaly(machine_id: str, severity: str = "critical") -> Dict[str, Any]:
    """Inject an abnormal operating condition and trigger the 4-agent orchestration pipeline."""
    if machine_id not in simulator.machines:
        raise HTTPException(status_code=404, detail=f"Machine '{machine_id}' not found")

    telemetry = simulator.inject_anomaly(machine_id, anomaly_type=severity)
    workflow = orchestrator.process_telemetry(telemetry)
    return {
        "status": "anomaly_processed",
        "workflow": workflow.model_dump() if workflow else None,
    }


@app.post("/api/workflows/{workflow_id}/approve")
def approve_workflow(workflow_id: str, req: ApprovalRequest) -> Dict[str, Any]:
    """Human-in-the-loop approval or rejection for critical corrective actions."""
    if workflow_id not in orchestrator.workflows:
        raise HTTPException(status_code=404, detail=f"Workflow '{workflow_id}' not found")

    workflow = orchestrator.resolve_human_approval(
        workflow_id=workflow_id,
        approved=req.approved,
        reviewer=req.reviewer,
    )
    if req.approved:
        simulator.set_machine_status(workflow.machine_id, MachineStatus.MAINTENANCE)
    else:
        simulator.set_machine_status(workflow.machine_id, MachineStatus.WARNING)

    return {"status": "resolved", "workflow": workflow.model_dump()}


@app.get("/api/omniverse/scene.usda", response_class=PlainTextResponse)
def get_openusd_scene() -> str:
    """Export the live OpenUSD (.usda) scene representation for NVIDIA Omniverse."""
    return simulator.export_openusd_usda()
