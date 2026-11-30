Checkout failures previously existed only inside a simulated single-process order
route. Add a separate FastAPI inventory service, a real HTTP checkout journey,
shared trace propagation and custom business spans while preserving the original
order debugging route.

Apply error/transaction/breadcrumb privacy hooks and scoped trace propagation.
Keep structured logs for legacy mode and capture handled 5xx failures through the
framework integration once. Add offline cross-process tests, CORS checks,
unavailable-dependency coverage, a Python lockfile and backend CI.

Validation: 43 pytest checks passed on this branch in the connected Linux workspace.
Tests assert parent/trace linkage, exact error counts, business attributes, seeded
PII removal and legacy behavior. Hosted ingestion and GitHub CI remain unverified.
