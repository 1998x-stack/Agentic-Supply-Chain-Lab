# Multi-Agent Supply Chain Intelligence

## Problem definition
How can decision makers operating under partial information, delayed feedback, stochastic disruptions and conflicting objectives coordinate reliable decisions? The supply chain is the first controlled environment, not the full scope of the research program. The scientific target is system-level intelligence, not merely fluent model output.

Represent the chain by a directed network; state includes inventory, backlogs, order and shipment pipelines, capacity and exogenous demand. The environment transitions under validated actions and shocks. Policies may be deterministic rules, forecasts, OR solvers, learned policies or LLM-driven controllers. Global objective and local incentives must be explicit.

## Research questions
| ID | Question | Primary evidence |
|---|---|---|
| RQ1 | When does a learned or LLM policy exceed strong classical baselines? | Paired cost, fill, tail risk and compute |
| RQ2 | Does multi-agent coordination add value at equivalent information and budget? | Matched single/multi-agent ablation |
| RQ3 | How does stochastic decision variability propagate across tiers? | Repeated identical external paths; order and cost dispersion |
| RQ4 | What is the marginal value of forecasts, tools, information sharing and negotiation? | Factorial and single-factor ablations |
| RQ5 | Can bounded execution and verification prevent constraint violations? | Deterministic invariants, failure injection |
| RQ6 | When do service and risk objectives conflict? | Pareto analysis, recovery and CVaR |
| RQ7 | How robust are controllers out of distribution? | Frozen holdouts and topology/shock shifts |
| RQ8 | Can results transfer to real business? | Authorized data, calibration, prospective evaluation |

Stage 01 covers a single SKU, four tiers and synthetic demand. Its experiments establish hypotheses, not proof of real-world performance. Refer to the [archived results](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01/research).
