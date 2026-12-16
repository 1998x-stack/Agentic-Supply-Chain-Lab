# Agentic Supply Chain Lab

面向复杂供应链网络的多智能体决策智能与数字孪生研究平台。以可复现的世界模型、传统策略、运筹优化与随机压力测试为基础，研究 LLM 决策、协作与可靠性，避免将演示效果误认为系统增益。

**Stage 01 archived:** [stage-01](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01) at `2c755d7ce01596b826ce1f30957422974b4419ee`. The new main tree replaces the flat research prototype with an installable package, API, frontend, scripts and a structured research library. The original Git history is retained. Stage 02 foundation only: the model-provider harness, negotiated multi-agent control and live model evaluation are not implemented yet.

## Start

Python 3.11+ and Node.js 18+ (for frontend parity test). The optimization extra installs SciPy; the local API and most experiments need only the standard library.

```sh
python -m pip install -e '.[optimization]'
sh scripts/verify.sh
sh scripts/serve.sh
```

Open http://127.0.0.1:8000/. The server binds loopback only. It is a local research service, not an authenticated production API.

```sh
# Reproduce the unified benchmark
sh scripts/run_benchmark.sh --output results/v1
# Or use a checked-in JSON manifest
python scripts/run_config.py configs/benchmark.json --output results/v1
# Rebuild static publishing tree
python scripts/build_pages.py
```

## Code categories

| Category | Path |
|---|---|
| Environment and conservation | src/asc_lab/environments/ |
| Forecasts and inventory policies | src/asc_lab/policies/ |
| Mathematical planning | src/asc_lab/planning/ |
| Experiment runners and controller | src/asc_lab/benchmarks/ |
| Metrics interface | src/asc_lab/evaluation/ |
| Validated Agent action contract | src/asc_lab/agents/ |
| HTTP service | src/asc_lab/api/ |
| Frontend source / static publish output | frontend/ · docs/ |
| Scripts, configuration and tests | scripts/ · configs/ · tests/ |
| Research knowledge base | research/ |

## Documentation and publishing

- [Architecture and classification](research/architecture/system.md)
- [Research questions](research/foundation/problem.md)
- [Experiment protocol](research/protocols/experiment.md)
- [API specification](research/protocols/api.md)
- [Agent interface](research/protocols/agent.md)
- [Research report index](research/reports/index.md)
- [Implementation roadmap](research/roadmap/implementation.md)
- [GitHub Pages publishing](research/architecture/pages.md)

The static website includes a browser-based Beer Game, historical V1.0 results, research document catalog, and a live experiment frontend that requires the local API. Set Pages to main /docs, or use the optional manual Actions workflow if Pages is configured for Actions. The static site cannot execute Python. The site URL is not considered live until verified.

No real supply-chain data, live model integration, or production decisions are claimed.
