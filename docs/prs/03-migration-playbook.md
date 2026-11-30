Add an executable structured-log baseline → Sentry canary → rollback rehearsal over
identical checkout scenarios. Assert response parity, linked trace/business-span
counts and exactly two distinct service errors. Publish only the synthetic report
as a CI artifact.

Document customer discovery, implementation, privacy limits, acceptance criteria,
sampling/budget decisions, rollout, ownership and rollback. Add a five-minute demo
guide, official references, observed local validation and one verification command.
Preserve the original support walkthrough separately.

Validation: the full verification script passed with 44 Python checks, one
JavaScript test, one Chromium journey, migration parity and a release dry run.
actionlint 1.7.7 and documentation-link checks passed. Hosted validation and
personal-machine execution limits are recorded explicitly.
