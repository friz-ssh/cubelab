# CubeLab

[![CI](https://github.com/friz-ssh/cubelab/actions/workflows/ci.yml/badge.svg)](https://github.com/friz-ssh/cubelab/actions/workflows/ci.yml)

Rubik's Cube engine and interactive workbench. The engine is pure Python: the FastAPI service solves
the full CFOP pipeline (cross, F2L, OLL, PLL) and returns per-move frames, and the Next.js
workbench lets you edit a cube state, scramble it, solve it, and watch the solution play back in
3D. A camera scanner for sticker colors is planned later.

> Status: early development. The cube engine (full CFOP with OLL/PLL case recognition), validation,
> the FastAPI endpoints, and the web workbench are working and tested; Roux, shareable state links,
> and camera capture are next.

## Repository layout

```text
cubelab/
├─ packages/
│  └─ cubecore/        Python engine (state, moves, validation, solvers)
├─ apps/
│  ├─ api/             FastAPI service (/health, /validate, /apply, /solve, /scramble)
│  └─ web/             Next.js workbench (sticker editor, 3D preview, step player)
├─ .github/workflows/  CI (Python checks + web lint, typecheck, build)
├─ AGENTS.md           Working agreement for AI agents and contributors
└─ pyproject.toml      uv workspace, lint, type-check, and test config
```

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/), Node.js 20.9+, and Git. Python 3.12+ is supported;
`.python-version` pins 3.14 for development and `uv` installs it automatically.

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

Then start the web workbench in a second terminal and open <http://localhost:3000>:

```bash
cd apps/web
npm install
npm run dev
```

## Development commands

| Command                            | Purpose                            |
| ---------------------------------- | ---------------------------------- |
| `uv run pytest -q`                 | Run all tests                      |
| `uv run ruff check .`              | Lint                               |
| `uv run ruff format .`             | Format                             |
| `uv run ruff format --check .`     | Verify formatting (CI mode)        |
| `uv run pyright`                   | Strict type check                  |
| `uv sync --dev`                    | Install/update the workspace       |
| `cd apps/web && npm run lint`      | Lint the web workbench             |
| `cd apps/web && npm run typecheck` | Type-check the web workbench       |
| `cd apps/web && npm run build`     | Production-build the web workbench |

Everything above must pass before a change is merged; CI runs the Python and web checks.

## Design principles

- **One source of truth for cube logic.** All move tables, validation, and solving live in Python.
  The web client receives the cube state after each move and displays those frames instead of
  reimplementing move permutations in TypeScript.
- **Geometry, not lookup tables.** Move permutations are generated from 3D sticker geometry, so
  slices, wide moves, and rotations stay consistent.
- **Validate before solving.** Every externally supplied state (form input, shared link, camera
  scan) passes `validate` first.
- **Test solvers as properties.** A solver is only accepted if applying its output always yields
  the expected stage goal for random scrambles, plus known-case fixtures.

## Solver roadmap

| Capability                                       | Status                  |
| ------------------------------------------------ | ----------------------- |
| Full 3x3 state validation                        | Done                    |
| Optimal D-layer cross (face turns)               | Done                    |
| CFOP: Official F2L (41 cases + solved, per slot) | Done                    |
| CFOP: OLL and PLL with case recognition          | Done                    |
| Roux (after CFOP)                                | Next                    |
| Web workbench (editor, scramble, 3D)             | Done (full CFOP stages) |
| Shareable cube-state links                       | Planned                 |
| Camera color detection                           | Planned                 |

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
- The OLL solver recognizes the 57 orientation cases plus solved under U rotation and orients the
  last layer using algorithms generated from safe macros that preserve the cross and F2L.
- The PLL solver recognizes the 21 permutation cases plus solved ignoring AUF and finishes the cube,
  including the final AUF turn. Case labels for OLL/PLL are CubeLab identifiers, not standard
  numbering.
- `validate` detects wrong color counts, twisted corners, flipped edges, mirrored pieces, duplicate
  pieces, and parity errors.
- The web workbench keeps all cube logic in Python: it calls the API for scrambling, validation,
  and solving, then renders the 54-sticker frames returned for each move.

See [`packages/cubecore/README.md`](packages/cubecore/README.md),
[`apps/api/README.md`](apps/api/README.md), and [`apps/web/README.md`](apps/web/README.md) for
module details, API contracts, and the workbench guide, plus [`AGENTS.md`](AGENTS.md) for the
working agreement.
