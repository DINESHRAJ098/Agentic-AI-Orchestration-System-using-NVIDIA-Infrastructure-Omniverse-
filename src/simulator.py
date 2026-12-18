"""Smart Factory Simulator & OpenUSD (.usda) Digital Twin State Generator."""

from __future__ import annotations

import random
from typing import Dict, List

from src.models import MachineState, MachineStatus, SensorTelemetry, utc_now


STATUS_COLORS = {
    MachineStatus.NORMAL: "#22c55e",       # Green
    MachineStatus.WARNING: "#f59e0b",      # Amber
    MachineStatus.CRITICAL: "#ef4444",     # Red
    MachineStatus.MAINTENANCE: "#3b82f6",  # Blue
}


class SmartFactorySimulator:
    """Simulates a multi-line Smart Factory and exports OpenUSD scene state."""

    def __init__(self) -> None:
        self.machines: Dict[str, MachineState] = {
            "CNC-01": MachineState(
                machine_id="CNC-01",
                line_id="LINE-A",
                machine_type="5-Axis CNC Mill",
                usd_prim_path="/World/SmartFactory/LineA/CNC_01",
                telemetry=SensorTelemetry(
                    machine_id="CNC-01",
                    line_id="LINE-A",
                    machine_type="5-Axis CNC Mill",
                    temperature_c=62.0,
                    vibration_mm_s=2.1,
                    power_kw=38.5,
                    rpm=4200.0,
                    defect_rate_pct=0.4,
                ),
            ),
            "ROBOT-ARM-02": MachineState(
                machine_id="ROBOT-ARM-02",
                line_id="LINE-A",
                machine_type="6-DOF Articulated Robot",
                usd_prim_path="/World/SmartFactory/LineA/RobotArm_02",
                telemetry=SensorTelemetry(
                    machine_id="ROBOT-ARM-02",
                    line_id="LINE-A",
                    machine_type="6-DOF Articulated Robot",
                    temperature_c=54.0,
                    vibration_mm_s=1.8,
                    power_kw=22.0,
                    rpm=1800.0,
                    defect_rate_pct=0.2,
                ),
            ),
            "PRESS-03": MachineState(
                machine_id="PRESS-03",
                line_id="LINE-B",
                machine_type="Hydraulic Stamping Press",
                usd_prim_path="/World/SmartFactory/LineB/Press_03",
                telemetry=SensorTelemetry(
                    machine_id="PRESS-03",
                    line_id="LINE-B",
                    machine_type="Hydraulic Stamping Press",
                    temperature_c=66.0,
                    vibration_mm_s=3.0,
                    power_kw=44.0,
                    rpm=950.0,
                    defect_rate_pct=0.6,
                ),
            ),
            "VISION-QC-04": MachineState(
                machine_id="VISION-QC-04",
                line_id="LINE-B",
                machine_type="Optical Quality Inspection",
                usd_prim_path="/World/SmartFactory/LineB/VisionQC_04",
                telemetry=SensorTelemetry(
                    machine_id="VISION-QC-04",
                    line_id="LINE-B",
                    machine_type="Optical Quality Inspection",
                    temperature_c=42.0,
                    vibration_mm_s=0.5,
                    power_kw=8.5,
                    rpm=0.0,
                    defect_rate_pct=0.8,
                ),
            ),
        }

    def set_machine_status(self, machine_id: str, status: MachineStatus) -> None:
        machine = self.machines[machine_id]
        machine.status = status
        machine.color_hex = STATUS_COLORS[status]

    def step_normal(self) -> List[SensorTelemetry]:
        """Advance all machines with normal operating jitter."""
        readings: List[SensorTelemetry] = []
        for machine in self.machines.values():
            t = machine.telemetry
            t.temperature_c = round(max(35.0, min(72.0, t.temperature_c + random.uniform(-1.5, 1.5))), 1)
            t.vibration_mm_s = round(max(0.3, min(4.2, t.vibration_mm_s + random.uniform(-0.3, 0.3))), 2)
            t.power_kw = round(max(5.0, min(50.0, t.power_kw + random.uniform(-1.2, 1.2))), 1)
            t.defect_rate_pct = round(max(0.1, min(1.8, t.defect_rate_pct + random.uniform(-0.2, 0.2))), 2)
            t.timestamp = utc_now()
            if machine.status != MachineStatus.MAINTENANCE:
                self.set_machine_status(machine.machine_id, MachineStatus.NORMAL)
            readings.append(t)
        return readings

    def inject_anomaly(self, machine_id: str, anomaly_type: str = "critical") -> SensorTelemetry:
        """Inject an abnormal operating condition on the target machine."""
        machine = self.machines[machine_id]
        t = machine.telemetry
        if anomaly_type == "warning":
            t.temperature_c = 79.5
            t.vibration_mm_s = 5.6
            t.power_kw = 58.0
            t.defect_rate_pct = 2.9
            self.set_machine_status(machine_id, MachineStatus.WARNING)
        else:
            t.temperature_c = 94.2
            t.vibration_mm_s = 8.4
            t.power_kw = 72.5
            t.defect_rate_pct = 4.8
            self.set_machine_status(machine_id, MachineStatus.CRITICAL)
        t.timestamp = utc_now()
        return t

    def export_openusd_usda(self) -> str:
        """Generate a live OpenUSD (.usda) scene representation for NVIDIA Omniverse."""
        lines = [
            "#usda 1.0",
            "(",
            '    defaultPrim = "SmartFactory"',
            '    doc = "Live Digital Twin state synchronized by Agentic AI Orchestration System"',
            ")",
            "",
            'def Xform "SmartFactory" {',
        ]
        for m in self.machines.values():
            lines.extend([
                f'    def Xform "{m.machine_id}" (',
                f'        customData = {{',
                f'            string lineId = "{m.line_id}"',
                f'            string status = "{m.status.value}"',
                f'            string indicatorColor = "{m.color_hex}"',
                f'            double temperatureC = {m.telemetry.temperature_c}',
                f'            double vibrationMmS = {m.telemetry.vibration_mm_s}',
                f'            double powerKw = {m.telemetry.power_kw}',
                f'        }}',
                "    ) {}",
            ])
        lines.append("}")
        return "\n".join(lines)
