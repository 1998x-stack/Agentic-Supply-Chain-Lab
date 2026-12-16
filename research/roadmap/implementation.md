# Implementation roadmap and quality gates

| Milestone | Scope | Acceptance |
|---|---|---|
| F0 | Archive Stage 01, replace main tree | same archive SHA; no history rewrite |
| F1 | Installable package and migration | prior numerical tests pass, imports and module runners work |
| F2 | Frontend, local API, scripts and docs | HTTP tests, request validation, static build, smoke benchmark, browser E2E and Pages verification |
| A1 | LLM Harness | deterministic adapter, strict action schema, tool allowlist, budgets, replay and failure injection |
| A2 | Direct decisions | paired rules/LLM comparison, frozen prompts and models, invalid action and token costs |
| A3 | Tool-augmented agent | forecast, inventory, simulation, solver tools; matched no-tool comparison |
| A4 | Meta-controller | strategy/parameter selection, fair information and compute budget |
| A5 | Behavioral reliability | repeated identical paths, variance propagation, Agent Bullwhip, tail loss, fallback |
| C1 | Multi-agent coordination | local/shared/global information groups, message protocol, single vs multi ablations |
| C2 | Negotiation | incentives and contracts, individual/global objectives, communication cost |
| D1 | Network extension | arbitrary topology, multi-SKU, capacity, stochastic planning |
| D2 | Real-world validation | authorized data, calibration, prospective evaluation |

F0/F1 initial migration implemented; F2 code and HTTP/smoke checks implemented, browser/remote CI/Pages validation pending. A1 offline harness and fault-injection acceptance are implemented; [architecture and limits](../architecture/agents.md), [results](../reports/agent-a1.md). A2 provider adapter and direct-decision benchmark infrastructure are implemented; live-model experiments remain outstanding. A3 tool augmentation follows a validated live baseline. Each subsequent milestone must add tests, docs, reproducible result artifacts and a review of actual capability boundaries; do not create empty modules and call them completed.
