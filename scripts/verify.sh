#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
python -m unittest discover -s tests -v
python scripts/build_pages.py --check
node tests/dashboard-parity.mjs
python -m asc_lab.benchmarks.unified --weeks 14 --seeds 2 --horizon 3 --samples 2 --no-mpc --output results/ci
python -c "import json; m=json.load(open('results/ci/report.json'))['manifest']; assert (m['cases'],m['episodes'],m['node_weeks'])==(8,72,4032)"
