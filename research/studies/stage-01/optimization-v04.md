> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# V0.4 — Optimization Baseline

## Scope and mathematical contract

The V0.1 environment is unchanged. Index i=0..3 from retailer to factory; t is a period starting at a known pre-week state. Let I, B, F, Q represent end-period stock, backlog, shipment and order. For each period:

    I[i,t] = I[i,t-1] + arrivals[i,t] - F[i,t]
    B[i,t] = B[i,t-1] + demand[i,t] - F[i,t]

For each node, initial queues determine receipts until the relevant delay expires. Subsequent arrivals are upstream shipments delayed by L, except factory arrivals are its own orders delayed by L. Internal incoming orders are downstream orders delayed by D; retailer demand is exogenous.

Minimize sum over i,t of holding_cost*I + backlog_cost*B, with nonnegative variables and Q <= cap (60 per week in this benchmark). The MILP requires integer orders and a binary Z per node/period:

    I <= M*Z
    B <= M*(1-Z)

A safe finite M follows from initial inventory, shipments in flight, cumulative demand and maximum possible external replenishment. The equalities plus complementarity imply F=min(available, owed), matching mandatory fulfillment in the simulator. Old backlog is served first on replay. With integer initial state, demand and orders, remaining states are integral by induction. The LP drops complementarity and integrality: it is a lower bound, not an executable policy. Every oracle incumbent is replayed through the unchanged simulator and its cost is checked against the solver objective.

## Information and policies

- Oracle LP/MILP know the entire realized demand path. These are clairvoyant references, not deployable agents. Report solver dual bound, optimal flag and gap.
- Central MPC observes the current market demand and all pre-week network state/queues. Update a causal SES forecast (alpha=.3) and repeat the rounded forecast for unknown future periods. Solve a finite MILP, execute only the first order vector, advance the authoritative simulator, and repeat. Compare 6 and 12 weeks of planning horizon.
- Local MPC solves a separate one-node MILP for each node using its own stock/backlog, incoming demand, outstanding orders and scheduled inbound shipments. Its uncertain unsent outstanding is assumed to arrive at nominal lead minus one (index relative to current week), and its own new orders have nominal lead D+L (factory L). This assumption may be optimistic or pessimistic. The local optimization does not know upstream actual future supply. It is decentralized but not a negotiated distributed optimization algorithm.
- All MPC methods know the episode length and shorten the horizon near its end; none see future realized demand. They are deterministic conditional on solver version and tie-breaking.
- Fixed, Demand Match and frozen V0.3 SES (.1,.25,z=1) are comparators. They are not clipped to the optimization cap; check and flag any violations. No cap violations occurred in the default run.

## Reproduction

Python 3.11+ with SciPy 1.17.0 (HiGHS). The original simulation and V0.3 need no additional packages.

    python -m pip install -r requirements-optimization.txt
    python -m unittest -v
    python optimization_experiments.py --output results/optimization

25 weeks; deterministic steady and step; iid, trend, bursts at seeds 200–202 (new seeds); 7 policies on each of 11 paths. 1,672 solver calls including 11 LP calls. Each solve has a 10s limit; all default-run MILPs reached optimal status and all LPs succeeded. 77 policy episodes and 7,700 node-week records. The test suite checks brute-force tiny instances, bound/replay agreement, causal-prefix invariance, zero demand and order caps, invalid inputs, and existing invariants. See [generated results](optimization-v04-results.md).

Outputs: episodes.csv, summary.csv, trace.csv, manifest.json, report.md. Optimal plans need not be unique. Solver versions may select different optimal actions and produce different MPC trajectories; exact reproduction of the cost-only oracle objective is more meaningful than action equality.

## Findings and boundaries

The six-week central controller fails to appreciate much of the downstream benefit of upstream production. The 12-week controller restores factory replenishment and reduces costs across all five scenarios; it still loses service relative to Demand Match in step, iid and trend. Short central vs local compares information AND model assumptions, not an isolated coordination effect. On all 11 paths the LP relaxation and certified MILP optimum coincide within tolerance, an empirical observation rather than a general integrality result.

The 12-week comparison was added after inspecting six-week results, so treat it as exploratory, not a preregistered holdout comparison. Only three seeds per stochastic scenario. No terminal value, explicit service constraint, procurement/transport cost, actual capacity or variable lead-time; artificial cap applies only to planning. The cost-only objective may favor depleted inventories and poor fill. Before calling MPC a strong production baseline, add terminal value/reserve targets, service constraints or service-aware objectives, horizon sensitivity, uncertainty scenarios and a larger independent evaluation. V0.5 should introduce stochastic disruptions and capacity constraints without changing these baseline definitions.
