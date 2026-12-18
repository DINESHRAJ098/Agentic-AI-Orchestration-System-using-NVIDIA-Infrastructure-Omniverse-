"""Agent 1: Monitoring Agent — analyses incoming sensor telemetry and detects anomalies."""

from __future__ import annotations

from typing import List, Optional

from src.agents.base import BaseAgent
from src.models import AnomalyReport, SensorTelemetry, Severity


class MonitoringAgent(BaseAgent):
    """Monitors simulated factory equipment and flags abnormal operating conditions."""

    THRESHOLDS = {
        "temperature_c": (75.0, 85.0),     # (warning, critical)
        "vibration_mm_s": (5.0, 7.0),
        "power_kw": (55.0, 68.0),
        "defect_rate_pct": (2.5, 4.0),
    }

    def __init__(self) -> None:
        super().__init__(
            name="MonitoringAgent",
            role="Real-time Sensor Telemetry & Anomaly Detection",
        )

    def inspect_telemetry(self, telemetry: SensorTelemetry) -> Optional[AnomalyReport]:
        """Evaluate incoming sensor data against operational thresholds."""
        detected: List[str] = []
        max_severity = Severity.LOW

        checks = [
            ("temperature_c", telemetry.temperature_c, "°C"),
            ("vibration_mm_s", telemetry.vibration_mm_s, "mm/s"),
            ("power_kw", telemetry.power_kw, "kW"),
            ("defect_rate_pct", telemetry.defect_rate_pct, "%"),
        ]

        for metric, value, unit in checks:
            warn, crit = self.THRESHOLDS[metric]
            if value >= crit:
                detected.append(f"{metric}={value:.1f}{unit} (CRITICAL >= {crit}{unit})")
                max_severity = Severity.CRITICAL
            elif value >= warn:
                detected.append(f"{metric}={value:.1f}{unit} (WARNING >= {warn}{unit})")
                if max_severity != Severity.CRITICAL:
                    max_severity = Severity.HIGH

        if not detected:
            return None

        report = AnomalyReport(
            machine_id=telemetry.machine_id,
            line_id=telemetry.line_id,
            severity=max_severity,
            detected_metrics=detected,
            summary=f"Abnormal operating condition on {telemetry.machine_id}: " + "; ".join(detected),
            telemetry=telemetry,
        )
        self.remember("anomaly_detected", report.model_dump())
        return report
