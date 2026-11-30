"""Demo telemetry policy. Drop unstructured payloads; retain diagnostic structure."""
import re
from urllib.parse import urlsplit, urlunsplit

EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
BEARER = re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/-]+=*")
SENSITIVE = {"authorization", "cookie", "set-cookie", "password", "token", "secret",
             "email", "phone", "address", "customer", "customer_id", "user",
             "query_string", "headers", "cookies", "vars", "extra", "request_body"}


def scrub(value):
    if isinstance(value, dict):
        cleaned = {}
        for key, item in value.items():
            if str(key).lower() in SENSITIVE:
                continue
            if key == "request" and isinstance(item, dict):
                item = {k: v for k, v in item.items() if k != "data"}
            cleaned[key] = scrub(item)
        return cleaned
    if isinstance(value, (list, tuple)):
        return [scrub(item) for item in value]
    if isinstance(value, str):
        def clean_url(match):
            try:
                parts = urlsplit(match.group())
                host = parts.netloc.rsplit("@", 1)[-1]
                return urlunsplit((parts.scheme, host, parts.path, "", ""))
            except ValueError:
                return "[url]"
        value = re.sub(r"https?://[^\s]+", clean_url, value)
        return EMAIL.sub("[email]", BEARER.sub("[credential]", value))
    return value


def before_send(event, hint):
    return scrub(event)


def before_breadcrumb(crumb, hint):
    # Free-form console/log messages are unnecessary for this synthetic workload.
    if crumb.get("category") in {"console", "subprocess"} or crumb.get("type") == "log":
        return None
    return scrub(crumb)
