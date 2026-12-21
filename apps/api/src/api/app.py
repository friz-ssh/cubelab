"""FastAPI application for CubeLab."""

from fastapi import FastAPI

API_VERSION = "0.1.0"


def create_app() -> FastAPI:
    """Build the CubeLab API application."""
    app = FastAPI(title="CubeLab API", version=API_VERSION)

    @app.get("/health")
    def health() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok", "version": API_VERSION}

    return app


app = create_app()
