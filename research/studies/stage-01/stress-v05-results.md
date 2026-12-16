> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# V0.5 stress benchmark

192 episodes; 23040 node-week records; 30 weeks; seeds 300–307; 6 scenarios per candidate, 10-week lookahead.

| Profile | Policy | Mean cost | CVaR75 | Fill | Episodes ≥95% | Terminal backlog | Recovered | Fallbacks |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| normal | demand_match | 408.75 | 468.75 | 97.00% | 75.00% | 0.50 | 0/0 | 0 |
| normal | v03_selected | 649.25 | 735.25 | 97.92% | 87.50% | 0.00 | 0/0 | 0 |
| normal | reserve16 | 803.06 | 844.25 | 99.08% | 100.00% | 0.00 | 0/0 | 0 |
| normal | mean_plan | 375.06 | 397.00 | 96.22% | 62.50% | 0.25 | 0/0 | 0 |
| normal | worst_plan | 379.44 | 395.75 | 96.38% | 62.50% | 0.62 | 0/0 | 0 |
| normal | cvar_service | 517.38 | 582.75 | 96.66% | 75.00% | 0.25 | 0/0 | 17 |
| delay | demand_match | 426.38 | 467.00 | 72.47% | 0.00% | 7.88 | 0/0 | 0 |
| delay | v03_selected | 663.12 | 874.00 | 85.12% | 12.50% | 0.00 | 0/0 | 0 |
| delay | reserve16 | 705.31 | 788.50 | 92.07% | 37.50% | 0.38 | 0/0 | 0 |
| delay | mean_plan | 428.94 | 491.25 | 73.60% | 0.00% | 8.25 | 0/0 | 0 |
| delay | worst_plan | 447.69 | 508.00 | 72.56% | 0.00% | 8.25 | 0/0 | 0 |
| delay | cvar_service | 740.31 | 865.00 | 90.89% | 0.00% | 3.00 | 0/0 | 63 |
| outage | demand_match | 500.81 | 657.50 | 94.39% | 62.50% | 0.75 | 8/8 | 0 |
| outage | v03_selected | 1281.50 | 1873.00 | 91.87% | 62.50% | 20.12 | 8/8 | 0 |
| outage | reserve16 | 999.00 | 1365.50 | 99.08% | 100.00% | 7.38 | 8/8 | 0 |
| outage | mean_plan | 516.94 | 725.50 | 88.34% | 50.00% | 1.50 | 8/8 | 0 |
| outage | worst_plan | 526.44 | 724.00 | 88.13% | 37.50% | 1.25 | 8/8 | 0 |
| outage | cvar_service | 624.50 | 770.00 | 95.07% | 62.50% | 2.00 | 8/8 | 55 |
| compound | demand_match | 1044.25 | 1534.25 | 47.73% | 0.00% | 28.75 | 4/8 | 0 |
| compound | v03_selected | 2116.44 | 2972.50 | 47.37% | 0.00% | 71.12 | 3/8 | 0 |
| compound | reserve16 | 1398.19 | 2123.25 | 78.06% | 12.50% | 27.00 | 8/8 | 0 |
| compound | mean_plan | 1032.00 | 1560.00 | 49.83% | 0.00% | 31.62 | 5/8 | 0 |
| compound | worst_plan | 989.50 | 1569.50 | 53.16% | 12.50% | 30.62 | 5/8 | 0 |
| compound | cvar_service | 1126.56 | 1602.75 | 73.87% | 12.50% | 20.12 | 8/8 | 158 |

CVaR75 is empirical mean of the worst 25% of realized episode costs (fractional quantile mass). Fill is mean episode immediate retail fill. Recovery is confirmation of three consecutive weeks with weekly fill >=95% after the last outage week; unrecovered episodes are right-censored. The 95% sampled mean service filter is not a guarantee; fallbacks maximize sampled mean fill first. Small synthetic sample, not a real-world estimate.
