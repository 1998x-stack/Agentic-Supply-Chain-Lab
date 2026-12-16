# A1 — Offline Agent Harness acceptance

12 paired paths, 60 episodes, 3,360 node decisions. Seeds 500–502, four profiles, 14 weeks. All 60 episodes replayed and matched Demand Match physical traces exactly. These are deterministic test doubles, not live LLMs.

| Mode | Decisions | Fallbacks | Model calls | Tool calls | Mean cost | Mean fill |
|---|---:|---:|---:|---:|---:|---:|
| direct | 672 | 0 | 672 | 0 | 214.75 | 85.40% |
| tool | 672 | 0 | 1344 | 672 | 214.75 | 85.40% |
| invalid | 672 | 672 | 672 | 0 | 214.75 | 85.40% |
| error | 672 | 672 | 672 | 0 | 214.75 | 85.40% |
| loop | 672 | 672 | 2016 | 1344 | 214.75 | 85.40% |

43 Python tests passed (36 existing + 7 new). Fault cases cover invalid action, adapter failure, tool loops, duplicate JSON, nonfinite values, unknown tools, size budgets, local history, causal prefixes and replay tampering. Identical cost and fill are expected by construction; no intelligence improvement is demonstrated. Budgets are per decision and byte-based, not provider token or time limits.
