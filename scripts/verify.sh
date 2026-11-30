#!/usr/bin/env bash
# Run from the repository root using Linux, macOS, or WSL2; owns ports 5173/8000/8001.
set -euo pipefail
if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.lock.txt
.venv/bin/python -m pytest -q
npm --prefix frontend ci
npm --prefix frontend test
(cd frontend && npx playwright install chromium && npm run test:e2e)
.venv/bin/python scripts/run_migration.py
.venv/bin/python scripts/build_release.py --release sentry-toolkit@local-check
git diff --check
