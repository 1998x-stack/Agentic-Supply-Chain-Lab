> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# V0.3 inventory strategy experiment

Weeks: 52. Development runs: 1620; evaluation runs (including deterministic checks): 828. Feasible development candidates: 29/54. Selected: ses_0.1_g0.25_z1.0.

| Scenario | Policy | Cost | Fill | Bullwhip | Terminal backlog | Paired cost delta | Approx. 95% interval |
|---|---|---:|---:|---:|---:|---:|---|
| steady | fixed | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| steady | demand_match | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| steady | base_stock | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| steady | reactive | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| steady | ma4 | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| steady | ses03 | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| steady | ma4_damped | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| steady | ses03_safety | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| steady | dev_selected | 1248.00 | 100.00% | N/A | 0.00 | 0.00 | N/A |
| step | fixed | 5106.00 | 11.00% | 0.000 | 180.00 | 4864.00 | N/A |
| step | demand_match | 242.00 | 100.00% | 1.641 | 0.00 | 0.00 | N/A |
| step | base_stock | 242.00 | 100.00% | 1.641 | 0.00 | 0.00 | N/A |
| step | reactive | 7262.00 | 99.50% | 573.235 | 8.00 | 7020.00 | N/A |
| step | ma4 | 1510.50 | 100.00% | 64.714 | 0.00 | 1268.50 | N/A |
| step | ses03 | 1311.50 | 100.00% | 36.615 | 0.00 | 1069.50 | N/A |
| step | ma4_damped | 1411.50 | 100.00% | 39.993 | 0.00 | 1169.50 | N/A |
| step | ses03_safety | 2300.50 | 100.00% | 613.185 | 0.00 | 2058.50 | N/A |
| step | dev_selected | 1126.50 | 88.25% | 5.243 | 0.00 | 884.50 | N/A |
| iid | fixed | 3220.00 | 14.08% | 0.000 | 95.87 | 2510.48 | [2290.5, 2730.5] |
| iid | demand_match | 709.52 | 97.31% | 0.985 | 0.30 | 0.00 | [0.0, 0.0] |
| iid | base_stock | 709.52 | 97.31% | 0.985 | 0.30 | 0.00 | [0.0, 0.0] |
| iid | reactive | 4650.18 | 98.34% | 62.438 | 4.70 | 3940.67 | [3406.7, 4474.6] |
| iid | ma4 | 2126.77 | 99.40% | 31.622 | 2.03 | 1417.25 | [1329.8, 1504.7] |
| iid | ses03 | 1767.78 | 99.53% | 26.909 | 1.80 | 1058.27 | [1021.0, 1095.5] |
| iid | ma4_damped | 1799.13 | 99.08% | 13.037 | 1.60 | 1089.62 | [1005.6, 1173.6] |
| iid | ses03_safety | 4675.92 | 99.98% | 230.272 | 1.73 | 3966.40 | [3292.3, 4640.5] |
| iid | dev_selected | 1256.85 | 99.78% | 0.602 | 0.00 | 547.33 | [509.8, 584.9] |
| trend | fixed | 2953.33 | 25.42% | 0.000 | 134.17 | 2131.77 | [2028.3, 2235.2] |
| trend | demand_match | 821.57 | 73.70% | 0.926 | 30.47 | 0.00 | [0.0, 0.0] |
| trend | base_stock | 821.57 | 73.70% | 0.926 | 30.47 | 0.00 | [0.0, 0.0] |
| trend | reactive | 3218.57 | 99.50% | 63.089 | 11.23 | 2397.00 | [2158.0, 2636.0] |
| trend | ma4 | 1529.43 | 99.99% | 24.961 | 3.67 | 707.87 | [665.1, 750.6] |
| trend | ses03 | 1329.63 | 100.00% | 20.573 | 1.67 | 508.07 | [476.4, 539.8] |
| trend | ma4_damped | 1307.60 | 100.00% | 9.669 | 2.87 | 486.03 | [442.3, 529.7] |
| trend | ses03_safety | 2524.27 | 100.00% | 83.317 | 0.57 | 1702.70 | [1602.7, 1802.7] |
| trend | dev_selected | 830.77 | 99.99% | 1.166 | 0.13 | 9.20 | [-33.7, 52.1] |
| bursts | fixed | 2878.83 | 14.75% | 0.000 | 83.77 | 1824.90 | [1763.1, 1886.7] |
| bursts | demand_match | 1053.93 | 72.92% | 0.996 | 1.20 | 0.00 | [0.0, 0.0] |
| bursts | base_stock | 1053.93 | 72.92% | 0.996 | 1.20 | 0.00 | [0.0, 0.0] |
| bursts | reactive | 11787.12 | 81.21% | 119.238 | 0.00 | 10733.18 | [9269.3, 12197.1] |
| bursts | ma4 | 3671.97 | 78.93% | 31.028 | 17.10 | 2618.03 | [2555.7, 2680.4] |
| bursts | ses03 | 3096.65 | 79.41% | 26.129 | 0.53 | 2042.72 | [2015.0, 2070.5] |
| bursts | ma4_damped | 3186.38 | 75.39% | 13.473 | 13.60 | 2132.45 | [2080.6, 2184.3] |
| bursts | ses03_safety | 6574.75 | 84.28% | 165.717 | 0.00 | 5520.82 | [5282.4, 5759.2] |
| bursts | dev_selected | 1589.50 | 91.54% | 0.631 | 0.00 | 535.57 | [519.6, 551.5] |

Paired delta is policy minus demand_match; negative means lower cost. Intervals are descriptive normal approximations across paired seeds, unadjusted for multiple comparisons. Deterministic scenarios have one episode. Selection uses development seeds only, pooled mean episode fill (not a per-scenario guarantee). Fixed safety buffer is 12 units; sensitivity varies forecast, gain and residual-based safety multiplier, not buffer. No real data, terminal penalties, procurement cost or variable lead times; no claim of optimality.
