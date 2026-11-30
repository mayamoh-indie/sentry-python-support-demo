from pathlib import Path

import sentry_sdk
from dotenv import load_dotenv
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.checkout import Checkout, checkout

from app.config import configure_sentry
from app.services import Order, process_order

load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=False)

configure_sentry()

app = FastAPI(title="Sentry Forward Deployment Toolkit", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://127.0.0.1:5173")],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "sentry-trace", "baggage"],
)


@app.get("/")
async def root() -> dict[str, str]:
    return {"service": "sentry-support-demo", "status": "ok"}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/orders/{order_id}")
async def get_order(order_id: int) -> Order:
    sentry_sdk.set_tag("component", "order-api")
    sentry_sdk.set_context("order", {"id": order_id, "synthetic": True})
    return process_order(order_id)


@app.post("/api/checkout")
async def submit_checkout(payload: Checkout):
    return await checkout(payload)
