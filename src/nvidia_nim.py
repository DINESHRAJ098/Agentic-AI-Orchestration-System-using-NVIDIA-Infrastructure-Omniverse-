"""NVIDIA NIM, Nemotron, and Embedding/RAG integration layer.

Supports live NVIDIA NIM endpoints when NVIDIA_API_KEY is configured, and
provides a deterministic local reasoning/RAG fallback so the prototype runs
out-of-the-box without external credentials.
"""

from __future__ import annotations

import os
from typing import Dict, List


class NVIDIANimClient:
    """Adapter for NVIDIA NIM (Nemotron LLM + NeMo Retriever Embeddings)."""

    def __init__(self) -> None:
        self.api_key = os.getenv("NVIDIA_API_KEY", "")
        self.nim_base_url = os.getenv("NVIDIA_NIM_BASE_URL", "https://integrate.api.nvidia.com/v1")
        self.model_name = os.getenv("NVIDIA_NEMOTRON_MODEL", "nvidia/llama-3.1-nemotron-70b-instruct")

        # Simulated industrial knowledge base (indexed via NVIDIA NeMo Retriever Embeddings)
        self._knowledge_base: List[Dict[str, str]] = [
            {
                "topic": "thermal_overheat",
                "content": (
                    "SOP-THM-01: Spindle or motor temperature > 85°C indicates cooling loop "
                    "fouling or bearing friction. Reduce RPM by 30% and inspect coolant flow."
                ),
            },
            {
                "topic": "vibration_fault",
                "content": (
                    "SOP-VIB-02: Vibration > 7.0 mm/s RMS signals rotor imbalance or bearing wear. "
                    "Schedule immediate predictive bearing replacement within 4 hours."
                ),
            },
            {
                "topic": "power_surge",
                "content": (
                    "SOP-PWR-03: Power draw > 15% above nominal baseline indicates mechanical "
                    "binding or servo drive overload. Throttle feed rate and run diagnostics."
                ),
            },
            {
                "topic": "quality_defect",
                "content": (
                    "SOP-QUA-04: Optical inspection defect rate > 3.5% requires recalibrating "
                    "vision alignment and checking tooling wear."
                ),
            },
        ]

    def retrieve_sop_context(self, query: str, top_k: int = 2) -> List[str]:
        """Simulate NVIDIA Embedding Model semantic retrieval over factory SOPs."""
        query_lower = query.lower()
        scored: List[tuple[int, str]] = []
        keywords = {
            "thermal_overheat": ["temp", "heat", "cool", "thermal", "85"],
            "vibration_fault": ["vibrat", "bearing", "imbalance", "rms"],
            "power_surge": ["power", "kw", "surge", "overload", "current"],
            "quality_defect": ["defect", "quality", "vision", "inspection"],
        }
        for doc in self._knowledge_base:
            score = sum(1 for kw in keywords.get(doc["topic"], []) if kw in query_lower)
            scored.append((score, doc["content"]))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [content for _, content in scored[:top_k]]

    def reason(self, prompt: str, fallback_response: str) -> str:
        """Invoke NVIDIA Nemotron via NIM if configured, else return structured local reasoning."""
        if not self.api_key:
            return fallback_response
        try:
            import httpx

            response = httpx.post(
                f"{self.nim_base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model_name,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.2,
                    "max_tokens": 256,
                },
                timeout=10.0,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        except Exception:
            return fallback_response
