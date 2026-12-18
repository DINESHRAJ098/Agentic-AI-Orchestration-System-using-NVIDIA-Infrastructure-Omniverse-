"""Agent 3: Decision-Making Agent — applies business rules & Nemotron reasoning."""

from __future__ import annotations

from src.agents.base import BaseAgent
from src.models import AnomalyReport, DecisionRecommendation, PredictiveAnalysis, Severity
from src.nvidia_nim import NVIDIANimClient


class DecisionMakingAgent(BaseAgent):
    """Evaluates operational situations and recommends corrective actions."""

    def __init__(self, nim_client: NVIDIANimClient) -> None:
        super().__init__(
            name="DecisionMakingAgent",
            role="Business-Rule Evaluation & Corrective Action Planning",
        )
        self.nim_client = nim_client

    def evaluate(
        self,
        anomaly: AnomalyReport,
        prediction: PredictiveAnalysis,
    ) -> DecisionRecommendation:
        """Select corrective action and determine if human-in-the-loop approval is required."""
        if anomaly.severity == Severity.CRITICAL or prediction.failure_probability >= 0.75:
            action_type = "EMERGENCY_THROTTLE_AND_ISOLATE"
            requires_human = True
            rule = "RULE-CRIT-01: Critical severity or >=75% failure probability requires human sign-off before line isolation."
            fallback_action = (
                f"Isolate {anomaly.machine_id}, throttle production line {anomaly.line_id} to 40% capacity, "
                "and dispatch maintenance crew."
            )
        else:
            action_type = "SOFT_THROTTLE_AND_LOG"
            requires_human = False
            rule = "RULE-WARN-02: Non-critical anomaly may be auto-mitigated via 15% speed reduction."
            fallback_action = (
                f"Apply 15% speed reduction on {anomaly.machine_id} and queue preventive maintenance."
            )

        rationale = self.nim_client.reason(
            prompt=(
                f"Explain in 1 sentence why '{action_type}' is appropriate for "
                f"{prediction.predicted_failure_mode} (RUL={prediction.estimated_rul_hours}h)."
            ),
            fallback_response=(
                f"Selected {action_type} due to {prediction.predicted_failure_mode} "
                f"(P={prediction.failure_probability:.0%}, RUL={prediction.estimated_rul_hours}h)."
            ),
        )

        decision = DecisionRecommendation(
            anomaly_id=anomaly.anomaly_id,
            prediction_id=prediction.prediction_id,
            machine_id=anomaly.machine_id,
            recommended_action=fallback_action,
            action_type=action_type,
            requires_human_approval=requires_human,
            business_rule_triggered=rule,
            rationale=rationale,
        )
        self.remember("decision_recommended", decision.model_dump())
        return decision
