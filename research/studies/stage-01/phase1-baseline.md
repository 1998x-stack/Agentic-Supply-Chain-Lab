> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# Phase 1 baseline results

Weeks: 25; random repeats: 30; initial seed: 42.

| Scenario | Policy | Mean cost | Cost SD | Retail immediate fill | Factory bullwhip | Mean terminal backlog |
|---|---|---:|---:|---:|---:|---:|
| steady | fixed | 600.00 | N/A | 100.00% | N/A | 0.00 |
| steady | demand_match | 600.00 | N/A | 100.00% | N/A | 0.00 |
| steady | base_stock | 600.00 | N/A | 100.00% | N/A | 0.00 |
| steady | reactive | 600.00 | N/A | 100.00% | N/A | 0.00 |
| step | fixed | 1164.00 | N/A | 23.91% | 0.000 | 72.00 |
| step | demand_match | 188.00 | N/A | 100.00% | 1.500 | 0.00 |
| step | base_stock | 188.00 | N/A | 100.00% | 1.500 | 0.00 |
| step | reactive | 3130.00 | N/A | 99.46% | 514.335 | 1.00 |
| random | fixed | 890.40 | 191.86 | 27.95% | 0.000 | 37.77 |
| random | demand_match | 375.95 | 58.27 | 94.89% | 0.937 | 0.07 |
| random | base_stock | 375.95 | 58.27 | 94.89% | 0.937 | 0.07 |
| random | reactive | 2877.70 | 1142.13 | 96.89% | 126.976 | 0.50 |

Synthetic demand; all policies use the same seed paths. No LLM or real business data. Cost excludes terminal inventory/obligation penalties and external procurement. Lower bullwhip alone is not evidence of a better policy; check fill and backlog. Deterministic scenarios are single runs.
