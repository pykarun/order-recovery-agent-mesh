# Order Recovery Agent Mesh

A local-first, observable multi-agent system for realistic e-commerce support operations. The demo shows how **Tools**, **Model Context Protocol (MCP)**, and **agent-to-agent communication (A2A)** solve different parts of one workflow.

![Order Recovery Agent Mesh demo](docs/media/order-recovery-agent-mesh.gif)

## Why This Project

A simple chatbot can draft an answer. Resolving a damaged-order claim requires evidence from customer history, order fulfillment, inventory, and policy systems, followed by risk-controlled decision making and human approval.

This project demonstrates that full path without requiring a cloud account or an OpenAI key.

## Three Scenarios

| Scenario | What It Exercises | Expected Outcome |
|---|---|---|
| Policy exception | Return window expired, timely damage claim, replacement available | Expedited replacement with human approval |
| Standard replacement | Normal return window, low value, no prior claims | Standard replacement without escalation |
| Manual review | Repeated claims, late report, high value, no inventory | Specialist review with human checkpoint |

## Tools, MCP, and A2A

```mermaid
flowchart LR
    UI[React Operations Dashboard] --> API[FastAPI Orchestrator]
    API -->|A2A task| C[Customer Agent]
    API -->|A2A task| F[Fulfillment Agent]
    API -->|A2A task| P[Policy Agent]
    C -->|MCP tool call| CRM[CRM MCP]
    F -->|MCP tool call| ORD[Orders MCP]
    F -->|MCP tool call| INV[Inventory MCP]
    P -->|MCP tool call| POL[Policy MCP]
    API --> T[Deterministic Tools]
    T --> R[Resolution]
    R --> H[Human Approval]
```

- **Tools** are bounded deterministic operations, including risk scoring and resolution validation.
- **MCP** provides a standardized boundary to system-specific CRM, order, inventory, and policy capabilities.
- **A2A** transfers work and structured evidence between independently responsible agents.
- **Human approval** remains mandatory for high-value or exceptional actions. The demo never executes a real refund or replacement.

The dashboard filters the live trace by protocol, making those boundaries visible instead of hiding them inside one prompt.

## Stack

- React + TypeScript + Vite
- Python + FastAPI + Pydantic
- Local mock data and deterministic policy tools
- Optional OpenAI explanation adapter
- pytest, TypeScript, ESLint, and VS Code tasks

## Run Locally

Prerequisites: Python 3.11+ and Node.js 20.19+.

```powershell
# Install dependencies
.venv\Scripts\python.exe -m pip install -r requirements.txt
npm install

# Terminal 1: backend
.venv\Scripts\python.exe -m uvicorn backend.app:app --reload --port 8000

# Terminal 2: frontend
npm run dev
```

Open `http://localhost:5173`. FastAPI documentation is available at `http://localhost:8000/docs`.

## Optional OpenAI Explanation

The complete deterministic workflow runs without an API key. To enable model-generated explanations:

```powershell
Copy-Item .env.example .env
```

Set `OPENAI_API_KEY` in `.env`. The key is read only by the Python backend and is ignored by Git. Model output cannot change the evidence, policy outcome, or human-approval requirement. If the API call fails, the deterministic result remains available.

## Validation

```powershell
.venv\Scripts\python.exe -m pytest
npm run build
npm run lint
```

## Regenerate The Demo GIF

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe tools/generate_demo_gif.py
```

The source screenshots are under `docs/media`; the reusable generator is `tools/generate_demo_gif.py`.

## Project Structure

```text
backend/
  agents.py          Customer, fulfillment, and policy agents
  app.py             FastAPI API and human approval endpoint
  mcp_servers.py     CRM, orders, inventory, and policy interfaces
  orchestrator.py    A2A workflow and resolution coordination
  tools.py           Risk and resolution validation tools
src/
  App.tsx            Observable operations dashboard
  api.ts             Typed frontend API client
docs/
  LINKEDIN_POST.md   Ready-to-edit portfolio post
  media/             Demo GIF and source screenshots
tests/               Scenario and API tests
```

This is a portfolio simulation using mock data. It is not customer-service, legal, or financial advice.
