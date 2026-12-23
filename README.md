# CubeLab

[![CI](https://github.com/friz-ssh/cubelab/actions/workflows/ci.yml/badge.svg)](https://github.com/friz-ssh/cubelab/actions/workflows/ci.yml)

Rubik's Cube engine and interactive workbench. The engine is pure Python; the upcoming web
interface will let you edit a cube state, solve it, and watch the solution play back move by move.
A camera scanner for sticker colors is planned after the web workbench.

> Status: early development. The cube engine (cross + F2L), validation, and the FastAPI endpoints
> are working and tested; OLL/PLL and the web UI are next.

## Repository layout

```text
cubelab/
├─ packages/
│  └─ cubecore/        Python engine (state, moves, validation, solvers)
├─ apps/
│  └─ api/             FastAPI service (/health, /validate, /apply, /solve, /scramble)
├─ .github/workflows/  CI (ruff, pyright, pytest)
├─ AGENTS.md           Working agreement for AI agents and contributors
└─ pyproject.toml      uv workspace, lint, type-check, and test config
```

`apps/web` (Next.js) will be added when the workbench starts.

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) and Git. Python 3.12+ is supported; `.python-version`
pins 3.14 for development and `uv` installs it automatically.

```bash
git clone https://github.com/friz-ssh/cubelab.git
cd cubelab
uv sync --dev
```

Try the engine in the terminal:

```bash
uv run python -m cubecore "R U R' U'"
```

Start the API (health check at `/health`, docs at `/docs`):

```bash
uv run api
```

## Development commands

| Command                        | Purpose                              |
| ------------------------------ | ------------------------------------ |
| `uv run pytest -q`             | Run all tests                        |
| `uv run ruff check .`          | Lint                                 |
| `uv run ruff format .`         | Format                               |
| `uv run ruff format --check .` | Verify formatting (CI mode)          |
| `uv run pyright`               | Strict type check                    |
| `uv sync --dev`                | Install/update the workspace         |

Everything above must pass before a change is merged; CI runs the same checks.

## Design principles

- **One source of truth for cube logic.** All move tables, validation, and solving live in Python.
  The web client will receive the cube state after each move and animate between frames instead of
  reimplementing move permutations in TypeScript.
- **Geometry, not lookup tables.** Move permutations are generated from 3D sticker geometry, so
  slices, wide moves, and rotations stay consistent.
- **Validate before solving.** Every externally supplied state (form input, shared link, camera
  scan) passes `validate` first.
- **Test solvers as properties.** A solver is only accepted if applying its output always yields
  the expected stage goal for random scrambles, plus known-case fixtures.

## Solver roadmap

| Capability                              | Status  |
| --------------------------------------- | ------- |
| Full 3x3 state validation               | Done    |
| Optimal D-layer cross (face turns)      | Done    |
| CFOP: F2L (41 cases + solved, per slot) | Done    |
| CFOP: OLL and PLL with case lookup      | Next    |
| Roux (after CFOP)                       | Planned |
| Web workbench (editor, 3D playback)     | Planned |
| Camera color detection                  | Planned |

CFOP comes first because it matches how the author actually solves the cube. Roux follows later as
a second method.

## Engine details

- Sticker order is `URFDLB` (Kociemba facelet convention).
- `Cube` is immutable; `apply("R U R' U'")` returns a new state.
- The cross solver runs BFS from the solved cross over all 190,080 cross states and returns an
  optimal face-turn solution (at most 8 moves).
- The F2L solver recognizes the 41 cases plus the solved state in each slot, uses a per-slot
  algorithm database, and extracts pieces from other slots with safe macros. Every algorithm
  preserves the cross and all other F2L slots.
- `validate` detects wrong color counts, twisted corners, flipped edges, mirrored pieces, duplicate
  pieces, and parity errors.

See [`packages/cubecore/README.md`](packages/cubecore/README.md) for module details and
[`AGENTS.md`](AGENTS.md) for the working agreement.
