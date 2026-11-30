# Telemetry privacy policy

The lab accepts only synthetic scenario names and bounded quantity on checkout.
Unknown request fields are rejected. It never needs names, addresses, payment
details or customer identifiers.

| Surface | Policy |
| --- | --- |
| Python SDK defaults | `send_default_pii=False`, no stack locals, no request bodies |
| Errors and transactions | Recursive filtering through `before_send` and `before_send_transaction` |
| Requests | Remove headers, cookies, bodies and query strings; strip URL credentials/query/fragment |
| User/free-form context | Remove user and extra objects and known sensitive field keys |
| Text | Redact email-shaped strings and Bearer credentials; sanitize embedded HTTP URLs |
| Breadcrumbs | Filter log/console or input/click content; scrub remaining breadcrumb metadata |
| Business spans | Keep approved synthetic quantity/value/currency/outcome fields |
| Trace identity | Keep trace IDs and parent/span IDs for diagnostic linkage |
| Browser replay | Not enabled |
| Source maps | Hidden while building; removed from final artifact; CI token stays server-side |

Tests inspect actual serialized backend envelopes and intercepted browser delivery
for seeded email/token values. Direct hook tests check nested structures and
preservation of business attributes. The capture runner always overrides the DSN
and disables dotenv, so tests cannot publish to a developer's real destination.

This is a demonstrated filtering policy for this workload, not a general PII
classifier or compliance certification. Unknown sensitive keys, secrets embedded
in arbitrary messages or path segments, custom integrations, source code context,
and local process/access logs require separate review. Treat local logs and
captured test files as internal. Do not send real data through demo endpoints.

For a customer deployment, replace assumptions with an approved field inventory,
review every enabled SDK product and version, add server-side scrubbing, restrict
source-code/source-map access, configure retention, and test representative payloads
at the actual egress boundary. Revalidate when enabling logs, replay, profiling or
streamed spans; this toolkit does not enable those products.
