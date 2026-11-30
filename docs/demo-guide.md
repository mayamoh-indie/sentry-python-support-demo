# Five-minute implementation demonstration

The [illustrated walkthrough](toolkit-tour.md) has screenshots you can use
alongside the running lab and links to the captured evidence.

1. **Customer problem, 30 seconds:** A checkout complaint spans a browser and two
   services. Logs show failure but do not connect the journey. Open the topology
   and name the acceptance criteria: linkage, useful context, safe data, release
   attribution and reversible rollout.
2. **Trace the journey, 90 seconds:** Run success then slow inventory. With live
   lab DSNs configured, open the resulting trace and follow browser fetch → API
   → inventory. Explain that the delay sits inside `inventory.reserve`, not the
   browser. Without live DSNs, show the test assertions and offline report and
   explicitly label them as local SDK evidence.
3. **Diagnose failure, 60 seconds:** Trigger failed checkout. API returns 502 while
   inventory returns 500. Locate the inventory exception, then its API impact
   under the same trace. Compare the original `/api/orders/999` support example.
4. **Explain delivery choices, 60 seconds:** Show business span attributes and
   privacy hooks. Describe what is excluded, what the tests prove, and why
   sampled checkout values are not accounting totals. Show the release workflow
   and source-map strategy; distinguish a dry run from live publication.
5. **Show migration and handoff, 60 seconds:** Run the migration replay, compare
   baseline/canary/rollback, show behavior parity. Open the playbook's acceptance
   matrix and mark live evidence as pending unless it has actually been captured.

Suggested application description after local validation:

> Extended a FastAPI support demo into a Sentry implementation toolkit with a
> monitored JavaScript checkout, distributed tracing across two Python services,
> custom business spans, tested privacy filtering, release automation, and a
> reversible migration replay with a customer implementation playbook.

Describe it as a portfolio implementation lab. Do not describe it as a production
customer deployment or claim measured business impact, live source-map validation,
or GitHub CI success without the corresponding evidence.
