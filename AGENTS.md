# Research engineering rules

- Keep environment transitions independent of decision policies. Never let an LLM mutate authoritative state.
- Specify timing, initial conditions, costs, demand paths, observations and assumptions before comparing strategies.
- Pair scenarios by seed across policies. Compare equivalent information access and compute budgets.
- Validate inventory, backlog, order conservation and timing; test equilibrium and edge cases.
- Separate simulated metrics from real business claims. Report terminal effects, failure cases and missing evidence.
- Do not introduce network/API dependencies into the core simulator. Never commit secrets or private business data.
- Run python -m unittest -v and regenerate the baseline report after changing the model.
