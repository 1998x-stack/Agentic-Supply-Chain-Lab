> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# V0.3 — Adaptive Inventory Intelligence

## Model

The V0.1 environment is unchanged. Each node receives only its frozen local observation and maintains independent causal forecast history. MA uses the latest w observations, initialized with w copies of initial demand. SES updates F(t) = (1-alpha) F(t-1) + alpha D(t). Before this update, record the one-step error D(t)-F(t-1). The rolling RMSE uses up to w observed errors (default w=4 for SES). No future demand or other agents' states enter a policy.

Post-fulfillment, pre-order inventory position IP = stock - backlog + outstanding. Nominal lead H is order delay + shipment delay, except at the factory (shipment delay only). Target S = H*F + buffer + z*sqrt(H)*RMSE. This is a **post-order** target in this simulator's timing convention, not a generic continuous-review reorder point. The buffer and safety multiplier are heuristic; correlated demand, backlogs and variable effective lead times invalidate a literal service-level interpretation of z.

Order = max(0, round((1-g)*F + g*(S-IP))), with Python nearest-even rounding and g in (0,1]. g=1 is a dynamic order-up-to policy; smaller g dampens target correction. Under constant demand and buffer equal to initial on-hand inventory all policies maintain the initial equilibrium. Buffer is fixed at 12 in the benchmark, not tuned.

## Experiments

Run:

    python -m unittest -v
    python inventory_experiments.py --output results/inventory

52 weeks per episode; MA windows 2/4/8, SES alpha .1/.3/.7, gain .25/.5/1, safety z 0/1/2: 54 combinations. Development seeds 10–19, three stochastic scenarios (iid, trend, periodic bursts), 1,620 episodes. Choose the lowest mean cost among configurations with pooled mean episode retail immediate fill >=95%. Evaluate only the frozen choice, four original baselines and four predeclared adaptive examples on seeds 100–129 plus one steady and one step case each (828 episodes). No holdout retuning. Development selection is limited to the tested grid and equal scenario weighting. No claim of statistical power or real-world optimality.

All policies receive identical exogenous demand paths within a scenario/seed. Cost is holding + backlog; fill counts new demand served immediately. Report terminal stock, backlog and outstanding in CSV for horizon-bias diagnostics. Paired cost differences versus Demand Match use descriptive normal-approximation intervals (unadjusted). The experiment outputs sensitivity.csv, episodes.csv, summary.csv, manifest.json and report.md; the full default report is checked in at [inventory-v03-results.md](inventory-v03-results.md).

## Findings

- Selected on development: SES alpha .1, gain .25, z=1. 29/54 candidates met the pooled 95% fill constraint. This is a conditional development-grid choice, not a universal optimum.
- Holdout trend: immediate fill 99.99% vs 73.70% for Demand Match, mean cost 830.77 vs 821.57; paired cost delta 9.20, approximate interval [-33.7,52.1].
- Holdout iid: cost rises 709.52 to 1256.85 for fill 97.31% to 99.78%; factory bullwhip falls .985 to .602.
- Holdout bursts: fill rises 72.92% to 91.54%, still below 95%; cost rises 1053.93 to 1589.50. Deterministic step fill is 88.25% vs 100% for Demand Match. This exposes lag from slow forecasting and damped feedback.
- SES .3, gain 1 and z=1 drives IID bullwhip to 230.272 vs 26.909 at z=0; residual-based safety stock can transmit and amplify upstream order variability. Damping MA4 gain from 1 to .5 reduces IID bullwhip from 31.622 to 13.037 with a small decrease in fill.

## Boundaries and next work

The old browser console is intentionally unchanged in its simulation logic; it remains V0.2 for the four original policies. V0.3 provides an offline Python runner and a read-only report. This is a synthetic experiment, not a calibrated supply chain or independently replicated paper. No variable lead-time, capacity, terminal penalties, forecast-accuracy comparisons, or formal constrained optimization yet. The service constraint is pooled, not per scenario. Future work should enforce per-scenario service constraints, compare rolling-horizon optimization, and vary buffer, holding/backlog cost ratios and lead time.
