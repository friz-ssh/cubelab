# CubeLab API

HTTP service for CubeLab, built with FastAPI.

## Run

From the repository root:

```bash
uv run api
```

The server listens on <http://127.0.0.1:8000>. Interactive docs are available at
<http://127.0.0.1:8000/docs>.

## Endpoints

| Method | Path      | Description        |
| ------ | --------- | ------------------ |
| GET    | `/health` | Liveness and version |

Planned: `/validate`, `/apply`, `/solve`, and `/scramble`. The solver endpoint will return the
cube state after each move so the web client can animate a solution without reimplementing cube
logic in TypeScript.
