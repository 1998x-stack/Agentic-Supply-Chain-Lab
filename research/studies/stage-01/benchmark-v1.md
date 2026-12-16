> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# V1.0 — Reproducible research benchmark

## Contract
StressGame is the shared execution environment, including its no-shock equivalence to BeerGame. Historical V0.1–V0.5 modules are retained. Controller.prepare returns four observation callbacks, a mode label, and fallback flag. Local controllers get only node observations; reserve16 receives current market demand; centralized search and deterministic MPC receive a deep copy of the current network plus current shock and demand. The environment alone commits transitions. This is an in-process trusted-code interface, not a security sandbox for arbitrary agents. Future LLM adapters require validated actions, budgets and explicit tool/permission boundaries.

The registry freezes complete synthetic paths to scenarios.json for audit. The runner reveals one period at a time and generates independent planner randomness keyed by seed and current week. MPC uses the known scoring length, but no realized future demands. Central MPC12 is only supported under normal supply; the legacy perfect-information oracle and local MPC remain separate historical experiments. No new Oracle comparison is claimed. Fixed, Demand Match, V0.3 SES and reserve16 are retained; mean/worst/CVaR variants use the same four candidates and forecast generator. The two-by-two ablation crosses mean/CVaR objective with service filter off/on. Service fallback selects maximal predicted fill, then minimal objective. The CVaR75 score is empirical, not a hard robustness guarantee.

## Default run
20 weeks, seeds 400–409, four profiles, nine policies on every path and an additional central MPC12 on normal paths. 40 paths, 370 episodes, 29,600 node-week rows. Scenario search horizon 5, 5 paths per candidate, 1,000 paired bootstrap resamples. The initial 30-week/12-seed/8-week horizon experiment hit the execution limit; this is the smaller completed run, not a direct replication of V0.5. All methods are paired within profiles. Bootstrap percentile intervals compare costs and fill versus Demand Match and factorial cells, unadjusted and exploratory. Tail cost uses empirical CVaR75 across 10 episodes. No cross-profile pooling or unsupported MPC imputation. Results are in simulation units.

## Reproduction
Python 3.11+ with the pinned optimization dependency. Run:

    python -m pip install -r requirements-optimization.txt
    python -m unittest -v
    node tests/dashboard-parity.mjs
    python benchmark_v1.py --output results/v1

Artifacts: scenarios.json (canonical JSON SHA-256 in report.json, excludes trailing newline), episodes.csv, trace.csv, summary.csv, ablations.csv, report.json. The static [benchmark dashboard](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/blob/stage-01/docs/benchmark.html) and [results](benchmark-v1-results.md) contain rounded data from the completed run. Historical interactive V0.2 remains unchanged. CI configuration runs existing tests and a smaller benchmark smoke test; it must be checked in Actions before claiming CI passed.

## Observations
Compound: mean_service vs mean raises fill 3.94 points (paired bootstrap interval 1.71–6.85), cost +20.25 (−33.00 to 74.75). CVaR vs mean reduces fill 1.35 points (−3.44 to −0.02) and adds cost 15.45 (−0.10 to 43.15). CVaR with service vs mean with service has fill −0.63 points (−1.63 to 0.00). Reserve16 achieves the highest compound mean fill 73.64% at higher mean cost 1038.80. Central MPC12 under normal supply lowers cost versus Demand Match, but loses fill. These are specific to this sample and finite policy space, not universal claims.

## Boundaries
Small synthetic sample; no pre-registered external replication, stochastic MILP, real data, LLM, negotiation, or full interactive trace viewer across all versions. No per-scenario hard 95% service constraint. No architecture-level isolation for untrusted plugins. The short search horizon can be myopic; do not interpret the experiment as a strong optimal policy ceiling. Next: LLM action adapter with deterministic stub, strict schemas, tool budget, causal trace replay and comparable local/shared/global information groups before live model evaluation.
