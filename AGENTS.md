# Engineering and research rules

- Read research/architecture/system.md and research/protocols/experiment.md before modifying behavior.
- Environment alone commits state; policies consume observations or copied snapshots. Never allow model text to mutate environment internals.
- Preserve stage-01; do not alter its branch or historical reported numbers. Label migrated studies as historical.
- Put code by responsibility, not release number: environments, policies, planning, benchmarks, evaluation, agents, api. Document any new dependency or public contract.
- Use paired paths, fresh policy state, separate scenario/model randomness, causal visibility and equal information/budget comparisons. Report failure, cost, service, uncertainty and terminal effects.
- Validate actions, invariants, error paths and reproducibility. No credentials, private business data or generated large traces in Git.
- Edit frontend/ only; regenerate docs/ with scripts/build_pages.py. Static Pages must not pretend to have a live Python backend.
- Run sh scripts/verify.sh before publication. Distinguish local tests from remote CI and deployment.
- No live model call without explicit configuration and bounded budgets. Do not describe protocol stubs as evaluated LLM agents.
