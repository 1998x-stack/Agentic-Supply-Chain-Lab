# System architecture and code taxonomy

## Separation of concerns

```text
frontend / docs         browser simulator, results, local API console
      |
api                     validation, HTTP, JSON, request limits
      |
benchmarks              registry, controller adapters, replay, paired experiments
      |
agents / policies / planning  action contracts, forecast rules, OR, scenario search
      |
environments            state, event queues, stock and order conservation
      |
evaluation              metrics and statistical comparison
```

The environment is authoritative. The current controller is trusted in-process Python. Snapshot copying is an integrity measure, not a security boundary. Future remote agent adapters must receive serialized observations rather than executable code or references to live state.

| Domain | Current modules | Future separation |
|---|---|---|
| Environment | beer_game, stress | graph topology, products, typed events, snapshots |
| Policies | inventory; fixed rules in beer_game | reusable forecast and controller interfaces |
| Planning | optimization; scenario search in stress and unified | exact stochastic planning, reusable candidate search |
| Benchmarks | inventory, optimization, stress, unified | declarative registry, replay and batch scheduling |
| Evaluation | metrics facade | independent metrics, bootstrap, invariants, behavioral eval |
| Agents | protocol, adapters, harness, tools, runtime | live provider transport, scoped tools, coordination |
| API | server | versioned job API, auth if remotely deployed |
| Frontend | native HTML/CSS/JS | unified trace viewer, agent conversation replay |
| Data | data/README.md | authorized datasets, schemas, immutable manifests |
| Documentation | research/ | evidence, design, protocols, reports and roadmap |

This migration deliberately preserves numerical implementations and uses absolute package imports. A few older modules still bundle environment, planning and measurement functions; the table identifies planned extraction rather than claiming full internal decoupling.

## Repository contract
`src/asc_lab` is the importable Python package. `frontend` is the source of truth for static assets; `docs` is a byte-for-byte build output for Pages. `configs` contains reproducible run parameters; `results` is generated and ignored. `tests` covers Python contracts, existing math and JS parity. `research` is the research record, not a package. CLI commands use module paths. Historical documents preserve original commands for the stage-01 branch.

## Data flow
Scenario seed -> realized path -> observation -> controller -> validated order -> environment transition -> node-week trace -> metrics -> report. Never reveal the future realized path to a deployable controller. The HTTP endpoint returns the full path only after executing the episode.

Stage 02 extension: [Agent framework architecture](agents.md). The local harness uses the same environment callbacks and does not change physical dynamics.
