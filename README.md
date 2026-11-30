# Sentry Python Support Demo

A FastAPI checkout lab with a separate inventory service and Sentry tracing.
The checkout uses synthetic data. The original order troubleshooting route is
still available at `GET /api/orders/999`.

Use Python 3.12. Run these commands from the repository root:

```bash
python -m pip install -r requirements.lock.txt
python -m pytest -q
```

For an interactive checkout, start `python -m uvicorn app.inventory:app --port 8001`
and `python -m uvicorn app.main:app --port 8000` in separate terminals. Send a
JSON body such as `{"scenario":"success","quantity":2}` to `POST /api/checkout`.
The `slow` scenario adds a synthetic inventory delay. The `failure` scenario
returns 502 and leaves both services available.

Use the example environment settings for a local lab. A blank `SENTRY_DSN`
disables delivery. Automated tests capture SDK envelopes locally and verify
trace parentage, checkout outcome and value, error counts, and privacy filtering.

- [Telemetry privacy](docs/privacy.md)
- [Original support walkthrough](docs/original-support-demo.md)
