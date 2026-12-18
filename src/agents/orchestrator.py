"""Agent 4: Execution & Orchestration Agent — coordinates agents, HITL, & digital twin."""

from __future__ import annotations

from typing import Dict, List, Optional

from src.agents.base import BaseAgent
from src.agents.decision import DecisionMakingAgent
from src.agents.monitoring import MonitoringAgent
from src.agents.predictive import PredictiveIntelligenceAgent
from src.models import (
    AgentMessage,
    ApprovalStatus,
    MachineStatus,
    SensorTelemetry,
    WorkflowExecution,
)
from src.nvidia_nim import NVIDIANimClient


class ExecutionOrchestrationAgent(BaseAgent):
    """Coordinates multi-agent communication, HITL approval, and workflow execution."""

    def __init__(self, nim_client: Optional[NVIDIANimClient] = None) -> None:
        super().__init__(
            name="ExecutionOrchestrationAgent",
            role="Multi-Agent Orchestration, HITL & API Execution",
        )
        self.nim_client = nim_client or NVIDIANimClient()
        self.monitoring_agent = MonitoringAgent()
        self.predictive_agent = PredictiveIntelligenceAgent(self.nim_client)
        self.decision_agent = DecisionMakingAgent(self.nim_client)

        self.workflows: Dict[str, WorkflowExecution] = {}
        self.message_bus: List[AgentMessage] = []

    def _record_message(self, msg: AgentMessage) -> None:
        self.message_bus.append(msg)
        if len(self.message_bus) > 100:
            self.message_bus.pop(0)

    def process_telemetry(self, telemetry: SensorTelemetry) -> Optional[WorkflowExecution]:
        """Run the end-to-end 4-agent orchestration pipeline for a telemetry reading."""
        anomaly = self.monitoring_agent.inspect_telemetry(telemetry)
        if anomaly is None:
            return None

        self._record_message(
            self.monitoring_agent.send_message(
                recipient=self.predictive_agent.name,
                topic="anomaly.detected",
                payload={"anomaly_id": anomaly.anomaly_id, "machine_id": anomaly.machine_id},
            )
        )

        prediction = self.predictive_agent.analyze(anomaly)
        self._record_message(
            self.predictive_agent.send_message(
                recipient=self.decision_agent.name,
                topic="prediction.ready",
                payload={
                    "prediction_id": prediction.prediction_id,
                    "failure_probability": prediction.failure_probability,
                },
            )
        )

        decision = self.decision_agent.evaluate(anomaly, prediction)
        self._record_message(
            self.decision_agent.send_message(
                recipient=self.name,
                topic="decision.recommended",
                payload={
                    "decision_id": decision.decision_id,
                    "requires_human_approval": decision.requires_human_approval,
                },
            )
        )

        if decision.requires_human_approval:
            approval_status = ApprovalStatus.PENDING
            executed_actions = [
                "ALERT_DISPATCHED_TO_SUPERVISOR",
                "DIGITAL_TWIN_HIGHLIGHT_CRITICAL",
            ]
        else:
            approval_status = ApprovalStatus.AUTO_EXECUTED
            executed_actions = [
                f"AUTO_EXECUTED:{decision.action_type}",
                "DIGITAL_TWIN_HIGHLIGHT_WARNING",
            ]

        workflow = WorkflowExecution(
            machine_id=telemetry.machine_id,
            anomaly=anomaly,
            prediction=prediction,
            decision=decision,
            approval_status=approval_status,
            executed_actions=executed_actions,
        )
        self.workflows[workflow.workflow_id] = workflow
        self.remember("workflow_created", {"workflow_id": workflow.workflow_id, "status": approval_status})
        return workflow

    def resolve_human_approval(
        self,
        workflow_id: str,
        approved: bool,
        reviewer: str = "Plant_Supervisor",
    ) -> WorkflowExecution:
        """Process human-in-the-loop approval or rejection for a pending workflow."""
        workflow = self.workflows[workflow_id]
        workflow.approved_by = reviewer
        if approved:
            workflow.approval_status = ApprovalStatus.APPROVED
            workflow.executed_actions.append(f"EXECUTED_BY_HITL:{workflow.decision.action_type}")
            workflow.executed_actions.append("WORK_ORDER_CREATED_IN_ERP")
        else:
            workflow.approval_status = ApprovalStatus.REJECTED
            workflow.executed_actions.append("HITL_REJECTED_OVERRIDE_ACTIVE")

        self._record_message(
            self.send_message(
                recipient="DigitalTwinSync",
                topic="workflow.resolved",
                payload={"workflow_id": workflow_id, "approved": approved, "reviewer": reviewer},
            )
        )
        return workflow
