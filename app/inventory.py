"""Separate process and SDK client: port 8001 in the local topology."""
import asyncio
from pathlib import Path

import sentry_sdk
from dotenv import load_dotenv
from fastapi import FastAPI

from app.checkout import Checkout, Scenario
from app.config import configure_sentry

load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=False)
configure_sentry(service="inventory")
app = FastAPI(title="Synthetic Inventory", version="2.0.0")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/reserve")
async def reserve(payload: Checkout):
    sentry_sdk.set_tag("component", "inventory")
    with sentry_sdk.start_span(op="inventory.reserve", description="inventory.reserve") as span:
        span.set_data("business.quantity", payload.quantity)
        if payload.scenario == Scenario.slow:
            await asyncio.sleep(0.35)
        if payload.scenario == Scenario.failure:
            raise RuntimeError("Synthetic inventory reservation failure")
        return {"reserved": True}
