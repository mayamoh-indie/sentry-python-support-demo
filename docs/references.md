# Official technical references

Reviewed November 30, 2026. The runnable Python code intentionally targets SDK
2.71.0 and transaction envelopes, not the SDK 3 tracing API.

- [FastAPI integration](https://docs.sentry.io/platforms/python/integrations/fastapi/)
- [HTTPX instrumentation](https://docs.sentry.io/platforms/python/integrations/httpx/) and the SDK's HTTPX2 auto-integration in the pinned dependency set; cross-process tests verify the actual behavior here.
- [Python filtering hooks](https://docs.sentry.io/platforms/python/configuration/filtering/)
- [Python SDK options](https://docs.sentry.io/platforms/python/configuration/options/)
- [JavaScript tracing migration and propagation target matching](https://docs.sentry.io/platforms/javascript/guides/tanstackstart-react/migration/v7-to-v8/)
- [Vite source-map uploading](https://docs.sentry.io/platforms/javascript/guides/solid/sourcemaps/uploading/vite/); the pinned toolkit uses `@sentry/vite-plugin`, with options verified against its installed package.
- [Release API and purpose](https://docs.sentry.io/api/releases/create-a-new-release-for-an-organization/)
- [Sentry token scopes](https://docs.sentry.io/api/permissions/)
- [Python SDK 3 migration announcement](https://changelog.sentry.dev/changelog/python-sdk-v3/)

The exact SDK and bundler/plugin versions are recorded in the Python and npm lock
files. The integration tests, built bundle and local release dry run are the
verification evidence for those versions. Current upstream examples may use newer
APIs and should not be pasted into this pinned implementation without testing.
