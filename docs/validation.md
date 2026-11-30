# Validation record

Reverified on November 30, 2026 on the local Windows machine using Ubuntu WSL2,
Python 3.12.14, Node 24.22.3, and headless Chromium 141.0.7390.37. The Ubuntu
26.04 environment used the Ubuntu 24.04 Chromium build and the required shared
libraries. GitHub Actions uses Ubuntu 24.04 for the browser job.

| Check | Observed result |
| --- | --- |
| Backend PR in isolation | 43 pytest checks passed |
| Final Python suite | 44 pytest checks passed |
| JavaScript privacy test | 1 passed |
| Chromium checkout journey | 1 passed covering success, slow and failure flows, browser errors, privacy and three-component trace linkage |
| Migration replay | Matching status codes and response bodies in baseline, canary and rollback |
| Canary SDK capture | 3 linked checkout traces, 3 business spans and 2 service errors |
| Baseline and rollback | Zero Sentry envelopes and structured checkout logs present |
| Release dry run | Successful Vite build, consistent release manifest and source maps removed from the final artifact |

The full `bash scripts/verify.sh` command passed using locked dependencies.
The original support-demo tests remain in the suite. The inventory traceback in
the Chromium test is part of the intentional failure scenario.

The [migration report](evidence/migration-report.json) records this local run.
Its individual request timings describe the synthetic workload. To regenerate
it, run the verification script. Captures and full logs are ignored in
`artifacts/`.

Live Sentry ingestion, source-map resolution and release publication require
configured lab projects and a scoped CI token. Follow the live acceptance steps
in the [customer implementation playbook](customer-playbook.md).
