Add a JavaScript checkout client with browser error capture, tracing, restricted
propagation targets and privacy hooks. A Chromium integration test asserts the
browser/API/inventory parent chain and intercepts Sentry delivery.

Add a manually dispatched release workflow that verifies first and defaults to a
dry run. It shares one release identifier across components, supports source-map
upload and commit association, and records backend release settings in the
artifact. It does not deploy the app or create a deployment record. Inventory can
use a separate project DSN within the same organization.

Validation: 44 pytest checks, one JavaScript privacy test and one Chromium journey
passed. The release dry run builds successfully and removes source maps from the
final artifact. Live publication/source-map resolution and GitHub CI remain unverified.
