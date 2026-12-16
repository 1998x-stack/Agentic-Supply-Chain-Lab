# Experiment protocol

1. Define state, transition timing, objective, service definition, physical constraints, and information access before comparing methods.
2. Freeze paths and configurations. Pair every supported method by case ID; keep model randomness distinct from scenario randomness. Use fresh controllers per episode.
3. Distinguish local, shared, global and clairvoyant information. Do not compare an oracle as if it were deployable. Match compute and tools for architectural ablations.
4. Evaluate total cost, immediate retail fill, terminal stock/backlog/outstanding, bullwhip, CVaR, recovery/censoring and violation/fallback counts. For LLMs also log tokens, latency, retries, tool calls and invalid actions.
5. Select hyperparameters on development paths only. Record holdout IDs and uncertainty intervals; no unreported retuning or selective dropping of failed runs.
6. Keep raw traces/config manifests with a run ID and provenance. Report numerical assumptions, solver statuses and null/undefined metric conventions.
7. Use deterministic invariant tests and causal-prefix tests before interpreting results.

The default unified experiment follows the historical 20-week, 10-seed V1.0 setup. The smoke test is only a quality check (8 paths, 72 episodes, 4,032 node-weeks). Old results are not relabeled as new runs.
