> Historical Stage 01 document. Original commands and layouts apply to the [archived branch](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/tree/stage-01). Results are not new platform measurements.

# V0.2 — Interactive Simulation Dashboard

## Deliverables

Open [docs/index.html](https://github.com/1998x-stack/Agentic-Supply-Chain-Lab/blob/stage-01/docs/index.html) locally in a modern browser. No dependencies, build step, remote calls or API credentials. The site supports editable demand scenarios (including custom integer demand paths), initial inventory, order/shipment delays, holding/backlog costs, week playback, node queues, order propagation, stock/backlog charts, all four policy comparisons, trace CSV and experiment config JSON exports.

The current-week KPI and node panels use the selected policy and prefix of the episode. The comparison table uses full episode results for all four policies. The chart cursor marks the selected week. Changes require running the experiment again; selecting a policy or chart metric does not regenerate data.

## Reproducibility

Run `node tests/dashboard-parity.mjs` with Node 18+. The test extracts the engine directly from the self-contained HTML. It verifies the 128 reference episodes and a 32-bit FNV-1a checksum of 12,800 canonical node rows (role, week, demand, received, shipped, immediate_fill, stock, backlog, outstanding, order, cost in half units), computed from the existing Python trace CSV; expected checksum 0x96f00453. It also checks nearest-even rounding, equilibrium, zero-demand metrics, alternate delays and invalid inputs. This is a regression fingerprint, not a cryptographic proof; use the trace export for row-level inspection. The Python random demand sequences for seeds 42–71 are frozen for 25 weeks to ensure exact replay; shorter runs take prefixes. Custom paths support up to 100 weeks.

## Publication

GitHub Pages: Settings → Pages → Deploy from a branch → main → /docs → Save. The dashboard is self-contained and can also be opened directly from a downloaded HTML file. A deployed site is not assumed to be live until checked.

## Boundaries

The simulator retains V0.1 limitations (single SKU, unlimited external production, no terminal penalties). No LLM agents, real data, new optimization policies or stress-testing mechanisms are added in V0.2.
