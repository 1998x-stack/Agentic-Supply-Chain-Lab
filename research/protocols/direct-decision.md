# A2 — LLM direct decision benchmark

## Research question

Does a model's local reasoning improve actual inventory outcomes relative to strong local policies? The primary comparison holds observation timing, physical environment, action cap (60), scenario and cost metric fixed. No external tools or other nodes' state are given to the model. Four separate role-local model instances act sequentially through the existing environment callback. This is not yet an experiment on communication or negotiation.

## Experimental groups

Local: Fixed, Demand Match, Base Stock, frozen V0.3 SES, direct model (or explicitly labeled offline deterministic stub). The rule adapters use the same runtime and cap; SES maintains its own causal forecast state. The LLM sees current observation plus up to eight previous local demands. Information access is local for all, although history representation and algorithmic memory differ. Rule adapter invocations are not paid model calls.

Optional global references: mean_service and Central MPC12 (normal supply only), with their original algorithms, information and action conventions; cap violations are reported. These are contextual references, not matched-information ablations. Oracle remains in the historical benchmark.

Four synthetic profiles, new seeds starting at 600, 14 weeks by default, paired on case ID. No tuning on these paths. Report immediate fill, total holding/backlog cost, tail cost, recovery, terminal quantities, fallbacks and paired bootstrap intervals. One-path intervals are suppressed; two paths per profile are a smoke-scale sample, not sufficient evidence of model superiority. Results of incomplete or fallback-heavy live runs must be labeled as such, not used as pure model performance.

## Provider contract

Use a Chat Completions-compatible endpoint with model ID, messages, completion limit field and usage response. Provider must return choices[0].message.content as text and finish_reason=stop; no native tool calling. Both max_completion_tokens and max_tokens are configurable. No auto-retry, no redirects, no implicit proxy, HTTPS except loopback HTTP. The key is read from ASC_MODEL_API_KEY, never written in a manifest. Provider settings and returned model IDs are recorded; aliases may drift. Use pinned model versions where available.

Versioned system prompt direct-local-v1; hash stored in manifest. The user message contains only week, observation, local demand history and order cap. No case ID, seed, future shock or future demand. One model invocation per decision, no tools. Invalid responses trigger capped Demand Match. A1 harness remains unchanged.

The run-wide ledger counts actual requests, known prompt/completion tokens, estimated costs from user-configured rates, response status and latency. A hard request-count preflight rejects runs exceeding configured calls. The total-token and estimated-cost thresholds stop further calls after observed usage, not exact billing limits: one call can overshoot, providers may omit usage or charge extra. Missing/invalid usage stops subsequent calls; current decision may still be valid. An HTTP/transport failure with unknown usage also stops new requests. No automatic retries. Network socket timeout is not a hard end-to-end deadline. Estimated USD excludes cache discounts, special tiers and other charges. Configure provider-side spend limits separately. Do not reuse an output directory; JSONL is flushed after each episode. A partial failed run is not silently removed.

## Run

Offline (no credentials, no network):
    python -m asc_lab.benchmarks.direct --output results/direct-offline

Optional global references:
    python -m asc_lab.benchmarks.direct --include-global --output results/direct-global

Live: copy configs/provider.example.json to an ignored private path, set exact endpoint/model, positive call/token/spend limits and verified token prices. Export ASC_MODEL_API_KEY locally. Then explicitly opt in:
    python -m asc_lab.benchmarks.direct --live --provider-config /path/to/provider.json --profiles normal --seeds 1 --weeks 14 --output results/direct-live-001

One normal path requires 56 requests (four nodes × 14 weeks); default four profiles × two seeds × 14 weeks requires 448 model requests. The offline baseline still uses the same number of decisions per method. No real provider is invoked by CI or by the static website.

Artifacts: manifest.json (frozen paths and prompt hash), episodes.jsonl (summary, actions and physical traces), provider-events.jsonl (actual call telemetry, empty offline), report.json (paired aggregate and run coverage). Raw provider reasoning and credentials are not persisted. Physical replay is not model regeneration. No current live-model result is claimed until a configured run completes.
