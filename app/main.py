import os
from datetime import UTC, datetime

from fastapi import FastAPI
from pydantic import BaseModel, Field

APP_ENV = os.getenv("APP_ENV", "development")
APP_VERSION = os.getenv("APP_VERSION", "0.1.0")

app = FastAPI(title="Pulse Telemetry API", version=APP_VERSION)

# Temporary in-memory store for Step 2 (we will connect PostgreSQL in Step 3)
telemetry_store: list[dict] = []


class TelemetryPayload(BaseModel):
    device_id: str = Field(..., min_length=1, max_length=64)
    metric_name: str = Field(..., min_length=1, max_length=64)
    value: float


@app.get("/")
def read_root():
    return {
        "service": "pulse-telemetry-api",
        "environment": APP_ENV,
        "version": APP_VERSION,
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/telemetry", status_code=201)
def ingest_telemetry(payload: TelemetryPayload):
    record = {
        "device_id": payload.device_id,
        "metric_name": payload.metric_name,
        "value": payload.value,
        "recorded_at": datetime.now(UTC).isoformat(),
    }
    telemetry_store.append(record)
    return record


@app.get("/telemetry")
def list_telemetry():
    return {"count": len(telemetry_store), "items": telemetry_store}