> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# V0.4 optimization benchmark

25 weeks; 3 seeds per stochastic scenario (starting at 200); horizons 6 and 12 (central long); cap 60; alpha 0.3; 10s solver limit per solve; SciPy 1.17.0.

77 policy episodes, 7700 node-week records. 0 nonoptimal accepted MILP solves. 0 baseline cap violations.

| Scenario | Policy | Cost | Immediate fill | Bullwhip | Terminal stock | Terminal backlog | LP bound | Oracle cost |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| steady | fixed | 600.00 | 100.00% | N/A | 48.00 | 0.00 | 252.00 | 252.00 |
| steady | demand_match | 600.00 | 100.00% | N/A | 48.00 | 0.00 | 252.00 | 252.00 |
| steady | v03_selected | 600.00 | 100.00% | N/A | 48.00 | 0.00 | 252.00 | 252.00 |
| steady | local_mpc | 322.00 | 84.00% | N/A | 24.00 | 0.00 | 252.00 | 252.00 |
| steady | central_mpc | 312.00 | 80.00% | N/A | 0.00 | 20.00 | 252.00 | 252.00 |
| steady | central_mpc_long | 252.00 | 100.00% | N/A | 0.00 | 0.00 | 252.00 | 252.00 |
| steady | oracle_milp | 252.00 | 100.00% | N/A | 0.00 | 0.00 | 252.00 | 252.00 |
| step | fixed | 1164.00 | 23.91% | 0.000 | 36.00 | 72.00 | 124.00 | 124.00 |
| step | demand_match | 188.00 | 100.00% | 1.500 | 4.00 | 0.00 | 124.00 | 124.00 |
| step | v03_selected | 474.50 | 74.46% | 5.621 | 35.00 | 0.00 | 124.00 | 124.00 |
| step | local_mpc | 817.00 | 48.91% | 32.661 | 48.00 | 0.00 | 124.00 | 124.00 |
| step | central_mpc | 852.00 | 43.48% | 0.000 | 0.00 | 104.00 | 124.00 | 124.00 |
| step | central_mpc_long | 172.00 | 78.26% | 12.190 | 0.00 | 0.00 | 124.00 | 124.00 |
| step | oracle_milp | 124.00 | 100.00% | 7.429 | 0.00 | 0.00 | 124.00 | 124.00 |
| iid | fixed | 946.00 | 29.68% | 0.000 | 36.00 | 45.00 | 130.83 | 130.83 |
| iid | demand_match | 331.67 | 97.29% | 0.967 | 19.67 | 0.00 | 130.83 | 130.83 |
| iid | v03_selected | 417.83 | 98.96% | 0.837 | 55.00 | 0.00 | 130.83 | 130.83 |
| iid | local_mpc | 870.67 | 43.45% | 17.773 | 48.00 | 3.33 | 130.83 | 130.83 |
| iid | central_mpc | 650.50 | 51.03% | 0.000 | 0.00 | 77.00 | 130.83 | 130.83 |
| iid | central_mpc_long | 215.67 | 76.74% | 5.341 | 8.67 | 4.33 | 130.83 | 130.83 |
| iid | oracle_milp | 130.83 | 99.81% | 1.910 | 0.00 | 0.00 | 130.83 | 130.83 |
| trend | fixed | 621.17 | 69.34% | 0.000 | 36.00 | 15.67 | 231.33 | 231.33 |
| trend | demand_match | 476.50 | 100.00% | 0.901 | 28.00 | 0.00 | 231.33 | 231.33 |
| trend | v03_selected | 486.00 | 100.00% | 0.995 | 30.00 | 0.00 | 231.33 | 231.33 |
| trend | local_mpc | 782.33 | 33.75% | 29.015 | 39.00 | 9.33 | 231.33 | 231.33 |
| trend | central_mpc | 446.67 | 62.83% | 0.000 | 0.00 | 47.67 | 231.33 | 231.33 |
| trend | central_mpc_long | 279.50 | 75.15% | 4.554 | 1.33 | 6.33 | 231.33 | 231.33 |
| trend | oracle_milp | 231.33 | 100.00% | 3.248 | 0.00 | 0.00 | 231.33 | 231.33 |
| bursts | fixed | 823.33 | 29.90% | 0.000 | 36.00 | 36.33 | 140.00 | 140.00 |
| bursts | demand_match | 534.83 | 70.38% | 0.986 | 1.67 | 10.00 | 140.00 | 140.00 |
| bursts | v03_selected | 664.00 | 82.96% | 0.956 | 49.00 | 0.33 | 140.00 | 140.00 |
| bursts | local_mpc | 1653.83 | 27.86% | 20.403 | 48.67 | 23.33 | 140.00 | 140.00 |
| bursts | central_mpc | 530.33 | 53.94% | 0.000 | 0.00 | 68.33 | 140.00 | 140.00 |
| bursts | central_mpc_long | 260.83 | 88.77% | 3.734 | 0.00 | 14.33 | 140.00 | 140.00 |
| bursts | oracle_milp | 140.00 | 100.00% | 1.187 | 0.00 | 0.00 | 140.00 | 140.00 |

Oracle LP is a relaxation (not executable). Oracle MILP is a replay-verified incumbent; only if optimal is it the exact cap-constrained optimum. MPC knows the current week and episode length but not future realized demand. Local MPC approximates unsent outstanding goods with nominal arrival timing. Local and short central MPC use the same horizon and forecast rule; long central MPC doubles the horizon without changing other settings. The information sets and prediction models differ, so their gap is not a pure causal estimate of coordination. No terminal cost or fill constraint; cost-only solutions can sacrifice service. Small synthetic sample; no broad statistical claims.
