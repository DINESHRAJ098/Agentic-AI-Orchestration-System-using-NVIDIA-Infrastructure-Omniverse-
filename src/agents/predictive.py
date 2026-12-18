"""Agent 2: Predictive Intelligence Agent — forecasts failures & RUL using RAG + NIM."""

from __future__ import annotations

from src.agents.base import BaseAgent
from src.models import AnomalyReport, PredictiveAnalysis, Severity
from src.nvidia_nim import NVIDIANimClient


class PredictiveIntelligenceAgent(BaseAgent):
    """Analyses equipment performance patterns and generates predictive maintenance insights."""

    def __init__(self, nim_client: NVIDIANimClient) -> None:
        super().__init__(
            name="PredictiveIntelligenceAgent",
            role="Failure Forecasting & Predictive Maintenance",
        )
        self.nim_client = nim_client

    def analyze(self, anomaly: AnomalyReport) -> PredictiveAnalysis:
        """Compute failure probability, remaining useful life (RUL), and maintenance advice."""
        t = anomaly.telemetry
        rag_docs = self.nim_client.retrieve_sop_context(anomaly.summary, top_k=2)

        # Calculate failure probability & RUL from telemetry severity
        if anomaly.severity == Severity.CRITICAL:
            failure_prob = min(0.95, 0.72 + (t.temperature_c - 85.0) * 0.01 + (t.vibration_mm_s - 7.0) * 0.04)
            rul_hours = max(0.5, 4.0 - (t.vibration_mm_s - 7.0) * 0.5)
        else:
            failure_prob = 0.45
            rul_hours = 18.0

        if t.vibration_mm_s >= 7.0:
            failure_mode = "Bearing Wear / Rotor Imbalance"
            fallback_rec = "Schedule immediate bearing inspection and dynamic balancing within 2 hours."
        elif t.temperature_c >= 85.0:
            failure_mode = "Thermal Overload / Coolant Loop Fouling"
            fallback_rec = "Throttle spindle RPM by 30% and flush primary cooling manifold."
        elif t.defect_rate_pct >= 4.0:
            failure_mode = "Optical Inspection Drift / Tooling Wear"
            fallback_rec = "Recalibrate vision sensor array and replace cutting insert."
        else:
            failure_mode = "Servo Drive Overcurrent"
            fallback_rec = "Reduce feed rate by 20% and inspect servo amplifier diagnostics."

        recommendation = self.nim_client.reason(
            prompt=(
                f"Given anomaly '{anomaly.summary}' and SOPs {rag_docs}, "
                "provide a concise 1-sentence predictive maintenance recommendation."
            ),
            fallback_response=fallback_rec,
        )

        analysis = PredictiveAnalysis(
            anomaly_id=anomaly.anomaly_id,
            machine_id=anomaly.machine_id,
            failure_probability=round(max(0.1, min(0.99, failure_prob)), 2),
            estimated_rul_hours=round(rul_hours, 1),
            predicted_failure_mode=failure_mode,
            maintenance_recommendation=recommendation,
            rag_context=rag_docs,
        )
        self.remember("prediction_generated", analysis.model_dump())
        return analysis
