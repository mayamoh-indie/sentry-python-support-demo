# Customer implementation playbook

## Outcome and discovery

Example customer: a small commerce team can see checkout failures in logs but
cannot connect a browser report to the inventory request that caused it. The
implementation goal is a trace from browser interaction through checkout and
inventory, actionable errors with release attribution, and useful business
context without customer data.

Before changing a real customer application, record:

| Question | Decision to capture | Accountable owner |
| --- | --- | --- |
| Which journey and failure matter? | Checkout success, slow dependency, reservation failure | Product owner |
| Which services, runtimes and deployments? | Browser/Vite, FastAPI API and inventory; existing SDKs/OTel agents | Engineering lead |
| What is already collected? | Log fields, retention, alerts, error grouping, trace propagation | Observability owner |
| What data may leave each boundary? | Approved fields, prohibited PII, residency, retention, source-code policy | Security/privacy owner |
| What is the volume and budget? | Requests/day, errors/day, spans/trace, desired sample rates | Platform owner |
| How will developers respond? | Issue ownership, on-call routing, escalation and rollback authority | Team lead |
| What is already in production? | Project slugs, release naming, CI permissions, deploy rollback | Release owner |

The table is a proposed engagement framework, not a claim that a real customer
approved these decisions.

## Implementation sequence

1. **Baseline:** Run `python scripts/run_migration.py`. Capture current status/body
   behavior and diagnostic gaps. In a real rollout, compare the same traffic
   windows and releases; retain the existing telemetry until parity is proven.
2. **Configure projects:** Choose separate frontend/API/inventory projects in one
   organization, or share a Python project and distinguish services with tags.
   Configure DSNs privately and assign engineering ownership. Set a shared lab
   environment and immutable release string. DSNs identify destinations; auth
   tokens are separate, server-side CI credentials.
3. **Instrument backend:** Preserve framework error capture. Trace the real
   dependency call with the HTTP client integration. Add `checkout.submit` and
   `inventory.reserve` spans. Keep names low cardinality; store only approved
   quantity, outcome, value in cents and currency attributes.
4. **Connect frontend:** Initialize before checkout handlers run. Enable browser
   tracing and allow trace headers only to the exact API origin. At the API,
   allow that frontend origin plus `sentry-trace` and `baggage` in CORS. At a
   customer proxy, verify these headers are forwarded unchanged. Assess incoming
   trace trust and sampling at the public edge before production.
5. **Apply privacy policy:** Review both SDK hook paths, stack locals, request
   bodies, breadcrumbs and source-map access. Run seeded marker tests. Add
   server-side Sentry scrubbing for defense in depth. Adapt the demo policy to
   the customer's actual schema before real data is introduced.
6. **Integrate releases:** Configure GitHub/Sentry repository integration and CI
   variables. Run the release workflow in dry-run mode first. Publish a lab
   release only when token/project access is ready. Deploy its built frontend
   and exact backend environment values; then validate source-mapped frames.
7. **Canary:** Roll out to a small approved traffic cohort. Compare HTTP behavior,
   trace completeness, error usefulness and event volume against the baseline.
   Monitor latency using enough samples and a representative workload. Avoid
   running overlapping auto-instrumentation agents without a compatibility test.
8. **Handoff:** Complete the acceptance matrix and evidence pack below. Train an
   owner to reproduce, diagnose, roll back and revalidate. Retire old telemetry
   only after the owner's agreed observation period and sign-off.

## Acceptance matrix

| Check | Acceptance criterion | Evidence to retain |
| --- | --- | --- |
| Application behavior | Same status/body for baseline, canary and rollback workloads | Generated migration report |
| Trace propagation | Browser header parent links to API; API HTTP span links to inventory | Chromium and subprocess assertions; live trace URL |
| Useful diagnostics | Slow inventory span is visible; failure has inventory stack and API impact | Captured events and live issue/trace URLs |
| Business context | Quantity/value/currency/outcome retained with stable span names | Span payload / live attributes |
| Data minimization | Seeded email/token/header markers absent from SDK envelopes | Python/JS/browser test output and privacy review |
| Release attribution | Same immutable release across all components | Build manifest and live events |
| JavaScript source maps | Browser error resolves to original source function and line | Live issue screenshot or URL, privately reviewed |
| Ownership | Issue routes to named team; notification tested against lab recipient | Customer-owned alert test and runbook |
| Volume/performance | Within agreed daily quota and latency budget | Measured canary window, volume and latency comparison |
| Rollback | Legacy behavior returns with Sentry disabled | Rollback report and operational rehearsal |

Automated local checks cover behavior, SDK payloads, trace links and seeded privacy
markers. Hosted ingestion, notification routing, production overhead and source-map
resolution require live evidence; leave those rows pending until observed.

## Sampling, cost and scale

For planning, 100,000 new root requests/day at a 10% trace sample rate gives roughly
10,000 sampled traces/day. With an average of 12 spans each, that is roughly
120,000 spans/day before product-specific ingestion rules. Parent sampling and
cross-service traces affect how this estimate applies to each project. Measure
actual usage and compare the customer's plan limits; do not infer pricing from
this illustrative arithmetic. Error volume is budgeted separately.

Agree what can be sampled and what must remain in an independent business system.
Use stable route/span names. Never add email, order IDs or arbitrary customer IDs
to tags, transaction names or metrics dimensions. Measure tail latency and SDK
queue pressure under representative load before broad rollout.

## Rollback and escalation

Triggers: any seeded data leak, unacceptable behavior/latency regression, missing
critical errors, or quota pressure beyond the agreed threshold. Pause expansion,
retain the failing release identifier, and involve the assigned owner.

For this lab, set `OBSERVABILITY_MODE=legacy` and restart **both** Python processes.
Clear `VITE_SENTRY_DSN` and rebuild/restart the frontend to disable browser delivery.
Keep structured logs for diagnosis. Production rollbacks should use the customer's
normal immutable deploy rollback, not ad hoc edits to running instances.

If privacy is implicated, stop capture first and follow the organization's event
removal process. Re-run tests, investigate the offending field and SDK path, then
repeat acceptance before restoring telemetry. Do not paste raw payloads or tokens
into support tickets.

Handoff pack: topology and service owners, approved field schema, runtime versions,
DSN-to-project mapping, release/CI setup, migration report, test results, live
issue/trace/source-map evidence, open risks, alert owners and rollback instructions.
