# Smart Factory — Agentic AI Orchestration System (NVIDIA NIM & Omniverse)

A conceptual and functional prototype of a **Multi-Agent AI Orchestration System** for an **Intelligent Smart Factory**, built with **Python**, **FastAPI**, **NVIDIA NIM / Nemotron**, **NeMo Retriever (RAG)**, and **OpenUSD / NVIDIA Omniverse** digital twin synchronization.

---

## 1. Architecture Diagram

```mermaid
flowchart TD
    subgraph DigitalTwin["NVIDIA Omniverse / OpenUSD Digital Twin"]
        M1["CNC-01 (Line A)"]
        M2["ROBOT-ARM-02 (Line A)"]
        M3["PRESS-03 (Line B)"]
        M4["VISION-QC-04 (Line B)"]
        USD["Live OpenUSD (.usda) Scene"]
    end

    subgraph Agents["Multi-Agent Orchestration Layer (NeMo Pattern)"]
        A1["Agent 1: Monitoring Agent"]
        A2["Agent 2: Predictive Intelligence Agent"]
        A3["Agent 3: Decision-Making Agent"]
        A4["Agent 4: Execution & Orchestration Agent"]
    end

    subgraph NVIDIA["NVIDIA AI Infrastructure"]
        NIM["NVIDIA NIM (Model Serving)"]
        NEM["NVIDIA Nemotron (Reasoning)"]
        EMB["NVIDIA Embedding Models (SOP RAG)"]
    end

    HITL["Human Supervisor (HITL Approval)"]

    DigitalTwin -->|Sensor Telemetry| A1
    A1 -->|AnomalyReport| A2
    A2 <-->|SOP Retrieval| EMB
    A2 <-->|Inference| NIM
    A2 -->|PredictiveAnalysis| A3
    A3 <-->|Business Rules + Reasoning| NEM
    A3 -->|DecisionRecommendation| A4
    A4 -->|Critical Action Sign-off| HITL
    A4 -->|Status & Color Sync| USD
```

---

## 2. Workflow Diagram

```mermaid
sequenceDiagram
    participant Sim as Smart Factory / Omniverse
    participant Mon as Monitoring Agent
    participant Pred as Predictive Intelligence Agent
    participant Dec as Decision-Making Agent
    participant Orch as Execution & Orchestration Agent
    participant Human as Plant Supervisor (HITL)

    Sim->>Mon: SensorTelemetry (Temp=94.2°C, Vib=8.4mm/s)
    Mon->>Pred: anomaly.detected (CRITICAL)
    Pred->>Pred: Retrieve SOPs via NVIDIA Embeddings (RAG)
    Pred->>Dec: prediction.ready (P=86%, RUL=3.3h)
    Dec->>Orch: decision.recommended (requires_human_approval=True)
    Orch->>Sim: Highlight CNC-01 RED in OpenUSD
    Orch->>Human: Request Approval for Line Isolation
    Human->>Orch: Approve Action
    Orch->>Sim: Transition CNC-01 to MAINTENANCE (BLUE)
```

---

## 3. NVIDIA Technology Mapping

| NVIDIA Technology | Role in This Architecture |
| :--- | :--- |
| **NVIDIA NIM** | Serves Nemotron and embedding models via an OpenAI-compatible REST endpoint (`src/nvidia_nim.py`), with deterministic local fallback for offline/sandboxed demos. |
| **NVIDIA NeMo** | Conceptual framework for agent orchestration, contextual memory, and evaluation. |
| **NVIDIA Nemotron** | Powers reasoning in `PredictiveIntelligenceAgent` and `DecisionMakingAgent`. |
| **NVIDIA Embedding Models** | Semantic retrieval (RAG) over factory Standard Operating Procedures (SOPs). |
| **NVIDIA Omniverse** | 3D Digital Twin environment visualizing live machine health and alerts. |
| **OpenUSD (`.usda`)** | Live scene representation exported at `/api/omniverse/scene.usda` for Omniverse interoperability. |
| **NVIDIA Isaac Sim** | *(Optional)* Physics-accurate robotics simulation for `ROBOT-ARM-02` kinematics. |

---

## 4. AWS Deployment Architecture (Production Readiness)

- **Compute**: Deploy FastAPI + Agentic Orchestrator on **AWS ECS (Fargate)** or **EC2 (G5/G6 GPU instances)** for self-hosted NVIDIA NIM containers.
- **API & Auth**: Expose REST endpoints behind **Amazon API Gateway** with IAM/Cognito authentication.
- **State & Telemetry**: Stream machine telemetry via **AWS IoT Core / Kinesis** and persist workflow audit logs in **Amazon DynamoDB**.

---

## 5. Quick Start

### Install Dependencies
```bash
python -m pip install -r requirements.txt
```

### Run the Prototype Server
```bash
python -m uvicorn src.api:app --reload --port 8000
```
Open **http://localhost:8000** in your browser to interact with the **Smart Factory Digital Twin & Agentic Orchestration Dashboard**.

### Optional: Enable Live NVIDIA NIM
```bash
set NVIDIA_API_KEY=your_nvidia_nim_api_key
```

### Run Automated Tests
```bash
python -m pytest -v
```
