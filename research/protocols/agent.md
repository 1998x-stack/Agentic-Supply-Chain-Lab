# Agent interface v1 — current contract and extension

Implemented: observation_payload converts a frozen local Observation to JSON-compatible data with schema_version and inventory position; validate_orders requires exactly retailer, wholesaler, distributor and factory keys, nonnegative integer values no greater than the configured cap (default 60). Reject booleans, floats, missing or extra keys. The validator is a reusable building block, not yet wired to a live LLM controller.

Planned: provider adapters, structured local actions, schema validation before dispatch, explicit tool registry, model/time/token budgets, fallback and append-only trace. No model receives the full realized future scenario. Model text cannot execute arbitrary Python, shell, database or HTTP commands. Agent decisions must be recorded before committing them to the environment. Separate deterministic stub tests from real-model eval. Add per-role permission boundaries, replay and fault injection before coordination experiments.

## Stage 02 A1 implementation

The new local Harness accepts exactly one integer order or one allowlisted tool request, with strict JSON parsing, local history, per-decision call/byte limits and capped Demand Match fallback. `agents/runtime.py` instantiates independent role-local adapters and verifies recorded physical traces. See [Agent framework architecture](../architecture/agents.md). The four-order protocol remains the replay validation boundary. No live provider or multi-agent messaging yet.
