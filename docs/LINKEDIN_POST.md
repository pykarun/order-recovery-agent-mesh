# LinkedIn Post

## Suggested Title

Building an Observable Multi-Agent System with Tools, MCP, and A2A

## Post

What happens when a damaged-order claim is one day outside the return window, but still eligible under a damage exception?

I built **Order Recovery Agent Mesh**, a local-first portfolio project that answers that question with multiple cooperating AI agents instead of one oversized prompt.

The demo visibly separates three concepts that are often mixed together:

- **Tools** perform deterministic operations such as risk scoring and resolution validation.
- **MCP** connects agents to system-specific capabilities for customer, order, inventory, and policy data.
- **A2A** transfers structured tasks and evidence between specialized customer, fulfillment, and policy agents.

The React operations dashboard shows the complete execution trace, evidence, policy references, recommendation, and human checkpoint in real time.

Three realistic scenarios demonstrate different control paths:

1. A valid damage-policy exception produces an expedited replacement recommendation.
2. A normal low-risk order follows the standard replacement path.
3. Repeated claims, late reporting, high value, and unavailable inventory route the case to specialist review.

The important design choice: the AI can explain and coordinate, but it cannot bypass policy or execute a refund or replacement. High-value outcomes require human approval, and the whole deterministic workflow still works without an API key.

Stack: React, TypeScript, FastAPI, Python, Pydantic, local mock data, and an optional OpenAI explanation layer.

GitHub: Add the repository URL before publishing.

#MultiAgentSystems #AIEngineering #MCP #AgenticAI #FastAPI #React #Python #OpenAI #SoftwareEngineering

## Shorter Alternate Version

I built a local-first multi-agent demo for damaged-order resolution.

Instead of one large prompt, specialized agents investigate customer history, fulfillment evidence, inventory, and policy. The interface makes **Tools**, **MCP calls**, and **A2A messages** visibly different, then routes the case to a replacement recommendation or human review.

The system includes three testable scenarios, a live execution trace, evidence and policy references, risk scoring, and a required human checkpoint for sensitive actions.

Stack: React + TypeScript + FastAPI + Python, with an optional OpenAI explanation layer.

GitHub: Add the repository URL before publishing.

#AgenticAI #MCP #A2A #AIEngineering #FastAPI

## Publishing Notes

Upload `docs/media/order-recovery-agent-mesh.gif` to the LinkedIn post as its primary visual. Keep the first two post lines above the fold and attach the GitHub repository link in the post or first comment.
