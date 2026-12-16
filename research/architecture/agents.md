# Stage 02 — Agent framework architecture

The Stage 01 world models and baselines are frozen in `stage-01`. Main is an extensible research platform. Stage 02 adds agents without replacing the environment or redefining historical measurements.

## Boundaries

- `agents/adapters.py`: provider-neutral `ModelAdapter.complete(request: str) -> str`. A1 includes deterministic stubs only; future provider transport owns timeouts, token usage and credentials.
- `agents/harness.py`: local observation/context, bounded history, action decoding, budgets, tool dispatch, fallback and structured decision events.
- `agents/tools.py`: fixed allowlist of read-only local calculations. Future tools may use copied snapshots and explicit information scopes, never live environment references.
- `agents/runtime.py`: per-role lifecycle, environment callback integration and physical trace replay. Four local adapters run independently; no communication or negotiated coordination yet.
- `benchmarks/agents.py`: frozen paired paths, fault injection, replay and Demand Match parity.
- `evaluation/`: retain comparable system metrics; later add model usage, latency, behavior variance and communication cost.

The environment calls the controller after receipt and fulfillment, before new replenishment decisions. Only the environment commits state. A local agent receives only its own immutable observation serialized as JSON, past local demand, tool results and the current week. Neither future demand nor other agents' observations are provided. The model sees no scenario seed. All Python adapters and tool implementations are trusted code, not a security sandbox. No shell or general HTTP tools exist.

A1 budgets are per node decision: 3 model calls, 2 tool calls, 8192 request bytes per call, 2048 response bytes accepted per call, cap 60, 8 historical observations. Output size is checked after receipt; bytes are not tokens. No hard wall-clock interruption, network transport or episode-wide budget yet. Invalid output, tool failure or exhausted budget triggers capped Demand Match. Fallback is a valid action, not a service guarantee. Decision events preserve accepted tool results, final orders and failure codes; raw model text is not persisted. Replay verifies scenario, observation, identity and physical trajectory without calling a model; it is not a cryptographic audit or full reasoning replay.

## Extension sequence

A2: live provider adapter with explicit opt-in, transport deadline, token and monetary accounting, prompts, frozen model configuration, direct-decision benchmark. A3: scoped forecast, simulation and solver tools with matched no-tool controls. A4: meta-controller chooses policy and parameters. A5: repeated same-path model randomness and behavioral reliability. C1: serialized message protocol, local/shared/global information groups, single vs multiple agents at equal information/budget. C2: negotiation and incentives. D1: general network and multi-SKU. Keep the model interface separate from coordination policy and environment. Add files only when they have behavior and tests.

## A1 reproduction

`PYTHONPATH=src python -m asc_lab.benchmarks.agents --output results/agents`

This writes report.json and decisions.jsonl, including full physical traces and decision events. It is an offline integration test, not an LLM quality benchmark. See [A1 results](../reports/agent-a1.md).

## A2 extension

`agents/provider.py` implements explicit opt-in provider transport and a run-wide ledger; `agents/prompts.py` defines the frozen direct-only prompt. `benchmarks/direct.py` uses A1 runtime for local comparisons and labels global references separately. See [direct-decision protocol](../protocols/direct-decision.md). A1 call/byte limits remain intact; live scientific evaluation has not been completed.
