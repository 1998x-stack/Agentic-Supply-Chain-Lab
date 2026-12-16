# Website and GitHub Pages

## Site map
- index.html — research portal and startup instructions
- simulator.html — existing standalone four-tier Beer Game and CSV export
- benchmark.html — historical V1.0 result comparison and factorial ablations
- lab.html — live Python simulation, metrics, weekly state table, charts, JSON export
- research.html — classified document catalog
- agents.html — Stage 02 architecture and offline acceptance results

Edit frontend/, not docs/. Build using python scripts/build_pages.py; verify with --check. The static site works under a repository subpath because page navigation and assets use relative URLs. The API uses same-origin /api/v1/... and intentionally shows an unavailable state on static hosts.

## Publish
Option A: Settings -> Pages -> Deploy from a branch -> main -> /docs. Option B: select GitHub Actions, then run the optional manual Publish Pages workflow. Use one deployment mode, not both. Expected URL: https://1998x-stack.github.io/Agentic-Supply-Chain-Lab/. A successful source commit does not prove deployment. Check workflow status and the actual site. No administration permission is assumed.

## Local runtime
Run sh scripts/serve.sh (default loopback port 8000). The live lab needs this process. GitHub Pages is a static host; do not deploy Python credentials or expose the research server publicly.

- direct.html — A2 experiment groups, planned call calculator, CLI instructions (no live model calls).
