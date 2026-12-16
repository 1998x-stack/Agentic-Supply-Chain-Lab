# A2 — Direct decision infrastructure acceptance

A2 adds a provider-neutral Chat Completions-compatible transport, frozen local direct-decision prompt, run-wide request cap and observed-usage ledger, five-method local paired comparison, optional global references, and test coverage for loopback HTTP, usage accounting, opt-in, redirects, budget exhaustion, missing usage, preflight and offline pairing.

The default offline experiment runs 8 paths (four profiles, two seeds), 40 episodes and 2,240 local decisions; the stub matches Demand Match by construction. CI runs a smaller one-seed offline experiment and a simulated HTTP provider. These counts describe the configured acceptance workload; consult Actions for actual execution status. No live LLM request, real token bill or model-performance result is claimed. A2 remains incomplete scientifically until live provider runs and adequately sized independent evaluations are performed.

See [protocol](../protocols/direct-decision.md) for assumptions and execution instructions.
