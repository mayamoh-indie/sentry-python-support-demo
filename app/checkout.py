import os
import json
import logging
from enum import StrEnum

import httpx2 as httpx
import sentry_sdk
from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field


class Scenario(StrEnum):
    success = "success"
    slow = "slow"
    failure = "failure"


class Checkout(BaseModel):
    model_config = ConfigDict(extra="forbid")
    quantity: int = Field(default=1, ge=1, le=10)
    scenario: Scenario = Scenario.success


def inventory_url():
    return os.getenv("INVENTORY_URL", "http://127.0.0.1:8001").rstrip("/")


async def checkout(payload: Checkout):
    sentry_sdk.set_tag("component", "checkout-api")
    sentry_sdk.set_tag("demo.scenario", payload.scenario.value)
    with sentry_sdk.start_span(op="checkout.submit", description="checkout.submit") as span:
        span.set_data("business.quantity", payload.quantity)
        span.set_data("business.value_cents", payload.quantity * 2500)
        span.set_data("business.currency", "CAD")
        try:
            async with httpx.AsyncClient(timeout=2.0, trust_env=False) as client:
                response = await client.post(
                    inventory_url() + "/reserve",
                    json=payload.model_dump(mode="json"),
                )
                response.raise_for_status()
        except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.RequestError):
            logging.getLogger("business").warning(json.dumps({"operation": "checkout", "outcome": "failed"}))
            span.set_data("business.outcome", "failed")
            span.set_status("internal_error")
            # The pinned framework integration captures handled HTTP 5xx errors.
            # A separate capture_message would duplicate this API failure.
            # Never attach the upstream response body or exception text.
            raise HTTPException(502, "Inventory reservation failed") from None
        logging.getLogger("business").warning(json.dumps({"operation": "checkout", "outcome": "confirmed"}))
        span.set_data("business.outcome", "confirmed")
        return {"status": "confirmed", "quantity": payload.quantity,
                "value_cents": payload.quantity * 2500, "currency": "CAD"}
