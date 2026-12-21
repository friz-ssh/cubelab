"""Run the CubeLab API with uvicorn."""

import uvicorn

from .app import app


def main() -> None:
    """Start the development server."""
    uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
