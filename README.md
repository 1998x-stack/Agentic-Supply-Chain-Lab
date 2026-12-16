# Agentic Supply Chain Lab

A research platform for reproducible supply-chain simulation, multi-agent decision-making and agent reliability. Phase 1 establishes a deterministic world model and classical policy baselines before introducing LLM agents.

## Unified research benchmark (V1.0)

[Research dashboard](docs/benchmark.html) · [Protocol](research/benchmark-v1.md) · [Results](research/benchmark-v1-results.md). Shared execution environment, frozen paired scenarios, controller interface, risk × service ablations and bootstrap intervals.

```sh
python -m pip install -r requirements-optimization.txt
python -m unittest -v
node tests/dashboard-parity.mjs
python benchmark_v1.py --output results/v1
```

Open `docs/benchmark.html` locally for the completed benchmark results. The V0.2 interactive simulation remains available.

## Supply chain stress testing (V0.5)

Dated shipment queues, random delays, factory outages, production/dispatch/storage constraints, empirical CVaR and service-filtered scenario policy search. [Design](research/stress-v05.md) · [Actual benchmark](research/stress-v05-results.md).

```sh
python -m unittest test_stress -v
python stress_experiments.py --output results/stress
```

## Optimization baseline (V0.4)

LP relaxation, replay-verified perfect-information MILP, causal local and centralized rolling-horizon MILP controllers. Compare 6- and 12-week horizons with classical and V0.3 policies. [Mathematical specification](research/optimization-v04.md) · [Actual benchmark](research/optimization-v04-results.md).

```sh
python -m pip install -r requirements-optimization.txt
python -m unittest -v
python optimization_experiments.py --output results/optimization
```

The optimization extension requires Python 3.11+ and SciPy; V0.1–V0.3 simulation itself remains standard-library-only.

## Adaptive inventory research (V0.3)

V0.3 introduces causal moving-average and exponential-smoothing forecasts, dynamic inventory targets, residual-based safety stock and damped feedback. The paired benchmark separates development and holdout seeds, with 54 parameter combinations. See [design and findings](research/inventory-v03.md) and [full results](research/inventory-v03-results.md).

```sh
python -m unittest -v
python inventory_experiments.py --output results/inventory
```

## Interactive dashboard (V0.2)

Open [docs/index.html](docs/index.html) locally after cloning or downloading the file. The self-contained HTML runs the same Beer Game mechanics in the browser, with playback, configurable delays/costs, four-policy comparisons, and CSV/JSON export. [Dashboard specification and parity test](research/dashboard-v02.md).

```sh
node tests/dashboard-parity.mjs
```

## Quick start

Python 3.10+ for the original simulator; no API keys. Install the optimization requirements above before running the full test suite; without SciPy, run `python -m unittest test_beer_game test_inventory test_stress -v`.

```sh
python -m unittest -v
python beer_game.py --weeks 25 --repeats 30 --seed 42 --output results
```

The command writes episode-level metrics, full weekly/node traces and a Markdown baseline report. The checked-in [baseline report](research/phase1-baseline.md) records the default experiment. See [world model specification](research/world-model.md) for semantics and limitations.

## Research questions

- How do local replenishment decisions amplify order variability?
- When do information sharing, tools and coordination improve system outcomes relative to simple policies?
- How can we evaluate an AI decision policy without allowing it to modify the environment or violate constraints?

## Phase 1 scope

Four echelons, one product, discrete weekly periods, explicit order and transport delays, FIFO backlog service, unlimited external factory replenishment, four non-LLM policies, and three synthetic demand scenarios. All agents receive immutable local observations. Different policies can be passed to BeerGame.step.

## Roadmap

1. World model and baseline experiment (this initial version).
2. Adaptive forecasting policies and sensitivity analysis (V0.3); rolling-horizon optimization (V0.4); stress scenarios and risk-aware policy search (V0.5).
3. Unified reproducible benchmark (V1.0).
4. LLM agent adapters, controlled information sharing, tool access and coordination.
5. System reliability, tail risk, trace replay and broader supply-chain networks.

Not a production ERP or a reproduction of any published numerical experiment.
