"""FastAPI app factory + gRPC server entry. PLAN §10,§20."""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException

from veripay_supervised_model.config import settings
from veripay_supervised_model.service import ScoreRequest, ScoreResponse, evaluate, model_version


def create_app() -> FastAPI:
    """Build the scoring API."""
    app = FastAPI(title="veripay-supervised_model", version="0.1.0")

    @app.get("/health")
    def health() -> dict[str, str]:
        version = model_version()
        if version == "unavailable" and os.getenv("REQUIRE_MODEL") == "1":
            raise HTTPException(503, "Trained model unavailable")
        return {"status": "ok", "service": "veripay-supervised_model", "model_version": version}

    @app.post("/api/v1/score", response_model=ScoreResponse)
    def score(request: ScoreRequest) -> ScoreResponse:
        return evaluate(request)

    return app


app = create_app()


def main() -> None:
    """Run the service (HTTP + gRPC)."""
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=settings.HTTP_PORT)  # pragma: no cover


if __name__ == "__main__":
    main()
