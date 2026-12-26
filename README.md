# langchain-kryptera-ethalys

Deterministic **3-Layer Post-Quantum Security (<2ms)** via [Kryptera GP Cloud](https://krypteragp.com) and **Verifiable Payment & Outbound Action Guardrails** via [Ethalys](https://ethalys.com) for **LangChain**, **LangGraph**, and **CrewAI**.

## Features
- **EHRKAN Post-Quantum Membrane**: Blocks ES/EN prompt injections in volatile RAM (<0.5ms) with hybrid `ML-DSA-65 (NIST FIPS 204) + Ed25519` receipts.
- **Kryptera Pulse Radar (`KrypteraPulseTool` & `KrypteraGuardCallback`)**: Detects infinite agent loops, A2A collisions, and MCP drift in <2ms.
- **Ethalys Verifiable Permissions (`EthalysPermissionTool`)**: Enforces deterministic, idempotent rules before any AI agent executes payments or external sends (`EU AI Act`, `SOC 2`, `ISO 42001`). Zero PII or banking data leaves your server (hashes only).

## Installation

```bash
pip install langchain-kryptera-ethalys
```

## Quickstart: LangChain & LangGraph

```python
import os
from langchain_kryptera_ethalys import (
    KrypteraPulseTool,
    EthalysPermissionTool,
    KrypteraGuardCallback,
)

# 1. Initialize tools (Get free Sandbox/Shadow keys at krypteragp.com & ethalys.com)
kryptera_tool = KrypteraPulseTool(api_key=os.environ["KRYPTERA_API_KEY"])
ethalys_tool = EthalysPermissionTool(api_key=os.environ["ETHALYS_KEY"])

# 2. Automatic Callback Guardrail for any LangChain/LangGraph agent
guard_callback = KrypteraGuardCallback(
    api_key=os.environ["KRYPTERA_API_KEY"],
    session_id="langgraph-prod-01",
    fail_closed=True,
)
```

## Quickstart: CrewAI

```python
from crewai import Agent
from langchain_kryptera_ethalys import KrypteraPulseTool, EthalysPermissionTool

agent = Agent(
    role="Autonomous Finance & Ops Agent",
    goal="Execute verified payments and tool calls safely",
    backstory="Protected by EHRKAN PQC Membrane and Ethalys deterministic rules.",
    tools=[
        KrypteraPulseTool(api_key="kp_..."),
        EthalysPermissionTool(api_key="ek_..."),
    ],
)
```

## Free Sandbox & Shadow Mode Keys
- **Kryptera GP Cloud (15 days / 200,000 pulses free)**: `POST https://krypteragp.com`
- **Ethalys Shadow Mode (7 days / 1,000 evaluations free)**: `POST https://ethalys.com`
