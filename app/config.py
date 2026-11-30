import os
import re

import sentry_sdk
from sentry_sdk.integrations.logging import LoggingIntegration

from app.privacy import before_send, before_breadcrumb


def parse_trace_sample_rate(value: str) -> float:
    message = "SENTRY_TRACES_SAMPLE_RATE must be a finite number between 0 and 1."
    try:
        rate = float(value)
    except ValueError:
        raise ValueError(message) from None
    if not 0 <= rate <= 1:
        raise ValueError(message)
    return rate


def read_nonblank_setting(name: str, default: str) -> str:
    value = os.getenv(name, default).strip()
    if not value:
        raise ValueError(f"{name} must not be blank.")
    return value


def configure_sentry(service="checkout-api") -> None:
    mode = os.getenv("OBSERVABILITY_MODE", "sentry")
    if mode not in {"legacy", "sentry"}:
        raise ValueError("OBSERVABILITY_MODE must be legacy or sentry.")
    if mode == "legacy":
        sentry_sdk.init(dsn="", default_integrations=False)
        return
    environment = read_nonblank_setting("SENTRY_ENVIRONMENT", "candidate-demo")
    release = read_nonblank_setting("SENTRY_RELEASE", "sentry-support-demo@2.0.0")
    sample_rate = parse_trace_sample_rate(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1"))
    dsn = os.getenv("SENTRY_DSN", "").strip()
    if service == "inventory":
        dsn = os.getenv("SENTRY_INVENTORY_DSN", "").strip() or dsn
    try:
        sentry_sdk.init(
            dsn=dsn,
            environment=environment,
            release=release,
            traces_sample_rate=sample_rate,
            trace_propagation_targets=[
                "^" + re.escape(
                    os.getenv("INVENTORY_URL", "http://127.0.0.1:8001").rstrip("/")
                ) + "/"
            ],
            before_send=before_send,
            before_send_transaction=before_send,
            before_breadcrumb=before_breadcrumb,
            integrations=[LoggingIntegration(event_level=None)],
            send_default_pii=False,
            include_local_variables=False,
            max_request_body_size="never",
        )
        sentry_sdk.set_tag("service", service)
    except ValueError:
        # SDK parsing errors can include parts of the supplied DSN.
        raise ValueError("Invalid Sentry configuration; check SENTRY_DSN.") from None
