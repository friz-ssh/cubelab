# AGENTS.md

Working agreement for AI agents and contributors in this repository.

## Project

CubeLab is a Rubik's Cube engine and workbench. Python (`packages/cubecore`) is the only source of
truth for cube state, move tables, validation, and solvers. `apps/api` is the FastAPI service;
`apps/web` (Next.js) will be added later.

## Layout

- `packages/cubecore/src/cubecore/` — engine
  - `facelets.py` — 3D positions/normals, slot indexing, `SOLVED`
  - `moves.py` — move definitions, permutation tables, notation parser
  - `cube.py` — immutable `Cube`
  - `validation.py` — reachability checks (`InvalidCubeError`)
  - `cross.py` — optimal D-cross solver
  - `render.py` — terminal net renderer
- `apps/api/src/api/` — FastAPI app (`app.py`, entrypoint `api.__main__:main`)
- Tests live in `<package>/tests/`.

## Commands

Run from the repository root (use `uv`):

```bash
uv sync --dev
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run python -m cubecore "R U R' U'"
uv run api
```

## Conventions

- Python 3.12+ syntax; line length 100; ruff rules `E, F, I, UP, B`; pyright strict must pass.
- Keep `Cube` immutable and sticker order `URFDLB`.
- Never hand-edit move permutations. Moves are generated from geometry in `moves.py`; add a
  definition to `BASE_MOVES` and test it against inverses, 4x order, and known equivalences.
- Raise `ValueError`/`InvalidCubeError` with clear messages for invalid input. Validate any
  external state before solving.
- Solver functions return normalized move tokens; tests must verify property-style on random
  scrambles (solution + scramble solves the stage) plus fixed fixtures.
- Do not duplicate cube logic in TypeScript. The API returns per-move frames so the web client only
  animates.
- Add tests for every behavior change; update docstrings and README when public behavior changes.
- Do not add dependencies without a clear reason. Do not commit secrets or `.env` files.

## Definition of done

`uv run ruff check .`, `uv run ruff format --check .`, `uv run pyright`, and `uv run pytest -q` all
pass, and docs reflect the change.

## Roadmap priorities

1. FastAPI endpoints (`/validate`, `/apply`, `/solve`, `/scramble`).
2. Next.js workbench: sticker editor, scramble input, 3D cube playback, shareable state links.
3. Advanced CFOP (F2L, OLL, PLL with case recognition). CFOP is the primary method.
4. Roux as a second method.
5. Camera color detection (guided capture, classification, manual correction, validation).
