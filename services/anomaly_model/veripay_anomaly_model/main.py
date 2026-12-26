"""FastAPI app factory + gRPC server entry. PLAN §11."""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException

from veripay_anomaly_model.config import settings
from veripay_anomaly_model.service import AnomalyRequest, AnomalyResponse, evaluate, model_version


def create_app() -> FastAPI:
    """Build the anomaly scoring API."""
    app = FastAPI(title="veripay-anomaly_model", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        version = model_version()
        if version == "unavailable" and os.getenv("REQUIRE_MODEL") == "1":
            raise HTTPException(503, "Trained model unavailable")
        return {"status": "ok", "service": "veripay-anomaly_model", "model_version": version}

    @app.post("/api/v1/score", response_model=AnomalyResponse)
    def score(request: AnomalyRequest) -> AnomalyResponse:
        return evaluate(request)

    return app


app = create_app()


def main() -> None:
    """Run the service (HTTP + gRPC)."""
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.HTTP_PORT)  # pragma: no cover


if __name__ == "__main__":
    main()
