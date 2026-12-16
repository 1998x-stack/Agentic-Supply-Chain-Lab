> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# V1.0 benchmark results

40 paired paths; 370 episodes; 29,600 node-weeks. Seeds 400–409, 20 weeks, candidate horizon 5, 5 samples, central MPC horizon 12 (normal only). All summaries rounded. Scenario SHA-256: `086059bdc2bd8a9035a0c95b57dfcc189e16d98c7062e19e82a65823edf982d6` (canonical JSON excluding trailing newline).

| Profile | Policy | Cost | Fill % | CVaR75 | Backlog | Episodes ≥95% (%) | Recovered | Fallbacks | Cost delta vs match | Bootstrap low | Bootstrap high |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| normal | fixed | 675.90 | 34.57 | 823.10 | 32.5 | 0 | 0/0 | 0 | 397.85 | 277.05 | 507.30 |
| normal | demand_match | 278.05 | 95.26 | 356.90 | .9 | 50 | 0/0 | 0 | 0 | 0 | 0 |
| normal | v03_selected | 333.85 | 97.23 | 427.60 | 0 | 80 | 0/0 | 0 | 55.80 | 17.45 | 102.20 |
| normal | reserve16 | 477.20 | 99.55 | 515.10 | 0 | 100 | 0/0 | 0 | 199.15 | 166.55 | 230.60 |
| normal | mean | 589.50 | 99.55 | 657.50 | 0 | 100 | 0/0 | 0 | 311.45 | 282.40 | 339.10 |
| normal | mean_service | 589.90 | 99.55 | 657.50 | 0 | 100 | 0/0 | 2 | 311.85 | 283.20 | 339.10 |
| normal | cvar | 595.90 | 99.55 | 647.60 | 0 | 100 | 0/0 | 0 | 317.85 | 291.85 | 343.85 |
| normal | cvar_service | 597.15 | 99.55 | 647.60 | 0 | 100 | 0/0 | 2 | 319.10 | 294.30 | 344.15 |
| normal | worst | 596.60 | 99.55 | 645.20 | 0 | 100 | 0/0 | 0 | 318.55 | 293.75 | 343.50 |
| normal | central_mpc12 | 154.15 | 86.88 | 192.00 | 1.6 | 30 | 0/0 | 0 | -123.90 | -147.40 | -104.70 |
| delay | fixed | 653.85 | 28.65 | 809.80 | 34.9 | 0 | 0/0 | 0 | 284.30 | 208.70 | 353.55 |
| delay | demand_match | 369.55 | 59.39 | 492.40 | 6.3 | 10 | 0/0 | 0 | 0 | 0 | 0 |
| delay | v03_selected | 548.65 | 61.18 | 804.90 | 8.1 | 20 | 0/0 | 0 | 179.10 | 115.90 | 243.25 |
| delay | reserve16 | 474.15 | 82.36 | 572.40 | .3 | 30 | 0/0 | 0 | 104.60 | 43.25 | 154.45 |
| delay | mean | 350.85 | 70.73 | 449.50 | 3.6 | 30 | 0/0 | 0 | -18.70 | -77.05 | 40.35 |
| delay | mean_service | 375.50 | 76.35 | 485.00 | .8 | 30 | 0/0 | 91 | 5.95 | -45.25 | 59.75 |
| delay | cvar | 355.55 | 68.62 | 451.10 | 3 | 30 | 0/0 | 0 | -14.00 | -71.20 | 42.30 |
| delay | cvar_service | 373.85 | 76.56 | 483.00 | 1.5 | 30 | 0/0 | 91 | 4.30 | -44.70 | 55.70 |
| delay | worst | 357.25 | 68.68 | 445.70 | 3.3 | 20 | 0/0 | 0 | -12.30 | -68.65 | 40.55 |
| outage | fixed | 647.90 | 34.57 | 795.10 | 32.5 | 0 | 0/10 | 0 | 162.05 | 99.60 | 224.75 |
| outage | demand_match | 485.85 | 89.68 | 636.90 | 26.7 | 30 | 10/10 | 0 | 0 | 0 | 0 |
| outage | v03_selected | 889.95 | 89.81 | 1236.30 | 82.4 | 40 | 10/10 | 0 | 404.10 | 287.80 | 521.90 |
| outage | reserve16 | 778.40 | 99.41 | 1066.30 | 35.4 | 100 | 10/10 | 0 | 292.55 | 207.35 | 384.80 |
| outage | mean | 433.80 | 97.22 | 551.70 | 10.6 | 80 | 10/10 | 0 | -52.05 | -132.55 | 21.65 |
| outage | mean_service | 441.20 | 98.23 | 575.00 | 9.8 | 90 | 10/10 | 24 | -44.65 | -128.70 | 35.35 |
| outage | cvar | 443.75 | 96.57 | 543.80 | 13.4 | 80 | 10/10 | 0 | -42.10 | -116.90 | 23.75 |
| outage | cvar_service | 473.75 | 97.04 | 615.70 | 15.2 | 80 | 10/10 | 38 | -12.10 | -100.70 | 65.70 |
| outage | worst | 443.00 | 96.57 | 543.80 | 13.2 | 80 | 10/10 | 0 | -42.85 | -116.20 | 22.55 |
| compound | fixed | 635.65 | 28.65 | 791.80 | 34.9 | 0 | 0/10 | 0 | -102.80 | -207.90 | 7.20 |
| compound | demand_match | 738.45 | 51.61 | 1073.00 | 59.8 | 10 | 3/10 | 0 | 0 | 0 | 0 |
| compound | v03_selected | 1206.70 | 52.39 | 1734.70 | 120.5 | 20 | 3/10 | 0 | 468.25 | 348.10 | 584.85 |
| compound | reserve16 | 1038.80 | 73.64 | 1504.80 | 61.4 | 20 | 9/10 | 0 | 300.35 | 200.55 | 405.45 |
| compound | mean | 609.05 | 58.34 | 909.00 | 39.3 | 10 | 5/10 | 0 | -129.40 | -219.40 | -43.15 |
| compound | mean_service | 629.30 | 62.28 | 931.60 | 37 | 10 | 5/10 | 139 | -109.15 | -181.70 | -42.25 |
| compound | cvar | 624.50 | 56.98 | 925.30 | 41.7 | 10 | 4/10 | 0 | -113.95 | -202.45 | -37.90 |
| compound | cvar_service | 631.70 | 61.65 | 943.20 | 39.1 | 10 | 5/10 | 140 | -106.75 | -195.75 | -31.75 |
| compound | worst | 627.00 | 56.95 | 931.00 | 41.6 | 10 | 4/10 | 0 | -111.45 | -200.70 | -37.95 |

## Factorial contrasts

Differences are first method minus second, with fill in percentage points. 1,000 paired bootstrap resamples, percentile intervals, exploratory and unadjusted.

| Profile | Contrast | Metric | Delta | Low | High |
|---|---|---|---:|---:|---:|
| normal | risk_only | cost | 6.40 | -12.05 | 22.35 |
| normal | risk_only | fill | 0 | 0 | 0 |
| normal | service_only | cost | .40 | 0 | 1.20 |
| normal | service_only | fill | 0 | 0 | 0 |
| normal | risk_with_service | cost | 7.25 | -11.90 | 24.05 |
| normal | risk_with_service | fill | 0 | 0 | 0 |
| normal | service_with_risk | cost | 1.25 | 0 | 3.75 |
| normal | service_with_risk | fill | 0 | 0 | 0 |
| delay | risk_only | cost | 4.70 | -5.50 | 16.80 |
| delay | risk_only | fill | -2.11 | -4.48 | -.25 |
| delay | service_only | cost | 24.65 | -5.60 | 51.45 |
| delay | service_only | fill | 5.62 | 1.28 | 11.99 |
| delay | risk_with_service | cost | -1.65 | -13.80 | 9.00 |
| delay | risk_with_service | fill | .21 | -.60 | 1.29 |
| delay | service_with_risk | cost | 18.30 | -13.35 | 48.70 |
| delay | service_with_risk | fill | 7.94 | 2.62 | 13.97 |
| outage | risk_only | cost | 9.95 | -20.15 | 43.85 |
| outage | risk_only | fill | -.65 | -1.80 | .43 |
| outage | service_only | cost | 7.40 | -10.50 | 30.60 |
| outage | service_only | fill | 1.01 | 0 | 3.02 |
| outage | risk_with_service | cost | 32.55 | -.65 | 83.25 |
| outage | risk_with_service | fill | -1.19 | -2.34 | -.22 |
| outage | service_with_risk | cost | 30.00 | 5.80 | 58.50 |
| outage | service_with_risk | fill | .47 | 0 | 1.40 |
| compound | risk_only | cost | 15.45 | -.10 | 43.15 |
| compound | risk_only | fill | -1.35 | -3.44 | -.02 |
| compound | service_only | cost | 20.25 | -33.00 | 74.75 |
| compound | service_only | fill | 3.94 | 1.71 | 6.85 |
| compound | risk_with_service | cost | 2.40 | -18.05 | 22.05 |
| compound | risk_with_service | fill | -.63 | -1.63 | 0 |
| compound | service_with_risk | cost | 7.20 | -32.55 | 43.70 |
| compound | service_with_risk | fill | 4.67 | 1.86 | 7.86 |
