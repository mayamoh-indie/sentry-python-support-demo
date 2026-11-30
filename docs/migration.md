# Rehearse an observability migration

The implemented source is structured checkout logs, and the destination is Sentry
SDK error/tracing instrumentation. This is a real instrumentation toggle over the
same running application workload. It does not claim a Datadog/New Relic migration,
historical data transfer or an OpenTelemetry collector cutover.

```bash
python scripts/run_migration.py
```

The script starts two separate HTTP service processes for each stage and runs
success, 350ms inventory delay and inventory failure. It asserts status/body parity
and captures local SDK envelopes, then shuts the processes down.

| Stage | Mode | What the report must show |
| --- | --- | --- |
| Baseline | `legacy` | 200/200/502, structured success/failure logs, zero Sentry events |
| Canary | `sentry` | Same responses, three linked checkout traces, three business spans, two error events |
| Rollback | `legacy` | Same responses and zero Sentry events after disabling instrumentation |

The failure produces two distinct error signals, one inventory exception and one
safe handled API exception, linked by the shared trace. Repeated HTTP logging is not captured
as extra error events. These are different service signals rather than duplicate
manual and framework capture of the same exception.

`artifacts/migration/report.json` records per-request elapsed times and counts.
One local run is not an overhead benchmark, a production canary, or proof of hosted
Sentry delivery. The captured envelopes prove what the SDK prepared for transport.
Keep the legacy telemetry during a real overlap window, measure parity, data
handling and budget on representative traffic, then retire it only after acceptance.

Manual rollback requires restarting both Python services with
`OBSERVABILITY_MODE=legacy`. Browser delivery has its own build-time DSN setting;
disable it separately or redeploy the previous frontend artifact. The automated
migration script covers the backend rollout/rollback; browser instrumentation is
covered by the separate Chromium integration test.
