# Sentry Forward Deployment Toolkit walkthrough

Use this walkthrough to explain how a support engineer can reproduce a report,
localize it across services, and hand an observability integration over to the
team that operates it. The checkout images are from the running lab in Chromium.
The evidence image is rendered from the same run's offline SDK captures,
migration report, and release manifest.

## Follow a checkout

A successful request returns the reserved quantity and value. The browser adds
trace headers to the API call, and FastAPI propagates the trace to the inventory
service. In the slow scenario, the trace locates the delay in
`inventory.reserve`, which gives support a service to investigate.

![The checkout page shows a confirmed reservation for one item worth 2500 CAD cents.](images/checkout-success.png)

In the failure scenario, the checkout reports HTTP 502. The API and inventory
errors share the trace, so the support engineer can follow the customer-visible
failure to the inventory exception. The original order troubleshooting endpoint
still offers a short example for inspecting Python stack frames.

![The inventory-failure scenario shows Checkout failed (502) and directs the reader to the inventory trace.](images/checkout-failure.png)

The browser error button demonstrates a JavaScript error while the page remains
usable. The automated run intercepted the SDK envelope and verified that seeded
email and token markers were removed.

![The checkout page reports that a synthetic browser error was triggered and directs the reader to the JavaScript issue in Sentry.](images/browser-error.png)

## Check trace linkage, rollout, and release evidence

The browser span ID matches the API transaction's parent. The API's outgoing span
ID matches the inventory transaction's parent. The custom checkout span carries
the outcome and value. The migration replay kept HTTP statuses and response
bodies equal across baseline, canary, and rollback. The release dry run recorded
one release identifier, with zero source maps in the frontend artifact.

![Offline verification evidence showing matching trace parent IDs, three linked canary traces and business spans, two canary errors, and the release dry-run result.](images/offline-evidence.png)

- Use the captured events and [migration walkthrough](migration.md) to rehearse
  trace inspection and rollback.
- Use the [privacy policy](privacy.md) to review which fields the demo filters
  and which need a customer-specific policy.
- Use the GitHub-hosted dry run to see the verification jobs and frontend
  artifact. Hosted Sentry ingestion and source-map resolution require live lab
  validation. [GitHub Actions run](https://github.com/mayamoh-indie/sentry-python-support-demo/actions/runs/46492675728)

## Apply it to a customer rollout

Start with a staging journey and retain the existing logs. Ask the service owner
to define expected responses, the observability owner to define trace and
volume targets, and the privacy owner to approve fields. Promote to a small
canary after the team can reproduce the failure, identify the relevant service
and release, and rehearse rollback. Use the acceptance matrix to record owners,
results, and the live checks still pending. [Customer implementation playbook](customer-playbook.md).
