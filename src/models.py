"""Pydantic data models for the Smart Factory Agentic AI Orchestration System."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class MachineStatus(str, Enum):
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    MAINTENANCE = "MAINTENANCE"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ApprovalStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    AUTO_EXECUTED = "AUTO_EXECUTED"


class SensorTelemetry(BaseModel):
    machine_id: str
    line_id: str
    machine_type: str
    temperature_c: float
    vibration_mm_s: float
    power_kw: float
    rpm: float
    defect_rate_pct: float = 0.0
    timestamp: str = Field(default_factory=utc_now)


class MachineState(BaseModel):
    machine_id: str
    line_id: str
    machine_type: str
    status: MachineStatus = MachineStatus.NORMAL
    telemetry: SensorTelemetry
    usd_prim_path: str
    color_hex: str = "#22c55e"


class AnomalyReport(BaseModel):
    anomaly_id: str = Field(default_factory=lambda: f"ANM-{uuid4().hex[:8].upper()}")
    machine_id: str
    line_id: str
    severity: Severity
    detected_metrics: List[str]
    summary: str
    telemetry: SensorTelemetry
    timestamp: str = Field(default_factory=utc_now)


class PredictiveAnalysis(BaseModel):
    prediction_id: str = Field(default_factory=lambda: f"PRD-{uuid4().hex[:8].upper()}")
    anomaly_id: str
    machine_id: str
    failure_probability: float
    estimated_rul_hours: float
    predicted_failure_mode: str
    maintenance_recommendation: str
    rag_context: List[str] = Field(default_factory=list)
    timestamp: str = Field(default_factory=utc_now)


class DecisionRecommendation(BaseModel):
    decision_id: str = Field(default_factory=lambda: f"DEC-{uuid4().hex[:8].upper()}")
    anomaly_id: str
    prediction_id: str
    machine_id: str
    recommended_action: str
    action_type: str
    requires_human_approval: bool
    business_rule_triggered: str
    rationale: str
    timestamp: str = Field(default_factory=utc_now)


class WorkflowExecution(BaseModel):
    workflow_id: str = Field(default_factory=lambda: f"WF-{uuid4().hex[:8].upper()}")
    machine_id: str
    anomaly: AnomalyReport
    prediction: PredictiveAnalysis
    decision: DecisionRecommendation
    approval_status: ApprovalStatus
    executed_actions: List[str] = Field(default_factory=list)
    approved_by: Optional[str] = None
    timestamp: str = Field(default_factory=utc_now)


class AgentMessage(BaseModel):
    message_id: str = Field(default_factory=lambda: f"MSG-{uuid4().hex[:8].upper()}")
    sender: str
    recipient: str
    topic: str
    payload: Dict[str, Any]
    timestamp: str = Field(default_factory=utc_now)


class ApprovalRequest(BaseModel):
    approved: bool
    reviewer: str = "Plant_Supervisor"
    notes: Optional[str] = None
