# Sentry Forward Deployment Toolkit

A runnable implementation lab for onboarding a customer to Sentry: instrument a
checkout journey, connect its distributed trace, protect telemetry, introduce
release tracking, and rehearse a reversible observability migration.

Built by Yash Kaushik. Synthetic workload; no customer, payment, or production
traffic. Extends the original Python support demo while preserving its order
troubleshooting route.

## Why this toolkit exists

A checkout report can start in the browser while the delay or error originates
in a downstream service. This lab gives a support engineer one trace to follow
from the browser request through FastAPI to inventory. The trace carries
checkout outcome and value alongside the technical signals. Release tracking
gives the team a commit to investigate when an error appears after a change.

![The synthetic checkout completes and shows the confirmed quantity, value in cents, and currency.](docs/images/checkout-success.png)

The screenshots show the working demo and the trace, migration, and release
evidence captured during local verification. [Walk through the screenshots](docs/toolkit-tour.md).

```mermaid
flowchart TD
    B["Browser checkout :5173"] -->|"fetch + trace headers"| A["FastAPI checkout :8000"]
    A -->|"HTTP + trace headers"| I["Inventory service :8001"]
    B -.-> S["Sentry organization"]
    A -.-> S
    I -.-> S
```

| Capability | Implementation and evidence |
| --- | --- |
| FastAPI instrumentation | Automatic framework integration; original unhandled order failure preserved |
| Distributed tracing | Real API → inventory HTTP call; tests assert trace ID and parent span linkage |
| Frontend JavaScript | Browser SDK, tracing, browser error scenario and Chromium journey test |
| Business telemetry | Checkout outcome, quantity, value in cents and currency on custom spans |
| Release tracking | GitHub Actions workflow, commit association and source map upload configuration |
| Migration | Executable structured-log baseline → Sentry canary → rollback comparison |
| Customer playbook | Discovery, rollout gates, acceptance criteria, ownership and handoff |
| Integration tests | Separate HTTP processes, captured SDK payloads, CORS, privacy and browser linkage |
| PII filtering | Error/transaction/breadcrumb hooks; tests seed private values and inspect envelopes |

## Adopt it in stages

1. **Pick one customer journey.** Agree on a successful outcome, a slow
   dependency, and a failure to investigate. Record existing responses, logs,
   and the service owner before adding instrumentation.
2. **Instrument a staging copy.** Set up the frontend, API, and inventory
   projects in the same Sentry organization. Share a release identifier,
   restrict trace propagation to trusted services, and review the approved
   fields in captured events with the privacy owner.
3. **Validate and canary.** Run the integration checks and release dry run.
   Confirm a live lab trace and source-mapped browser error before exposing the
   integration to a small cohort. Compare behavior, trace completeness, and
   event volume against the baseline.
4. **Hand off and rehearse rollback.** Keep the existing logs through the
   canary, name the team responsible for alerts and rollback, and verify that
   disabling Sentry restores the baseline telemetry mode. The rollout gates and
   evidence to retain are in the [customer implementation playbook](docs/customer-playbook.md).

## Run on your machine

Use Python 3.12 and Node 24. For all automated checks on Linux, macOS or WSL2:

```bash
bash scripts/verify.sh
```

Stop anything using ports 5173, 8000 or 8001 first. The suite starts and stops its
own services. Tests disable dotenv and use offline transports, so a developer's
live Sentry settings do not receive test events. Linux may need browser system
dependencies installed with `cd frontend && npx playwright install --with-deps chromium`.

For an interactive demo, install and configure the Python services:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock.txt
cp .env.example .env
python -m uvicorn app.inventory:app --port 8001
```

In a second terminal using the same virtual environment:

```bash
python -m uvicorn app.main:app --port 8000
```

In a third terminal:

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev
```

Open http://127.0.0.1:5173 and try successful, slow and failing checkout, then the
browser error button. Native Windows manual setup uses
`.venv\Scripts\Activate.ps1` and `Copy-Item .env.example .env`; the browser test
runner and verification script target Linux/macOS/WSL2.

A blank DSN runs the application locally without Sentry delivery. For live lab
inspection, set `SENTRY_DSN` for the API, optionally `SENTRY_INVENTORY_DSN` for a
separate inventory project, and `VITE_SENTRY_DSN` in `frontend/.env` for JavaScript.
All projects must be in the same organization. Keep release and environment equal
across services. Restart after changing configuration.

## Scenarios and expected results

| Trigger | Result | Diagnostic evidence |
| --- | --- | --- |
| Checkout / success | 200, confirmed | Linked browser/API/inventory trace, confirmed business span |
| Checkout / slow | 200 after inventory delay | 350ms synthetic delay inside `inventory.reserve` |
| Checkout / failure | API 502, inventory 500 | One handled API exception plus one inventory exception, same trace |
| Inventory stopped | API 502 | Safe API failure event, API remains responsive |
| Browser error button | Page stays usable | JavaScript issue with synthetic error |
| `GET /api/orders/999` | 500 | Original `OrderProcessingError`, meaningful application frames |
| Invalid checkout quantity/scenario/extra field | 422 | Rejected before business processing |

`GET /health` is a process health check. It does not verify Sentry ingestion.
There is no database, payment gateway, authentication system or production deploy.
Keep intentional failure routes local to a lab.

## Configuration

| Setting | Default / behavior |
| --- | --- |
| `SENTRY_DSN` | Empty; API destination, inventory fallback |
| `SENTRY_INVENTORY_DSN` | Empty; uses `SENTRY_DSN` unless supplied |
| `SENTRY_ENVIRONMENT` | `candidate-demo` |
| `SENTRY_RELEASE` | `sentry-support-demo@2.0.0` |
| `SENTRY_TRACES_SAMPLE_RATE` | Code default 0.1; example file 1.0 for lab verification |
| `INVENTORY_URL` | `http://127.0.0.1:8001`; only configured host gets outgoing trace headers |
| `FRONTEND_ORIGIN` | `http://127.0.0.1:5173`; exact CORS origin |
| `OBSERVABILITY_MODE` | `sentry`; `legacy` keeps checkout logs and disables SDK capture |
| `VITE_API_ORIGIN` | `http://127.0.0.1:8000` |
| `VITE_SENTRY_ENVIRONMENT` / `VITE_SENTRY_RELEASE` | Browser equivalents of Python defaults |

Frontend tracing is sampled at 1.0 for this lab. Reduce it for a customer rollout.
Errors and tracing have independent sampling. Business spans are sampled telemetry,
so their counts and values are not an authoritative sales ledger. Trace headers
should only cross trusted service boundaries. Internal inventory HTTP deliberately
ignores ambient proxy variables for this local topology.

Python SDK **2.71.0** is retained and locked with transitive Python dependencies;
JavaScript packages have an npm lockfile. SDK 3 has a different tracing API; an SDK
upgrade needs separate migration and privacy tests.

## Release tracking

[Prepare Sentry release](.github/workflows/releases.yml) is manually dispatched,
defaults to a dry run, and publishes only from `main` after verification succeeds.
It uses `sentry-toolkit@<commit SHA>` across frontend and backend settings, associates
commits, uploads hidden source maps and finalizes the release after the build.
Source maps are removed from the final artifact. No application is deployed and
no Sentry deployment record is created.

Configure Actions secret `SENTRY_AUTH_TOKEN` and repository variables `SENTRY_ORG`,
`SENTRY_PROJECT_API`, `SENTRY_PROJECT_INVENTORY`, `SENTRY_PROJECT_FRONTEND`,
`VITE_SENTRY_DSN` and `VITE_API_ORIGIN`. Configure Sentry's GitHub repository
integration before automatic commit association. Use a scoped organization CI
token with release/source-map permissions. Never prefix this token with `VITE_`.
Project variables must match the DSN destinations; the two Python projects may
share one slug when using one DSN.

```bash
python scripts/build_release.py --release sentry-toolkit@local-check
```

The build's `release.json` includes backend release/environment settings to apply
when deploying. If live publication fails, the workflow fails; inspect the draft
release and upload errors before retrying. Source-map upload and resolved frames
require the live acceptance checks in the playbook.

## Migration and customer delivery

```bash
python scripts/run_migration.py
```

This runs the same three HTTP scenarios in structured-log baseline, Sentry canary,
and rollback modes, asserts response parity, and writes a measured JSON report to
`artifacts/migration/report.json`. The canary captures offline Sentry SDK envelopes;
it does not migrate an external vendor account or prove hosted ingestion.

- [Customer implementation playbook](docs/customer-playbook.md)
- [Migration walkthrough](docs/migration.md)
- [Privacy policy and limits](docs/privacy.md)
- [Validation record](docs/validation.md)
- [Five-minute interview demonstration](docs/demo-guide.md)
- [Original support demo walkthrough](docs/original-support-demo.md)
- [Official technical references](docs/references.md)

MIT licensed. Live Sentry ingestion, source-map resolution and GitHub-hosted
workflow execution remain separate from local verification.
